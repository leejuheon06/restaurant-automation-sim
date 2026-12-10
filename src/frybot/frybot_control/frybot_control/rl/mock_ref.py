"""D1 관문용 MockFleet 기준 실행(FleetCore + 모의 로봇, ccbs).

FleetCore 는 고치지 않고 그대로 불러 쓴다. 이동 명령(MOVE_TO_VERTEX)을
같은 틱에 세 로봇에 보내고, 목적지 노드 ZONE_ENTER 시각을 잰다.
"""
# [수정 2026-12-10] 신규: RL D1 관문용 MockFleet 기준 실행
import os

from frybot_control.rl import common as C

SCHEDULER = 'min_cost_eta_rh'  # v07 30시드 비교와 같은 배정기(이동 명령엔 영향 없음)


def _fleet(map_id, n, planner, jitter=0.0, seed=0, **core_kw):
    """FRYBOT_MAP_ID 를 맞추고 MockFleet 을 만든다(실기기 런치와 같은 계획 인자).

    계획 인자: speed 0.135, plan_overhead 2.27, plan_speed_factor 0.9
    (실기기 런치의 speed:=0.135 plan_overhead:=2.27).
    """
    os.environ['FRYBOT_MAP_ID'] = map_id
    from frybot_control.mock_fleet import MockFleet
    from frybot_control.mock_fleet import TimeModel
    model = TimeModel('measured', C.SPEED, C.OVERHEAD, jitter=jitter)
    return MockFleet(list(C.ROBOT_IDS[:n]), model, dt=C.DT, seed=seed,
                     scheduler=SCHEDULER, planner=planner, pv_base=0,
                     speed=C.SPEED, guide_speed=0.05,
                     plan_overhead=C.OVERHEAD, **core_kw)


def segment_ticks(map_id: str, a: str, b: str) -> dict:
    """로봇 한 대가 a -> b 한 구간을 갈 때 허가부터 도착까지 틱 수.

    Args:
        map_id: 지도 이름.
        a: 출발 노드.
        b: 이웃 노드.

    Returns:
        dict(grant_t, enter_t, ticks).
    """
    w = _fleet(map_id, 1, 'ccbs')
    rid = C.ROBOT_IDS[0]
    w.place(rid, a)
    for _ in range(3):
        w.step()
    ok, msg = w.core.command('MOVE_TO_VERTEX', rid, b)
    if not ok:
        raise RuntimeError(f'{a}->{b}: {msg}')
    grant = enter = None
    while w.t < 120.0 and enter is None:
        w.step()
        for e in w.events:
            if e['event'] == 'ZONE_GRANT' and e['zone_id'] == b \
                    and grant is None:
                grant = e['t']
            if e['event'] == 'ZONE_ENTER' and e['zone_id'] == b:
                enter = e['t']
    if grant is None or enter is None:
        raise RuntimeError(f'{a}->{b}: 도착하지 않음')
    return dict(grant_t=round(grant, 2), enter_t=round(enter, 2),
                ticks=round((enter - grant) / C.DT))


def run_scenario(sc: C.Scenario, planner: str = 'ccbs', jitter=0.0,
                 seed=0, max_t=C.TIME_LIMIT_SEC, **core_kw) -> dict:
    """시나리오를 MockFleet 으로 돌린다(같은 틱에 세 명령).

    Args:
        sc: 시나리오.
        planner: 플래너 이름.
        jitter: 흔들림 폭.
        seed: 씨앗.
        max_t: 명령 뒤 최대 시간(초).
        **core_kw: FleetCore 에 더 넘길 인자(예: prefer_yield=False,
            참고 실행용).

    Returns:
        로봇별 도착 소요(명령 시각 기준), 재계획·물러섬 등 관제 지표.
    """
    n = len(sc.starts)
    w = _fleet(sc.map_id, n, planner, jitter, seed, **core_kw)
    rids = list(C.ROBOT_IDS[:n])
    for rid, s in zip(rids, sc.starts, strict=True):
        w.place(rid, s)
    for _ in range(3):
        w.step()
    t_cmd = w.t
    msgs = {}
    for rid, g in zip(rids, sc.goals, strict=True):
        ok, msg = w.core.command('MOVE_TO_VERTEX', rid, g)
        msgs[rid] = (ok, msg)
    goal_of = dict(zip(rids, sc.goals, strict=True))
    arrive = {}
    while w.t < t_cmd + max_t:
        w.step()
        rows = [e for e in w.events if e['event'] == 'ZONE_ENTER']
        for e in rows:
            if goal_of.get(e['robot_id']) == e['zone_id']:
                arrive[e['robot_id']] = e['t'] - t_cmd
        at_goal = all(w.core.robots[r].node == goal_of[r]
                      and not w.core.robots[r].route for r in rids)
        if at_goal and len(arrive) == n:
            break
    m = w.core.m
    ev = [e['event'] for e in w.events]
    return dict(
        commands={r: msgs[r][0] for r in rids},
        arrive={r: round(arrive[r], 1) if r in arrive else None
                for r in rids},
        makespan=(round(max(arrive.values()), 1)
                  if len(arrive) == n else None),
        replans=m['replans'], retreats=m['retreats'], stalls=m['stalls'],
        flips=m['flips'], yields=m['yields'],
        joint_plans=m['joint_plans'], joint_fail=m['joint_fail'],
        plan_fail=m['plan_fail'], min_sep=round(w.min_sep, 4),
        close_time=round(w.close_time, 1),
        replan_events=ev.count('REPLAN'),
        trace=[(round(e['t'] - t_cmd, 1), e['event'], e['robot_id'],
                e['zone_id'], e['reason'])
               for e in w.events
               if e['event'] in ('PLAN', 'REPLAN', 'RETREAT', 'YIELD',
                                 'PLAN_FAIL', 'ZONE_REQUEST')
               or e['event'].startswith('YIELD')],
    )
