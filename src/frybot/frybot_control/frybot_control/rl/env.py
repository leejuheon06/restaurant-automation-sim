"""사건 기반 학습 환경(gymnasium, 파라미터 공유 단일 환경).

FleetCore 를 감싸지 않은 경량 그래프 환경이다. 로봇이 노드에 도착하거나
대기(1초)가 끝나면 그 로봇만 결정한다. 같은 시각에 결정할 로봇이 여럿이면
로봇 번호 순으로 한 대씩 처리하고 결정마다 락을 갱신한다. 평가 실행기
(executor.py)도 같은 틱에 로봇 번호 순으로 한 대씩 허가하므로 두 쪽 규칙이
같다(2026-12-11 6차 검토 ②, FleetCore._drive 와 같음). 그래서 충돌 거절이
학습 중에는 생기지 않으며 그 감점은 보상에 넣지 않는다.

한 env.step = 결정할 로봇 한 대의 행동. 관측은 그 로봇의
[로컬 56 + 전역 169](features.full_obs). 가치 함수도 같은 입력을 본다.

보상(팀 공유 에피소드 합, 모든 항에 상한):
  행동한 로봇에게 그 행동이 쓰는 시간만큼 시간 감점(목적지에서 대기는 0),
  그 로봇의 퍼텐셜 변화를 결정한 step 에 준다. 도착 보상은 목적지에 실제로
  처음 닿은 뒤 그 로봇의 다음 step(또는 끝나는 step)에 준다(2026-12-11).
  시간 경과·다른 로봇 도착 보상을 마지막으로 결정한 로봇에게 몰아 주던 방식(6차 검토 (2)-2)은 없앴다. 모두 도착·교착·시간
  초과는 에피소드를 끝내는 step 에 준다.

시나리오(Stage): 로봇 수, 목표 시나리오(S1/S2) 비율, 마주 보는 시작
비율, 무작위·마주 보기 시나리오에서 v04 를 쓰는 비율(20%, 6차 검토 ③).
일반화 사례(cases.GEN_CASES)와 같은 조합은 뽑지 않는다.
"""
# [수정 2026-12-10] 신규: RL D안 사건 기반 학습 환경
# [수정 2026-12-11] 6차 검토 반영: 로봇 번호 순 처리, 관측 로컬+전역,
# 행동 단위 보상 귀속, 단계(Stage)·v04 섞기·일반화 사례 제외
import collections
import dataclasses
import math

import gymnasium as gym
import numpy as np

from frybot_control.rl import cases
from frybot_control.rl import common as C
from frybot_control.rl import features as F

ALT_MAP = 'test_map_v04'  # 학습에 섞는 지도(차수 4 노드 포함)


@dataclasses.dataclass
class RewardConfig:
    """보상 항. 각 항은 한 step 에서 [-cap, cap] 로 자름.

    Attributes:
        time_per_sec: 목적지 밖 로봇의 행동 1초당 감점.
        potential: 퍼텐셜 성형 계수(목표까지 시간(60초 정규화) 감소분).
        arrive: 로봇이 목적지에 처음 닿는 이동.
        all_done: 모두 목적지에 섰을 때(기본 항). 실제 보너스는
            all_done + all_done_fast * max(0, 1 - T / fast_horizon),
            T 는 에피소드 소요(초).
        deadlock: 60초 동안 아무도 못 움직여 종료할 때(감점).
        timeout: 제한 시간 초과(감점).
        cap: 한 항의 한 step 상한(절댓값).
        all_done_fast: 완료 보너스 속도 항 계수(7차 검토: 5).
        fast_horizon: 속도 항이 0 이 되는 소요(초, 7차 검토: 120).
        leave_goal: 목적지에 서 있던 로봇이 떠나는 이동의 감점
            (7차 검토: 0.1). 규칙이 아니라 보상이라 비켜서기는 가능.
        revisit: 전체 상태 재방문 감점 계수(10차 검토: 0.05). 이동 행동
            뒤 키를 k 번째로 만나면(k >= revisit_start) 이동한 로봇에
            -revisit * min(k - 2, revisit_cap).
        livelock_k: 같은 키를 이 횟수째 만나면 outcome='livelock' 으로
            끝내고 -livelock(학습 전용, 10차 검토: 10, 5).
    """

    time_per_sec: float = 0.01
    potential: float = 1.0
    arrive: float = 1.0
    all_done: float = 5.0
    deadlock: float = 5.0
    timeout: float = 5.0
    cap: float = 10.0
    # [수정 2026-12-11] 7차 검토 보상 미세조정(둘만). 기본 0 = D2 와 같음
    all_done_fast: float = 0.0  # 완료 보너스 속도 항 계수
    fast_horizon: float = 120.0  # 속도 항이 0 이 되는 소요(초)
    leave_goal: float = 0.0  # 목적지에 닿은 로봇이 목적지를 떠나는 이동 감점
    # [수정 2026-12-11] 10차 검토 라이브락 감점. 기본 0 = 끔
    revisit: float = 0.0  # 계수 b: k >= revisit_start 이면 -b*min(k-2, cap)
    revisit_start: int = 3
    revisit_cap: int = 5
    livelock_k: int = 0  # 같은 키 k 번째에 학습 조기 종료(0 = 끔)
    livelock: float = 5.0  # 조기 종료 감점
    # [수정 2026-12-12] 12차 검토 (4): 교착·livelock 종료 감점에 남은 시간
    # 항을 더함: -(deadlock 또는 livelock + term_time * 미도착 * (300 - t)).
    # 이 종료 감점은 cap 으로 자르지 않음(최대 5 + 0.01*3*300 = 14)
    term_time: float = 0.0
    # [수정 2026-12-12] 12차 검토 (4): 목적지 밖 한 노드에 wait_after 초
    # 넘게 서 있으면 그 뒤 wait_every 초마다 현재 키를 한 번 센 것으로 침
    # (재방문 감점·livelock 종료 대상. 관측의 재방문 값에는 넣지 않음).
    # 0 = 끔
    wait_after: float = 0.0
    wait_every: float = 5.0


@dataclasses.dataclass
class Stage:
    """커리큘럼 단계의 시나리오 구성.

    Attributes:
        n_robots: 로봇 수.
        p_target: 목표 시나리오(S1/S2, v07) 비율. 3대 단계만.
        p_face: 마주 보는 시작(두 로봇이 서로의 자리로) 비율. p_lane 포함.
        p_alt_map: 무작위·마주 보기 시나리오 중 v04 비율.
        p_lane: 마주 보기 중 한 줄 통로 양끝에서 시작하는 비율(목표
            시나리오가 아닌 에피소드 기준).
    """

    n_robots: int
    p_target: float = 0.0
    p_face: float = 0.0
    p_alt_map: float = 0.2
    # [수정 2026-12-11] 7차 검토: 한 줄 통로 양끝 마주 보기
    p_lane: float = 0.0
    # [수정 2026-12-11] 10차 검토 지도 섞기: 목표 시나리오가 아닌
    # 에피소드에서 (v07, 다른 실제 지도, 생성 그래프) 비율. None 이면
    # 예전 방식(p_alt_map 으로 v04 섞기)
    mix: tuple[float, float, float] | None = None
    # [수정 2026-12-12] 12차 검토 (4) MAIN 가중: mix 의 MAIN 몫 중 작업
    # 지점 사례 비율, 다른 실제 지도 목록(None 이면 env 기본), MAIN 3대
    # 사례에서 MAIN 검증·시험 세트와 S1·S2 조합을 뺄지
    p_work: float = 0.0
    other: tuple[str, ...] | None = None
    exclude_main: bool = False


STAGES = {
    1: Stage(1),
    2: Stage(2, p_face=0.5),
    3: Stage(3, p_target=0.3, p_face=0.35),
}

# [수정 2026-12-11] 10차 검토 여러 지도 학습 단계. 3대: 목표 20%, v07
# 무작위·마주 보기 30%, 다른 실제 지도 20%, 생성 그래프 30%(목표가 아닌
# 에피소드 기준 0.375/0.25/0.375). 1·2대: v07 60%, 생성 40%
STAGES_V2 = {
    1: Stage(1, p_alt_map=0.0, mix=(0.6, 0.0, 0.4)),
    2: Stage(2, p_face=0.5, p_alt_map=0.0, mix=(0.6, 0.0, 0.4)),
    3: Stage(3, p_target=0.2, p_face=0.5, p_lane=0.2, p_alt_map=0.0,
             mix=(0.375, 0.25, 0.375)),
}
# [수정 2026-12-12] 12차 검토 (4): MAIN(v07) 70%. 3대: S1·S2 15%, 작업 지점
# 25%, 무작위·마주 보기 30%, 옛 실제 지도 15%(v05 포함), 생성 그래프 15%.
# 1·2대: MAIN 70%, 생성 30%
OTHER_MAPS_V3 = ('test_map_v04', 'test_map_v03', 'test_map_v002',
                 'test_map_v001', 'test_map_v05')
STAGES_V3 = {
    1: Stage(1, p_alt_map=0.0, mix=(0.7, 0.0, 0.3), exclude_main=True),
    2: Stage(2, p_face=0.5, p_alt_map=0.0, mix=(0.7, 0.0, 0.3),
             exclude_main=True),
    3: Stage(3, p_target=0.15, p_face=0.5, p_lane=0.2, p_alt_map=0.0,
             mix=(0.55, 0.15, 0.15), p_work=0.25 / 0.55,
             other=OTHER_MAPS_V3, exclude_main=True),
}
# 작업 지점(12차 검토 (2)와 같은 정의, cases_main 과 같음)
WORK_FLOWS = ((('H1', 'H2', 'H3'), ('D1_STOP',)),
              (('D1_STOP',), ('A2', 'B2', 'A4', 'B4', 'B5')),
              (('A2', 'B2', 'A4', 'B4', 'B5'), ('H1', 'H2', 'H3')))
_MAIN_EXCLUDE = None


def main_exclude() -> frozenset:
    """2단계 학습에서 뽑지 않을 MAIN 3대 조합(세 세트 + S1·S2)."""
    global _MAIN_EXCLUDE
    if _MAIN_EXCLUDE is None:
        from frybot_control.rl import cases_main
        ks = set(cases_main.all_keys())
        ks |= {cases.key(s.starts, s.goals) for s in C.SCENARIOS.values()}
        _MAIN_EXCLUDE = frozenset(ks)
    return _MAIN_EXCLUDE


# 학습에 쓰는 다른 실제 지도(v06 은 v06b 오염 방지로 뺌, 10차 검토)
OTHER_MAPS = ('test_map_v04', 'test_map_v03', 'test_map_v002',
              'test_map_v001')


@dataclasses.dataclass
class _Bot:
    rid: str
    index: int
    node: str
    goal: str
    nxt: str | None = None
    t_free: float = 0.0  # 다음 결정 시각(도착 또는 대기 끝)
    # [수정 2026-12-11] 7차 검토 (3)-2: 실제 도착 때 쌓아 두고 그 로봇의
    # 다음 step(또는 끝나는 step)에 주는 도착 보상
    pending: float = 0.0
    stand_since: float = 0.0  # 지금 노드에 선 시각
    reached: bool = False  # 목적지에 한 번이라도 닿았는지


class NoAlgoEnv(gym.Env):
    """알고리즘 없는 다중 로봇 주행 환경.

    Args:
        stage: 시작 단계 번호(STAGES) 또는 Stage.
        jitter: 구간 시간 흔들림 폭.
        reward: 보상 설정.
        main_map: 주 지도(목표 시나리오 지도).
        alt_map: 섞는 지도. None 이면 섞지 않음.
    """

    metadata = {'render_modes': []}

    def __init__(self, stage=3, jitter=0.0,
                 reward: RewardConfig | None = None, main_map=C.MAIN_MAP,
                 alt_map: str | None = ALT_MAP,
                 other_maps: tuple[str, ...] = OTHER_MAPS):
        super().__init__()
        # [수정 2026-12-11] 10차 검토: 지도 섞기용 다른 실제 지도(필요할 때
        # 불러옴)와 라이브락 기록
        self.other_maps = tuple(other_maps)
        self.live = F.LiveTracker()
        self.jitter = jitter
        self.rc = reward or RewardConfig()
        self.main_graph = C.load_graph(main_map)
        self.alt_graph = C.load_graph(alt_map) if alt_map else None
        self.graph = self.main_graph
        self.stage = stage if isinstance(stage, Stage) else STAGES[stage]
        self.observation_space = gym.spaces.Box(
            -1.0, 1.0, shape=(F.FULL_DIM,), dtype=np.float32)
        self.action_space = gym.spaces.Discrete(C.N_ACTIONS)
        self.bots: list[_Bot] = []
        self.queue: list[_Bot] = []
        self.t = 0.0
        self.last_progress = 0.0
        self.steps = 0
        self.outcome = ''
        self.kind = ''
        self.counts = collections.Counter()
        self.wcounts = collections.Counter()  # 연속 대기로 더한 키 셈

    def set_stage(self, stage) -> None:
        """다음 reset 부터 쓸 단계(VecEnv.env_method 로 부름)."""
        self.stage = stage if isinstance(stage, Stage) else STAGES[stage]

    # ---- 상태
    def _views(self) -> list[F.RobotView]:
        out = []
        for b in self.bots:
            remain = max(b.t_free - self.t, 0.0) if b.nxt else 0.0
            wait = 0.0 if b.nxt else self.t - b.stand_since
            out.append(F.RobotView(b.rid, b.index, b.node, b.nxt, remain,
                                   wait, b.goal))
        return self.live.annotate(out)

    def _locks(self) -> dict[str, str]:
        locks = {}
        for b in self.bots:
            locks[b.node] = b.rid
            if b.nxt:
                locks[b.nxt] = b.rid
        return locks

    def _phi(self, b: _Bot) -> float:
        """로봇 b 의 퍼텐셜 -(목표까지 시간)/60. 주행 중이면 가는 노드."""
        gd = C.goal_dist(self.graph, b.goal)
        return -min(gd.get(b.nxt or b.node, 1e9) / C.SPEED / C.NORM_SEC,
                    1.0)

    def _all_at_goal(self) -> bool:
        return all(b.nxt is None and b.node == b.goal for b in self.bots)

    def _spread(self, nodes) -> bool:
        """서로 같거나 가까운 노드가 없는지(동시에 설 수 있는지)."""
        return not any(C.nodes_conflict(self.graph, a, b)
                       for i, a in enumerate(nodes) for b in nodes[i + 1:])

    # ---- 시나리오 생성
    def _hops(self, src: str) -> dict[str, int]:
        hops, frontier = {src: 0}, [src]
        while frontier:
            nxt = []
            for u in frontier:
                for v, _ in self.graph.adj[u]:
                    if v not in hops:
                        hops[v] = hops[u] + 1
                        nxt.append(v)
            frontier = nxt
        return hops

    def _lanes(self) -> list[list[str]]:
        """한 줄 통로: 안쪽 노드가 모두 차수 2 인 경로(양끝 포함).

        양끝은 차수가 2 가 아닌 노드(갈림길·막다른 곳). 막다른 곳으로 이어진
        통로(예: H3-A5)도 포함. 지도별로 한 번 계산해 둠.
        """
        cache = getattr(self.graph, '_rl_lanes', None)
        if cache is not None:
            return cache
        g, lanes, seen = self.graph, [], set()
        for u in sorted(g.adj):
            if len(g.adj[u]) == 2:
                continue
            for v, _ in sorted(g.adj[u]):
                path = [u, v]
                while len(g.adj[path[-1]]) == 2:
                    a, b = (w for w, _ in g.adj[path[-1]])
                    path.append(b if a == path[-2] else a)
                k = (min(path[0], path[-1]), max(path[0], path[-1]),
                     len(path))
                if k not in seen:
                    seen.add(k)
                    lanes.append(path)
        g._rl_lanes = lanes
        return lanes

    def _sample(self, n: int, face: bool,
                lane: bool = False) -> tuple[list, list]:
        nodes = sorted(self.graph.nodes)
        rng = self.np_random
        lanes = self._lanes() if lane else []
        for _ in range(1000):
            starts, goals = [None] * n, [None] * n
            if lanes and n >= 2:
                # 한 줄 통로 양끝에서 서로의 끝으로
                path = lanes[int(rng.integers(len(lanes)))]
                a, b = path[0], path[-1]
                i, j = rng.choice(n, 2, replace=False)
                starts[i], goals[i], starts[j], goals[j] = a, b, b, a
            elif face and n >= 2:
                a = str(rng.choice(nodes))
                far = [v for v, h in sorted(self._hops(a).items())
                       if 2 <= h <= 6]
                b = str(rng.choice(far))
                i, j = rng.choice(n, 2, replace=False)
                starts[i], goals[i], starts[j], goals[j] = a, b, b, a
            for k in range(n):
                if starts[k] is None:
                    starts[k] = str(rng.choice(nodes))
                    goals[k] = str(rng.choice(nodes))
            if any(s == g for s, g in zip(starts, goals, strict=True)):
                continue
            if not (self._spread(starts) and self._spread(goals)):
                continue
            if self.graph is self.main_graph and n == 3 and \
                    cases.key(starts, goals) in cases.HELD_OUT:
                continue
            if self.graph is self.main_graph and n == 3 and \
                    self.stage.exclude_main and \
                    cases.key(starts, goals) in main_exclude():
                continue
            return starts, goals
        raise RuntimeError('시나리오를 만들지 못함')

    def _sample_work(self, n: int) -> tuple[list, list]:
        """[수정 2026-12-12] MAIN 작업 지점 사례(로봇마다 작업 흐름 하나)."""
        rng = self.np_random
        for _ in range(1000):
            starts, goals = [], []
            for _k in range(n):
                a, b = WORK_FLOWS[int(rng.integers(3))]
                starts.append(str(rng.choice(a)))
                goals.append(str(rng.choice(b)))
            if any(s == g for s, g in zip(starts, goals, strict=True)):
                continue
            if not (self._spread(starts) and self._spread(goals)):
                continue
            k = cases.key(starts, goals)
            if n == 3 and (k in cases.HELD_OUT or (
                    self.stage.exclude_main and k in main_exclude())):
                continue
            return starts, goals
        raise RuntimeError('시나리오를 만들지 못함')

    def _scenario(self, options: dict) -> tuple[list, list, list[int]]:
        """(출발, 목적지, 로봇 번호) 를 정한다."""
        rng = self.np_random
        self.graph = self.main_graph
        if 'scenario' in options or 'starts' in options:
            sc = options.get('scenario')
            starts = list(sc.starts if sc else options['starts'])
            goals = list(sc.goals if sc else options['goals'])
            self.kind = sc.name if sc else 'given'
            return starts, goals, list(range(len(starts)))
        st = self.stage
        n = st.n_robots
        if n == 3 and rng.random() < st.p_target:
            sc = C.SCENARIOS['S1' if rng.random() < 0.5 else 'S2']
            self.kind = sc.name
            return list(sc.starts), list(sc.goals), [0, 1, 2]
        suffix = ''
        if st.mix is not None:
            # [수정 2026-12-11] 10차 검토 지도 섞기
            w = np.asarray(st.mix, dtype=float)
            grp = int(rng.choice(3, p=w / w.sum()))
            if grp == 0 and st.p_work and rng.random() < st.p_work:
                # [수정 2026-12-12] 12차 검토: MAIN 작업 지점 사례
                self.kind = 'work'
                starts, goals = self._sample_work(n)
                idx = sorted(int(i) for i in rng.choice(3, n, replace=False))
                return starts, goals, idx
            if grp == 1:
                others = st.other or self.other_maps
                m = others[int(rng.integers(len(others)))]
                self.graph = C.load_graph(m)
                suffix = '_' + m.replace('test_map_', '')
            elif grp == 2:
                from frybot_control.rl import gen_graph
                s = int(rng.integers(gen_graph.POOL))
                self.graph = C.load_graph(f'gen:{s}')
                suffix = '_gen'
        elif self.alt_graph is not None and rng.random() < st.p_alt_map:
            self.graph = self.alt_graph
            suffix = '_v04'
        u = rng.random()
        lane = u < st.p_lane
        face = u < st.p_face
        self.kind = ('lane' if lane else 'face' if face else 'random') + \
            suffix
        try:
            starts, goals = self._sample(n, face, lane)
        except RuntimeError:
            # [수정 2026-12-11] 10차 검토: 이 지도에서 마주 보기·통로 시작을
            # 못 만들면(가까운 노드가 많은 생성 그래프 등) 무작위 시작으로,
            # 그래도 안 되면 v07 로 바꿔 뽑는다
            try:
                starts, goals = self._sample(n, False, False)
                self.kind = 'random' + suffix
            except RuntimeError:
                self.graph = self.main_graph
                self.kind = 'random'
                starts, goals = self._sample(n, False, False)
        idx = sorted(int(i) for i in rng.choice(3, n, replace=False))
        return starts, goals, idx

    # ---- gymnasium
    def reset(self, *, seed=None, options=None):
        """에피소드 시작.

        Args:
            seed: 난수 씨앗.
            options: {'scenario': Scenario}, {'starts', 'goals'} 또는 None
                (지금 단계의 시나리오 생성).

        Returns:
            (첫 결정 로봇의 관측, info).
        """
        super().reset(seed=seed)
        starts, goals, idx = self._scenario(options or {})
        if not self._spread(starts) or not self._spread(goals):
            raise ValueError(f'겹치는 출발·목적지: {starts} {goals}')
        self.bots = [_Bot(C.ROBOT_IDS[i], i, s, g)
                     for i, s, g in zip(idx, starts, goals, strict=True)]
        for b in self.bots:
            b.reached = b.node == b.goal
        self.t, self.last_progress, self.steps = 0.0, 0.0, 0
        self.outcome = ''
        self.live = F.LiveTracker()
        self.wcounts = collections.Counter()
        self._fill_queue()
        return self._obs(), self._info()

    def _fill_queue(self) -> None:
        """지금 시각에 결정할 로봇들을 로봇 번호 순으로 줄 세움."""
        self.queue = [b for b in self.bots
                      if b.nxt is None and b.t_free <= self.t + 1e-9]

    def _obs(self) -> np.ndarray:
        if not self.queue:
            return np.zeros(F.FULL_DIM, dtype=np.float32)
        views = self._views()
        me = next(v for v in views if v.rid == self.queue[0].rid)
        return F.full_obs(self.graph, views, me, self.t, self._locks())

    def action_masks(self) -> np.ndarray:
        """MaskablePPO 가 부르는 현재 결정 로봇의 행동 마스크."""
        if not self.queue:
            mask = np.zeros(C.N_ACTIONS, dtype=bool)
            mask[C.WAIT_ACTION] = True
            return mask
        return self.action_masks_for(self.queue[0])

    def action_masks_for(self, b: _Bot) -> np.ndarray:
        """로봇 b 의 현재 행동 마스크."""
        views = self._views()
        me = next(v for v in views if v.rid == b.rid)
        return F.action_mask(self.graph, views, me, self._locks())

    def _info(self) -> dict:
        return dict(rid=self.queue[0].rid if self.queue else '',
                    t=self.t, outcome=self.outcome, kind=self.kind,
                    at_goal=sum(b.nxt is None and b.node == b.goal
                                for b in self.bots),
                    n_robots=len(self.bots))

    def _clip(self, x: float) -> float:
        return float(np.clip(x, -self.rc.cap, self.rc.cap))

    def step(self, action):
        """결정할 로봇 한 대의 행동을 적용하고 다음 결정 시점까지 진행.

        Args:
            action: 슬롯 번호(0~3) 또는 대기(4). 마스크에 막힌 행동은
                대기로 처리한다(MaskablePPO 는 고르지 않음).

        Returns:
            (관측, 보상, terminated, truncated, info).
        """
        if self.outcome:
            raise RuntimeError('끝난 에피소드: reset 필요')
        self.steps += 1
        b = self.queue.pop(0)
        mask = self.action_masks_for(b)
        phi0 = self._phi(b)
        at_goal = b.node == b.goal
        a = int(action)
        # [수정 2026-12-11] 7차 검토: 실제 도착 때 쌓인 도착 보상을 지급
        reward = self._clip(b.pending)
        b.pending = 0.0
        if a != C.WAIT_ACTION and mask[a]:
            if at_goal and b.reached:
                # [수정 2026-12-11] 7차 검토: 목적지를 떠나는 이동 감점
                reward += self._clip(-self.rc.leave_goal)
            views = self._views()
            me = next(v for v in views if v.rid == b.rid)
            n = F.slot_nodes(self.graph, me)[a]
            d = math.dist(self.graph.nodes[b.node], self.graph.nodes[n])
            factor = (1.0 + self.np_random.uniform(-self.jitter, self.jitter)
                      if self.jitter > 0.0 else 1.0)
            dur = C.segment_time(d) * factor
            src = b.node
            b.nxt, b.t_free = n, self.t + dur
            self.last_progress = self.t
            reward += self._clip(-self.rc.time_per_sec * dur)
            # [수정 2026-12-11] 10차 검토: 전체 상태 재방문 감점·조기 종료
            views = self._views()
            k = self.live.on_move(b.rid, src, n, views)
            # [수정 2026-12-12] 연속 대기로 센 횟수도 더함
            k += self.wcounts.get(F.state_key(views), 0)
            reward += self._revisit(k)
        else:
            stood = self.t - b.stand_since
            b.t_free = self.t + C.WAIT_SEC
            if not at_goal:
                reward += self._clip(-self.rc.time_per_sec * C.WAIT_SEC)
                # [수정 2026-12-12] 12차 검토: 목적지 밖 연속 대기 셈
                m = self._wait_marks(stood, stood + C.WAIT_SEC)
                if m:
                    key = F.state_key(self._views())
                    self.wcounts[key] += m
                    k = self.live.counts.get(key, 0) + self.wcounts[key]
                    reward += self._revisit(k)
        reward += self._clip(self.rc.potential * (self._phi(b) - phi0))
        if not self.queue and not self.outcome:
            self._advance()
        if not self.outcome and self._all_at_goal():
            self.outcome = 'success'
        if self.outcome:
            # 끝나는 step 에 아직 지급하지 않은 도착 보상을 모두 줌
            reward += self._clip(sum(x.pending for x in self.bots))
            for x in self.bots:
                x.pending = 0.0
        if self.outcome == 'success':
            fast = max(0.0, 1.0 - self.t / self.rc.fast_horizon)
            reward += self._clip(self.rc.all_done
                                 + self.rc.all_done_fast * fast)
        elif self.outcome == 'deadlock':
            reward -= self._term(self.rc.deadlock)
        elif self.outcome == 'timeout':
            reward += self._clip(-self.rc.timeout)
        elif self.outcome == 'livelock':
            reward -= self._term(self.rc.livelock)
        if self.outcome:
            self.counts[(self.kind, self.outcome)] += 1
        # [수정 2026-12-11] 10차 검토: 시간 초과도 terminated(관측에 경과
        # 시간이 있어 마르코프함. truncated 면 가치로 부트스트랩되어 감점이
        # 거의 사라짐)
        terminated = bool(self.outcome)
        truncated = False
        return self._obs(), reward, terminated, truncated, self._info()

    def _revisit(self, k: int) -> float:
        """키 k 번째 방문의 재방문 감점(그리고 livelock 종료 표시)."""
        r = 0.0
        if self.rc.revisit and k >= self.rc.revisit_start:
            r = self._clip(-self.rc.revisit * min(
                k - (self.rc.revisit_start - 1), self.rc.revisit_cap))
        if self.rc.livelock_k and k >= self.rc.livelock_k:
            self.outcome = 'livelock'
        return r

    def _wait_marks(self, before: float, after: float) -> int:
        """서 있은 시간이 before -> after 로 늘 때 지나는 셈 시점 수.

        셈 시점은 wait_after + wait_every * j (j >= 1), 즉 10초를 넘긴 뒤
        5초마다(15, 20, ...초).
        """
        if not self.rc.wait_after:
            return 0
        e, w = self.rc.wait_every, self.rc.wait_after

        def n(x):
            return max(0, math.floor((x - w) / e + 1e-9))
        return n(after) - n(before)

    def _term(self, base: float) -> float:
        """교착·livelock 종료 감점 크기(양수, cap 으로 자르지 않음)."""
        left = sum(not (x.nxt is None and x.node == x.goal)
                   for x in self.bots)
        return base + self.rc.term_time * left * max(
            C.TIME_LIMIT_SEC - self.t, 0.0)

    def _advance(self) -> None:
        """결정할 로봇이 생길 때까지 시간을 진행한다(보상 없음)."""
        while not self.queue and not self.outcome:
            t_next = min(b.t_free for b in self.bots)
            moving = any(b.nxt for b in self.bots)
            # 교착: 아무도 움직이지 않은 채 DEADLOCK_SEC 가 지나면 종료
            if not moving and t_next - self.last_progress \
                    >= C.DEADLOCK_SEC - 1e-9:
                self.t = self.last_progress + C.DEADLOCK_SEC
                self.outcome = 'deadlock'
                break
            if t_next >= C.TIME_LIMIT_SEC - 1e-9:
                self.t = C.TIME_LIMIT_SEC
                self.outcome = 'timeout'
                break
            self.t = t_next
            for b in self.bots:
                if b.nxt and b.t_free <= self.t + 1e-9:
                    b.node, b.nxt = b.nxt, None
                    b.stand_since = self.t
                    self.last_progress = self.t
                    if b.node == b.goal and not b.reached:
                        b.reached = True
                        b.pending += self.rc.arrive
            if self._all_at_goal():
                break
            self._fill_queue()

    def lock_violation(self) -> bool:
        """두 로봇이 같은·가까운 노드를 잡고 있는지(검사용)."""
        held = [{b.node} | ({b.nxt} if b.nxt else set()) for b in self.bots]
        for i in range(len(held)):
            for j in range(i + 1, len(held)):
                if any(C.nodes_conflict(self.graph, x, y)
                       for x in held[i] for y in held[j]):
                    return True
        return False
