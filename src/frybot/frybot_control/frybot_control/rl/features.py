"""지도 공통 관측과 행동 마스크(노드 이름·원-핫을 쓰지 않음).

학습 환경(env.py)과 평가 실행기(executor.py)가 같은 함수를 쓴다. 두 쪽
모두 로봇 상태를 RobotView 로 넘긴다. 거리는 정적 최단 거리(지도 정보)를
주행 속도로 나눈 시간(초)으로 바꾸고 NORM_SEC(60초)로 나눈다.

관측(로봇별, 계획서 5절):
  자기(6): 목표까지 거리, 연속 대기 시간, 로봇 번호 원-핫(3), 목표에 있음
  이웃 슬롯 4개 x 9: 있음, (이웃의 목표 거리 - 내 목표 거리), 락 여부,
      그 방향에서 나를 향해 오는 로봇 유무·거리, 이웃 차수/4, 막다른 곳,
      그 이웃을 지나는 내 최단 경로 위의 다른 로봇 수/3, 그 로봇 중
      이쪽(그 이웃)으로 오는 로봇 유무
  다른 로봇(가까운 순 2대) x 7: 있음, 그래프 거리, 서로를 향해 오는지,
      남은 목표 거리, 목표에 도착해 머무는지, 연속 대기 시간, 남은 주행 시간
"""
# [수정 2026-12-10] 신규: RL D안 지도 공통 관측·마스크
import dataclasses

import numpy as np

from frybot_control.rl import common as C

SELF_DIM = 6
SLOT_DIM = 9
OTHER_DIM = 7
N_OTHERS = 2
OBS_DIM = SELF_DIM + C.MAX_DEGREE * SLOT_DIM + N_OTHERS * OTHER_DIM
GLOBAL_DIM = len(C.ROBOT_IDS) * OBS_DIM + 1
# [수정 2026-12-11] 6차 검토: 정책·가치 입력 = 로컬 + 전역(MaskablePPO 가
# info 를 쓰지 않으므로 이어 붙임)
FULL_DIM = OBS_DIM + GLOBAL_DIM


@dataclasses.dataclass
class RobotView:
    """관측 계산에 쓰는 로봇 한 대의 상태.

    Attributes:
        rid: 로봇 이름.
        index: 로봇 번호(0~2, 원-핫 위치).
        node: 서 있는 노드, 주행 중이면 떠난 노드.
        nxt: 주행 중이면 가는 노드, 서 있으면 None.
        remain: 주행 중인 구간의 남은 시간(초).
        wait: 지금 노드에서 이어서 서 있던 시간(초).
        goal: 목적 노드.
    """

    rid: str
    index: int
    node: str
    nxt: str | None
    remain: float
    wait: float
    goal: str

    @property
    def pos(self) -> str:
        """점유 판단용 위치: 주행 중이면 가는 노드."""
        return self.nxt or self.node

    @property
    def at_goal(self) -> bool:
        """목적지에 서 있는지."""
        return self.nxt is None and self.node == self.goal


def locks_of(views: list[RobotView]) -> dict[str, str]:
    """로봇 상태에서 락 표를 만든다(서 있는 노드, 주행 중이면 두 노드)."""
    locks = {}
    for v in views:
        locks[v.node] = v.rid
        if v.nxt:
            locks[v.nxt] = v.rid
    return locks


def _t(dist_m: float) -> float:
    """거리(m)를 정규화한 시간으로. 닿지 않으면 1."""
    if dist_m >= 1e8:
        return 1.0
    return min(dist_m / C.SPEED / C.NORM_SEC, 1.0)


def _toward(graph, o: RobotView, me_node: str) -> bool:
    """로봇 o 가 me_node 쪽으로 오는지.

    주행 중이면 가는 노드가 me_node 에 더 가까워지는지, 서 있으면 o 의
    목표 최단 경로 위에 me_node 가 있는지(정적 거리표 조회).
    """
    if o.at_goal:
        return False
    d = graph.sp_from(me_node)
    if o.nxt:
        return d.get(o.nxt, 1e9) < d.get(o.node, 1e9) - 1e-9
    return C.on_shortest(graph, o.node, me_node, o.goal)


def action_mask(graph, views: list[RobotView], me: RobotView,
                locks: dict[str, str] | None = None) -> np.ndarray:
    """행동 마스크: 슬롯 4개(없는 간선·현재 락 충돌은 막음) + 대기.

    Args:
        graph: 지도.
        views: 모든 로봇의 상태.
        me: 결정할 로봇(서 있어야 함).
        locks: 락 표. None 이면 views 에서 만듦.

    Returns:
        길이 N_ACTIONS 의 bool 배열.
    """
    locks = locks_of(views) if locks is None else locks
    gd = C.goal_dist(graph, me.goal)
    slots = C.ordered_slots(graph, me.node, gd)
    mask = np.zeros(C.N_ACTIONS, dtype=bool)
    for i, (n, _) in enumerate(slots[:C.MAX_DEGREE]):
        mask[i] = C.blocker(graph, locks, n, me.rid) is None
    mask[C.WAIT_ACTION] = True
    return mask


def slot_nodes(graph, me: RobotView) -> list[str]:
    """me 의 슬롯 순서대로 이웃 노드 목록."""
    gd = C.goal_dist(graph, me.goal)
    return [n for n, _ in C.ordered_slots(graph, me.node, gd)]


def observe(graph, views: list[RobotView], me: RobotView,
            locks: dict[str, str] | None = None) -> np.ndarray:
    """로봇 me 의 지도 공통 관측 벡터(OBS_DIM).

    Args:
        graph: 지도.
        views: 모든 로봇의 상태.
        me: 관측할 로봇. 주행 중이면 가는 노드 기준으로 본다.
        locks: 락 표. None 이면 views 에서 만듦.

    Returns:
        float32 배열.
    """
    locks = locks_of(views) if locks is None else locks
    here = me.pos
    gd = C.goal_dist(graph, me.goal)
    my_gd = gd.get(here, 1e9)
    others = [o for o in views if o.rid != me.rid]
    out = np.zeros(OBS_DIM, dtype=np.float32)
    # 자기
    out[0] = _t(my_gd)
    out[1] = min(me.wait / C.NORM_SEC, 1.0)
    out[2 + me.index] = 1.0
    out[5] = float(me.at_goal)
    # 이웃 슬롯
    d_here = graph.sp_from(here)
    slots = C.ordered_slots(graph, here, gd)[:C.MAX_DEGREE]
    for i, (n, _) in enumerate(slots):
        base = SELF_DIM + i * SLOT_DIM
        out[base] = 1.0
        out[base + 1] = np.clip(
            (gd.get(n, 1e9) - my_gd) / C.SPEED / C.NORM_SEC, -1.0, 1.0)
        out[base + 2] = float(C.blocker(graph, locks, n, me.rid) is not None)
        # 그 방향(내 노드 -> n -> 상대 위치가 최단)에서 나를 향해 오는 로봇
        near = 1e9
        for o in others:
            if C.on_shortest(graph, here, n, o.pos) and _toward(
                    graph, o, here):
                near = min(near, d_here.get(o.pos, 1e9))
        out[base + 3] = float(near < 1e8)
        out[base + 4] = _t(near) if near < 1e8 else 1.0
        deg = len(graph.adj[n])
        out[base + 5] = deg / C.MAX_DEGREE
        out[base + 6] = float(deg == 1)
        # n 을 지나는 내 최단 경로(n -> 목표) 위의 다른 로봇
        on_path = [o for o in others
                   if C.on_shortest(graph, n, o.pos, me.goal)]
        out[base + 7] = len(on_path) / 3.0
        out[base + 8] = float(any(
            o.pos != n and _toward(graph, o, n) for o in on_path))
    # 다른 로봇(그래프 거리 가까운 순 2대)
    others.sort(key=lambda o: (d_here.get(o.pos, 1e9), o.index))
    for j, o in enumerate(others[:N_OTHERS]):
        base = SELF_DIM + C.MAX_DEGREE * SLOT_DIM + j * OTHER_DIM
        ogd = C.goal_dist(graph, o.goal).get(o.pos, 1e9)
        out[base] = 1.0
        out[base + 1] = _t(d_here.get(o.pos, 1e9))
        out[base + 2] = float(_toward(graph, o, here)
                              and _toward(graph, me, o.pos))
        out[base + 3] = _t(ogd)
        out[base + 4] = float(o.at_goal)
        out[base + 5] = min(o.wait / C.NORM_SEC, 1.0)
        out[base + 6] = min(o.remain / C.NORM_SEC, 1.0)
    return out


def full_obs(graph, views: list[RobotView], me: RobotView, t: float,
             locks: dict[str, str] | None = None) -> np.ndarray:
    """정책 입력: [me 의 로컬 관측 56, 전역 관측 169].

    Args:
        graph: 지도.
        views: 모든 로봇의 상태.
        me: 결정할 로봇.
        t: 에피소드 경과 시간(초).
        locks: 락 표. None 이면 views 에서 만듦.

    Returns:
        float32 배열(FULL_DIM).
    """
    locks = locks_of(views) if locks is None else locks
    return np.concatenate([observe(graph, views, me, locks),
                           global_obs(graph, views, t, locks)])


def global_obs(graph, views: list[RobotView], t: float,
               locks: dict[str, str] | None = None) -> np.ndarray:
    """가치 함수용 전역 관측: 로봇 번호 순 관측을 잇고 경과 시간을 더함.

    Args:
        graph: 지도.
        views: 모든 로봇의 상태(로봇 수가 3보다 적으면 빈칸은 0).
        t: 에피소드 경과 시간(초).

    Returns:
        float32 배열(GLOBAL_DIM).
    """
    locks = locks_of(views) if locks is None else locks
    out = np.zeros(GLOBAL_DIM, dtype=np.float32)
    for v in views:
        out[v.index * OBS_DIM:(v.index + 1) * OBS_DIM] = observe(
            graph, views, v, locks)
    out[-1] = min(t / C.TIME_LIMIT_SEC, 1.0)
    return out
