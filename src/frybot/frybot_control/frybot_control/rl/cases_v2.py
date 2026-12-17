"""10차 검토 검증·시험 사례 생성(학습 결과를 보기 전에 고정).

- VAL_GEN: 생성 그래프 씨앗 1,000,000 부터, HOLDOUT_GEN: 2,000,000 부터.
  학습 풀(씨앗 0~1,999)과 WL 해시가 같은 구조는 건너뛰고 다음 씨앗으로
  20개 지도를 채운다. 지도마다 3대 사례 3건(ccbs 1.0 이 푸는 사례만,
  풀 수 없는 후보는 분모에서 뺌).
- V05_EXT: v05 시험 전용 새 씨앗(20261215)으로 30건, ccbs 1.0 이 푸는
  사례만, 4일차 T5_* 와 같은 조합은 뺌.

생성 결과는 runs/rl_noalgo_v2/cases_v2.json 에 쓰고, 평가는 그 파일만
읽는다(load()).

실행(.venv_rl):
  cd ~/frybot_ws && OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.cases_v2
"""
# [수정 2026-12-11] 신규: 10차 검토 VAL_GEN·HOLDOUT_GEN·v05 확장 사례
import argparse
import json
import pathlib
import random

from frybot_control.rl import cases
from frybot_control.rl import common as C
from frybot_control.rl import gen_graph as G
from frybot_control.rl import transfer_cases

PATH = 'runs/rl_noalgo_v2/cases_v2.json'
V05_SEED = 20261215


def _spread(g, xs) -> bool:
    return not any(C.nodes_conflict(g, x, y)
                   for i, x in enumerate(xs) for y in xs[i + 1:])


def _candidates(map_id: str, seed: int):
    """겹침 없는 무작위 3대 (출발, 목적지) 후보를 끝없이 낸다."""
    g = C.load_graph(map_id)
    nodes = sorted(g.nodes)
    rng = random.Random(seed)
    while True:
        s, t = rng.sample(nodes, 3), rng.sample(nodes, 3)
        if _spread(g, s) and _spread(g, t) and all(
                a != b for a, b in zip(s, t, strict=True)):
            yield tuple(s), tuple(t)


def _solved(sc: C.Scenario) -> dict:
    from frybot_control.rl import evaluate as V
    return V.run_ccbs(sc, factor=1.0)


def gen_set(name: str, base: int, n_maps=20, per_map=3,
            max_try=40) -> dict:
    """생성 그래프 세트(VAL_GEN 또는 HOLDOUT_GEN)."""
    pool = {G.wl_hash(G.make(s)) for s in range(G.POOL)}
    out, skipped_iso, seed = [], [], base
    unsolved = 0
    while len(out) < n_maps * per_map:
        mid = f'gen:{seed}'
        g = C.load_graph(mid)
        if G.wl_hash(g) in pool:
            skipped_iso.append(seed)
            seed += 1
            continue
        got, tries = 0, 0
        for s, t in _candidates(mid, seed):
            if got == per_map or tries >= max_try:
                break
            tries += 1
            sc = C.Scenario(f'{name}_{seed}_{got}', mid, s, t)
            r = _solved(sc)
            if r['success']:
                out.append(dict(name=sc.name, map_id=mid, starts=s,
                                goals=t, ccbs10=r['makespan'],
                                shape=g.shape))
                got += 1
            else:
                unsolved += 1
        seed += 1
    return dict(cases=out, seeds=sorted({int(c['map_id'][4:])
                                         for c in out}),
                skipped_isomorphic=skipped_iso,
                ccbs_unsolved_candidates=unsolved)


def v05_ext(n=30) -> dict:
    """v05 시험 전용 30건(ccbs 1.0 이 푸는 것만)."""
    old = {cases.key(c.starts, c.goals)
           for c in transfer_cases.TRANSFER_CASES}
    out, unsolved = [], 0
    for s, t in _candidates('test_map_v05', V05_SEED):
        if len(out) == n:
            break
        if cases.key(s, t) in old:
            continue
        sc = C.Scenario(f'V5_{len(out)}', 'test_map_v05', s, t)
        r = _solved(sc)
        if r['success']:
            out.append(dict(name=sc.name, map_id=sc.map_id, starts=s,
                            goals=t, ccbs10=r['makespan']))
        else:
            unsolved += 1
    return dict(cases=out, seed=V05_SEED, ccbs_unsolved_candidates=unsolved)


def load() -> dict[str, list[C.Scenario]]:
    """고정 파일에서 세트별 Scenario 목록을 읽는다."""
    d = json.loads(pathlib.Path(PATH).read_text())
    return {k: [C.Scenario(c['name'], c['map_id'], tuple(c['starts']),
                           tuple(c['goals'])) for c in v['cases']]
            for k, v in d.items() if isinstance(v, dict) and 'cases' in v}


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=PATH)
    a = ap.parse_args()
    p = pathlib.Path(a.out)
    if p.exists():
        raise SystemExit(f'{p} 가 이미 있음(고정 파일은 덮어쓰지 않음)')
    res = dict(VAL_GEN=gen_set('VAL', 1_000_000),
               HOLDOUT_GEN=gen_set('HO', 2_000_000),
               V05_EXT=v05_ext())
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for k, v in res.items():
        info = {x: y for x, y in v.items() if x != 'cases'}
        print(k, len(v['cases']), info)


if __name__ == '__main__':
    main()
