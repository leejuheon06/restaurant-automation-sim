"""10차 검토 평가·모델 선택(규칙은 학습 결과를 보기 전에 고정).

묶음:
  S1, S2, GEN(10), DEV(20), TRANSFER_v06b(10), TRANSFER_v05(10)
  VAL_GEN(60), HOLDOUT_GEN(60), V05_EXT(30)  (cases_v2.json)
  JITTER: S1·S2 jitter 0.2 씨앗 0~4
소요비 = RL / ccbs 이상적 공동 계획 배율 1.0(공동 계획 실패 시 1.0 배율
SIPP 대체). 52건 기준값은 runs/rl_noalgo/d4/baselines.json, 나머지는
cases_v2.json 의 ccbs10 을 쓴다(DEV 도 1.0 기준).

선택 규칙(사전 고정, 10차 검토 (3)): DEV 20/20 이고 DEV·VAL 락 위반 0 인
후보 중 VAL_GEN 성공 수 최대 -> VAL_GEN 소요비 중앙값 최소 -> DEV 소요비
최대값 최소. v05·v06b·HOLDOUT 은 선택에 쓰지 않는다.

실행(.venv_rl):
  # 선택(DEV + VAL_GEN 만)
  OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.eval_v2 select \\
    --cands 'runs/rl_noalgo_v2/ckpt/seed*_v2ll/ckpt_*.zip' \\
    --out runs/rl_noalgo_v2/select
  # 최종 평가(전체 묶음)
  ... eval_v2 final --models A.zip B.zip --out runs/rl_noalgo_v2/final
"""
# [수정 2026-12-11] 신규: 10차 검토 평가·선택
import argparse
import concurrent.futures
import glob
import json
import os
import pathlib
import statistics

from frybot_control.rl import cases
from frybot_control.rl import cases_v2
from frybot_control.rl import common as C
from frybot_control.rl import transfer_cases

BASE52 = 'runs/rl_noalgo/d4/baselines.json'
SELECT_GROUPS = ('DEV', 'VAL_GEN')
ALL_GROUPS = ('S1', 'S2', 'GEN', 'DEV', 'TRANSFER_v06b', 'TRANSFER_v05',
              'VAL_GEN', 'HOLDOUT_GEN', 'V05_EXT', 'JITTER')


def groups() -> dict[str, list]:
    """묶음 이름 -> [(Scenario, jitter 씨앗 또는 None)]."""
    tr = transfer_cases.TRANSFER_CASES
    v2 = cases_v2.load()
    g = {
        'S1': [C.SCENARIOS['S1']], 'S2': [C.SCENARIOS['S2']],
        'GEN': list(cases.GEN_CASES), 'DEV': list(cases.DEV_CASES),
        'TRANSFER_v06b': [s for s in tr if s.map_id == 'test_map_v06b'],
        'TRANSFER_v05': [s for s in tr if s.map_id == 'test_map_v05'],
        'VAL_GEN': v2['VAL_GEN'], 'HOLDOUT_GEN': v2['HOLDOUT_GEN'],
        'V05_EXT': v2['V05_EXT']}
    out = {k: [(s, None) for s in v] for k, v in g.items()}
    out['JITTER'] = [(C.SCENARIOS[n], j) for n in ('S1', 'S2')
                     for j in range(5)]
    return out


def refs() -> dict[str, float | None]:
    """사례 이름 -> ccbs 1.0 기준 소요(초)."""
    out = {}
    base = json.loads(pathlib.Path(BASE52).read_text())
    for name, row in base.items():
        r = None
        for k in ('ccbs10', 'fallback10'):
            if row.get(k) and row[k]['success']:
                r = row[k]['makespan']
                break
        out[name] = r
    d = json.loads(pathlib.Path(cases_v2.PATH).read_text())
    for v in d.values():
        for c in v['cases']:
            out[c['name']] = c['ccbs10']
    return out


def _run(args) -> dict:
    path, gname, sc, jit = args
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    import torch
    torch.set_num_threads(1)
    from frybot_control.rl import evaluate as V
    act = _act(path)
    r = (V.run_policy(act, sc) if jit is None
         else V.run_policy(act, sc, jitter=0.2, seed=jit))
    return dict(model=path, group=gname, name=sc.name, jitter_seed=jit,
                success=r['success'], reason=r['reason'],
                makespan=r['makespan'], at_goal=r['at_goal'],
                lock_violations=r['lock_violations'],
                unproposed_moves=r['unproposed_moves'],
                min_sep=r['min_sep'], max_revisit=r['max_revisit'],
                backtracks=r['backtracks'])


_ACTS = {}


def _act(path):
    if path not in _ACTS:
        from frybot_control.rl import evaluate as V
        _ACTS[path] = V.load_act(path)
    return _ACTS[path]


def summarize(rows: list[dict], ref: dict) -> dict:
    """묶음 요약(소요비는 성공 사례만, 실패는 따로)."""
    ratios = []
    for r in rows:
        b = ref.get(r['name'])
        r['ratio10'] = (round(r['makespan'] / b, 3)
                        if r['success'] and b else None)
        if r['ratio10'] is not None and r['jitter_seed'] is None:
            ratios.append(r['ratio10'])
    return dict(
        n=len(rows), success=sum(r['success'] for r in rows),
        timeout=sum(r['reason'] == 'timeout' for r in rows),
        deadlock=sum(r['reason'] == 'deadlock' for r in rows),
        lock_violations=sum(r['lock_violations'] for r in rows),
        unproposed_moves=sum(r['unproposed_moves'] for r in rows),
        min_sep=min((r['min_sep'] for r in rows), default=None),
        ratio10_med=(round(statistics.median(ratios), 3)
                     if ratios else None),
        ratio10_max=round(max(ratios), 3) if ratios else None,
        max_revisit=max((r['max_revisit'] for r in rows), default=0),
        fails=[f"{r['name']}"
               + (f"/j{r['jitter_seed']}" if r['jitter_seed'] is not None
                  else '') + f":{r['reason']}"
               for r in rows if not r['success']])


def evaluate_models(paths, gnames, jobs) -> dict:
    """모델 x 묶음 평가. {모델: {묶음: {summary, rows}}}."""
    gs = groups()
    ref = refs()
    tasks = [(p, g, sc, j) for p in paths for g in gnames
             for sc, j in gs[g]]
    with concurrent.futures.ProcessPoolExecutor(jobs) as ex:
        rows = list(ex.map(_run, tasks, chunksize=4))
    out = {}
    for p in paths:
        out[p] = {}
        for g in gnames:
            rs = [r for r in rows if r['model'] == p and r['group'] == g]
            out[p][g] = dict(summary=summarize(rs, ref), rows=rs)
    return out


def rank_key(res: dict):
    """선택 규칙 정렬 키(작을수록 좋음)."""
    dev, val = res['DEV']['summary'], res['VAL_GEN']['summary']
    ok = (dev['success'] == dev['n'] and dev['lock_violations'] == 0
          and val['lock_violations'] == 0)
    return (not ok, -val['success'],
            val['ratio10_med'] if val['ratio10_med'] is not None else 9e9,
            dev['ratio10_max'] if dev['ratio10_max'] is not None else 9e9)


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('select', 'final'))
    ap.add_argument('--cands', nargs='*', default=[])
    ap.add_argument('--models', nargs='*', default=[])
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', type=int, default=12)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.mode == 'select':
        paths = sorted({p for g in a.cands for p in glob.glob(g)})
        res = evaluate_models(paths, SELECT_GROUPS, a.jobs)
        order = sorted(paths, key=lambda p: rank_key(res[p]))
        table = [dict(model=p, **{g: res[p][g]['summary']
                                  for g in SELECT_GROUPS}) for p in order]
        (out / 'select.json').write_text(json.dumps(
            dict(order=table, rows=res), ensure_ascii=False, indent=1))
        for t in table:
            print(t['model'], 'DEV', t['DEV']['success'],
                  t['DEV']['ratio10_med'], t['DEV']['ratio10_max'],
                  'VAL', t['VAL_GEN']['success'],
                  t['VAL_GEN']['ratio10_med'])
        print('selected', order[0] if order else None)
    else:
        res = evaluate_models(a.models, ALL_GROUPS, a.jobs)
        (out / 'final.json').write_text(json.dumps(
            res, ensure_ascii=False, indent=1))
        for p in a.models:
            print(p)
            for g in ALL_GROUPS:
                s = res[p][g]['summary']
                print(' ', g, {k: s[k] for k in (
                    'n', 'success', 'timeout', 'ratio10_med',
                    'ratio10_max', 'lock_violations', 'max_revisit',
                    'fails')})


if __name__ == '__main__':
    main()
