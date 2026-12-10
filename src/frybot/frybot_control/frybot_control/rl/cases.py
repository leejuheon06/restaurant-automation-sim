"""학습 전에 고정한 일반화 사례(2026-12-11, 6차 검토 ②).

v07, 로봇 3대, 겹치지 않는 출발·목적지를 씨앗 20261211 로 뽑아 S1/S2 와
같은 것을 뺀 앞 10개. 학습 시나리오 생성기(env.py)는 이 10개와 같은
(출발, 목적지) 조합을 뽑지 않는다. ccbs 공동 계획이 실패하는 사례도 빼지
않으며 RL 성공률의 분모에 넣는다.
"""
# [수정 2026-12-11] 신규: 일반화 사례 10개 고정(학습 전)
from frybot_control.rl import common as C

GEN_CASES = tuple(
    C.Scenario(name, C.MAIN_MAP, starts, goals)
    for name, starts, goals in (
        ('G0', ('H2', 'A5', 'A2'), ('B5', 'H3', 'C3')),
        ('G1', ('B2', 'H2', 'A4'), ('C2', 'A5', 'B3')),
        ('G2', ('C3', 'A5', 'H1'), ('A3', 'B5', 'A5')),
        ('G3', ('B5', 'B1', 'C3'), ('A5', 'B2', 'C2')),
        ('G4', ('B1', 'B5', 'B3'), ('H2', 'C3', 'B2')),
        ('G5', ('A3', 'B5', 'D1_IN'), ('H2', 'B3', 'C3')),
        ('G6', ('B3', 'H2', 'B1'), ('B4', 'A3', 'A5')),
        ('G7', ('C3', 'B2', 'A1'), ('B3', 'H1', 'D1_IN')),
        ('G8', ('B5', 'D1_IN', 'C3'), ('C2', 'D1_STOP', 'H3')),
        ('G9', ('B2', 'H1', 'D1_STOP'), ('A5', 'D1_STOP', 'B5')),
    ))


def key(starts, goals) -> frozenset:
    """로봇 순서와 상관없는 (출발, 목적지) 조합 키."""
    return frozenset(zip(starts, goals, strict=True))


HELD_OUT = frozenset(key(c.starts, c.goals) for c in GEN_CASES)
