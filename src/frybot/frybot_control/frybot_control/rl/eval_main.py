"""12차 검토 MAIN 평가·선택(사전 고정 규칙 runs/rl_noalgo_v3/select_rule_main.txt).

  select: 후보 풀 -> 관문(S1·S2·GEN·DEV 32건 -> VAL_GEN 60) -> MAIN_VAL 300
          -> 순위. 결과 <out>/select.json
  final:  주어진 모델들을 주어진 묶음으로 평가. 결과 <out>/final.json

실행(.venv_rl):
  cd ~/frybot_ws && OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.eval_main select \\
    --pool runs/rl_noalgo_v3/pool.json --out runs/rl_noalgo_v3/stage1
"""
# [수정 2026-12-12] 신규: 12차 검토 MAIN 관문·선택·판정
import argparse
import concurrent.futures
import json
import os
import pathlib
import statistics

import numpy as np

from frybot_control.rl import cases_main
from frybot_control.rl import eval_v2
# 작업 프로세스가 fork 시점의 모듈을 쓰도록 미리 불러 둠(평가 중 다른
# 파일을 고쳐도 영향 없게)
from frybot_control.rl import evaluate  # noqa: F401

GATE1 = ('S1', 'S2', 'GEN', 'DEV')
MAIN_SETS = ('MAIN_VAL', 'MAIN_TEST_A', 'MAIN_TEST_B')
CHUNK = 30


def groups() -> dict[str, list]:
    """묶음 -> [(Scenario, jitter 씨앗, 종류)]."""
    out = {k: [(sc, j, k) for sc, j in v]
           for k, v in eval_v2.groups().items()}
    out.update(cases_main.load())
    return out


def refs() -> dict:
    """사례 이름 -> ccbs 1.0 소요(초)."""
    r = eval_v2.refs()
    d = json.loads(pathlib.Path(cases_main.PATH).read_text())
    for k in MAIN_SETS:
        for c in d[k]['cases']:
            r[c['name']] = c['ccbs10']
    return r


def _work(args) -> list[dict]:
    """한 모델로 사례 묶음을 돌린다(모델은 한 번만 불러옴)."""
    path, items = args
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    import torch
    torch.set_num_threads(1)
    from frybot_control.rl import evaluate as V
    act = V.load_act(path)
    rows = []
    for gname, sc, jit, kind in items:
        r = (V.run_policy(act, sc) if jit is None
             else V.run_policy(act, sc, jitter=0.2, seed=jit))
        rows.append(dict(model=path, group=gname, name=sc.name, kind=kind,
                         jitter_seed=jit, success=r['success'],
                         reason=r['reason'], makespan=r['makespan'],
                         lock_violations=r['lock_violations'],
                         unproposed_moves=r['unproposed_moves'],
                         min_sep=r['min_sep'],
                         max_revisit=r['max_revisit'],
                         backtracks=sum(r['backtracks'].values())))
    return rows


def run(paths, gnames, jobs) -> dict:
    """{모델: {묶음: [행]}} (행에 ratio10 채움)."""
    gs, ref = groups(), refs()
    tasks = []
    for p in paths:
        items = [(g, sc, j, k) for g in gnames for sc, j, k in gs[g]]
        for i in range(0, len(items), CHUNK):
            tasks.append((p, items[i:i + CHUNK]))
    out = {p: {g: [] for g in gnames} for p in paths}
    with concurrent.futures.ProcessPoolExecutor(jobs) as ex:
        for rows in ex.map(_work, tasks):
            for r in rows:
                b = ref.get(r['name'])
                ok = r['success'] and b and r['jitter_seed'] is None
                r['ratio10'] = round(r['makespan'] / b, 3) if ok else None
                out[r['model']][r['group']].append(r)
    return out


def summary(rows: list[dict]) -> dict:
    """묶음 요약."""
    rat = [r['ratio10'] for r in rows if r['ratio10'] is not None]
    by = {}
    for r in rows:
        k = by.setdefault(r['kind'], [0, 0])
        k[0] += r['success']
        k[1] += 1
    return dict(
        n=len(rows), success=sum(r['success'] for r in rows),
        by_kind={k: f'{a}/{b}' for k, a_b in by.items()
                 for a, b in [a_b]},
        timeout=sum(r['reason'] == 'timeout' for r in rows),
        deadlock=sum(r['reason'] == 'deadlock' for r in rows),
        lock_violations=sum(r['lock_violations'] for r in rows),
        unproposed_moves=sum(r['unproposed_moves'] for r in rows),
        min_sep=min((r['min_sep'] for r in rows), default=None),
        ratio_med=round(statistics.median(rat), 3) if rat else None,
        ratio_p90=round(float(np.percentile(rat, 90)), 3) if rat else None,
        ratio_max=round(max(rat), 3) if rat else None,
        max_revisit=max((r['max_revisit'] for r in rows), default=0),
        fails=[r['name'] + ':' + r['reason'] for r in rows
               if not r['success']])


def gate1(res: dict) -> tuple[bool, list[str]]:
    """관문 앞부분(S1·S2·GEN·DEV). (통과, 이유 목록)."""
    why = []
    s1, s2 = res['S1'][0], res['S2'][0]
    if not (s1['success'] and s1['makespan'] <= 41.7 + 1e-9):
        why.append(f"S1 {s1['reason']} {s1['makespan']}")
    if not (s2['success'] and s2['makespan'] <= 32.9 + 1e-9):
        why.append(f"S2 {s2['reason']} {s2['makespan']}")
    for g, n in (('GEN', 10), ('DEV', 20)):
        k = sum(r['success'] for r in res[g])
        if k != n:
            why.append(f'{g} {k}/{n}')
    dmax = max((r['ratio10'] for r in res['DEV']
                if r['ratio10'] is not None), default=99)
    if dmax > 2.5 + 1e-9:
        why.append(f'DEV max {dmax}')
    if any(r['lock_violations'] or r['unproposed_moves']
           for g in GATE1 for r in res[g]):
        why.append('lock')
    return not why, why


def gate2(res: dict) -> tuple[bool, list[str]]:
    """관문 뒷부분(VAL_GEN >= 48/60, 락 위반 0)."""
    rows = res['VAL_GEN']
    why = []
    k = sum(r['success'] for r in rows)
    if k < 48:
        why.append(f'VAL_GEN {k}/60')
    if any(r['lock_violations'] or r['unproposed_moves'] for r in rows):
        why.append('lock')
    return not why, why


def _common_ratios(rows_by_model: dict, names) -> dict:
    """모든 모델이 성공한 jitter 아닌 사례의 소요비(모델별 목록)."""
    common = None
    for rows in rows_by_model.values():
        ok = {r['name'] for r in rows if r['ratio10'] is not None}
        common = ok if common is None else common & ok
    common = sorted(common or ())
    return {m: [next(r['ratio10'] for r in rows if r['name'] == n)
                for n in common] for m, rows in rows_by_model.items()}


def rank(main_val: dict, steps: dict) -> list[dict]:
    """관문 통과 후보의 MAIN_VAL 행 -> 규칙 ②~⑤ 순서 목록."""
    info = []
    for m, rows in main_val.items():
        lock = any(r['lock_violations'] or r['unproposed_moves']
                   for r in rows)
        info.append(dict(model=m, lock=lock,
                         succ=sum(r['success'] for r in rows),
                         work=sum(r['success'] for r in rows
                                  if r['kind'] == 'work'),
                         steps=steps[m]))
    info = [x for x in info if not x['lock']]
    out = []
    while info:
        top = max(x['succ'] for x in info)
        tied = [x for x in info if x['succ'] >= top - 2]
        wmax = max(x['work'] for x in tied)
        tied = [x for x in tied if x['work'] == wmax]
        cr = _common_ratios({x['model']: main_val[x['model']]
                             for x in tied}, None)
        for x in tied:
            v = cr[x['model']]
            x['common_n'] = len(v)
            x['common_p90'] = (round(float(np.percentile(v, 90)), 3)
                               if v else 9e9)
            x['common_med'] = round(statistics.median(v), 3) if v else 9e9
        tied.sort(key=lambda x: (x['common_p90'], x['common_med'],
                                 x['steps']))
        best = tied[0]
        best['tied_with'] = len(tied) - 1
        out.append(best)
        info = [x for x in info if x is not best]
    return out


def _steps(path: str) -> int:
    import zipfile
    with zipfile.ZipFile(path) as z:
        d = json.loads(z.read('data'))
    return int(d.get('num_timesteps', 0))


def select(pool: list[str], out: pathlib.Path, jobs: int) -> dict:
    """관문 -> MAIN_VAL -> 순위. 중간 결과를 out 에 남긴다."""
    out.mkdir(parents=True, exist_ok=True)
    r1 = run(pool, GATE1, jobs)
    g1 = {m: gate1(r1[m]) for m in pool}
    pass1 = [m for m in pool if g1[m][0]]
    r2 = run(pass1, ('VAL_GEN',), jobs) if pass1 else {}
    g2 = {m: gate2(r2[m]) for m in pass1}
    pass2 = [m for m in pass1 if g2[m][0]]
    r3 = run(pass2, ('MAIN_VAL',), jobs) if pass2 else {}
    steps = {m: _steps(m) for m in pool}
    order = rank({m: r3[m]['MAIN_VAL'] for m in pass2}, steps)
    res = dict(
        pool=len(pool), gate1_pass=len(pass1), gate2_pass=len(pass2),
        order=order,
        candidates={m: dict(
            steps=steps[m], gate1=g1[m][1],
            gate1_summary={g: summary(r1[m][g]) for g in GATE1},
            gate2=g2.get(m, (None, ['not run']))[1],
            val_gen=summary(r2[m]['VAL_GEN']) if m in r2 else None,
            main_val=summary(r3[m]['MAIN_VAL']) if m in r3 else None)
            for m in pool})
    (out / 'select.json').write_text(json.dumps(res, ensure_ascii=False,
                                                indent=1))
    rows = {m: {**r1.get(m, {}), **r2.get(m, {}), **r3.get(m, {})}
            for m in pool}
    (out / 'rows.json').write_text(json.dumps(rows, ensure_ascii=False))
    return res


def judge(js: dict, model: str, base: str, test: str) -> dict:
    """사전 고정 판정 기준 1~4(final.json 내용, 판정 모델, 기존 대표)."""
    g = {k: v['rows'] for k, v in js[model].items()}
    t = g[test]
    kind = {k: (sum(r['success'] for r in t if r['kind'] == k),
                sum(r['kind'] == k for r in t))
            for k in ('random', 'face', 'lane', 'work', 'jitter')}
    lock = sum(r['lock_violations'] + r['unproposed_moves']
               for rows in g.values() for r in rows)
    succ = sum(r['success'] for r in t)
    c1 = (succ >= 297 and kind['work'][0] == 100 and kind['jitter'][0] >= 39
          and lock == 0)
    cr = _common_ratios({model: t, base: js[base][test]['rows']}, None)
    v = cr[model]
    med = round(statistics.median(v), 3)
    p90 = round(float(np.percentile(v, 90)), 3)
    mx = round(max(v), 3)
    vb = cr[base]
    c2 = med <= 1.10 and p90 <= 1.6 and mx <= 2.5
    ok3, why3 = gate1(g)
    ho = sum(r['success'] for r in g['HOLDOUT_GEN'])
    v5 = sum(r['success'] for r in g['V05_EXT'])
    c4 = ho >= 48 and v5 >= 27
    return dict(
        model=model, test=test,
        c1=dict(ok=c1, success=f'{succ}/{len(t)}', by_kind=kind,
                lock=lock),
        c2=dict(ok=c2, common_n=len(v), med=med, p90=p90, max=mx,
                base_med=round(statistics.median(vb), 3),
                base_p90=round(float(np.percentile(vb, 90)), 3),
                base_max=round(max(vb), 3)),
        c3=dict(ok=ok3, why=why3, S1=g['S1'][0]['makespan'],
                S2=g['S2'][0]['makespan']),
        c4=dict(ok=c4, holdout=f'{ho}/60', v05_ext=f'{v5}/30'),
        passed=c1 and c2 and ok3 and c4,
        fails=[r['name'] + ':' + r['reason'] for r in t
               if not r['success']])


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('select', 'final', 'judge'))
    ap.add_argument('--base', default='runs/rl_noalgo/frozen/d3_selected/'
                    'seed1_d3ft_ckpt_7778910.zip')
    ap.add_argument('--test', default='MAIN_TEST_A')
    ap.add_argument('--pool', default='runs/rl_noalgo_v3/pool.json')
    ap.add_argument('--cands', nargs='*', default=None,
                    help='select 후보 경로(없으면 --pool 파일)')
    ap.add_argument('--models', nargs='*', default=[])
    ap.add_argument('--groups', nargs='*', default=[])
    ap.add_argument('--out', required=True)
    ap.add_argument('--jobs', type=int, default=10)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    if a.mode == 'judge':
        js = json.loads((out / 'final.json').read_text())
        res = {m: judge(js, m, a.base, a.test) for m in a.models}
        (out / f'judge_{a.test}.json').write_text(json.dumps(
            res, ensure_ascii=False, indent=1))
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return
    if a.mode == 'select':
        pool = a.cands or [p['path'] for p in json.loads(
            pathlib.Path(a.pool).read_text())]
        res = select(pool, out, a.jobs)
        print(json.dumps(dict(pool=res['pool'], gate1=res['gate1_pass'],
                              gate2=res['gate2_pass'],
                              top=res['order'][:5]), ensure_ascii=False))
    else:
        res = run(a.models, a.groups, a.jobs)
        out.mkdir(parents=True, exist_ok=True)
        js = {m: {g: dict(summary=summary(v), rows=v)
                  for g, v in d.items()} for m, d in res.items()}
        (out / 'final.json').write_text(json.dumps(js, ensure_ascii=False,
                                                   indent=1))
        for m, d in js.items():
            print(m, {g: (v['summary']['success'], v['summary']['n'])
                      for g, v in d.items()})


if __name__ == '__main__':
    main()
