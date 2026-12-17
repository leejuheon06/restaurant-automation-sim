"""함께 계획하는 플래너를 같은 문제로 비교한다(작업 지시 56 시험 1).

매장 전체를 돌리면 앞의 계획이 달라져 뒤에 푸는 문제도 달라진다. 그래서
문제(요청과 고정 예약)를 파일로 저장해 두고 모든 플래너에 똑같이 준다.

    cd ~/frybot_ws && source install/setup.bash
    P=scripts/joint_planner_bench.py; OUT=<폴더>
    # 문제 1: ccbs 로 매장을 돌리며 plan_joint 입력을 저장(최대 200개)
    python3 $P capture --out $OUT
    # 저장한 문제를 다시 풀어 ccbs 결과가 저장할 때와 같은지 확인
    python3 $P verify --out $OUT
    # 문제 2: 가상 매장에서 씨앗으로 뽑은 2~7대 문제
    python3 $P random --out $OUT
    # 한도 0.25초와 5초로 풀고 표를 냄
    python3 $P solve --out $OUT
    python3 $P report --out $OUT

계산 시간을 재므로 solve 는 다른 무거운 작업이 없을 때 돌린다.
"""
# [수정 2026-12-15] 작업 지시 56: 신규
import argparse
import csv
import json
import math
import os
import random
import statistics
import time

INF = float('inf')
SCENARIOS = ('rush', 'normal', 'bottleneck')
QUOTA = {3: 150, 2: 50}  # 문제 1: 로봇 수 -> 뽑을 문제 수
LIMITS = (0.25, 5.0)  # 운영 한도, 알고리즘 자체를 보는 한도(초)
GRID = ('cbs', 'od_id', 'mstar')  # 같은 격자의 최적해를 구하는 플래너
PLANNERS = ('sipp', 'ccbs', 'ccbs_pure', *GRID)
UNLIMITED = 10 ** 9  # 충돌 트리 노드 수 상한 없음
EPS = 1e-6


def _pack(graph, reqs, static) -> dict:
    """문제 하나(요청과 고정 예약)를 JSON 으로 쓸 값으로 바꾼다."""
    return dict(
        map_id=graph.map_id,
        reqs=[dict(vars(r), blocked=sorted(r.blocked)) for r in reqs],
        pad=static.pad,
        res={n: [list(x) for x in v] for n, v in static.res.items()},
        conflict={n: sorted(v) for n, v in static.conflict.items()})


def _unpack(p: dict):
    """저장한 문제를 (요청 목록, 예약표)로 되돌린다."""
    from frybot_control.planners.base import PlanRequest
    from frybot_control.planners.base import ReservationTable
    reqs = [PlanRequest(**dict(r, blocked=frozenset(r['blocked'])))
            for r in p['reqs']]
    table = ReservationTable(
        p['pad'], {n: set(v) for n, v in p['conflict'].items()})
    table.res = {n: [tuple(x) for x in v] for n, v in p['res'].items()}
    return reqs, table


def _pack_plans(plans) -> dict | None:
    """경로를 [노드, 도착, 출발] 목록으로 바꾼다(관제가 뒤에 고치므로)."""
    if plans is None:
        return None
    return {k: [[s.node, s.arrive, s.depart] for s in v]
            for k, v in plans.items()}


def _load(path: str) -> list[dict]:
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def _save(path: str, data) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    print('saved', path, len(data))


def capture(out: str, seeds: int) -> None:
    """매장 모의 실행에서 plan_joint 입력을 모아 문제 1 을 만든다."""
    os.environ['FRYBOT_MAP_ID'] = ''
    from frybot_control import offline_bench
    from frybot_control.mock_fleet import MEASURED_OVERHEAD
    from frybot_control.mock_fleet import MEASURED_SPEED
    from frybot_control.mock_fleet import TimeModel
    from frybot_control.planners.ccbs import CcbsPlanner
    os.environ[offline_bench.COOK_TIME_ENV] = 'fast'
    got = []
    tag = {}
    original = CcbsPlanner.plan_joint

    def recorded(self, graph, reqs, static):
        p = _pack(graph, reqs, static)
        plans = original(self, graph, reqs, static)
        got.append(dict(p, **tag, n=len(reqs), ccbs=_pack_plans(plans)))
        return plans

    CcbsPlanner.plan_joint = recorded
    try:
        for scenario in SCENARIOS:
            for name in ('ideal', 'measured'):
                model = (TimeModel('ideal', 0.08, 0.0, guide_speed=0.05)
                         if name == 'ideal' else
                         TimeModel('measured', MEASURED_SPEED,
                                   MEASURED_OVERHEAD, guide_speed=0.05))
                for seed in range(seeds):
                    tag.update(scenario=scenario, model=name, seed=seed)
                    offline_bench.run('min_cost_eta_rh', 'ccbs', scenario,
                                      seed=seed, model=model, max_t=3000.0)
    finally:
        CcbsPlanner.plan_joint = original
    rng = random.Random(56)
    picked = []
    for n, quota in QUOTA.items():
        pools = [[p for p in got if p['n'] == n and p['scenario'] == s]
                 for s in SCENARIOS]
        for pool in pools:
            rng.shuffle(pool)
        print(f'{n}대 문제:', {s: len(p) for s, p in
                              zip(SCENARIOS, pools, strict=True)})
        # 시나리오를 돌아가며 하나씩 뽑음(모자라면 남은 시나리오에서 더)
        take = []
        while len(take) < quota and any(pools):
            for pool in pools:
                if pool and len(take) < quota:
                    take.append(pool.pop())
        picked += take
    for i, p in enumerate(picked):
        p['id'] = f'S{i:03d}'
    _save(f'{out}/problems_store.json', picked)


def make_random(out: str, count: int) -> None:
    """가상 매장에서 씨앗으로 뽑은 2~7대 문제(문제 2)를 만든다."""
    os.environ['FRYBOT_MAP_ID'] = ''
    from frybot_control.layout import Graph
    from frybot_control.planners.base import PlanRequest
    from frybot_control.planners.base import ReservationTable
    graph = Graph()
    names = sorted(graph.nodes)

    def pick(rng, n):
        """서로 겹치지 않고 가깝지도 않은 노드 n 개."""
        got = []
        while len(got) < n:
            x = rng.choice(names)
            if all(x != y and x not in graph.conflict[y] for y in got):
                got.append(x)
        return got

    problems = []
    for n in range(2, 8):
        for seed in range(count):
            rng = random.Random(n * 1000 + seed)
            # 관제의 기본 계획 속도(0.08 m/s x 0.9), 도착 뒤 5초 머묾
            reqs = [PlanRequest(f'pinky{i + 1}', s, g, 0.0, 0.072)
                    for i, (s, g) in enumerate(
                        zip(pick(rng, n), pick(rng, n), strict=True))]
            table = ReservationTable(conflict=graph.conflict)
            problems.append(dict(_pack(graph, reqs, table), n=n, seed=seed,
                                 scenario='random', model='',
                                 id=f'R{n}_{seed:02d}'))
    _save(f'{out}/problems_random.json', problems)


def verify(out: str) -> None:
    """저장한 문제를 ccbs 로 다시 풀어 저장할 때의 결과와 비교한다."""
    from frybot_control.layout import Graph
    from frybot_control.planners.ccbs import CcbsPlanner
    problems = _load(f'{out}/problems_store.json')
    graphs = {}
    same = 0
    for p in problems:
        graph = graphs.setdefault(p['map_id'], Graph(p['map_id']))
        reqs, table = _unpack(p)
        plans = CcbsPlanner().plan_joint(graph, reqs, table)
        if _pack_plans(plans) == p['ccbs']:
            same += 1
        else:
            print('다름', p['id'], p['scenario'], p['n'])
    print(f'저장할 때와 같은 결과 {same}/{len(problems)}')


def _make(name: str, limit: float):
    """비교할 설정의 플래너 객체를 만든다.

    0.25초 한도는 운영 설정 그대로이고, 그보다 긴 한도에서는 충돌 트리
    노드 수 상한(120)도 풀어 시간만으로 끊는다.
    """
    from frybot_control.planners import make_planner
    from frybot_control.planners.cbs import CbsPlanner
    from frybot_control.planners.ccbs import CcbsPlanner
    kw = {} if limit <= LIMITS[0] else dict(max_nodes=UNLIMITED)
    if name == 'cbs':
        return CbsPlanner(time_limit=limit, **kw)
    if name == 'ccbs':
        return CcbsPlanner(time_limit=limit, **kw)
    if name == 'ccbs_pure':
        return CcbsPlanner(time_limit=limit, wait_limit=INF,
                           wait_penalty=0.0, **kw)
    planner = make_planner(name)
    planner.time_limit = limit
    return planner


def _one_by_one(planner, graph, reqs, static):
    """한 대씩 요청 순서로 계획한다(sipp 참고값)."""
    table = static.copy()
    plans = {}
    for r in reqs:
        steps = planner.plan(graph, r, table)
        if steps is None:
            return None
        plans[r.robot_id] = steps
        table.add_plan(r.robot_id, steps, r.goal_hold)
    return plans


def _violations(graph, reqs, static, plans) -> tuple[int, int]:
    """해의 규칙 위반 수 (로봇끼리 점유 충돌, 고정 예약·막힌 노드)."""
    from frybot_control.planners.ccbs import occupancy
    occ = {r.robot_id: occupancy(plans[r.robot_id], r.goal_hold)
           for r in reqs}
    ids = list(occ)
    pair = fixed = 0
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            for na, a0, a1 in occ[a]:
                for nb, b0, b1 in occ[b]:
                    near = nb == na or nb in graph.conflict.get(na, ())
                    pair += near and min(a1, b1) - max(a0, b0) > EPS
    for r in reqs:
        steps = plans[r.robot_id]
        ok = steps[0].node == r.start and steps[-1].node == r.goal
        fixed += not ok
        for u, w in zip(steps, steps[1:], strict=False):
            fixed += w.node not in [x for x, _ in graph.adj[u.node]]
            fixed += w.node in r.blocked
        for node, t0, t1 in occ[r.robot_id]:
            # 출발 노드는 이미 예약과 겹쳐 있어도 물러날 시간을 줌(grace)
            if node != r.start:
                fixed += not static.is_free(node, t0 + EPS, t1 - EPS)
    return pair, fixed


def solve(out: str, sets: list[str], planners: list[str]) -> None:
    """문제를 플래너·한도마다 풀어 results.csv 에 한 줄씩 적는다."""
    from frybot_control.layout import Graph
    graphs = {}
    rows = []
    for kind in sets:
        problems = _load(f'{out}/problems_{kind}.json')
        for limit in LIMITS:
            for i, p in enumerate(problems):
                graph = graphs.setdefault(p['map_id'], Graph(p['map_id']))
                for r in p['reqs']:        # 관제처럼 거리표는 미리 구해 둠
                    graph.sp_from(r['goal'])
                for name in planners:
                    rows.append(dict(
                        set=kind, id=p['id'], scenario=p['scenario'],
                        n=p['n'], limit=limit, planner=name,
                        **_solve_one(name, limit, graph, p)))
                if i % 50 == 49:
                    print(kind, limit, i + 1, '/', len(problems), flush=True)
    path = f'{out}/results.csv'
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print('saved', path, len(rows))


def _solve_one(name: str, limit: float, graph, p: dict) -> dict:
    """문제 하나를 풀어 시간·비용·위반 수를 잰다."""
    reqs, static = _unpack(p)
    planner = _make(name, limit)
    trees = [0]
    if hasattr(planner, '_conflict') and name not in ('od_id', 'mstar'):
        # cbs·ccbs 는 펼친 수를 남기지 않아 충돌 검사 횟수(= 펼친 충돌
        # 트리 노드 수)를 셈
        check = planner._conflict

        def counted(*a):
            trees[0] += 1
            return check(*a)

        planner._conflict = counted
    t = time.perf_counter()
    if name == 'sipp':
        plans = _one_by_one(planner, graph, reqs, static)
    else:
        plans = planner.plan_joint(graph, reqs, static)
    ms = (time.perf_counter() - t) * 1000.0
    stats = getattr(planner, 'last_stats', None) or {}
    result = stats.get('result', '')
    if plans is not None:
        result = 'ok'
    elif not result:
        # 시간이나 충돌 트리 노드 수 상한에 걸렸으면 limit
        full = trees[0] >= getattr(planner, 'max_nodes', UNLIMITED)
        result = 'limit' if full or ms >= limit * 1000.0 else 'none'
    pair = fixed = cost = ''
    if plans is not None:
        pair, fixed = _violations(graph, reqs, static, plans)
        if name == 'sipp' and pair:
            # 먼저 계획한 로봇은 아직 계획하지 않은 로봇의 자리를 모름.
            # 쓸 수 없는 해이므로 성공으로 세지 않음
            result = 'conflict'
        cost = round(sum(plans[r.robot_id][-1].arrive - r.t0
                         for r in reqs), 6)
    return dict(result=result, ms=round(ms, 3), cost=cost,
                expanded=stats.get('expanded', trees[0] or ''),
                group=stats.get('max_group', ''), pair_conflicts=pair,
                rule_violations=fixed)


def _pct(values: list[float], q: float) -> float:
    """정렬한 값의 q 분위(가까운 순위)."""
    v = sorted(values)
    return v[min(len(v) - 1, math.ceil(q * len(v)) - 1)]


def report(out: str) -> None:
    """results.csv 로 표(마크다운)를 만들어 출력하고 저장한다."""
    with open(f'{out}/results.csv', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    lines = []
    names = [p for p in PLANNERS if any(r['planner'] == p for r in rows)]
    for kind in dict.fromkeys(r['set'] for r in rows):
        for limit in dict.fromkeys(r['limit'] for r in rows):
            lines += ['', f'### {kind}, 한도 {limit}초', '',
                      '| 로봇 | 플래너 | 성공 | 한도 | 해 없음 | 충돌 '
                      '| 중앙 ms | 상위 5% ms | 최대 ms '
                      '| 펼친 수 중앙 | 그룹 최대 |',
                      '|' + '---|' * 11]
            part = [r for r in rows if r['set'] == kind
                    and r['limit'] == limit]
            for n in sorted({r['n'] for r in part}):
                for name in names:
                    rs = [r for r in part
                          if r['n'] == n and r['planner'] == name]
                    ms = [float(r['ms']) for r in rs]
                    ex = [int(r['expanded']) for r in rs if r['expanded']]
                    gr = [int(r['group']) for r in rs if r['group']]
                    cnt = [sum(r['result'] == x for r in rs)
                           for x in ('ok', 'limit', 'none', 'conflict')]
                    lines.append(
                        f'| {n} | {name} | {cnt[0]}/{len(rs)} '
                        f'({cnt[0] / len(rs):.1%}) '
                        f'| {cnt[1]} | {cnt[2]} | '
                        f'{cnt[3]} | '
                        f'{statistics.median(ms):.1f} | {_pct(ms, .95):.1f} '
                        f'| {max(ms):.1f} | '
                        f'{statistics.median(ex) if ex else "-"} | '
                        f'{max(gr) if gr else "-"} |')
    # 세 방식이 모두 푼 문제의 비용
    lines += ['', '### 비용이 같은지 (cbs·od_id·mstar 가 모두 푼 문제만)',
              '', '| 문제 | 한도 | 모두 푼 수 | 비용 같음 | 다름 |',
              '|---|---|---|---|---|']
    by = {}
    for r in rows:
        if r['planner'] in GRID:
            by.setdefault((r['set'], r['limit'], r['id']), []).append(r)
    tally = {}
    for (kind, limit, pid), rs in by.items():
        if len(rs) < len(GRID) or any(r['result'] != 'ok' for r in rs):
            continue
        costs = [float(r['cost']) for r in rs]
        t = tally.setdefault((kind, limit), [0, []])
        t[0] += 1
        if max(costs) - min(costs) > 1e-4:
            t[1].append(pid)
    for (kind, limit), (n, bad) in tally.items():
        lines.append(f'| {kind} | {limit} | {n} | {n - len(bad)} | '
                     f'{len(bad)} {" ".join(bad)} |')
    bad = [r for r in rows if r['result'] == 'ok'
           and (r['pair_conflicts'] != '0' or r['rule_violations'] != '0')]
    ok = sum(r['result'] == 'ok' for r in rows)
    lines += ['', f'해 {ok}개 중 점유 충돌·규칙 위반이 있는 해: {len(bad)}']
    lines += [f'- {r["id"]} {r["planner"]} {r["limit"]}' for r in bad[:20]]
    text = '\n'.join(lines)
    print(text)
    with open(f'{out}/report_tables.md', 'w', encoding='utf-8') as f:
        f.write(text + '\n')


def main() -> None:
    """명령행 진입점."""
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('step', choices=('capture', 'verify', 'random', 'solve',
                                     'report'))
    ap.add_argument('--out', required=True, help='문제·결과 폴더')
    ap.add_argument('--seeds', type=int, default=10,
                    help='capture: 시나리오·시간 모델마다 돌릴 씨앗 수')
    ap.add_argument('--count', type=int, default=50,
                    help='random: 로봇 수마다 만들 문제 수')
    ap.add_argument('--sets', nargs='*', default=['store', 'random'])
    ap.add_argument('--planners', nargs='*', default=list(PLANNERS))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.step == 'capture':
        capture(a.out, a.seeds)
    elif a.step == 'random':
        make_random(a.out, a.count)
    elif a.step == 'verify':
        verify(a.out)
    elif a.step == 'solve':
        solve(a.out, a.sets, a.planners)
    else:
        report(a.out)


if __name__ == '__main__':
    main()
