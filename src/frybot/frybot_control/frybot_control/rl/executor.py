"""dt=0.1초 공통 평가 실행기(RL 정책·ccbs·탐욕 기준선이 같이 씀).

FleetCore 없이 노드 락만 둔다. 한 틱 순서는 MockFleet.step 과 같다:
시각 += dt -> 로봇 이동(도착하면 지나온 노드 락을 풂) -> 간격 측정 ->
제어기 제안 -> 락 판정·허가. 이동 계산(구간 지연을 dt 씩 깎은 뒤 속도 x dt
씩 이동)은 MockFleet._move 와 같은 식이다.

락 판정(계획서 2절, 2026-12-11 6차 검토 ② 반영):
  - 들어가려는 노드·가까운 노드를 다른 로봇이 잡고 있으면 거절
  - 같은 틱에는 로봇 번호 순으로 한 대씩 판정하고 허가하면 락을 바로
    잡는다(FleetCore._drive 와 같음). 뒤 로봇은 그 락을 본다
  - 길을 대신 찾아 주거나 교착을 풀어 주지 않는다

감사(audit): 틱마다 두 로봇이 잡은 노드가 겹치거나 가까우면 락 위반,
허가된 제안 없이 위치가 바뀌면 제안 외 이동으로 센다.
"""
# [수정 2026-12-10] 신규: RL D안 공통 평가 실행기
import dataclasses
import itertools
import math
import random

from frybot_control.layout import SAFE_DIST
from frybot_control.rl import common as C
from frybot_control.rl import features as F


@dataclasses.dataclass
class ExecBot:
    """실행기의 로봇 한 대."""

    rid: str
    index: int
    node: str
    goal: str
    x: float = 0.0
    y: float = 0.0
    seg_to: str | None = None  # 허가받아 가는 노드
    hold: float = 0.0  # 구간 출발 전 남은 지연(초)
    factor: float = 1.0  # 구간 흔들림 배율
    seg_new: bool = False  # 이번 구간을 아직 시작하지 않음
    granted_by_proposal: bool = False  # 이 구간이 받아들인 제안인지
    wait: float = 0.0  # 지금 노드에서 서 있던 시간(초)
    # [수정 2026-12-11] 궤적 분석용: 목적지 밖에서 서 있던 시간 합(초)과
    # 지나간 노드
    idle_away: float = 0.0
    path: list = dataclasses.field(default_factory=list)
    arrived_at: float | None = None  # 마지막으로 목적지에 닿은 시각


class Executor:
    """락만 있는 틱 실행기.

    Args:
        graph: 지도(layout.Graph).
        starts: 로봇별 출발 노드.
        goals: 로봇별 목적 노드.
        rids: 로봇 이름(로봇 번호 순).
        dt: 한 틱(초).
        overhead: 구간 지연(초).
        speed: 주행 속도(m/s).
        jitter: 구간 시간 흔들림 폭(0.2 면 0.8~1.2배).
        seed: 흔들림 난수 씨앗.
        deadlock_sec: 아무도 못 움직인 시간이 이만큼이면 교착 종료.
        time_limit: 제한 시간(초).
        keep_log: 틱별 제안·판정 기록을 남길지.
    """

    def __init__(self, graph, starts, goals, rids=C.ROBOT_IDS, dt=C.DT,
                 overhead=C.OVERHEAD, speed=C.SPEED, jitter=0.0, seed=0,
                 deadlock_sec=C.DEADLOCK_SEC, time_limit=C.TIME_LIMIT_SEC,
                 keep_log=True):
        self.graph, self.dt = graph, dt
        self.overhead, self.speed, self.jitter = overhead, speed, jitter
        self.deadlock_sec, self.time_limit = deadlock_sec, time_limit
        self._rng = random.Random(seed)
        self.t = 0.0
        self.bots = []
        for i, (rid, s, g) in enumerate(zip(rids, starts, goals,
                                            strict=True)):
            x, y = graph.nodes[s]
            self.bots.append(ExecBot(rid, i, s, g, x, y, path=[s]))
        self.locks = {b.node: b.rid for b in self.bots}
        if len(self.locks) != len(self.bots):
            raise ValueError(f'출발 노드가 겹침: {starts}')
        self.keep_log = keep_log
        self.log: list[dict] = []
        self.min_sep = 9.9
        self.close_time = 0.0
        self.lock_violations = 0
        self.unproposed_moves = 0
        self.proposals = 0
        self.rejects_lock = 0
        self.grants = 0
        self.last_progress = 0.0
        self.done_reason = ''
        # [수정 2026-12-11] 10차 검토: 전체 상태 재방문·되돌아가기 기록
        # (관측과 지표용. 평가 판정은 바꾸지 않음)
        self.live = F.LiveTracker()

    # ---- 상태
    def views(self) -> list[F.RobotView]:
        """관측용 로봇 상태."""
        out = []
        for b in self.bots:
            remain = 0.0
            if b.seg_to:
                d = math.hypot(self.graph.nodes[b.seg_to][0] - b.x,
                               self.graph.nodes[b.seg_to][1] - b.y)
                remain = max(b.hold, 0.0) * (not b.seg_new) + d / (
                    self.speed / b.factor)
                if b.seg_new:
                    remain += self.overhead * b.factor
            out.append(F.RobotView(b.rid, b.index, b.node, b.seg_to, remain,
                                   b.wait, b.goal))
        return self.live.annotate(out)

    def ready(self) -> list[ExecBot]:
        """노드에 서 있어 다음 이동을 제안할 수 있는 로봇."""
        return [b for b in self.bots if b.seg_to is None]

    def all_at_goal(self) -> bool:
        """모든 로봇이 목적지에 서 있는지."""
        return all(b.seg_to is None and b.node == b.goal for b in self.bots)

    # ---- 한 틱
    def _move(self, b: ExecBot) -> bool:
        """MockFleet._move 와 같은 식으로 한 틱 이동. 위치가 바뀌면 True."""
        if b.seg_to is None:
            return False
        if not b.granted_by_proposal:
            self.unproposed_moves += 1
        if b.seg_new:
            b.factor = (1.0 + self._rng.uniform(-self.jitter, self.jitter)
                        if self.jitter > 0.0 else 1.0)
            b.hold = self.overhead * b.factor
            b.seg_new = False
        if b.hold > 0.0:
            b.hold -= self.dt
            return False
        tx, ty = self.graph.nodes[b.seg_to]
        dist = math.hypot(tx - b.x, ty - b.y)
        step = self.speed / b.factor * self.dt
        if dist > step:
            b.x += (tx - b.x) / dist * step
            b.y += (ty - b.y) / dist * step
            return True
        # 도착: 지나온 노드 락을 풂
        prev = b.node
        b.x, b.y, b.node, b.seg_to = tx, ty, b.seg_to, None
        if self.locks.get(prev) == b.rid:
            del self.locks[prev]
        self.locks[b.node] = b.rid
        b.wait = 0.0
        b.path.append(b.node)
        if b.node == b.goal:
            b.arrived_at = self.t
        if self.keep_log:
            self.log.append(dict(t=round(self.t, 1), rid=b.rid,
                                 ev='ARRIVE', node=b.node))
        return True

    def _audit(self) -> None:
        """락 위반(두 로봇이 같은·가까운 노드를 잡음)과 간격을 잰다."""
        held = {b.rid: {b.node} | ({b.seg_to} if b.seg_to else set())
                for b in self.bots}
        for a, b in itertools.combinations(self.bots, 2):
            if any(C.nodes_conflict(self.graph, na, nb)
                   for na in held[a.rid] for nb in held[b.rid]):
                self.lock_violations += 1
        closest = 9.9
        for a, b in itertools.combinations(self.bots, 2):
            closest = min(closest, math.hypot(a.x - b.x, a.y - b.y))
        self.min_sep = min(self.min_sep, closest)
        if closest < SAFE_DIST - 1e-6:
            self.close_time += self.dt

    # [수정 2026-12-11] 6차 검토 ②: 같은 틱 겹침 '모두 거절' 폐기. FleetCore
    # _drive 처럼 로봇 번호 순으로 한 대씩 결정·허가하고 락을 바로 갱신
    # (안전층 중재, 경로 계획 아님). 학습 환경(env.py)과 같은 규칙
    def step(self, controller) -> None:
        """한 틱 진행(MockFleet.step 순서).

        서 있는 로봇은 로봇 번호 순으로 하나씩 제어기에 묻고, 제안이 락에
        막히지 않으면 바로 허가해 락을 잡는다. 뒤 로봇은 앞 로봇이 이번
        틱에 잡은 락을 본다.

        Args:
            controller: decide(executor, [bot]) -> {rid: 노드|None}
                를 가진 제어기.
        """
        self.t += self.dt
        progress = False
        for b in self.bots:
            busy = b.seg_to is not None
            self._move(b)
            progress |= busy
            if b.seg_to is None and not busy:
                b.wait += self.dt
                if b.node != b.goal:
                    b.idle_away += self.dt
        self._audit()
        # [수정 2026-12-11] 모두 목적지에 섰으면 그 틱에서 끝(학습 환경과
        # 같은 종료 시점). 전에는 같은 틱에 목적지 로봇이 다시 결정해
        # 떠날 수 있었음
        if self.all_at_goal():
            if progress:
                self.last_progress = self.t
            return
        for b in self.ready():
            n = controller.decide(self, [b]).get(b.rid)
            if n is None:
                continue
            if n not in {m for m, _ in self.graph.adj[b.node]}:
                raise ValueError(f'{b.rid}: 없는 간선 {b.node}->{n}')
            self.proposals += 1
            who = C.blocker(self.graph, self.locks, n, b.rid)
            if who is not None:
                self.rejects_lock += 1
                self._note(b.rid, 'REJECT_LOCK', n, who)
                continue
            self.locks[n] = b.rid
            b.seg_to, b.seg_new, b.granted_by_proposal = n, True, True
            self.live.on_move(b.rid, b.node, n, self.views())
            self.grants += 1
            progress = True
            self._note(b.rid, 'GRANT', n, '')
        if progress:
            self.last_progress = self.t

    def _note(self, rid, ev, node, why):
        if self.keep_log:
            self.log.append(dict(t=round(self.t, 1), rid=rid, ev=ev,
                                 node=node, why=why))

    def run(self, controller) -> dict:
        """끝날 때까지 실행하고 결과를 돌려준다.

        끝: 모두 목적지(성공), 교착(deadlock_sec 동안 진행 없음), 제한 시간.

        Args:
            controller: 제어기.

        Returns:
            결과 dict.
        """
        while True:
            if self.all_at_goal():
                self.done_reason = 'success'
                break
            if self.t - self.last_progress >= self.deadlock_sec - 1e-9:
                self.done_reason = 'deadlock'
                break
            if self.t >= self.time_limit - 1e-9:
                self.done_reason = 'timeout'
                break
            self.step(controller)
        return self.result()

    def result(self) -> dict:
        """결과 요약."""
        ok = self.done_reason == 'success'
        return dict(
            success=ok and self.lock_violations == 0
            and self.unproposed_moves == 0
            and self.min_sep >= SAFE_DIST - 1e-6,
            reason=self.done_reason,
            makespan=round(self.t, 1),
            arrive={b.rid: (round(b.arrived_at, 1)
                            if b.arrived_at is not None else None)
                    for b in self.bots},
            at_goal=sum(b.seg_to is None and b.node == b.goal
                        for b in self.bots),
            min_sep=round(self.min_sep, 4),
            close_time=round(self.close_time, 1),
            lock_violations=self.lock_violations,
            unproposed_moves=self.unproposed_moves,
            proposals=self.proposals,
            rejects_lock=self.rejects_lock,
            grants=self.grants,
            paths={b.rid: list(b.path) for b in self.bots},
            idle_away={b.rid: round(b.idle_away, 1) for b in self.bots},
            # [수정 2026-12-11] 10차 검토 지표
            max_revisit=self.live.max_count,
            backtracks={b.rid: self.live.backtracks.get(b.rid, 0)
                        for b in self.bots},
        )


class GreedyController:
    """'최단 경로 + 락만' 기준선: 서 있으면 정적 최단 거리 다음 노드를 제안.

    막혀도 다른 길을 찾지 않고 같은 제안을 반복한다(교착 해소 없음).
    """

    def decide(self, ex: Executor, ready) -> dict:
        """서 있는 로봇마다 최단 거리 다음 노드(목적지면 제안 없음)."""
        out = {}
        for b in ready:
            if b.node == b.goal:
                continue
            gd = C.goal_dist(ex.graph, b.goal)
            nxt, _ = min(ex.graph.adj[b.node],
                         key=lambda e: (e[1] + gd.get(e[0], 1e9), e[0]))
            out[b.rid] = nxt
        return out


class CcbsController:
    """ccbs 기준선: 공동 계획의 Step 시각대로 다음 노드를 제안.

    시작할 때 세 요청을 CcbsPlanner.plan_joint 에 넘긴다.
    FleetCore._drive 처럼 출발 시각 0.05초 전부터 제안하고, 0.2초 넘게
    늦으면 남은 계획을 늦은 만큼 미룬다. 재계획·양보·물러서기는 하지 않는다.

    Args:
        plan_speed: 계획 속도(m/s). 기본은 주행 속도 x 0.9(FleetCore 기본).
        overhead: 계획 구간 지연(초).
        goal_hold: 도착 뒤 목적지 점유(초). 이동 명령의 마지막 단계는 INF.
    """

    # [수정 2026-12-11] 6차 검토: 공동 계획 실패 시 SIPP 대체(fallback)
    # 변형 추가. 기본은 대체 없음(이상적 공동 계획만)
    def __init__(self, plan_speed=C.SPEED * C.PLAN_SPEED_FACTOR,
                 overhead=C.OVERHEAD, goal_hold=float('inf'),
                 fallback: bool = False):
        from frybot_control.planners import ccbs as _ccbs
        from frybot_control.planners import sipp as _sipp
        self._sipp = _sipp.SippPlanner()
        self.fallback = fallback
        self.used_fallback = False
        from frybot_control.planners.base import PlanRequest
        from frybot_control.planners.base import ReservationTable
        self._planner = _ccbs.CcbsPlanner()
        self._req, self._table = PlanRequest, ReservationTable
        self.plan_speed, self.overhead, self.goal_hold = (
            plan_speed, overhead, goal_hold)
        self.plans = None
        self.idx: dict[str, int] = {}
        self.failed = False

    def _plan(self, ex: Executor) -> None:
        reqs = [self._req(b.rid, b.node, b.goal, ex.t, self.plan_speed,
                          goal_hold=self.goal_hold, overhead=self.overhead)
                for b in ex.bots]
        static = self._table(conflict=ex.graph.conflict)
        self.plans = self._planner.plan_joint(ex.graph, reqs, static)
        if self.plans is None:
            self.failed = True
            self.plans = {}
            if self.fallback:
                self._plan_sipp(ex, reqs)
        self.idx = {rid: 0 for rid in self.plans}

    def _plan_sipp(self, ex: Executor, reqs) -> None:
        """로봇 번호 순 우선순위 SIPP(관제의 '혼자 계획' 대체와 같은 취지).

        앞 로봇의 계획을 예약표에 넣고 다음 로봇을 계획한다. 계획이 없는
        로봇은 출발하지 않는다.
        """
        self.used_fallback = True
        table = self._table(conflict=ex.graph.conflict)
        for b in ex.bots:   # 아직 계획하지 않은 로봇의 출발 노드 점유
            table.add(b.node, ex.t, ex.t + 1.5, b.rid)
        for r in reqs:
            tb = self._table(conflict=ex.graph.conflict)
            for node, rows in table.res.items():
                tb.res[node] = [x for x in rows if x[2] != r.robot_id]
            p = self._sipp.plan(ex.graph, r, tb)
            if p is not None:
                self.plans[r.robot_id] = p
                table.add_plan(r.robot_id, p, last_hold=self.goal_hold)

    def decide(self, ex: Executor, ready) -> dict:
        """출발 시각이 된 로봇의 다음 노드(처음 부를 때 공동 계획)."""
        if self.plans is None:
            self._plan(ex)
        out = {}
        for b in ready:
            route = self.plans.get(b.rid)
            if not route:
                continue
            i = self.idx[b.rid]
            while i + 1 < len(route) and route[i].node != b.node:
                i += 1
            self.idx[b.rid] = i
            if i >= len(route) - 1:
                continue
            cur = route[i]
            if ex.t < cur.depart - 0.05:
                continue
            late = ex.t - cur.depart
            if late > 0.2:
                for s in route[i:]:
                    s.arrive += late if s is not cur else 0.0
                    s.depart += late
            out[b.rid] = route[i + 1].node
        return out

    def summary(self) -> dict:
        """계획 결과(노드, 도착, 출발 시각)."""
        return {rid: [(s.node, round(s.arrive, 2), round(s.depart, 2))
                      for s in p] for rid, p in (self.plans or {}).items()}


class PolicyController:
    """정책 제어기: 서 있는 로봇마다 관측 -> 행동(슬롯 또는 대기 1초).

    실행기가 로봇 번호 순으로 한 대씩 묻고 바로 허가하므로, 뒤 로봇의
    관측·마스크는 앞 로봇이 이번 틱에 잡은 락을 본다(학습 환경과 같음).

    Args:
        act: (관측, 마스크) -> 행동 번호 함수. 결정적 행동을 넘김.
    """

    def __init__(self, act):
        self.act = act
        self.wait_until: dict[str, float] = {}
        self.decisions = 0

    def decide(self, ex: Executor, ready) -> dict:
        """대기 중이 아닌 서 있는 로봇마다 정책 행동을 제안으로 바꿈."""
        views = ex.views()
        by_id = {v.rid: v for v in views}
        out = {}
        for b in ready:
            if ex.t < self.wait_until.get(b.rid, -1.0) - 1e-9:
                continue
            me = by_id[b.rid]
            # [수정 2026-12-11] 6차 검토: 관측 = 로컬 56 + 전역 169
            obs = F.full_obs(ex.graph, views, me, ex.t, ex.locks)
            mask = F.action_mask(ex.graph, views, me, ex.locks)
            a = int(self.act(obs, mask))
            self.decisions += 1
            if a == C.WAIT_ACTION or not mask[a]:
                self.wait_until[b.rid] = ex.t + C.WAIT_SEC
                continue
            out[b.rid] = F.slot_nodes(ex.graph, me)[a]
        return out
