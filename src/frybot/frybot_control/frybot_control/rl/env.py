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
  그 로봇의 퍼텐셜 변화, 그 이동으로 목적지에 처음 닿으면 도착 보상을
  결정한 step 에 준다. 시간 경과·다른 로봇 도착 보상을 마지막으로 결정한
  로봇에게 몰아 주던 방식(6차 검토 (2)-2)은 없앴다. 모두 도착·교착·시간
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
        all_done: 모두 목적지에 섰을 때.
        deadlock: 60초 동안 아무도 못 움직여 종료할 때(감점).
        timeout: 제한 시간 초과(감점).
        cap: 한 항의 한 step 상한(절댓값).
    """

    time_per_sec: float = 0.01
    potential: float = 1.0
    arrive: float = 1.0
    all_done: float = 5.0
    deadlock: float = 5.0
    timeout: float = 5.0
    cap: float = 10.0


@dataclasses.dataclass
class Stage:
    """커리큘럼 단계의 시나리오 구성.

    Attributes:
        n_robots: 로봇 수.
        p_target: 목표 시나리오(S1/S2, v07) 비율. 3대 단계만.
        p_face: 마주 보는 시작(두 로봇이 서로의 자리로) 비율.
        p_alt_map: 무작위·마주 보기 시나리오 중 v04 비율.
    """

    n_robots: int
    p_target: float = 0.0
    p_face: float = 0.0
    p_alt_map: float = 0.2


STAGES = {
    1: Stage(1),
    2: Stage(2, p_face=0.5),
    3: Stage(3, p_target=0.3, p_face=0.35),
}


@dataclasses.dataclass
class _Bot:
    rid: str
    index: int
    node: str
    goal: str
    nxt: str | None = None
    t_free: float = 0.0  # 다음 결정 시각(도착 또는 대기 끝)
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
                 alt_map: str | None = ALT_MAP):
        super().__init__()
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
        return out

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

    def _sample(self, n: int, face: bool) -> tuple[list, list]:
        nodes = sorted(self.graph.nodes)
        rng = self.np_random
        for _ in range(1000):
            starts, goals = [None] * n, [None] * n
            if face and n >= 2:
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
        if self.alt_graph is not None and rng.random() < st.p_alt_map:
            self.graph = self.alt_graph
        face = rng.random() < st.p_face
        self.kind = ('face' if face else 'random') + (
            '_v04' if self.graph is self.alt_graph else '')
        starts, goals = self._sample(n, face)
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
        reward = 0.0
        if a != C.WAIT_ACTION and mask[a]:
            views = self._views()
            me = next(v for v in views if v.rid == b.rid)
            n = F.slot_nodes(self.graph, me)[a]
            d = math.dist(self.graph.nodes[b.node], self.graph.nodes[n])
            factor = (1.0 + self.np_random.uniform(-self.jitter, self.jitter)
                      if self.jitter > 0.0 else 1.0)
            dur = C.segment_time(d) * factor
            b.nxt, b.t_free = n, self.t + dur
            self.last_progress = self.t
            reward += self._clip(-self.rc.time_per_sec * dur)
            if n == b.goal and not b.reached:
                b.reached = True
                reward += self._clip(self.rc.arrive)
        else:
            b.t_free = self.t + C.WAIT_SEC
            if not at_goal:
                reward += self._clip(-self.rc.time_per_sec * C.WAIT_SEC)
        reward += self._clip(self.rc.potential * (self._phi(b) - phi0))
        if not self.queue:
            self._advance()
        if not self.outcome and self._all_at_goal():
            self.outcome = 'success'
        if self.outcome == 'success':
            reward += self._clip(self.rc.all_done)
        elif self.outcome == 'deadlock':
            reward += self._clip(-self.rc.deadlock)
        elif self.outcome == 'timeout':
            reward += self._clip(-self.rc.timeout)
        if self.outcome:
            self.counts[(self.kind, self.outcome)] += 1
        terminated = self.outcome in ('success', 'deadlock')
        truncated = self.outcome == 'timeout'
        return self._obs(), reward, terminated, truncated, self._info()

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
