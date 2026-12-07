# 웍 팔(jetcobot2) 실물 연동 기획 (2026-11-28 작성, 미실행)

> 갱신(2026-11-30): 2026-11-29 실행 예정이었으나 실행하지 않았습니다(`runs/`에 11-29 실행 폴더 없음). 2차 연동테스트의 조리 팔 관제 연동(Confluence T-15)도 미실시로 끝나, Sprint 5(11-30~12-04)에서 시험 범위를 정해 3차 연동테스트(12-04 예정)와 함께 진행합니다(11-30 주간발표 자료 기준). 아래 "정할 것" 7건은 그대로 미결정입니다.

사용자 요청(2026-11-28): 웍 조리가 들어가는 주문이 들어오면 실물 웍 팔(jetcobot2)이 움직이고, 조리가 끝나면 AMR이 음식을 받아 테이블로 가는 흐름을 실제 로봇들로 확인한다. 이 문서는 기획 초안이며, 아래 "정할 것"이 정해지면 작업 지시서로 옮깁니다. 코드는 아직 바꾸지 않았습니다.

## 1. 지금 상태 (코드 확인, 2026-11-28)

| 구간 | 지금 | 근거 |
| --- | --- | --- |
| 주문 접수(실측 지도) | 거절. 실측 지도에서는 테이블 표가 비어 있고, 주문은 착석 중(`IN_USE`)인 테이블에서만 받음 | `restaurant.py` `__init__`(실측 지도면 `tables = {}`), `place_order` |
| 조리 임무(실측 지도) | 거절. `_missing_stations`가 실측 지도의 COOK을 항상 "빠짐"으로 돌려줌 | `fleet_core.py` `_missing_stations` |
| 조리 노드 | `real.launch.py`는 `master_controller`·`arm_controller`를 띄우지 않음 | `real.launch.py`, `frybot_arm/cooking.py` |
| 조리 팔 구동 | `arm_controller`는 대역(관절 애니메이션, 시간만 지나면 성공). 실물 조리 팔 구동부 없음 | `frybot_arm/arm_controller.py` |
| 웍 조리 순서(볶음밥) | 팔 A `ADD_INGREDIENTS` 3초 → 팔 B `STIR_FRY`(300초 ÷ `cook_time_scale`) → `PLATE` 3초 → `PLACE_HANDOFF` 2초 → `WOK_PICKUP` 준비 | `fleet_core.py` `_recipe` |
| 조리 완료 → 서빙 | COOK `READY` 이벤트를 받으면 `central_control`이 SERVE를 접수. 주문 항목이 있어야 동작 | `restaurant.py` `on_task_event` |
| 서빙(실기기) | 됨. v06에서 D1_STOP 적재 → 테이블 → 홈 확인(2026-11-27, pinky2) | `runs/20261127_10_integ2_t64_serve` |
| 실물 팔 구동부 | `serving_arm_driver`가 JetCobot 280을 `ArmJob`으로 움직임(자세 목록은 `serving_arm.yaml`). 액션 이름은 `/{pinky}/serving_arm/arm_job`로 고정 | `serving_arm_driver.py` |
| jetcobot2 | 등록부에 `role: cooking`, `enabled: false`, 주소 없음. 2026-11-28 14:23 공유기 대역에서 기록된 MAC(`2c:cf:67:e5:aa:b5`)을 찾지 못함. 같은 계열 Pi가 192.168.0.22·192.168.0.33에 보임(확인 필요) | `~/.config/frybot/robots.yaml`, 대역 조회 |

[2차 연동테스트 시험 구성](2026-11-27_INTEGRATION_TEST_V02_PLAN.md) 4.3절은 조리 팔을 "팀의 모션 코드를 따로 실행"하는 것으로 두었고, 관제를 거친 실물 조리 연동은 확인하지 않은 것으로 적었습니다. 이번 작업이 그 빈 곳입니다.

## 2. 범위 제안

한 번에 주문 화면까지 가지 않고 세 단계로 나눕니다. 단계마다 경량 시뮬(가짜 팔 구동부)로 먼저 확인한 뒤 실물로 갑니다.

| 단계 | 내용 | 바뀌는 곳(예상) | 확인 |
| --- | --- | --- | --- |
| W1 웍 팔 구동부 | jetcobot2에서 `/cook_arm_b/arm_job`을 받아 실물 팔을 움직임. `serving_arm_driver`를 재사용(액션 이름을 인자로)하거나 얇은 조리 팔 구동부를 추가. 웍 자세 목록(`STIR_FRY`, `PLATE`, `PLACE_HANDOFF`, `ADD_SAUCE`)을 설정 파일로 | `frybot_mobile` 또는 `frybot_arm`, 설정 yaml, 팔 Pi 배포 | 팔 단독: `ArmJob` 목표를 직접 보내 동작·결과·취소 확인 |
| W2 실측 지도 조리 | 실측 지도에서도 웍 메뉴의 COOK을 받음(지도 `stations`에 조리 설정이 있을 때만). `real.launch.py`가 `master_controller`와 팔 A 대역을 띄움. 팔 B는 실물 | `fleet_core.py`, `real.launch.py`, `roadmap.json`(v06b) | `/fms/submit_task`로 COOK 직접 접수 → 팔 B 동작 → `COOK_READY` |
| W3 주문 → 서빙 | 실측 지도에서 테이블 표를 `stations.tables`로 채우고, 착석 상태를 만들어(관리자 명령 또는 접수) 테이블 화면에서 주문 → COOK → SERVE → 전달 | `restaurant.py`, 필요하면 `central_control` | 주문 1건: 팔 B 조리 → AMR이 D1_STOP에서 적재 → 테이블 → 홈 |

- 튀김 메뉴(팔 A)와 익힘 판정(AI)은 범위 밖입니다. 볶음밥은 팔 A의 `ADD_INGREDIENTS` 한 단계가 있어 팔 A 대역을 함께 띄웁니다(실물 없음을 기록에 적음).
- 인터페이스(`ArmJob`, `SubmitTask`)는 바꾸지 않는 것을 목표로 합니다. 바꿔야 하면 Confluence I/F v0.3과 대조하고 승인받습니다.
- `frybot_mobile`은 시뮬과 실기기가 같은 코드를 쓰므로 시뮬 전용 분기를 넣지 않습니다.

## 3. 정할 것 (사용자)

1. **jetcobot2 주소:** 켜서 공유기(AIE_509_5G)에 붙인 뒤 주소 확인. 192.168.0.22·192.168.0.33 중 하나인지.
2. **웍질 자세:** 팀의 웍질 모션 코드(담당 김예지슬, Jira OT-38·OT-46. 두 이슈는 Sprint 4에서 완료, 2차 시험은 Sprint 5의 OT-51, 2026-11-30 갱신)를 받아 자세 목록으로 옮길지, 우선 시험용 흔들기 동작으로 연동만 볼지. 실물 웍·도구가 있는 상태에서 할지.
3. **메뉴:** 볶음밥(`FRIED_RICE`) 한 가지로 할지. 양념치킨은 튀김 단계가 앞에 있어 팔 A 대역 시간이 깁니다.
4. **주문 입력:** 테이블 화면에서 주문(W3까지)할지, 임무 직접 접수(W2 + SERVE 직접)로 줄일지. W3은 착석 상태를 만드는 방법(손님 안내 임무를 실제로 돌릴지, 관리자 명령으로 착석 처리할지)도 정해야 합니다.
5. **음식 전달:** 웍 팔의 `PLACE_HANDOFF`와 AMR의 `LOAD`는 지금 실제로 음식을 옮기지 않는 동작입니다. 연동 순서만 보는 것으로 할지.
6. **조리 시간:** `cook_time_scale` 20이면 볶음 15초입니다. 실물 웍질 시간에 맞춰 바꿀지.
7. **팔 구동부 원격 기동:** 2026-11-28에 jetcobot1 구동부를 원격으로 띄웠습니다(사용자 지시). jetcobot2도 같은 방식으로 할지.

## 4. 예상 시간 (기획 추정, 설계 확인 전)

| 단계 | 시간 |
| --- | --- |
| W1 구동부 + 팔 단독 확인 | 1~1.5시간 |
| W2 실측 지도 조리 + 시뮬·실물 확인 | 1~1.5시간 |
| W3 주문 → 서빙 + 실물 1건 | 1~2시간 |
| 기록 | 30분 |

웍 자세를 실물에서 새로 잡아야 하면 그 시간이 더 듭니다(재 본 적 없음).

## 5. 완료 기준 (제안)

- 주문(또는 임무 접수) 1건에 대해 이벤트 기록이 `TASK_SUBMIT COOK` → `COOK_STEP`(cook_arm_b, 실물 동작) → `COOK_READY` → SERVE 배정 → D1_STOP `LOAD` → 테이블 `UNLOAD` → `DONE` 순서로 남고, 천장 카메라 녹화(`scripts/cam_record.py`)에 웍 팔 동작과 AMR 주행이 함께 찍힘.
- 팔 B 구동부가 없거나 실패하면 COOK이 보류·알람으로 끝나는 것(성공으로 넘어가지 않음)을 한 번 확인.
- 실물 음식 전달, 튀김, 익힘 판정은 "확인하지 않음"으로 적음.
