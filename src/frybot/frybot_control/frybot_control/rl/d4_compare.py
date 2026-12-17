"""4일차 비교표(8차 검토 (4)-3).

행 묶음: S1, S2, GEN 10, DEV 20(모델 선택에 씀), 전이 20(v06b·v05).
열: RL(선택 모델, 결정적 1회), ccbs 이상적 공동 계획 0.9·1.0, ccbs 공동
계획 실패 시 SIPP 대체, MockFleet(현재 디스크 코드로 재계산), 탐욕+락.
기준선을 모두 먼저 계산해 저장한 뒤 RL 을 한 번만 돌린다.

실행(.venv_rl):
  cd ~/frybot_ws && OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.d4_compare \\
    --model runs/rl_noalgo/frozen/d3_selected/seed1_d3ft_ckpt_7778910.zip \\
    --out runs/rl_noalgo/d4
"""
# [수정 2026-12-11] 신규: 4일차 비교표
import argparse
import concurrent.futures
import json
import os
import pathlib
import statistics

from frybot_control.rl import cases
from frybot_control.rl import common as C
from frybot_control.rl import transfer_cases


def groups() -> dict[str, list[C.Scenario]]:
    """비교표 행 묶음."""
    tr = transfer_cases.TRANSFER_CASES
    return {
        'S1': [C.SCENARIOS['S1']],
        'S2': [C.SCENARIOS['S2']],
        'GEN': list(cases.GEN_CASES),
        'DEV': list(cases.DEV_CASES),
        'TRANSFER_v06b': [s for s in tr if s.map_id == 'test_map_v06b'],
        'TRANSFER_v05': [s for s in tr if s.map_id == 'test_map_v05'],
    }


def _brief(r: dict | None) -> dict | None:
    if r is None:
        return None
    return {k: r.get(k) for k in ('reason', 'success', 'makespan',
                                  'joint_failed', 'used_fallback',
                                  'replans', 'retreats', 'error')
            if k in r}


def baselines(sc: C.Scenario) -> dict:
    """한 사례의 기준선 열(RL 없음)."""
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    from frybot_control.rl import evaluate as V
    from frybot_control.rl import executor as X
    from frybot_control.rl import mock_ref
    x09 = V.run_ccbs(sc)
    x10 = V.run_ccbs(sc, factor=1.0)
    fb09 = (V.run_ccbs(sc, fallback=True) if x09['joint_failed'] else None)
    fb10 = (V.run_ccbs(sc, factor=1.0, fallback=True)
            if x10['joint_failed'] else None)
    try:
        m = mock_ref.run_scenario(sc)
        mock = dict(success=m['makespan'] is not None,
                    makespan=m['makespan'], replans=m['replans'],
                    retreats=m['retreats'])
    except Exception as e:  # noqa: BLE001 지도 미지원 등은 기록만
        mock = dict(success=False, makespan=None, error=repr(e)[:200])
    g = C.load_graph(sc.map_id)
    ex = X.Executor(g, sc.starts, sc.goals,
                    rids=C.ROBOT_IDS[:len(sc.starts)], keep_log=False)
    gr = ex.run(X.GreedyController())
    return dict(name=sc.name, map=sc.map_id, ccbs09=_brief(x09),
                ccbs10=_brief(x10), fallback09=_brief(fb09),
                fallback10=_brief(fb10), mockfleet=mock,
                greedy=dict(reason=gr['reason'], success=gr['success'],
                            makespan=gr['makespan']))


def ref10(row: dict) -> float | None:
    """속도 비교 기준: ccbs 1.0, 공동 계획 실패면 1.0 배율 SIPP 대체."""
    for k in ('ccbs10', 'fallback10'):
        r = row.get(k)
        if r and r['success']:
            return r['makespan']
    return None


def summarize(rows: list[dict]) -> dict:
    """묶음 요약: RL 성공 수, RL/ccbs1.0 소요비(성공 사례만), 실패 목록."""
    ratios = [r['ratio10'] for r in rows if r['ratio10'] is not None]

    def cnt(k):
        return sum(bool(r[k] and r[k]['success']) for r in rows)
    return dict(
        n=len(rows), rl_success=cnt('rl'),
        ratio10_med=round(statistics.median(ratios), 3) if ratios else None,
        ratio10_max=round(max(ratios), 3) if ratios else None,
        rl_fail=[f"{r['name']}:{r['rl']['reason']}" for r in rows
                 if not r['rl']['success']],
        ccbs09_success=cnt('ccbs09'), ccbs10_success=cnt('ccbs10'),
        ccbs09_joint_fail=[r['name'] for r in rows
                           if r['ccbs09']['joint_failed']],
        mock_success=cnt('mockfleet'), greedy_success=cnt('greedy'),
        greedy_deadlock=sum(r['greedy']['reason'] == 'deadlock'
                            for r in rows))


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--out', default='runs/rl_noalgo/d4')
    ap.add_argument('--jobs', type=int, default=8)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    gs = groups()
    allsc = [sc for v in gs.values() for sc in v]
    # 1) 기준선을 먼저 모두 계산해 저장(RL 결과를 보기 전)
    with concurrent.futures.ProcessPoolExecutor(a.jobs) as ex:
        base = dict(zip([s.name for s in allsc],
                        ex.map(baselines, allsc), strict=True))
    (out / 'baselines.json').write_text(
        json.dumps(base, ensure_ascii=False, indent=1))
    # 2) RL 한 번(결정적)
    import torch
    torch.set_num_threads(1)
    from frybot_control.rl import evaluate as V
    act = V.load_act(a.model)
    res = {}
    for gname, scs in gs.items():
        rows = []
        for sc in scs:
            r = V.run_policy(act, sc)
            row = dict(base[sc.name])
            row['rl'] = dict(reason=r['reason'], success=r['success'],
                             makespan=r['makespan'],
                             at_goal=r['at_goal'],
                             lock_violations=r['lock_violations'],
                             unproposed_moves=r['unproposed_moves'],
                             min_sep=r['min_sep'], paths=r['paths'],
                             idle_away=r['idle_away'])
            ref = ref10(row)
            row['ratio10'] = (round(r['makespan'] / ref, 3)
                              if r['success'] and ref else None)
            rows.append(row)
        res[gname] = dict(summary=summarize(rows), rows=rows)
    res['_meta'] = dict(model=a.model)
    (out / 'compare.json').write_text(
        json.dumps(res, ensure_ascii=False, indent=1))
    for gname in gs:
        print(gname, json.dumps(res[gname]['summary'], ensure_ascii=False))


if __name__ == '__main__':
    main()
