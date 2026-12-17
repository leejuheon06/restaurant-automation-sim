"""RL D안 공통 정의: 지도, 시간 모델, 시나리오, 락 규칙.

락 규칙은 FleetCore._blocker 와 같다: 들어가려는 노드와 그 가까운
노드(graph.conflict, 중심 거리 SAFE_DIST 미만)를 다른 로봇이 잡고 있으면
막는다. 로봇은 서 있는 노드를 잡고, 허가받은 구간을 가는 동안 앞·뒤 두
노드를 잡으며, 도착하면 지나온 노드를 놓는다(base.py 의 점유 규칙).
"""
# [수정 2026-12-10] 신규: RL D안 공통 정의(지도·시간 모델·시나리오·락)
import dataclasses
import math

from frybot_control.layout import Graph
from frybot_control.mock_fleet import MEASURED_OVERHEAD
from frybot_control.mock_fleet import MEASURED_SPEED

ROBOT_IDS = ('pinky1', 'pinky2', 'pinky3')  # 로봇 번호 원-핫 순서
DT = 0.1  # 평가 실행기 한 틱(초), MockFleet 과 같음
WAIT_SEC = 1.0  # 정책의 '대기' 행동 한 번의 길이(초)
DEADLOCK_SEC = 60.0  # 아무도 못 움직인 시간이 이만큼이면 교착 종료
TIME_LIMIT_SEC = 300.0  # 에피소드 제한 시간(초)
MAX_DEGREE = 4  # 이웃 슬롯 수(전 지도 최대 차수, d1_check 로 확인)
NORM_SEC = 60.0  # 관측 정규화 상수(초)
N_ACTIONS = MAX_DEGREE + 1  # 이웃 슬롯 4개 + 대기
WAIT_ACTION = MAX_DEGREE  # 대기 행동 번호
# ccbs 기준선의 계획 속도 배율(FleetCore 기본값, 실기기 런치와 같음)
PLAN_SPEED_FACTOR = 0.9
SPEED = MEASURED_SPEED  # 주행 속도(m/s), 11-16 실기기 값
OVERHEAD = MEASURED_OVERHEAD  # 구간 지연(초)
MAIN_MAP = 'test_map_v07'
TRANSFER_MAPS = ('test_map_v06b', 'test_map_v04', 'test_map_v05')
_EPS = 1e-6  # 거리 비교 허용 오차(m)


@dataclasses.dataclass(frozen=True)
class Scenario:
    """3대 동시 출발 시나리오(로봇 번호 순서의 출발·목적지).

    Attributes:
        name: 시나리오 이름.
        map_id: 지도 이름.
        starts: 로봇별 출발 노드.
        goals: 로봇별 목적 노드.
    """

    name: str
    map_id: str
    starts: tuple[str, ...]
    goals: tuple[str, ...]


# 계획서 3절의 목표 시나리오
SCENARIOS = {
    'S1': Scenario('S1', MAIN_MAP, ('H1', 'H2', 'H3'), ('B2', 'A2', 'A4')),
    'S2': Scenario('S2', MAIN_MAP, ('A3', 'B3', 'C3'), ('B3', 'A3', 'B2')),
}

_GRAPHS: dict[str, Graph] = {}


def load_graph(map_id: str) -> Graph:
    """지도 그래프(캐시). 'proto' 또는 '' 는 가상 매장 도면.

    Args:
        map_id: 지도 이름.

    Returns:
        layout.Graph.
    """
    if map_id not in _GRAPHS:
        # [수정 2026-12-11] 10차 검토: 'gen:<씨앗>' 은 생성 그래프
        if map_id.startswith('gen:'):
            from frybot_control.rl import gen_graph
            _GRAPHS[map_id] = gen_graph.make(int(map_id[4:]))
        else:
            _GRAPHS[map_id] = Graph(
                map_id='' if map_id == 'proto' else map_id)
    return _GRAPHS[map_id]


def segment_time(dist: float, overhead: float = OVERHEAD,
                 speed: float = SPEED) -> float:
    """한 구간의 주행 시간(초) = 구간 지연 + 거리 / 속도."""
    return overhead + dist / speed


def blocker(graph: Graph, locks: dict[str, str], node: str,
            rid: str) -> str | None:
    """rid 가 node 에 들어가는 것을 막는 로봇(FleetCore._blocker 와 같음).

    Args:
        graph: 지도.
        locks: 노드 -> 잡은 로봇.
        node: 들어가려는 노드.
        rid: 들어가려는 로봇.

    Returns:
        막는 로봇 이름, 없으면 None.
    """
    for n in (node, *sorted(graph.conflict[node])):
        o = locks.get(n)
        if o not in (None, rid):
            return o
    return None


def nodes_conflict(graph: Graph, a: str, b: str) -> bool:
    """두 노드를 동시에 점유할 수 없는지(같거나 가까운 노드)."""
    return a == b or b in graph.conflict[a]


def goal_dist(graph: Graph, goal: str) -> dict[str, float]:
    """노드 -> goal 까지 정적 최단 거리(m). 지도 정보이며 탐색이 아님."""
    return graph.sp_from(goal)


def ordered_slots(graph: Graph, node: str,
                  gdist: dict[str, float]) -> list[tuple[str, float]]:
    """이웃 슬롯 순서: 목표까지 거리 순, 같으면 각도 순(노드 이름 안 씀).

    Args:
        graph: 지도.
        node: 지금 노드.
        gdist: 노드 -> 목표까지 거리.

    Returns:
        [(이웃, 구간 거리)] 목록(최대 차수까지).
    """
    x0, y0 = graph.nodes[node]

    def key(item):
        n, _ = item
        x, y = graph.nodes[n]
        ang = math.atan2(y - y0, x - x0)
        return (round(gdist.get(n, 1e9), 6), round(ang, 6))

    return sorted(graph.adj[node], key=key)


def max_degree(graph: Graph) -> tuple[int, str]:
    """지도의 최대 차수와 그 노드."""
    node = max(sorted(graph.adj), key=lambda n: len(graph.adj[n]))
    return len(graph.adj[node]), node


def on_shortest(graph: Graph, a: str, via: str, b: str) -> bool:
    """via 가 a -> b 최단 경로 위에 있는지(정적 거리표 조회)."""
    da = graph.sp_from(a)
    db = graph.sp_from(b)
    return abs(da.get(via, 1e9) + db.get(via, 1e9) - da.get(b, 1e9)) < _EPS
