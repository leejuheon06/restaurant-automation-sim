"""12차 검토 MAIN 검증·시험 세트 생성(학습·평가 결과를 보기 전에 고정).

MAIN = v07(= v06 = v06b, 주행 그래프가 같음). 같은 생성기에 씨앗만 바꿔
MAIN_VAL·MAIN_TEST_A·MAIN_TEST_B 를 300건씩 만든다.

한 세트:
  - 무작위 100: 출발 3개끼리·목표 3개끼리 충돌하지 않는 조합.
  - 마주 보기 60: 두 로봇이 서로의 자리로(나머지 한 대는 무작위). 그중
    20건은 한 줄 통로 양끝(env._lanes 와 같은 정의).
  - 작업 지점 100: 로봇마다 작업 흐름 하나(홈→픽업, 픽업→테이블,
    테이블→홈)를 고르게 뽑는다. 홈 H1~H3, 픽업 D1_STOP(FRY/WOK_PICKUP,
    DISH_RETURN), 테이블 쪽 지점 A2·B2·A4·B4 와 입구 B5(ENTRANCE).
  - jitter 40: 작업 지점 사례 앞 20건 x jitter 0.2 씨앗 2개.

제외: S1·S2·GEN·DEV·v06b 10 과 같은 조합, 앞서 만든 세트와 겹치는 조합.
ccbs 1.0 이 풀지 못한 후보는 다시 뽑고 그 수를 기록한다.

실행(.venv_rl):
  cd ~/frybot_ws && OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.cases_main
"""
# [수정 2026-12-12] 신규: 12차 검토 MAIN_VAL·MAIN_TEST_A·MAIN_TEST_B
import argparse
import concurrent.futures
import json
import os
import pathlib
import random

from frybot_control.rl import cases
from frybot_control.rl import common as C
from frybot_control.rl import transfer_cases

PATH = 'runs/rl_noalgo_v3/cases_main.json'
SEEDS = {'MAIN_VAL': 20261221, 'MAIN_TEST_A': 20261222,
         'MAIN_TEST_B': 20261223}
N_RANDOM, N_FACE, N_LANE, N_WORK = 100, 40, 20, 100
N_JIT_BASE, JIT_SEEDS, JIT = 20, (0, 1), 0.2
HOMES = ('H1', 'H2', 'H3')
PICKUP = ('D1_STOP',)
TABLES = ('A2', 'B2', 'A4', 'B4', 'B5')
FLOWS = ((HOMES, PICKUP), (PICKUP, TABLES), (TABLES, HOMES))


def seen_keys() -> set:
    """이미 본 MAIN 조합(S1·S2·GEN·DEV·v06b 10)."""
    out = set(cases.HELD_OUT)
    for sc in C.SCENARIOS.values():
        out.add(cases.key(sc.starts, sc.goals))
    for sc in transfer_cases.TRANSFER_CASES:
        if sc.map_id == 'test_map_v06b':
            out.add(cases.key(sc.starts, sc.goals))
    return out


def _spread(g, xs) -> bool:
    return not any(C.nodes_conflict(g, x, y)
                   for i, x in enumerate(xs) for y in xs[i + 1:])


def _hops(g, src):
    hops, front = {src: 0}, [src]
    while front:
        nxt = []
        for u in front:
            for v, _ in g.adj[u]:
                if v not in hops:
                    hops[v] = hops[u] + 1
                    nxt.append(v)
        front = nxt
    return hops


def lanes(g) -> list[list[str]]:
    """한 줄 통로(env.NoAlgoEnv._lanes 와 같은 정의)."""
    out, seen = [], set()
    for u in sorted(g.adj):
        if len(g.adj[u]) == 2:
            continue
        for v, _ in sorted(g.adj[u]):
            path = [u, v]
            while len(g.adj[path[-1]]) == 2:
                a, b = (w for w, _ in g.adj[path[-1]])
                path.append(b if a == path[-2] else a)
            k = (min(path[0], path[-1]), max(path[0], path[-1]), len(path))
            if k not in seen:
                seen.add(k)
                out.append(path)
    return out


def draw(g, kind: str, rng: random.Random):
    """kind 하나의 후보 (출발, 목표). 조건을 못 맞추면 None."""
    nodes = sorted(g.nodes)
    s, t = [None] * 3, [None] * 3
    if kind == 'work':
        for k in range(3):
            a, b = FLOWS[rng.randrange(3)]
            s[k], t[k] = rng.choice(a), rng.choice(b)
    else:
        if kind in ('face', 'lane'):
            if kind == 'lane':
                p = rng.choice(lanes(g))
                a, b = p[0], p[-1]
            else:
                a = rng.choice(nodes)
                b = rng.choice([v for v, h in sorted(_hops(g, a).items())
                                if 2 <= h <= 6])
            i, j = rng.sample(range(3), 2)
            s[i], t[i], s[j], t[j] = a, b, b, a
        for k in range(3):
            if s[k] is None:
                s[k], t[k] = rng.choice(nodes), rng.choice(nodes)
    if any(a == b for a, b in zip(s, t, strict=True)):
        return None
    if not (_spread(g, s) and _spread(g, t)):
        return None
    return tuple(s), tuple(t)


def _ccbs(args):
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    from frybot_control.rl import evaluate as V
    name, s, t = args
    r = V.run_ccbs(C.Scenario(name, C.MAIN_MAP, s, t), factor=1.0)
    return r['success'], r['makespan']


def make_set(name: str, seed: int, banned: set, jobs: int) -> dict:
    """세트 하나(300건). banned 는 제외할 조합 키(갱신함)."""
    g = C.load_graph(C.MAIN_MAP)
    rng = random.Random(seed)
    plan = [('random', N_RANDOM), ('face', N_FACE), ('lane', N_LANE),
            ('work', N_WORK)]
    out, unsolved = [], {}
    with concurrent.futures.ProcessPoolExecutor(jobs) as ex:
        for kind, n in plan:
            got = []
            unsolved[kind] = 0
            while len(got) < n:
                batch = []
                while len(batch) < (n - len(got)) * 2:
                    c = draw(g, kind, rng)
                    if c is None:
                        continue
                    k = cases.key(*c)
                    if k in banned or any(cases.key(*b) == k
                                          for b in batch):
                        continue
                    batch.append(c)
                res = list(ex.map(_ccbs, [(f'{name}_{kind}', s, t)
                                          for s, t in batch]))
                for (s, t), (ok, ms) in zip(batch, res, strict=True):
                    if len(got) == n:
                        break
                    if not ok:
                        unsolved[kind] += 1
                        continue
                    banned.add(cases.key(s, t))
                    got.append(dict(starts=s, goals=t, ccbs10=ms))
            for i, c in enumerate(got):
                out.append(dict(name=f'{name}_{kind}_{i}', kind=kind,
                                map_id=C.MAIN_MAP, jitter_seed=None, **c))
    work = [c for c in out if c['kind'] == 'work'][:N_JIT_BASE]
    for c in work:
        for j in JIT_SEEDS:
            out.append(dict(c, name=f"{c['name']}_j{j}", kind='jitter',
                            jitter_seed=j))
    return dict(cases=out, seed=seed, ccbs_unsolved_candidates=unsolved)


def load() -> dict[str, list[tuple[C.Scenario, int | None, str]]]:
    """세트 이름 -> [(Scenario, jitter 씨앗 또는 None, 종류)]."""
    d = json.loads(pathlib.Path(PATH).read_text())
    return {k: [(C.Scenario(c['name'], c['map_id'], tuple(c['starts']),
                            tuple(c['goals'])), c['jitter_seed'], c['kind'])
                for c in v['cases']]
            for k, v in d.items() if isinstance(v, dict) and 'cases' in v}


def all_keys() -> set:
    """세 세트의 조합 키(2단계 학습 생성기에서 뺌)."""
    d = json.loads(pathlib.Path(PATH).read_text())
    return {cases.key(c['starts'], c['goals'])
            for v in d.values() if isinstance(v, dict) and 'cases' in v
            for c in v['cases']}


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=PATH)
    ap.add_argument('--jobs', type=int, default=10)
    a = ap.parse_args()
    p = pathlib.Path(a.out)
    if p.exists():
        raise SystemExit(f'{p} 가 이미 있음(고정 파일은 덮어쓰지 않음)')
    banned = seen_keys()
    n_seen = len(banned)
    res = {}
    for name, seed in SEEDS.items():
        res[name] = make_set(name, seed, banned, a.jobs)
    res['_meta'] = dict(excluded_seen=n_seen, map=C.MAIN_MAP,
                        homes=HOMES, pickup=PICKUP, tables=TABLES)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for k, v in res.items():
        if k != '_meta':
            print(k, len(v['cases']), v['ccbs_unsolved_candidates'])


if __name__ == '__main__':
    main()
