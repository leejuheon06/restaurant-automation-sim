# 실기기 3대 관제 + 로봇팔 인터페이스 연동 시험 기획 (2026-12-01)

> 갱신(2026-12-01 19:10): 사용자 결정으로 범위가 바뀌었습니다. 관제 → Master → 실물 조리 팔을 이번에 보고, 보조 팔도 실물(jetcobot3)입니다. 바뀐 내용은 10장에 있고, 2장·3장의 L4·L5·6장·9장 중 10장과 다른 부분은 10장이 우선입니다.

작성: 기획 패널. 실행·분석은 부장이 맡고, 실기기를 움직이는 단계는 사용자 신호 뒤에 시작합니다. 이 문서는 초안이며 6장의 "정할 것"이 정해지면 작업 지시서로 옮깁니다. 코드는 바꾸지 않았습니다.

사용자 요청(2026-12-01): 실기기로 로봇 3대 관제와, 로봇팔이 인터페이스로 연결돼 연동하는지 시험한다. 녹화는 하지 않는다(사용자 결정, 같은 날).

## 1. 왜 하는가 (초안, 사용자와 다듬음)

- 2차 연동테스트에서 미실시로 넘긴 4건(T-09 여러 대 회피, T-10 비상 정지, T-15 조리 팔 관제 연동, T-16 I/F 실행 확인)이 3차(12-04 예정, Jira OT-39) 대상입니다. 이번 시험은 그 앞에서 "연결이 되는가"를 먼저 가르는 것입니다.
- 12-01 에 팔 쪽 구조가 바뀌었고 모두 PC 확인까지만 했습니다: 서빙 팔 대역을 별도 노드로 분리(`serving_arm_sim`), 조리 팔 실물 구동부(`cook_arm_driver`) 신규, 임무를 놓은 로봇의 홈 복귀(T-69).
- 세 대 동시 주행은 11-28 T-61 의 7분 한 번뿐이고, v06b 에서 양보·회피 기록은 없습니다(백로그 P-9).
- 보는 것은 **인터페이스 연결과 순서**입니다. 팔 동작 모양(자리 표시 흔들기), 실제 음식 전달, 웍질 품질은 범위 밖입니다(양팔 조리 기획 4.5절의 우선순위와 같음).

## 2. 지금 상태 (2026-12-01 18:55 확인)

| 항목 | 상태 | 근거 |
| --- | --- | --- |
| 관제 PC 네트워크 | `AIE_509_5G` → 등록부 `~/.config/frybot/robots_509.yaml` | `iwgetid` |
| 응답하는 주소 | pinky1 .21, pinky2 .29, pinky3 .28, jetcobot1 .37, jetcobot2 .16 모두 ping 응답 | ping 1회. 그 주소가 그 장치인지는 SSH 로 확인하지 않음(주소 자동 할당, 확인 필요) |
| jetcobot3 | 509 등록부에 주소·역할 없음(`enabled: false`) | 등록부 |
| 서빙 팔 | jetcobot1, 등록부 `mount: [pinky1]` → pinky1 은 `serving_arm:=real`, 관제 `serving_robots` = pinky1 | 등록부, `real.launch.py` |
| 로봇 배포본 | 12-01 의 `frybot_mobile` 변경(`serving_arm_sim` 분리)이 로봇에 없음. 재배포 전에는 옛 코드(내부 대역) | 12-01 부장 보고(`archive/sim_runs_2026-12-01/20261201_serving_arm_structure_REPORT.md`) |
| 조리 팔 구동부 | `cook_arm_driver` 는 PC 가짜 백엔드로만 확인. 팔 Pi 에 `frybot_arm` 배포·빌드한 적 없고 pymycobot 백엔드는 실행한 적 없음 | `DUAL_ARM_STAGE2_DRIVER_REPORT.md` 6절 |
| 관제 → 조리 팔(실기기) | **지금 코드로는 경로가 없음.** `real.launch.py` 는 `master_controller` 를 띄우지 않고, 실측 지도의 관제는 COOK 을 거절(`store_ops`·`cooking` 기본 거짓) | README "실행 방식", 웍 팔 기획 1장 |
| 팔 구동부의 비상 정지 | 서빙·조리 구동부 모두 `/fms/heartbeat` 를 직접 보지 않음. 서빙 팔은 `mobile_controller` 가 목표를 취소해 멈추고, 조리 팔은 Master 의 취소로만 멈춤 | R16-26, 2단계 보고 |
| 배터리 | 미확인. 보고 값 25 % 미만이면 새 임무·이동을 받지 않음(30 % 에서 해제) | T-65~T-67 |

## 3. 확인할 연결

| 번호 | 연결 | 보내는 쪽 → 받는 쪽 | 실물 |
| --- | --- | --- | --- |
| L1 | `/fleet/robot_status`(10 Hz), `/fms/heartbeat`(5 Hz), `/fms/traffic_grant`(0.5초 재발행), `/{pinky}/navigate_route` | task_manager ↔ mobile_controller ×3 | pinky1·2·3 |
| L2 | `/pinky1/arm_job` → `/pinky1/serving_arm/arm_job`, `/fleet/arm_status` | task_manager → mobile_controller → serving_arm_driver | pinky1 + jetcobot1 |
| L3 | `/{pinky}/arm_job` → `/{pinky}/serving_arm/arm_job` | (직접 보낸 목표) → mobile_controller → serving_arm_sim(로봇 Pi 의 대역) | pinky2·3, 팔 없음 |
| L4 | `/frybot_arm/arm_job` → `/cook_arm_b/arm_job`, `/fleet/arm_status`(2 Hz) | cell_demo(관제 대신) → master_controller(PC) → cook_arm_driver | jetcobot2 |
| L5 | `/cook_arm_a/arm_job` | master_controller → cook_arm_driver `backend:=fake`(PC) | 없음(가짜, 6장 결정 2) |
| L6 | `/frybot/admin`, `/fms/submit_task`, `/fms/command`, `/fms/state`, `/frybot/state` | web_service ↔ central_control ↔ task_manager | 관제 PC |

L4 는 관제(task_manager)가 아니라 `cell_demo` 가 목표를 보냅니다. 관제에서 조리 팔까지 이어지는 실물 경로는 코드 수정이 필요해 이번 기본 범위에서 뺐습니다(6장 결정 1).

## 4. 단계

지도 `test_map_v06b`, 홈 pinky1 H1·pinky2 H2·pinky3 H3, 모든 도크 후진. RViz 는 끕니다(`rviz:=false`, T-40). 실행 폴더는 `runs/20261201_NN_link3_<단계>`(오늘 `runs/` 에 날짜 순번 폴더가 없어 01 부터, 실행 직전 다시 확인).

### S0 준비 (로봇 정지 상태, 움직임 없음)

| No | 내용 | 통과 기준 |
| --- | --- | --- |
| S0-1 | `robot_remote --robots-file ~/.config/frybot/robots_509.yaml --all --check`, 팔 Pi 2대 SSH 접속 | 다섯 대 접속, 호스트가 등록부의 장치와 맞음 |
| S0-2 | 빌드 → `robot_remote --all --deploy`(로봇 3대). 로봇 프로그램이 꺼진 상태에서 | 배포 뒤 `--check` 통과 |
| S0-3 | jetcobot2 Pi 에 `frybot_interfaces`·`frybot_arm` 복사·빌드, `~/venv/jetcobot`·`/dev/ttyJETCOBOT` 확인 | `cook_arm.launch.py backend:=fake` 가 Pi 에서 뜸(모터 안 움직임) |
| S0-4 | jetcobot1 Pi 의 `frybot_mobile` 이 PC 와 같은 판인지(다르면 재배포) | md5 일치 또는 재배포 |
| S0-5 | 배터리(세 대 보고 값), 팔 전원, 팔 주변 물건·웍·접시 제거 | 세 대 모두 35 % 이상(아니면 충전 뒤 시작. 35 는 30 % 해제 기준에 출발 때 내려가는 약 3 %p 를 더한 기획 값) |
| S0-6 | PC: `python3 -m pytest src/frybot` | 12-01 보고의 200건 통과와 같음 |

### S1 세 대 기동과 L1·L6 (주행 없음)

`ros2 launch frybot_bringup real.launch.py map_id:=test_map_v06b robots_file:=~/.config/frybot/robots_509.yaml rviz:=false run_id:=<이름>`, 로봇은 각자 홈에 놓고 초기 자세 없이 띄웁니다.

| No | 내용 | 통과 기준 |
| --- | --- | --- |
| S1-1 | 자동 위치 추정 | 세 대 모두 `OK_*` 로 대기 상태. 결과 종류와 연결까지 걸린 시간 기록 |
| S1-2 | `ros2 topic list -t`, `ros2 action list -t`, `ros2 service list -t` 저장 | L1·L6 이름·타입이 README 표(I/F v0.3)와 같음, `/frybot/central`·`/frybot/tasks` 0건 |
| S1-3 | `ros2 topic hz` 3종 | `/fleet/robot_status` 로봇당 약 10 Hz, `/fms/heartbeat` 약 5 Hz |
| S1-4 | 기동 로그 | pinky1: 서빙 팔 `serving_arm:=real`, pinky2·3: `serving_arm_sim` 이 뜸. `wheel_radius ... (robot value)` 세 줄 |

### S2 팔 연결만 (AMR 정지)

| No | 내용 | 통과 기준 |
| --- | --- | --- |
| S2-1 | jetcobot1 구동부 기동(`robot_remote jetcobot1 --arm-command` 출력 명령) | 액션 서버 `/pinky1/serving_arm/arm_job` 이 PC 에서 보임 |
| S2-2 | L3: `/pinky2/arm_job`, `/pinky3/arm_job` 에 `LOAD` 목표 1건씩 직접 전송 | 결과 `OK`, 피드백 수신(대역이 로봇 Pi 에서 받음) |
| S2-3 | L2: `/pinky1/arm_job` 에 `REST` → `HOME` 1건씩 | 실물 팔이 접고 폄, 결과 `OK`, `/fleet/arm_status` 에 pinky1 팔 보고 |
| S2-4 | L2 실패 경로: jetcobot1 구동부를 끄고 `/pinky1/arm_job` `LOAD` 1건 | 약 2초 뒤 `ARM_OFFLINE` |

### S3 세 대 관제 주행 (L1)

세 대 이동 조합은 아직 모의로 확인하지 않았습니다. **실기기 전에 부장이 아래 후보를 모의(`mock_fleet`, 명령 간격 0~5초)와 경량 시뮬(`sim.launch.py map_id:=test_map_v06b store:=false`)로 돌려, 명령 거절·`PLAN_FAIL` 0건과 최소 중심 거리를 보고합니다.** 보고 결과로 조합을 확정합니다(2차의 T-09 재기획과 같은 절차).

| No | 내용(후보) | 통과 기준 |
| --- | --- | --- |
| S3-1 | 한 대씩 차례로: pinky1 → A2, pinky2 → B2, pinky3 → A4 | 각각 도착, 홈에서 전진 출발 |
| S3-2 | 세 대 동시 이동(통로가 겹치는 조합 1개, 모의로 고름) | 모두 도착, `PLAN_FAIL`·`TASK_SUSPEND`·`ROUTE_FAIL` 0건. 관제 판단(`PLAN_WAIT`·`RETREAT`·`YIELD_WAIT`)은 나온 대로 기록 |
| S3-3 | 주행 중 pinky2 `ESTOP` → 5초 뒤 `RESUME` | 바로 정지, 다른 두 대는 계속 또는 계획상 대기, 재개 뒤 도착(2차 T-10) |
| S3-4 | `GO_HOME` 세 대(pinky3 → pinky2 → pinky1 차례) | 세 대 후진 도킹으로 홈 도착, 접촉 없음 |

- 통과 기준 공통: 눈으로 본 두 로봇 간격이 12 cm 안으로 들어오지 않음. 녹화가 없어 중심 거리 15.5 cm 는 보고 위치(`robot_status.csv`)로만 판정하고, 영상 판정은 "미실시"로 적습니다.
- `ROBOT_OFFLINE` 횟수·길이를 기록합니다(B-12, 통과 기준 아님).

### S4 조리 팔 연결 (L4·L5, AMR 정지)

관제 PC: `ros2 launch frybot_arm cook_cell.launch.py arm_driver:=none rviz:=false`(Master 만), PC 에서 `cook_arm.launch.py arm_id:=cook_arm_a backend:=fake`, jetcobot2 Pi 에서 `cook_arm.launch.py arm_id:=cook_arm_b`(실물). 팔 Pi 의 도메인·탐색 설정은 서빙 팔의 `--arm-command` 출력과 같은 방식으로 부장이 맞춥니다(조리 팔용 명령 출력 기능은 없음, 확인 필요).

| No | 내용 | 통과 기준 |
| --- | --- | --- |
| S4-1 | 구동부 기동 | 로그 `cook_arm_b (웍 팔) ready, backend pymycobot, gripper off, jobs: POUR, STIR_FRY, WOK_HOLD`, `/fleet/arm_status` 에 두 팔 `IDLE` |
| S4-2 | `cell_demo --jobs cook_arm_b:STIR_FRY:3 --record <폴더>` | 실물이 J1 ±10도 반복 뒤 0도, 결과 `OK`, 상태 `COOKING` → `IDLE` |
| S4-3 | `cell_demo --record <폴더>`(전체 순서) | `STIR_FRY` → `STIR_ASSIST` → `STIR_FRY` → `PLATE` → `PLACE_HANDOFF` 모두 `OK`. 순서표가 PC 가짜 실행(`20261201_07_cook_arm_driver_fake/interface_trace.md`)과 같은 순서. `STIR_ASSIST` 동안 실물 웍 팔 정지 |
| S4-4 | 취소: `cell_demo --jobs cook_arm_b:STIR_FRY:10 --cancel-after 2` | 실물이 그 자리에 서고 `CANCELED` |
| S4-5 | 끊김: jetcobot2 구동부를 끄고 `cell_demo --jobs cook_cell:STIR_ASSIST` | `ARM_OFFLINE`, 가짜 보조 팔에 하위 목표가 가지 않음 |

첫 실물 동작(S4-2)은 속도 40·자세 제한 15초가 재 본 적 없는 값이므로 사람이 전원 차단을 잡고 봅니다. `ARM_TIMEOUT` 이 나면 값을 고치지 않고 멈춘 뒤 보고합니다.

### S5 함께 (L1 + L2 + L4)

`real.launch.py` 와 Master·조리 팔 구동부를 같은 도메인에 함께 띄웁니다. 조리 팔의 `/fleet/arm_status` 가 실측 지도 관제에 들어가도 임무 판단에 영향이 없는지는 실행한 적이 없습니다(확인 필요, S5-1 에서 먼저 봄).

| No | 내용 | 통과 기준 |
| --- | --- | --- |
| S5-1 | 함께 기동, 60초 대기 | 관제 오류 로그·알람 0, `/fms/state` 에 로봇 3대 정상 |
| S5-2 | `cell_demo` 전체 순서를 돌리는 중에 SERVE 테이블 1(`/fms/submit_task`) 접수 | pinky1 배정, 출발 전 팔 접기(`ARM_FOLD`) → D1_STOP 후진 도킹 → `LOAD` → 테이블 → `UNLOAD` → `DONE` → H1 복귀 → 1초 뒤 펴기. 조리 팔 순서는 S4-3 과 같음 |
| S5-3 | S5-2 중 pinky2 → A2, pinky3 → B4 이동(조합은 S3 모의에서 함께 확인) | 모두 도착, 보류 0건 |
| S5-4 | SERVE 의 `LOAD` 중 pinky1 `ESTOP` → `RESUME` | 서빙 팔이 그 자리에 서고, 재개 뒤 다음 주행 전에 접음(2차 A-06). 임무 처리 결과는 나온 대로 기록 |

조리 완료와 서빙을 이벤트로 잇는 것(COOK `READY` → SERVE)은 이번에 하지 않습니다. S5-2 는 두 흐름을 **같은 시간에 따로** 돌려 서로 방해하지 않는지만 봅니다.

## 5. 중단 기준

| 상황 | 조치 |
| --- | --- |
| 두 로봇이 눈으로 12 cm 안, 벽·도크에 닿으려 함 | `ESTOP`, 그 단계 실패 |
| 팔이 예상과 다른 방향·속도로 움직임, 서로 닿으려 함 | 팔 전원 차단(구동부 Ctrl+C 보다 먼저) |
| 이동 중 서빙 팔이 rest 가 아님 | 중단 후 기록 |
| 자동 위치 추정 실패(`AMBIGUOUS`·`NO_MATCH`) | 그 로봇은 2D Pose Estimate 로 정하고 결과에 적음. 두 대 이상이면 중단 |
| 배터리 보고 값 25 % 미만 | 그 로봇은 빼고 진행할지 사용자 결정. 하한은 풀지 않음 |
| 상태 보고 끊김으로 주행이 멈춤 | 횟수·시간 기록, 같은 단계 1회만 재시도 |

시험 중에는 코드를 바꾸지 않습니다. 바꾸면 실행 폴더를 새로 만듭니다.

## 6. 정할 것 (사용자)

1. **관제 → 조리 팔을 이번에 볼지.** 기본안은 `cell_demo` 가 관제 대신 보내는 것(L4, 코드 수정 없음)입니다. 관제의 COOK 임무로 실물 웍 팔을 움직이려면 웍 팔 기획의 W2(실측 지도에서 COOK 수락, `real.launch.py` 가 Master 를 띄움, `fleet_core` 공정을 셀 작업으로)가 먼저 필요합니다. 기획 권장: 오늘은 기본안, W2 는 3차 전에 따로.
2. **보조 팔(`cook_arm_a`).** 기본안은 PC 가짜 구동부입니다. jetcobot3 를 쓰려면 주소·등록·팔 Pi 배포가 필요합니다.
3. **서빙 팔 위치.** jetcobot1 을 pinky1 에 올릴지, 2차처럼 바닥·테이블에 둘지. 바닥이면 H3 는 pinky3 의 홈이라 둘 수 없으므로 지도 밖 자리여야 합니다.
4. **팔 구동부 원격 기동.** 11-28 에는 jetcobot1 구동부를 원격으로 띄웠습니다. jetcobot2 첫 실물 동작도 원격으로 할지, 현장에서 직접 칠지.
5. **S3·S5 의 세 대 이동 조합.** 부장의 모의 보고 뒤 확정.

## 7. 기록

- 녹화 없음(사용자 결정). `cam_record.py`·`screen_record.py` 는 쓰지 않습니다.
- 남기는 것: `events.csv`·`robot_status.csv`·`analyze_run`, 인터페이스 조회 출력(S1-2·S1-3), `cell_demo --record` 순서표, 로봇·팔 Pi 로그 회수, 단계별 시각과 결과를 적은 `scenario_steps.csv`.
- 끝나면 결과를 이 문서 8장에 채우고, 버그는 2차에 이어 B-13 부터 번호를 붙입니다.

## 8. 결과표 (2026-12-01 실행 뒤)

4장의 단계는 계획대로 실행하지 않았습니다. 사용자 결정(10장)으로 범위가 매장 흐름 전체로 바뀌어, 실제로는 11장의 두 실행(pinky1 한 대, 세 대)을 했습니다. 아래는 4장 단계 중 그 두 실행으로 확인된 것만 적은 것입니다.

| 단계 | 항목 수 | 통과 | 실패 | 미실시 | 비고 |
| --- | --- | --- | --- | --- | --- |
| S0 | 6 | 4 | 0 | 2 | 접속·배포·팔 Pi 빌드·배터리는 확인. S0-3 의 Pi 가짜 기동과 S0-6 은 방식이 바뀜(가짜 기동 생략, pytest 는 204건 통과) |
| S1 | 4 | 2 | 0 | 2 | 위치 추정(S1-1)과 기동 로그(S1-4)는 11장. 이름·타입 대조(S1-2)와 주기 측정(S1-3)은 목록만 저장하고 판정하지 않음 |
| S2 | 4 | 0 | 0 | 4 | 따로 하지 않음. 서빙 팔 접기·펴기와 LOAD·UNLOAD 는 흐름 안에서 동작(11장), 팔 없는 로봇의 대역(L3)과 `ARM_OFFLINE` 실패 경로는 미확인 |
| S3 | 4 | 0 | 0 | 4 | 세 대 동시 이동·`ESTOP`·`GO_HOME` 모두 미실시. 이동 조합은 모의·경량 시뮬로만 확인(12장) |
| S4 | 5 | 0 | 0 | 5 | `cell_demo` 단계는 건너뜀. 실물 두 팔의 순서는 관제 COOK 으로 확인(11장), 실물 취소·끊김은 미확인 |
| S5 | 4 | 1 | 0 | 3 | S5-2 는 범위가 넓어져 통과(조리 완료 → 서빙을 이벤트로 이음). S5-1 의 60초 대기 판정, S5-3 동시 이동, S5-4 `ESTOP` 은 미실시 |

## 9. 이번에 확인하지 않는 것

- 관제의 COOK 임무 → 실물 조리 팔, 조리 완료 → 서빙 연결, 접수·주문(실측 지도 실기기에서는 거절)
- 실제 음식 전달, 웍·접시를 든 동작, 웍질 모양, 보조 팔 실물
- 손님 안내·동행 확인, 영상으로 재는 로봇 간 중심 거리
- 세 대 15분 이상 연속 주행(T-61 에서 남은 것)

## 10. 사용자 결정과 바뀐 범위 (2026-12-01 19:10)

| 6장 항목 | 결정 |
| --- | --- |
| 1 관제 → 조리 팔 | 이번에 봄. `real.launch.py` 가 Master Controller 를 띄우고 관제의 COOK 임무가 Master 를 거쳐 실물 팔로 가게 함(코드 수정, 부장 작업 지시 20) |
| 2 보조 팔 | 실물. jetcobot3 = 오른팔로 jetcobot2(왼팔, 웍)를 서포트. 관제 이름은 jetcobot2 `cook_arm_b`, jetcobot3 `cook_arm_a`(기획 해석, 양팔 조리 기획 2장과 같음) |
| 3 서빙 팔 위치 | jetcobot1 은 바닥(지도 밖). 등록부 `mount: [pinky1]` 는 그대로 |
| 4 팔 구동부 기동 | 사용자가 현장에서 직접. 원격 기동하지 않음 |
| 5 이동 조합 | 부장 모의 보고 뒤 확정(변동 없음) |

추가 결정:

- Pinky 3대와 JetCobot 3대 모두 재배포한 뒤 시험합니다.
- 시험이 끝나면 코드 리뷰와 정리(필요 없는 코드, 안 쓰는 기능, 불필요한 구조의 수정·삭제)를 합니다. 시험 전에는 정리하지 않습니다.

2장에서 달라진 상태(19:07 기획이 SSH 로 확인):

| 항목 | 상태 |
| --- | --- |
| 주소와 장치 | pinky1 .21(`pinky_e9ca`), pinky2 .29(`pinky_b712`), pinky3 .28(`pinky_2a01`), jetcobot1 .37(`jetcobot_aa1f`), jetcobot2 .16(`jetcobot_aab4`), jetcobot3 .70(`jetcobot_aa85`). 여섯 대 모두 `AIE_509_5G`, 팔 자체 Wi-Fi 이름으로 장치 확인 |
| jetcobot3 등록 | 509 등록부에 주소 등록, 세 등록부 모두 `role: cooking` 으로 켬 |
| 팔 Pi 작업 공간 | jetcobot1 에만 `~/frybot_robot_ws/install` 있음. jetcobot2·3 은 없음(배포 필요) |

바뀌는 연결과 단계:

- L4·L5: `cell_demo` 대신 관제(`task_manager`)가 `/frybot_arm/arm_job` 으로 보냅니다. L5 의 `cook_arm_a` 는 가짜가 아니라 jetcobot3 실물입니다.
- 볶음밥 공정은 양팔 조리 기획 4.3절 권장안(웍질 → 젓기 → 웍질 → 담기 → 내놓기, 오른팔은 젓기·담기·내놓기 때만 묶음)을 스위치로 켭니다. 기본 공정은 그대로입니다.
- S4 는 `cell_demo` 로 팔 두 대의 실물 첫 동작과 취소·끊김을 먼저 보고, S5 에서 관제의 COOK 임무(`/fms/submit_task`)로 같은 순서가 나오는지 봅니다. S5 통과 기준에 `COOK_READY` 이벤트를 더합니다.
- 조리 완료 → 서빙을 이벤트로 잇는 것과 접수·주문 화면은 이번에도 범위 밖입니다(실기기에서 접수·주문을 켜는 것은 별도 결정).
- S2 의 서빙 팔은 바닥에 둔 상태로 봅니다. S5-2 의 `LOAD`·`UNLOAD` 는 pinky1 주행과 떨어진 자리에서 팔이 움직이는 것으로 확인합니다.

단계별 표(4장)는 고치지 않았습니다. 실제로 한 실행은 11장, 4장 단계와의 대응은 8장에 적었습니다(같은 날 사용자가 범위를 매장 흐름 전체로 넓혀 4장 단계를 그대로 하지 않음).

## 11. 실행 결과 (2026-12-01 20:06~20:38)

10장 뒤에 사용자가 범위를 한 번 더 넓혔습니다: 손님 안내 → 볶음밥 주문 → 서빙 → 식기 회수를 실기기에서 인터페이스 흐름대로 봄. 가짜 구동부·시뮬 사전 확인은 사용자 지시로 생략했고, 기동·화면 조작·기록·종료는 모두 부장이 원격으로 했습니다(팔 구동부도 원격 기동으로 변경, 10장 4번과 다름). 상세는 각 실행 폴더의 `REPORT.md`에 있습니다.

### 11.1 시험 전에 바꾼 것 (작업 지시 20·21)

| 항목 | 내용 |
| --- | --- |
| 실기기 매장 기능 | `real.launch.py store:=true`(기본 false): `central_control`·`web_service` 의 `store_ops`, `task_manager` 의 `cooking`·`cook_cell`, 관제 PC 의 `master_controller`(`cook_cell:=true`)를 함께 켬. `cooking:=true` 는 조리 경로만 |
| 손님 추적 없이 안내 | `guest_track_required:=false` 를 원격 로봇에 넘김(기본값은 그대로) |
| 볶음밥 공정 | `cook_cell` 이 켜지면 `STIR_FRY`(웍 팔) → `STIR_ASSIST`(셀) → `STIR_FRY` → `PLATE`(셀) → `PLACE_HANDOFF`(셀) → `COOK_READY`. 맨 앞 `ADD_INGREDIENTS` 는 뺌. 기본 공정은 그대로 |
| 조리 팔 자리 표시 동작 | 웍질: 왼팔 J1 +30 ↔ −30도 2번. 젓기: 오른팔 그리퍼 닫기 → J2 30 ↔ 0도 2번 → 열기. 담기: 오른팔 J3 60 ↔ 0도 2번, 왼팔 붓기 J1 −30도 1번. 내놓기: 오른팔 J1 +45도 |
| 서빙 팔 회수 동작 | `COLLECT_DISHES` J2 30 ↔ 0도 1번, `RETURN_DISHES` J3 60 ↔ 0도 1번(전에는 빈 자세라 `NO_POSE` 로 회수가 보류됐음) |
| 배포 | Pinky 3대, jetcobot1(`frybot_interfaces`·`frybot_mobile`), jetcobot2·3(작업 공간을 새로 만들어 `frybot_interfaces`·`frybot_arm`). `robot_remote` 가 팔 이름을 주면 역할별 패키지만 배포하고 조리 팔 기동 명령도 출력 |
| 등록부 | jetcobot3 를 509 등록부에 주소 등록, 세 등록부에 `role: cooking` 으로 켬. jetcobot2 = 왼팔(`cook_arm_b`), jetcobot3 = 오른팔(`cook_arm_a`) |

### 11.2 두 실행

구성 공통: `test_map_v06b`, 등록부 `~/.config/frybot/robots_509.yaml`, 도메인 73, `rviz:=false store:=true guest_track_required:=false`, 팔 3대(jetcobot1 서빙·바닥, jetcobot2 `cook_arm_b`, jetcobot3 `cook_arm_a`), 화면 조작은 `web_service` HTTP(`POST /api/visits` 2명, `/api/orders` 볶음밥 1개, `/api/end_use`).

| 항목 | 실행 1: pinky1 한 대 | 실행 2: 세 대 |
| --- | --- | --- |
| 실행 폴더 | `runs/20261201_01_real_store_flow_pinky1` | `runs/20261201_02_real_store_flow_3robots` |
| 위치 추정 | `OK_SAVED`, H1 에서 약 1 cm | 세 대 `OK_SAVED`, 홈에서 1.6 / 1.7 / 2.8 cm |
| 배터리(시작) | 98.5 % | 84.0 / 92.3 / 89.9 % |
| 관제 연결 | 기록 없음 | 108.2 s |
| 접수 → 착석 | 34.9 s (20:09:12 → 20:09:47) | 34.4 s (20:28:03 → 20:28:37) |
| 주문 → 조리 완료 | 59.0 s | 58.7 s |
| 조리 완료 → 전달 | 80.0 s | 77.0 s |
| 주문 → 전달 | 139.1 s | 135.6 s |
| 이용 종료 → 테이블 가용 | 57.7 s | 52.2 s |
| 홈 복귀 | 20:14:20 | 20:32:41 |
| 임무 | GUIDE·SERVE·COLLECT 모두 pinky1, COOK 완료 | 같음(pinky2·3 은 홈 대기만) |
| 보류·중단·계획 실패·`ESTOP` | 0 | 0 |
| 재배정·`PLAN_WAIT`·`RETREAT`·`YIELD_*` | 0 | 0 |
| 최소 로봇 간 중심 거리 | 해당 없음 | 22.7 cm(기준 15.5 cm 이상) |
| `scenario_steps.csv` | 14단계 통과 | 13단계 통과 |
| 녹화 | 화면만 `admin_200953.mp4`(324.4 s, 132.7 MB). 접수·안내 구간(20:09:12~20:09:47)은 녹화 시작 전이라 없음 | 화면 `admin_202701.mp4`(387.0 s, 160.3 MB), 천장 `camera_202705.mp4`(382.5 s, 479.9 MB, 1280×720 30 fps). 둘 다 접수 전에 시작 |

조리 하위 작업 순서는 두 실행 모두 기획과 같았습니다.

| # | 팔 | 작업 | 실행 1 | 실행 2 |
| --- | --- | --- | --- | --- |
| 1 | `cook_arm_b` | `STIR_FRY` | 11.1 s | 11.6 s |
| 2 | `cook_cell` | `STIR_ASSIST` | 14.3 s | 14.3 s |
| 3 | `cook_arm_b` | `STIR_FRY` | 11.8 s | 11.0 s |
| 4 | `cook_cell` | `PLATE` | 15.0 s | 15.0 s |
| 5 | `cook_cell` | `PLACE_HANDOFF` | 6.7 s | 6.7 s |

서빙 팔 작업 시간: `LOAD` 12.3 / 12.1 s, `UNLOAD` 12.3 / 12.2 s, `COLLECT_DISHES` 10.8 / 10.5 s, `RETURN_DISHES` 10.6 / 10.5 s.

### 11.3 관찰

- **세 대 상호작용 없음:** 실행 2 에서 임무 3개가 모두 pinky1 에 갔습니다(GUIDE 는 입구 B5 에 가장 가까운 H1 의 로봇, SERVE·COLLECT 는 서빙 팔이 등록된 로봇). 손님 한 팀으로는 세 대가 함께 움직이는 상황이 만들어지지 않았습니다.
- **Nav2 B4 구간 실패:** 두 실행 모두 B4 구간에서 한 번씩 실패하고 재시도로 통과했습니다(실행 1 은 위치 보정 2.7 cm 뒤). 관제 이벤트에는 남지 않습니다.
- **도킹:** H1·D1_STOP 모두 후진 도킹. 실행 1 은 오차 10 mm 이하, 실행 2 는 H1 첫 도킹 옆 오차 −21 mm(나머지 13 mm 이하). 로봇 보고 값이며 실제 정지 위치는 눈으로 확인하지 않았습니다.
- **상태 보고 끊김(`ROBOT_OFFLINE`):** 실행 1 은 1건(0.4 s), 실행 2 는 12건(기동 직후 0.1~0.7 s 3건, 흐름 중 0건, 흐름 뒤 9건·최장 3.3 s). 흐름 뒤의 것은 부장이 기록용 `ros2` 명령을 돌린 시각과 겹칩니다(원인은 추정, 확인 필요). 다음 시험에서는 실행 중 관제 PC 에서 `ros2` 명령을 돌리지 않습니다.
- **위치 추정:** 실행 2 의 pinky1 은 점수 1등 후보가 대칭 자리였고 저장 자세 후보와 0.2 mm 차이여서 저장 자세 규칙으로 H1 을 골랐습니다(천장 카메라 판정은 끔).
- **천장 카메라:** 매장 위 USB 카메라는 `/dev/video2`, `/dev/video0` 은 노트북 내장 웹캠이었습니다. 실행 1 의 판정 노드는 기준 화면이 없어(`NO_REFERENCE`) 쓰이지 않았습니다.
- **시계:** pinky1 시계가 관제 PC 보다 약 3.6 시간 느립니다. 로봇 로그와 관제 이력을 대조할 때 감안합니다.
- **팔 구동부 종료:** SIGINT 로 꺼지지 않아 SIGTERM 으로 껐습니다. 원인은 부장이 원격에서 `setsid nohup … &` 로 띄운 방식입니다(비대화형 셸의 백그라운드는 SIGINT 를 무시).
- **팔 마지막 상태:** 세 팔 모두 0도, 서보 토크 켜짐. 0도에서 풀면 쓰러질 수 있어 풀지 않았습니다.
- **기록:** `robot_status.csv` 는 이 판의 `central_control` 이 만들지 않아 없습니다. 실행 2 는 `/api/state` 를 0.2 s 마다 기록한 `logs/state_poll.jsonl` 로 거리를 계산했습니다.

## 12. 시험 뒤 코드 리뷰와 정리 (작업 지시 24)

리뷰 기록은 [코드 리뷰 체크리스트](CODE_REVIEW_CHECKLIST.md)의 "2026-12-01 실기기 매장 흐름 뒤 리뷰와 정리" 절, 상세는 `archive/sim_runs_2026-12-01/20261201_review_cleanup_REPORT.md`, 버그 기록은 `TROUBLESHOOTING.md` T-71~T-77 입니다.

| 구분 | 결과 |
| --- | --- |
| 결함 F1~F7 | 모두 수정(T-71~T-77): COOK 취소 때 조리 팔 취소, 조리 팔 구동부 종료 때 작업 스레드 정지, MOVE 취소 뒤 재출발 방지, `speed` 파라미터 중복 선언, 천장 카메라 기본 장치, `stop_all.sh` 범위, 조리 팔 작업 시간 제한 |
| 삭제 | 위험 낮은 28건 |
| 중복 정리 | 20건(보류 5건, 해당 없음 1건) |
| 틀린 주석 | 49건 정정 |
| 확인 | pytest 212 passed, `fleet_bench rush` 가 수정 전과 같음, 빌드 성공, 시뮬 회귀(`proto`·`test_map_v06b` demo 완료 10·중단 0), 가짜 구동부 통합(COOK 완료, 취소 → 두 팔 `CANCELED`, 한 팔 끔 → `ARM_OFFLINE` 보류) |

작업 지시 20 의 D(이동 조합 모의): pinky1 → A2, pinky2 → B2, pinky3 → A4 를 2초 간격으로 보내는 조합을 추천받았습니다(모의·경량 시뮬에서 거절·`PLAN_FAIL`·보류 0, 최소 중심 거리 20.7 cm). 실기기로는 하지 않았습니다.

## 13. 남은 것 (2026-12-01 밤 기준)

### 13.1 고치지 않은 결함

| 구분 | 내용 |
| --- | --- |
| 실제로 나타남 | R16-05: 취소된 COOK 이 받는 곳 칸(`slots`)을 돌려주지 않아 다음 COOK 이 대기(PC 통합 실행에서 나타남) |
| [안전] | 조리 팔 구동부와 Master 가 `/fms/heartbeat`·비상 정지 목록을 직접 보지 않음(Master 가 죽거나 끊기면 팔은 작업이 끝나거나 15초 제한까지 움직임, 서빙 팔 R16-26 과 같은 구조) |
| [안전] | `cook_arm_driver` 에 거의 동시에 온 두 번째 목표가 거절되지 않고 대기 뒤 실행 |
| 낮음(12-01 리뷰) | Master 의 목표 수락 대기에 시간 제한 없음, 조리 팔 구동부가 쉬는 중 팔 응답이 끊겨도 `IDLE` 보고, `robot_remote --arm-command --mount` 에 꺼진 로봇을 주면 traceback, `bringup.launch.py` 가 바퀴 치수·`cmd_vel_timeout` 을 넘기지 않음, `guest_tracker` 의 `/guides` 가 127.0.0.1 에만 열림, `/api/events` 가 기간 조건에서 형제 실행 폴더를 모두 읽음, 손님 시뮬레이터 화면이 첫 지도 요청 실패 뒤 다시 받지 않음 |
| 이전 리뷰에서 그대로(12-01 리뷰어 확인) | R16-02, R16-40, R16-43, R16-44, R16-46, 로봇 번호 끝자리만 보는 마커 id, 요청 크기 상한 없음, 테이블 화면 기본 번호 1, `task_manager` 의 `except Exception` |
| 다시 확인하지 않음 | 11-20 리뷰의 나머지 R16 항목(도킹, 위치 추정, 드라이버 등). 그때 "사용자와 다시 논의"로 미룬 상태 그대로 |

### 13.2 보류한 중복 정리

| 내용 | 보류 이유 |
| --- | --- |
| 관제 노드 파라미터가 시뮬 두 곳과 실기기 런치에 세 벌 | 실기기 런치를 건드림 |
| `mobile_controller` 의 팔 전달 루프 두 벌 | 팔 취소 경로([안전])라 동등함을 보이기 어려움 |
| Master 가 실기기에서도 관절 키프레임을 실어 보냄 | 시뮬 대역이 그 값을 읽어, 빼려면 런치 변경 필요 |
| 배터리 낮음 판정이 읽을 때마다 상태를 갱신 | 시험이 배터리 값을 직접 바꿈 |
| 화면의 매장 그리기 함수 두 개 | 좌표계가 달라 합치지 않음(색 표만 합침) |

### 13.3 결정이 필요한 삭제 후보

| # | 후보 | 정할 것 |
| --- | --- | --- |
| Q1 | 양팔 셀의 IK·웍질·간섭 계산 약 1,400줄(실기기 구동부는 결과를 쓰지 않음) | 실물 자세를 IK·키프레임으로 보낼 계획이 있는지 |
| Q2 | 1단계 시뮬 도구 약 990줄과 메시 6.8 MB, 팀 동작 2 사본, 크랭크 웍질, 구동부의 반복 옵션 | Q1 과 함께 |
| Q3 | `cooking`·`store` 인자, `cooking`·`cook_cell` 스위치 | 조리 팔만 따로 시험하는 절차를 계속 쓸지 |
| Q4 | Humble·Fortress 분기 약 15~20줄 | Jazzy·Harmonic 고정인지 |
| Q5 | 옛 지도 `test_map_v002`, `test_map_v03` | 지워도 되는지 |
| Q6 | `scripts/agent_panel.py`, `claude_statusline_dump.py` | 저장소 밖으로 옮길지(Claude 설정이 경로를 부름) |
| Q7 | `scripts/gz_compare.sh`, `relocalize.py` | 지워도 되는지 |
| Q8 | I/F v0.2 → v0.3 이름 왕복 이력 주석 약 110줄 | 수정 표기 규칙의 예외로 지울지 |
| Q9 | 런치가 넘기지 않는 노드 파라미터 약 45개, `FleetCore` 생성자 인자 11개, `drivers:=pinky_pro` 등 | 밖에서 쓰는지, 상수로 바꿀지 |

이전부터 결정 대기: Open-RMF 비교 코드(약 790줄), 비교용 플래너 `cbs`·`cooperative_astar`, `hungarian*` 옛 이름, `drive:=cmd_vel`.

### 13.4 실기기 쪽 남은 일

- **재배포:** 작업 지시 24 의 변경이 Pinky 3대와 JetCobot 3대에 들어가지 않았습니다(모두 꺼져 있었음). 로봇에는 11장 시험에 쓴 판(결함 수정 전)이 있습니다.
- **수정한 결함의 실기기 확인:** 실물 팔의 취소·종료 정지(T-71·T-72), 조리 시간 초과(T-77, 단위 시험만), 새 `stop_all.sh` 로 실기기 런치 끄기(T-76), 천장 카메라의 새 기본 경로(T-75, 카메라가 뽑혀 있었음).
- **천장 카메라 기준 화면:** `test_map_v06b` 용이 없어 위치 판정이 쓰이지 않습니다.
- **이번 시험에서 보지 않은 것:** 세 대가 임무를 나눠 맡는 것, 통로 대기·양보, 비상 정지, 팔 끊김(`ARM_OFFLINE`) 실패 경로, 팔 없는 로봇의 대역(L3), 튀김·양념치킨(실물 자세 없음), 손님 추적, 손님 여러 팀.
- **현장에서만 알 수 있는 것(미확인):** 팔 동작이 눈으로 구분됐는지, jetcobot3 그리퍼가 닫히고 열렸는지, D1_STOP 후진 도킹의 실제 정지 위치와 접촉 여부, 세 팔의 서보 토크를 푼 시점.
- **원인을 보지 않은 관찰:** B4 구간 Nav2 실패(두 실행 모두 1회), pinky1 시계 3.6 시간 차이, `ros2` 명령과 겹친 상태 보고 끊김.

### 13.5 문서·리뷰·커밋

- **읽지 않은 코드:** `mobile_controller.py` 의 주행·도킹 본문(약 1,200줄), `fleet_core.py` 의 계획·양보 구간, `mock_fleet`·`offline_bench`·`replay_run`, 플래너·스케줄러, `auto_localize`·`scan_match`·`pinky_driver`. 참조 건수와 ruff 검사만 했습니다.
- **기획이 직접 대조한 것:** 두 실행의 `events.csv`(순서·시각·보류 0건)와 `REPORT.md`, 작업 지시 24 뒤의 pytest 212 passed, ruff F 5건. 그 밖의 검증(벤치 비교, 시뮬 회귀, 가짜 구동부 통합, 녹화 내용)은 부장 보고 값입니다.
- **커밋:** 12-01 의 변경은 모두 커밋 전입니다. 커밋 메시지 초안은 부장 보고서(`20261201_real_cook_link_REPORT.md`, `20261201_real_store_flow_REPORT.md`, `20261201_review_cleanup_REPORT.md`)에 있습니다.
