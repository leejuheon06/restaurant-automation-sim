"""학습한 정책을 평가 실행기(dt=0.1)에서 결정적 행동으로 평가.

실행(.venv_rl):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.evaluate MODEL.zip \\
    --suites targets face2 gen --out runs/rl_noalgo/eval/<이름>

묶음(suite):
  targets  S1, S2(성공 기준 시나리오)
  gen      고정 일반화 사례 10개(cases.GEN_CASES)
  face2    v07 2대 마주 보기(서로의 자리로) 고정 20건: 기다리는 쪽·우회
           하는 쪽 궤적 분류
  single   v07 1대 무작위 고정 20건
  jitter   S1·S2 를 jitter 0.2 로 5회씩
  dev      모델 선택용 DEV 20개(cases.DEV_CASES). 소요비 = RL / ccbs 이상적
           공동 계획(배율 0.9), 공동 계획 실패 사례는 SIPP 대체 값으로 나눔
           (GEN 은 최종 보고에 한 번만 쓰고 선택에는 쓰지 않음)

ccbs 비교값(targets·gen): 이상적 공동 계획(실행기, 계획 배율 0.9 = 실기기
설정, 주 비교값), 같은 계획 배율 1.0, 공동 계획 실패 시 SIPP 대체 변형,
현재 관제 실제 동작(MockFleet, 명령 순차·RETREAT 포함).
"""
# [수정 2026-12-11] 신규: RL D안 평가 스크립트
import argparse
import json
import pathlib
import random

import numpy as np

from frybot_control.rl import cases
from frybot_control.rl import common as C
from frybot_control.rl import executor as X
from frybot_control.rl import features as F
from frybot_control.rl import mock_ref


def load_act(path: str):
    """모델을 불러 (관측, 마스크) -> 결정적 행동 함수를 돌려준다."""
    from sb3_contrib import MaskablePPO
    model = MaskablePPO.load(path, device='cpu')
    # [수정 2026-12-11] 10차 검토 뒤 관측이 233 이 되어, 옛 225 모델은
    # 새 라이브락 열을 뺀 관측을 받게 함(이식본과 같은 행동)
    cols = None
    if model.observation_space.shape[0] != F.FULL_DIM:
        from frybot_control.rl import expand_input
        cols = expand_input.column_map()

    def act(obs, mask):
        x = obs if cols is None else obs[cols]
        a, _ = model.predict(x, action_masks=mask, deterministic=True)
        return int(a)
    return act


def path_len(graph, path) -> float:
    """노드 목록의 주행 거리(m)."""
    return sum(graph.dist(a, b) for a, b in zip(path, path[1:]))


def run_policy(act, sc: C.Scenario, jitter=0.0, seed=0) -> dict:
    """정책 한 번 실행(결과 + 로봇별 우회·대기 분석)."""
    g = C.load_graph(sc.map_id)
    n = len(sc.starts)
    ex = X.Executor(g, sc.starts, sc.goals, rids=C.ROBOT_IDS[:n],
                    jitter=jitter, seed=seed)
    ctl = X.PolicyController(act)
    res = ex.run(ctl)
    res['decisions'] = ctl.decisions
    detour = {}
    for b in ex.bots:
        short = g.shortest_dist(sc.starts[b.index], sc.goals[b.index])
        detour[b.rid] = round(path_len(g, res['paths'][b.rid]) - short, 3)
    res['detour_m'] = detour
    return res


def free_time(sc: C.Scenario) -> float:
    """1대가 막힘 없이 최단 경로로 갈 때 시간(초, 연속 시간 모델)."""
    g = C.load_graph(sc.map_id)
    path = _hop_path_w(g, sc.starts[0], sc.goals[0])
    return sum(C.segment_time(g.dist(a, b)) for a, b in zip(path, path[1:]))


def _hop_path_w(g, a, b):
    """정적 최단 거리 경로(지도 거리표를 따라감, 탐색 결과 아님)."""
    gd = g.sp_from(b)
    path = [a]
    while path[-1] != b:
        u = path[-1]
        path.append(min(g.adj[u], key=lambda e: e[1] + gd[e[0]])[0])
    return path


def run_ccbs(sc: C.Scenario, factor=C.PLAN_SPEED_FACTOR,
             fallback=False) -> dict:
    """실행기에서 ccbs 기준선."""
    g = C.load_graph(sc.map_id)
    n = len(sc.starts)
    ex = X.Executor(g, sc.starts, sc.goals, rids=C.ROBOT_IDS[:n],
                    keep_log=False)
    ctl = X.CcbsController(plan_speed=C.SPEED * factor, fallback=fallback)
    res = ex.run(ctl)
    return dict(reason=res['reason'], makespan=res['makespan'],
                success=res['success'], joint_failed=ctl.failed,
                used_fallback=ctl.used_fallback)


def ccbs_columns(sc: C.Scenario) -> dict:
    """결과표용 ccbs 값 네 가지."""
    ideal = run_ccbs(sc)
    out = dict(
        ccbs_ideal=ideal,
        ccbs_ideal_x1=run_ccbs(sc, factor=1.0),
        ccbs_fallback=(run_ccbs(sc, fallback=True)
                       if ideal['joint_failed'] else None))
    ref = mock_ref.run_scenario(sc)
    out['ccbs_fleet'] = dict(makespan=ref['makespan'],
                             replans=ref['replans'],
                             retreats=ref['retreats'])
    return out


def face2_cases(n=20, seed=7) -> list[C.Scenario]:
    """v07 2대 마주 보기 고정 사례(거리 2~6 홉 노드 쌍)."""
    g = C.load_graph(C.MAIN_MAP)
    rng = random.Random(seed)
    nodes = sorted(g.nodes)
    out, seen = [], set()
    while len(out) < n:
        a, b = rng.sample(nodes, 2)
        hops = len(_hop_path(g, a, b)) - 1
        if not 2 <= hops <= 6 or C.nodes_conflict(g, a, b) or \
                (a, b) in seen:
            continue
        seen.add((a, b))
        out.append(C.Scenario(f'F{len(out)}', C.MAIN_MAP, (a, b), (b, a)))
    return out


def _hop_path(g, a, b):
    prev, frontier = {a: None}, [a]
    while frontier and b not in prev:
        nxt = []
        for u in frontier:
            for v, _ in sorted(g.adj[u]):
                if v not in prev:
                    prev[v] = u
                    nxt.append(v)
        frontier = nxt
    path, u = [], b
    while u is not None:
        path.append(u)
        u = prev.get(u)
    return path[::-1]


def single_cases(n=20, seed=11) -> list[C.Scenario]:
    """v07 1대 무작위 고정 사례."""
    g = C.load_graph(C.MAIN_MAP)
    rng = random.Random(seed)
    nodes = sorted(g.nodes)
    return [C.Scenario(f'O{i}', C.MAIN_MAP, (a,), (b,))
            for i, (a, b) in enumerate(rng.sample(nodes, 2)
                                       for _ in range(n))]


def classify_face(res: dict) -> str:
    """2대 마주 보기 결과를 기다림·우회·둘 다·없음으로 분류."""
    if res['reason'] != 'success':
        return 'fail'
    waited = any(v >= 2.0 for v in res['idle_away'].values())
    detoured = any(v > 1e-6 for v in res['detour_m'].values())
    if waited and detoured:
        return 'wait+detour'
    if waited:
        return 'wait'
    if detoured:
        return 'detour'
    return 'none'


# [수정 2026-12-11] 7차 검토: DEV 묶음과 그 ccbs 기준값(한 번 계산해 저장)
DEV_CCBS = 'runs/rl_noalgo/ccbs_dev.json'


def dev_ccbs() -> dict:
    """DEV 사례별 ccbs 기준 소요(초). 파일이 있으면 읽고, 없으면 계산."""
    p = pathlib.Path(DEV_CCBS)
    if p.exists():
        return json.loads(p.read_text())
    out = {}
    for sc in cases.DEV_CASES:
        ideal = run_ccbs(sc)
        fb = run_ccbs(sc, fallback=True) if ideal['joint_failed'] else None
        out[sc.name] = dict(ideal=ideal, fallback=fb,
                            ref=(ideal['makespan'] if ideal['success']
                                 else fb['makespan'] if fb and fb['success']
                                 else None))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def run_dev(act) -> dict:
    """DEV 20개: 성공 수와 소요비(RL / ccbs) 중앙값."""
    base = dev_ccbs()
    rows, ratios = [], []
    for sc in cases.DEV_CASES:
        r = run_policy(act, sc)
        ref = base[sc.name]['ref']
        ratio = (r['makespan'] / ref) if r['success'] and ref else None
        if ratio is not None:
            ratios.append(ratio)
        rows.append(dict(name=sc.name, success=r['success'],
                         reason=r['reason'], makespan=r['makespan'],
                         ccbs=ref, ratio=None if ratio is None
                         else round(ratio, 3),
                         lock_violations=r['lock_violations']))
    return dict(n=len(rows), success=sum(r['success'] for r in rows),
                ratio_med=(round(float(np.median(ratios)), 3)
                           if ratios else None),
                rows=rows)


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--suites', nargs='*',
                    default=['single', 'face2', 'targets', 'gen'])
    ap.add_argument('--out', default='')
    ap.add_argument('--no-ccbs', action='store_true')
    a = ap.parse_args()
    act = load_act(a.model)
    res = {'model': a.model}
    if 'single' in a.suites:
        rows, ratios = [], []
        for sc in single_cases():
            r = run_policy(act, sc)
            rows.append(r)
            if r['success']:
                ratios.append(r['makespan'] / free_time(sc))
        res['single'] = dict(
            n=len(rows), success=sum(r['success'] for r in rows),
            ratio_med=round(float(np.median(ratios)), 3) if ratios else None,
            ratio_max=round(max(ratios), 3) if ratios else None,
            reasons=[r['reason'] for r in rows])
    if 'face2' in a.suites:
        rows = []
        for sc in face2_cases():
            r = run_policy(act, sc)
            rows.append(dict(name=sc.name, starts=sc.starts,
                             kind=classify_face(r), reason=r['reason'],
                             makespan=r['makespan'], paths=r['paths'],
                             idle_away=r['idle_away'],
                             detour_m=r['detour_m'],
                             lock_violations=r['lock_violations']))
        kinds = {}
        for r in rows:
            kinds[r['kind']] = kinds.get(r['kind'], 0) + 1
        res['face2'] = dict(n=len(rows),
                            success=sum(r['reason'] == 'success'
                                        for r in rows),
                            kinds=kinds, rows=rows)
    for suite, scs in (('targets', list(C.SCENARIOS.values())),
                       ('gen', list(cases.GEN_CASES))):
        if suite not in a.suites:
            continue
        rows = []
        for sc in scs:
            r = run_policy(act, sc)
            row = dict(name=sc.name, success=r['success'],
                       reason=r['reason'], makespan=r['makespan'],
                       at_goal=r['at_goal'], min_sep=r['min_sep'],
                       lock_violations=r['lock_violations'],
                       unproposed_moves=r['unproposed_moves'],
                       rejects_lock=r['rejects_lock'],
                       paths=r['paths'], idle_away=r['idle_away'])
            if not a.no_ccbs:
                row.update(ccbs_columns(sc))
            rows.append(row)
        res[suite] = dict(n=len(rows),
                          success=sum(r['success'] for r in rows),
                          rows=rows)
    if 'dev' in a.suites:
        res['dev'] = run_dev(act)
    if 'jitter' in a.suites:
        out = {}
        for sc in C.SCENARIOS.values():
            ok = sum(run_policy(act, sc, jitter=0.2, seed=s)['success']
                     for s in range(5))
            out[sc.name] = f'{ok}/5'
        res['jitter'] = out
    text = json.dumps(res, ensure_ascii=False, indent=1, default=str)
    if a.out:
        p = pathlib.Path(a.out)
        p.mkdir(parents=True, exist_ok=True)
        (p / 'eval.json').write_text(text)
    summary = {k: ({kk: vv for kk, vv in v.items() if kk != 'rows'}
                   if isinstance(v, dict) else v) for k, v in res.items()}
    print(json.dumps(summary, ensure_ascii=False, default=str))
    np.set_printoptions()


if __name__ == '__main__':
    main()
