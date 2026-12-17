# 알고리즘 없는 주행 RL: 메인 지도(MAIN) 중심 회차 계획 (확정)

작성 2026-12-12. 수치·규칙은 유경험자 12차 검토(`docs/rl_plan_review/rl_expert.md` '## 12차 검토')가 최종이다.

## 사용자 방향 (2026-12-12)
"메인 지도는 v06 이후다. 이 지도에서 통과하는 게 중요하다. 이전 지도 기록은 경험치 측면으로 모델에 적용하고, v06 이후 성공을 더 중요시한다."

## 사실
- v06·v06b·v07 roadmap.json 은 nodes·edges·stations·homes·docks·waiting 이 같고 store(테이블·조리팔 장식)만 다르다 → 하나의 주행 그래프 MAIN.
- 옛 지도(v05·v04·v03·v002·v001)와 생성 그래프는 경험치(학습 보조)와 퇴행 감시용.

## 순서
1. 4일차 보고서 v06b 표기 정정(12차 (5)).
2. MAIN_VAL·MAIN_TEST_A·MAIN_TEST_B(각 300건)와 select_rule_main.txt 를 결과 보기 전에 고정(SHA 기록).
3. 1단계: 후보 136개(d3_selected + v2 48 + d2b 48 + d3ft 39) 관문 → MAIN_VAL → 선택 1개 → MAIN_TEST_A 로 1회 판정.
4. 11차 ② 교착 진단(해석용, 확정안은 바꾸지 않음).
5. 2단계(1단계 결과와 무관하게 개선 목적으로 진행 가능): MAIN 70% 가중 이어 학습, 안 A/B × 시드 3, 각 600만 step → 같은 규칙으로 선택 → MAIN_TEST_B 로 1회 판정.

## 원칙
- rl/ 안에서만 수정. FleetCore·플래너·layout.py·backend 수정 금지. commit 하지 않음. 기록은 runs/rl_noalgo_v3/.
