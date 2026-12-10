"""D1 확인 스크립트: 관문(구간 틱·ccbs ±5%), 기준선, 최대 차수, 환경 검사.

실행(.venv_rl 의 파이썬):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.d1_check

결과는 runs/rl_noalgo/d1/d1_check.json 에 쓴다. 학습은 하지 않는다.
"""
# [수정 2026-12-10] 신규: RL D1 관문·기준선·차수·환경 검사
import argparse
import json
import os
import pathlib
import random
import time

import numpy as np

from frybot_control import map_catalog
from frybot_control.rl import common as C
from frybot_control.rl import env as E
from frybot_control.rl import executor as X
from frybot_control.rl import features as F
from frybot_control.rl import mock_ref

GATE_TOL = 0.05  # ccbs 소요 허용 차(±5%)


def check_degrees() -> dict:
    """모든 지도(proto 포함)의 최대 차수."""
    out = {}
    for m in ['proto'] + map_catalog.map_ids():
        g = C.load_graph(m)
        deg, node = C.max_degree(g)
        out[m] = dict(max_degree=deg, node=node, nodes=len(g.nodes),
                      edges=len(g.edges), ok=deg <= C.MAX_DEGREE)
    return out


class _Once:
    """처음 한 번만 목적지(이웃 노드)를 제안하는 제어기(구간 틱 검사용)."""

    def __init__(self):
        self.sent = False

    def decide(self, ex, ready):
        if self.sent or not ready:
            return {}
        self.sent = True
        return {ready[0].rid: ready[0].goal}


def exec_segment_ticks(graph, a: str, b: str) -> int:
    """실행기에서 한 구간의 허가부터 도착까지 틱 수."""
    ex = X.Executor(graph, [a], [b], rids=C.ROBOT_IDS[:1])
    ex.run(_Once())
    grant = next(r['t'] for r in ex.log if r['ev'] == 'GRANT')
    arrive = next(r['t'] for r in ex.log if r['ev'] == 'ARRIVE')
    return round((arrive - grant) / C.DT)


def check_segments(map_id: str) -> dict:
    """모든 방향 구간의 도착 틱을 MockFleet 과 비교."""
    g = C.load_graph(map_id)
    rows = []
    for a in sorted(g.adj):
        for b, d in sorted(g.adj[a]):
            ref = mock_ref.segment_ticks(map_id, a, b)
            mine = exec_segment_ticks(g, a, b)
            rows.append(dict(seg=f'{a}->{b}', dist=round(d, 4),
                             mock=ref['ticks'], exec=mine,
                             model_s=round(C.segment_time(d), 2),
                             same=ref['ticks'] == mine))
    return dict(n=len(rows), same=sum(r['same'] for r in rows),
                rows=rows)


def run_exec_ccbs(sc: C.Scenario, jitter=0.0, seed=0) -> dict:
    """실행기에서 ccbs 기준선."""
    g = C.load_graph(sc.map_id)
    ex = X.Executor(g, sc.starts, sc.goals, rids=C.ROBOT_IDS[:len(sc.starts)],
                    jitter=jitter, seed=seed)
    ctl = X.CcbsController()
    res = ex.run(ctl)
    res['plan_failed'] = ctl.failed
    res['plan'] = ctl.summary()
    return res


def compare(sc: C.Scenario) -> dict:
    """한 시나리오의 MockFleet ccbs 와 실행기 ccbs 비교."""
    ref = mock_ref.run_scenario(sc)
    mine = run_exec_ccbs(sc)
    judged = ref['replans'] == 0 and ref['retreats'] == 0
    diff = None
    if ref['makespan'] and mine['reason'] == 'success':
        diff = (mine['makespan'] - ref['makespan']) / ref['makespan']
    return dict(
        scenario=sc.name, starts=sc.starts, goals=sc.goals,
        mock=ref, exec=mine,
        diff=None if diff is None else round(diff, 4),
        judged=judged,
        within=None if diff is None else abs(diff) <= GATE_TOL)


def random_scenarios(map_id: str, n: int, k: int, seed: int):
    """겹치지 않는 무작위 출발·목적지 k 대 시나리오 n 개."""
    g = C.load_graph(map_id)
    nodes = sorted(g.nodes)
    rng = random.Random(seed)
    out = []

    def spread(xs):
        return not any(C.nodes_conflict(g, x, y)
                       for i, x in enumerate(xs) for y in xs[i + 1:])

    while len(out) < n:
        s = rng.sample(nodes, k)
        t = rng.sample(nodes, k)
        if spread(s) and spread(t) and all(
                a != b for a, b in zip(s, t, strict=True)):
            out.append(C.Scenario(f'R{len(out)}', map_id, tuple(s),
                                  tuple(t)))
    return out


def check_random_ccbs(map_id: str, n: int, seed: int) -> dict:
    """무작위 3대 시나리오에서 재계획·RETREAT 0 인 경우만 ±5% 판정(추가)."""
    rows = []
    for sc in random_scenarios(map_id, n, 3, seed):
        c = compare(sc)
        rows.append(dict(name=sc.name, starts=sc.starts, goals=sc.goals,
                         judged=c['judged'], diff=c['diff'],
                         within=c['within'], mock=c['mock']['makespan'],
                         exec=c['exec']['makespan'],
                         exec_reason=c['exec']['reason'],
                         replans=c['mock']['replans'],
                         retreats=c['mock']['retreats']))
    judged = [r for r in rows if r['judged']]
    return dict(n=len(rows), judged=len(judged),
                within=sum(bool(r['within']) for r in judged),
                max_abs_diff=max((abs(r['diff']) for r in judged
                                  if r['diff'] is not None), default=None),
                rows=rows)


def check_greedy(map_id: str, n_random: int, seed: int) -> dict:
    """'최단 경로 + 락만' 탐욕 기준선: S1·S2 와 무작위 시나리오의 교착 수."""
    g = C.load_graph(map_id)
    out = {}
    for name, sc in C.SCENARIOS.items():
        ex = X.Executor(g, sc.starts, sc.goals)
        res = ex.run(X.GreedyController())
        stuck = [b.rid + '@' + b.node for b in ex.bots if b.node != b.goal]
        res['stuck'] = stuck
        out[name] = res
    for k in (2, 3):
        cnt = dict(success=0, deadlock=0, timeout=0)
        for sc in random_scenarios(map_id, n_random, k, seed + k):
            ex = X.Executor(g, sc.starts, sc.goals, rids=C.ROBOT_IDS[:k])
            res = ex.run(X.GreedyController())
            cnt[res['reason']] += 1
        out[f'random_{k}robots'] = dict(n=n_random, **cnt)
    return out


# [수정 2026-12-11] 단계(Stage)·지도 섞기·관측 225 차원 환경에 맞춤
def check_env(map_id: str, episodes: int, seed: int) -> dict:
    """무작위(마스크 안) 행동 롤아웃: 예외·무한 루프·락 위반·관측 범위."""
    env = E.NoAlgoEnv(main_map=map_id, alt_map=None)
    rng = np.random.default_rng(seed)
    outcomes = dict(success=0, deadlock=0, timeout=0)
    max_steps = lock_bad = obs_bad = 0
    t0 = time.perf_counter()
    for ep in range(episodes):
        env.set_stage(E.Stage(int(rng.integers(1, 4)), p_face=0.5,
                              p_alt_map=0.0))
        opts = None
        if ep % 10 == 0 and map_id == C.MAIN_MAP:
            opts = {'scenario': C.SCENARIOS['S1' if ep % 20 else 'S2']}
        obs, info = env.reset(seed=seed + ep, options=opts)
        steps = 0
        while True:
            mask = env.action_masks()
            a = int(rng.choice(np.flatnonzero(mask)))
            obs, r, term, trunc, info = env.step(a)
            steps += 1
            if env.lock_violation():
                lock_bad += 1
            if obs.shape != (F.FULL_DIM,) or not np.all(
                    np.abs(obs) <= 1.0 + 1e-6) or not np.all(
                        np.isfinite(obs)):
                obs_bad += 1
            if term or trunc:
                outcomes[info['outcome']] += 1
                break
            if steps > 10000:
                raise AssertionError(f'무한 루프 의심: ep {ep}')
        max_steps = max(max_steps, steps)
    return dict(episodes=episodes, outcomes=outcomes, max_steps=max_steps,
                lock_violation_steps=lock_bad, obs_out_of_range=obs_bad,
                sec=round(time.perf_counter() - t0, 1))


def check_policy_exec(map_id: str, n: int, seed: int) -> dict:
    """평가 실행기 + 정책 제어기(무작위 마스크 행동) 연결 검사."""
    g = C.load_graph(map_id)
    rng = np.random.default_rng(seed)
    cnt = dict(success=0, deadlock=0, timeout=0)
    viol = unprop = rej = 0
    for sc in random_scenarios(map_id, n, 3, seed):
        ex = X.Executor(g, sc.starts, sc.goals, keep_log=False)

        def act(obs, mask):
            return int(rng.choice(np.flatnonzero(mask)))

        res = ex.run(X.PolicyController(act))
        cnt[res['reason']] += 1
        viol += res['lock_violations']
        unprop += res['unproposed_moves']
        rej += res['rejects_lock']
    return dict(n=n, **cnt, lock_violations=viol, unproposed_moves=unprop,
                rejects_lock=rej)


def main():
    """D1 검사를 모두 돌려 JSON 으로 저장하고 요약을 출력."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='runs/rl_noalgo/d1')
    ap.add_argument('--random', type=int, default=30)
    ap.add_argument('--episodes', type=int, default=1000)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    res = {}
    res['degrees'] = check_degrees()
    res['segments'] = check_segments(C.MAIN_MAP)
    res['scenarios'] = {n: compare(sc) for n, sc in C.SCENARIOS.items()}
    res['scenarios_ref_prefer_yield_off'] = {
        n: {k: v for k, v in mock_ref.run_scenario(
            sc, prefer_yield=False).items() if k != 'trace'}
        for n, sc in C.SCENARIOS.items()}
    res['random_ccbs'] = check_random_ccbs(C.MAIN_MAP, a.random, a.seed)
    res['greedy'] = check_greedy(C.MAIN_MAP, 100, a.seed)
    res['env'] = {m: check_env(m, a.episodes if m == C.MAIN_MAP else 200,
                               a.seed)
                  for m in (C.MAIN_MAP,) + C.TRANSFER_MAPS}
    res['policy_exec'] = check_policy_exec(C.MAIN_MAP, 50, a.seed)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'd1_check.json', 'w') as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    seg = res['segments']
    degs = {m: v['max_degree'] for m, v in res['degrees'].items()}
    print(f'degrees: {degs}')
    print(f"segments: {seg['same']}/{seg['n']} same ticks")
    for n, c in res['scenarios'].items():
        print(f"{n}: mock {c['mock']['makespan']} exec {c['exec']['makespan']}"
              f" diff {c['diff']} judged {c['judged']} "
              f"(replans {c['mock']['replans']}, "
              f"retreats {c['mock']['retreats']})")
    rc = res['random_ccbs']
    print(f"random ccbs: judged {rc['judged']}/{rc['n']}, "
          f"within {rc['within']}, max|diff| {rc['max_abs_diff']}")
    print('greedy:', {k: (v.get('reason') or v) for k, v in
                      res['greedy'].items()})
    print('env:', {m: (v['outcomes'], v['max_steps'],
                       v['lock_violation_steps'], v['obs_out_of_range'])
                   for m, v in res['env'].items()})
    print('policy_exec:', res['policy_exec'])
    print('wrote', out / 'd1_check.json')
    os.sys.stdout.flush()


if __name__ == '__main__':
    main()
