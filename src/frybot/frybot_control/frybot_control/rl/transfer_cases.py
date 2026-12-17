"""4일차 전이 평가 사례(8차 검토 (4)-2, RL 실행 전에 고정).

v06b·v05 지도마다 로봇 3대 사례 10개. 생성 규칙은 D1 무작위 사례와 같음
(`d1_check.random_scenarios`: 출발끼리·목적지끼리 겹침 없음, 출발 ≠
목적지), 씨앗 20261213. v04 는 학습에 섞었으므로 전이에서 뺀다. 이
사례로는 재학습·미세조정·모델 재선택을 하지 않는다.
"""
# [수정 2026-12-11] 신규: 전이 사례 20개 고정(RL 실행 전)
from frybot_control.rl import common as C

TRANSFER_CASES = tuple(
    C.Scenario(name, map_id, starts, goals)
    for name, map_id, starts, goals in (
        ('T6_0', 'test_map_v06b', ('B5', 'C3', 'A5'), ('H3', 'H2', 'B5')),
        ('T6_1', 'test_map_v06b', ('H1', 'A4', 'A1'), ('C3', 'B2', 'B1')),
        ('T6_2', 'test_map_v06b', ('A4', 'A2', 'A1'), ('A2', 'A4', 'C3')),
        ('T6_3', 'test_map_v06b', ('B2', 'C3', 'H1'), ('H3', 'A2', 'A5')),
        ('T6_4', 'test_map_v06b', ('A3', 'A5', 'A1'), ('D1_STOP', 'A3', 'B1')),
        ('T6_5', 'test_map_v06b', ('A4', 'B3', 'A2'), ('A1', 'B2', 'H2')),
        ('T6_6', 'test_map_v06b', ('B2', 'A4', 'C2'), ('H3', 'A1', 'D1_IN')),
        ('T6_7', 'test_map_v06b', ('A2', 'D1_IN', 'A5'), ('C2', 'B4', 'H2')),
        ('T6_8', 'test_map_v06b', ('H2', 'A3', 'B1'), ('A3', 'D1_IN', 'H1')),
        ('T6_9', 'test_map_v06b', ('D1_STOP', 'A2', 'A5'),
         ('H1', 'D1_STOP', 'C2')),
        ('T5_0', 'test_map_v05', ('B2', 'B3', 'W3'), ('W3', 'C1', 'B5')),
        ('T5_1', 'test_map_v05', ('C2', 'W1', 'B5'), ('W2', 'C2', 'A3')),
        ('T5_2', 'test_map_v05', ('A2', 'B3', 'B1'), ('B3', 'W1', 'C2')),
        ('T5_3', 'test_map_v05', ('A3', 'A2', 'W2'), ('A2', 'A3', 'D1_STOP')),
        ('T5_4', 'test_map_v05', ('D1_STOP', 'W1', 'B1'), ('B3', 'C1', 'A2')),
        ('T5_5', 'test_map_v05', ('B2', 'W1', 'C2'), ('A3', 'A4', 'A2')),
        ('T5_6', 'test_map_v05', ('C1', 'W2', 'C2'), ('W1', 'D1_STOP', 'B4')),
        ('T5_7', 'test_map_v05', ('A3', 'B3', 'W3'), ('B1', 'A3', 'A2')),
        ('T5_8', 'test_map_v05', ('D1_STOP', 'B1', 'B4'), ('B1', 'C1', 'A3')),
        ('T5_9', 'test_map_v05', ('D1_IN', 'C1', 'A2'), ('W1', 'A2', 'B4')),
    ))
