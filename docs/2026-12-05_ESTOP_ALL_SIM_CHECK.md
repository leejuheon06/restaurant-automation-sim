# 전체 비상 정지·재개 시뮬 확인 절차 (작업 지시 31·32)

작성: 2026-12-05. 사용자가 경량 시뮬에서 직접 확인하는 절차입니다. 대상은 코드 리뷰(2026-12-05) R05-03·R05-04(작업 지시 31)와 R05-05·R05-06(작업 지시 32)의 수정입니다. 근거와 결정은 [CODE_REVIEW_CHECKLIST.md](CODE_REVIEW_CHECKLIST.md) "2026-12-05 리뷰" 절에 있습니다.

왜 직접 확인하는가: 비상 정지 해제는 실물이 다시 움직이기 시작하는 순간이라, 단위 시험 통과와 별개로 "버튼을 눌렀을 때 화면과 로봇이 기대대로인지"를 운영자 눈으로 한 번 봐 두려는 것입니다. 경량 시뮬은 자세를 직접 움직이므로 실제 정지 거리·팔 동작은 확인하지 못합니다(실기기 확인 필요).

> 상태(2026-12-05): 작업 지시 31(T-96)·32(T-97) 모두 끝났고 pytest 403 통과입니다. 아래 문구는 부장 보고서(`archive/sim_runs_2026-12-05/20261205_wo31_REPORT.md`, `20261205_wo32_REPORT.md` 1절)의 실제 문구입니다. 부장 시뮬은 모두 끝나 포트가 비어 있습니다(2026-12-05 12:55 확인).

## 0. 준비

다른 패널이 같은 PC 에서 시뮬을 돌리는 동안에는 웹 포트(8080)·손님 시뮬레이터 포트(8090)가 겹칩니다. `ss -ltnp | grep -E ':8080|:8090'` 가 비어 있을 때 실행합니다.

```bash
# 터미널 1: 빌드 후 실측 지도 매장 시뮬(v07, 로봇 3대, 조리 팔 대역 포함)
cd ~/frybot_ws && colcon build --symlink-install --packages-up-to frybot_bringup && source install/setup.bash
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 run_id:=20261205_44_user_estop_all_check
```

- `NN` 은 그날 순번입니다(`ls archive/sim_runs_2026-12-05 | tail` 로 마지막 번호 확인). 끝나면 `runs/<실행 이름>` 을 `archive/sim_runs_2026-12-05/` 로 옮깁니다.
- 화면: 관리자 http://localhost:8080/admin , 접수 http://localhost:8080/reception , 테이블 http://localhost:8080/table?id=1 , 손님 시뮬레이터 http://localhost:8090
- 터미널에서 `ros2` 명령을 쓰려면 `export ROS_DOMAIN_ID=74` 를 먼저 실행합니다.
- 관리자 명령은 화면 버튼 또는 아래 형식으로 보냅니다(응답 JSON 의 `message` 를 봅니다).

```bash
adm() { curl -s -X POST -H 'Content-Type: application/json' -d "{\"command\":\"$1\",\"target\":\"$2\",\"arg\":\"$3\"}" http://localhost:8080/api/admin/operations; echo; }
adm ESTOP ALL admin      # 전체 비상 정지
adm RESUME ALL           # 전체 재개
adm ESTOP pinky3         # 개별 정지
adm RESUME pinky3        # 개별 재개
adm RETRY_TASK M0003     # 보류 임무 재시도(임무 번호는 관리자 화면 알람·임무 목록)
```

- 로봇을 움직이게 하려면 손님 시뮬레이터(:8090)에서 손님을 넣거나 `ros2 run frybot_sim scenario --scenario demo`(터미널 2, 도메인 74)를 돌립니다. 임무 없이 확인할 때는 `adm MOVE_TO_VERTEX pinky1 B5` 를 씁니다.
- 끝낼 때: `./scripts/stop_all.sh`

## A. 작업 지시 31 — 전체 재개의 범위 (R05-03, R05-04)

| # | 하는 일 | 기대 결과 |
| --- | --- | --- |
| A1 | 세 대가 움직이는 중에 `adm ESTOP ALL admin` → 5초 뒤 `adm RESUME ALL` | 세 대 모두 서고, 재개 응답 "전체 재개: 로봇 3대", 하던 임무를 이어 감(기존 동작 유지). 머리줄이 "전체 비상 정지 중" → 원래대로 |
| A2 | `adm ESTOP pinky3`(개별) → `adm ESTOP ALL admin` → `adm RESUME ALL` | pinky1·2 만 재개, pinky3 은 정지 유지. 전체 정지 중 머리줄 '전체 재개' 옆에 "재개 뒤 유지: pinky3: 개별 정지". 응답 "전체 재개: 로봇 2대. 유지 1대(pinky3: 개별 정지)". 그 뒤 `adm RESUME pinky3` 로 풀림 |
| A3 | 전체 정지 중에 `adm RESUME pinky1` | 거절(`ok` false). 문구 "전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요." pinky1 은 그대로 서 있음 |
| A4 | 전체 정지 중에 보류 임무에 `adm RETRY_TASK <임무>` | 거절(같은 문구). 이력 탭 '실패' 필터에 `CMD_REJECT` 기록 |
| A5 | 전체 정지 중에 `adm ESTOP pinky2`(한 번 더) → `adm RESUME ALL` | pinky2 는 개별 정지로 남음, 나머지만 재개 |
| A6 | 다른 사유 보류 + 전체 정지: 아래 "보류 만들기"로 한 임무를 보류시킨 뒤 `ESTOP ALL` → `RESUME ALL` | 그 임무는 보류 유지(알람 그대로), 다시 출발하지 않음. `PAUSE` 로 만든 경우 응답은 "유지 1대(pinky2: 일시 중단)"이고 `adm RESUME pinky2` 로 임무까지 재개. 다른 사유 보류면 응답에 "보류 유지 1건(S0001 NO_PROGRESS)" 형식 |
| A7 | 전체 정지 중에 `adm CANCEL_TASK <임무>` → `adm RESUME ALL` | 취소된 임무는 재개되지 않고 그 로봇은 풀려서 홈으로 |

보류 만들기(A6): 시뮬에서 `NO_PROGRESS` 는 20초 무진행이 있어야 해 만들기 번거롭습니다. 가장 쉬운 방법은 임무 중인 로봇을 `adm PAUSE pinky2` 로 일시 중단하는 것(사유 `PAUSED`)이고, 이 경우 기대 결과는 "pinky2 는 정지 유지, 임무는 보류 유지"입니다. 다른 사유(`PLAN_FAIL` 등)의 확인은 부장의 단위 시험에 맡깁니다.

볼 곳: 관리자 화면 머리줄(전체 비상 정지/전체 재개 버튼과 그 옆 표시), 로봇 카드 상태, 알람·이력 탭의 `ESTOP`·`RESUME`·거절 기록, 응답 `message`.

## B. 작업 지시 32 — 조리 재개 (R05-05, R05-06, R05-07)

조리가 필요합니다. 접수(:8080/reception)로 손님을 넣고 착석 뒤 테이블 화면(:8080/table?id=<번호>)에서 주문하거나, 손님 시뮬레이터(:8090)에서 주문합니다. `ros2 run frybot_sim scenario --scenario demo` 를 돌리면 주문이 자동으로 들어옵니다. 조리 임무 번호(`C0001` 등)는 관리자 화면 조리 카드·알람이나 응답 문구에서 봅니다.

경량 시뮬의 조리 팔은 대역입니다. 튀김 공정처럼 키프레임이 없는 작업은 취소를 받지 않고 끝까지 간 뒤 성공을 돌려주므로, 정지 중에 그 공정이 "끝남"으로 표시되는 것이 정상입니다(실물 구동부는 그 자리에서 섬). 부장의 실행 43(가상 매장)에서 후라이드로 확인한 문구가 아래 예입니다.

| # | 하는 일 | 기대 결과 |
| --- | --- | --- |
| B1 | 조리 중(관리자 화면 조리 카드가 진행 중)에 `adm ESTOP ALL admin` | 응답 "전체 비상 정지: 로봇 3대, 조리 팔 작업 취소 1건". 조리 임무 보류(사유 `E_STOP`). 알람 "조리 임무 C0004 중단 (멈춘 공정 LOAD_BASKET 끝남, 다음 DROP_IN_FRYER) — 팔 자세·주걱·접시 확인 뒤 재시도(RETRY_TASK) 또는 취소 — 복구 대기"(공정 이름은 멈춘 시점에 따라 다름. 진행 중이던 공정이면 이름만) |
| B2 | 이어서 `adm RESUME ALL`(또는 화면 '전체 재개'. 확인 대화상자에 "조리는 자동으로 재개하지 않습니다" 문구) | 응답 "전체 재개: 로봇 3대. 조리 보류 유지 1건(확인 뒤 RETRY_TASK: C0004 LOAD_BASKET 끝남, 다음 DROP_IN_FRYER)". 로봇은 임무를 이어 가고, 조리는 다시 시작하지 않음(15초쯤 지켜봐도 조리 카드가 그대로) |
| B3 | `adm RETRY_TASK C0004` | 응답 "cook job resumed". 알람이 "→ 재개됨". 표시된 "다음" 공정부터 이어져 조리 완료 → 서빙. 끝난 공정을 다시 하지 않음 |
| B4 | B1·B2 를 다른 조리로 다시 한 뒤 `adm CANCEL_TASK <COOK 임무>` | 그 음식만 취소, 알람 "→ 취소됨". 조리 팔이 풀려 다음 주문 조리가 시작됨 |
| B5 | 조리 보류 중(B2 뒤)에 다른 테이블에서 같은 팔을 쓰는 음식을 하나 더 주문 | 새 조리는 보류된 조리가 잡은 팔을 기다림(B3 또는 B4 뒤에 시작) |
| B6 | 조리 중 `adm ESTOP ALL admin` 직후 곧바로 `adm RESUME ALL` → 바로 `adm RETRY_TASK <COOK 임무>` | 팔 정지 결과가 오기 전이면 "팔 정지 결과 대기 중: 조리 팔 작업의 정지 결과가 오면(최대 10초) 다시 시도하세요." 로 거절, 잠시 뒤 다시 보내면 받아짐. 대역 팔이 공정을 끝낼 때까지 걸리므로 시뮬에서도 볼 수 있음 |
| B7 | 전체 정지 중에 `adm RETRY_TASK <COOK 임무>` | "전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요." 로 거절 |
| B8 | 조리가 없을 때 `ESTOP ALL` → `RESUME ALL` | 응답 "전체 재개: 로봇 3대"(조리 문구 없음) |

기록에서 볼 것: `COOK_HOLD`(정지 때 멈춘 공정, 재개 때 "팔 자세·주걱·접시 확인 뒤 RETRY_TASK"), `COOK_STOP_RESULT`(정지 중 도착한 결과 OK/FAIL), `COOK_STOP_WAIT`(10초 넘게 결과 없음), `CMD_REJECT`(거절).

R05-06(공정이 끝나는 순간의 정지로 같은 공정이 두 번 나가는 문제)은 B3 에서 "끝남"으로 표시된 공정이 다시 나가지 않는 것으로 봅니다. 실행 뒤 기록에서 같은 조리 임무에 같은 팔 작업이 두 번 나갔는지 확인합니다.

```bash
# 실행 기록에서 조리·정지 관련 줄만 보기
grep -E 'ESTOP|RESUME|COOK_|ARM_|CMD_REJECT' runs/<실행 이름>/events.csv | less
```

양팔 볶음밥 젓기(`STIR_ASSIST`) 도중의 정지는 부장이 PC 통합(가짜 구동부 2개 + Master, 실행 41)으로 확인했습니다. 응답은 "전체 재개: 로봇 1대. 조리 보류 유지 1건(확인 뒤 RETRY_TASK: C0001 STIR_ASSIST)"이고 재개 뒤 15초 동안 팔 작업 재전송 0건, `RETRY_TASK` 뒤 조리 완료였습니다. 경량 시뮬에서 볶음밥이 이 공정을 타는지는 확인하지 못했습니다(확인 필요).

## 확인하지 못하는 것 (실기기 확인 필요)

- 실물 로봇의 정지·재출발 반응 시간, 실물 조리 팔의 정지 자세에서 `RETRY_TASK` 했을 때의 동작(주걱·접시 정리 포함).
- 관리자 화면 터치 조작(R05-17)과 자리 점유 카메라의 자동 이용 종료(R05-11)는 이번 범위 밖입니다. R05-11 은 실제 카메라와 실기기로 확인하면서 결정합니다(사용자, 2026-12-05).

## 결과 기록

| # | 결과(통과/실패) | 본 것 |
| --- | --- | --- |
| A1~A7 | | |
| B1~B8 | | |
