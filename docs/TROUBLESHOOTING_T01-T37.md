# FryBot 트러블슈팅 기록: T-01~T-37

[TROUBLESHOOTING.md](TROUBLESHOOTING.md)에서 2026-11-29에 나눈 파일입니다(2026-11-12~18). 내용은 나누기 전 그대로이고, 전체 표와 최근 항목은 TROUBLESHOOTING.md에 있습니다. 새 항목은 이 파일이 아니라 TROUBLESHOOTING.md 맨 아래에 추가합니다.

## T-01 Humble용 코드가 Jazzy에서 동작하지 않음

- **증상:** 저장소가 ROS 2 Humble + Gazebo Fortress 기준이라 Jazzy에서 Gazebo·브리지·Nav2가 뜨지 않음.
- **원인:** Jazzy는 Gazebo Harmonic을 쓰며 이름이 바뀜(`ign gazebo` → `gz sim`, `ignition.msgs.*` → `gz.msgs.*`, `ignition-gazebo-*` → `gz-sim-*`). Nav2 Jazzy는 BehaviorTree.CPP v4와 `::` 형식 플러그인 이름을 요구.
- **수정:**
  - `frybot_bringup/launch/gazebo.launch.py`: `ROS_DISTRO`로 Humble/Jazzy를 구분해 실행 명령과 메시지 이름을 선택.
  - `frybot_sim/gz_world_gen.py`, `frybot_bringup/urdf_tools.py`: 기본을 `gz-sim-*` 이름으로, Humble일 때만 예전 이름으로 치환.
  - `config/nav2_amr.yaml`(현재 `frybot_mobile/config/nav2_store.yaml`): `nav2_navfn_planner::NavfnPlanner`.
  - `config/segment_bt.xml`: `<root BTCPP_format="4" ...>`.
  - `scripts/stop_all.sh`: `gz sim` 프로세스도 종료.
- **검증:** 7개 패키지 빌드 성공, Gazebo·RViz·웹 UI(8080, 8090) 기동.

## T-02 Nav2가 `map → base_footprint` TF를 찾지 못함

- **증상:** `Timed out waiting for transform from pinkyN/base_footprint to map ... two or more unconnected trees` 가 반복되고 Nav2가 활성화되지 않음.
- **원인:** AMR 노드는 Gazebo의 실제 로봇 자세(`/world/frybot_store/dynamic_pose/info`)에서 자기 이름을 찾아 `map → odom`을 냄. Harmonic 브리지는 이 토픽을 ROS로 넘길 때 **자세의 이름(child_frame_id)을 비워서** 보내므로 자기 자세를 찾지 못함.
- **수정:** 로봇 URDF에 `gz-sim-pose-publisher-system`을 추가해 로봇마다 `/model/<이름>/pose`로 자기 자세를 내보내고(헤더에 이름 포함), 이를 `/gz/model_poses`로 브리지. (`urdf_tools.py`, `gazebo.launch.py`)
- **검증:** 세 로봇 모두 실제 자세와 TF 자세 오차 0.2 cm 이내, TF 오류 0건.

## T-03 Gazebo 화면에 Pinky가 1대만 보임

- **증상:** 시뮬레이션에는 3대가 있고 움직이는데, Gazebo 창에는 1대만 그려짐. 어느 로봇이 빠지는지는 실행마다 다름.
- **원인:** 이 PC는 Gazebo를 소프트웨어 렌더링으로 돌려 실시간의 약 37 % 속도. 이 상태에서 Gazebo가 뜬 **뒤에** `ros_gz_sim create`로 추가한 로봇을 GUI가 놓침. 로봇을 2초 간격으로 추가해도 재발.
- **수정:** Jazzy에서는 로봇 3대를 **월드 SDF 파일에 처음부터 포함**(`gz sdf -p`로 URDF → SDF 변환 후 삽입). Humble은 기존 방식 유지. (`gazebo.launch.py`의 `urdf_to_model`)
- **검증:** 사용자 화면에서 3대 모두 표시 확인.

## T-04 Nav2 기동이 일부 로봇에서 끝나지 않음

- **증상:** 가끔 한 로봇만 `Managed nodes are active`가 나오지 않고, 그 로봇은 임무를 받아도 움직이지 않음. 로그에 `failed to send response to /pinkyN/controller_server/change_state (timeout)`. 3~4회 기동에 1회꼴로 발생.
- **원인:** Gazebo와 Nav2 스택 여러 개가 함께 뜨는 초기 부하에서 lifecycle `change_state` 응답이 유실됨. lifecycle manager는 그 응답을 **무한히 기다리며 멈추고**, 자기 서비스(`is_active`, `manage_nodes`)에도 답하지 않음.
- **수정:**
  - Nav2 시작 시점을 6/13/20초 → 15/22/29초로 늦춤(발생 빈도만 줄임).
  - `frybot_sim/nav2_watchdog.py` 추가. 1차 구현은 manager의 `is_active`를 확인하고 `RESET`/`STARTUP`을 보내는 방식이었으나, manager가 멈춰 있어 **응답이 오지 않아 복구하지 못함**.
  - 2차 구현(현재): manager를 거치지 않고 각 Nav2 노드(`controller_server` → `planner_server` → `bt_navigator`)의 lifecycle 상태를 직접 읽어, 유예 시간(25초) 뒤에도 active가 아니면 `configure`/`activate`를 직접 보냄.
- **검증:** 멈춘 pinky2에 새 watchdog를 붙여 세 노드가 모두 active가 되고 이후 주행 18구간 성공. 다음 기동에서는 `pinky1: bt_navigator is not active after start-up, sending activate` → `pinky1: Nav2 active`로 자동 복구됨.

## T-05 경로가 엇갈리면 로봇이 멈춰 서고 대기 위치로 가지 않음

- **증상:** 한 로봇이 통로에서 계속 서 있고 나머지 두 대도 `held_by=pinky1`로 무한 대기. 약 10분간 `detected collision ahead` 4,926회, `Controller patience exceeded` 218회.
- **원인:** 경로가 엇갈려 재계획되면 로봇이 왔던 길로 되돌아가야 해서 폭 24 cm 통로에서 제자리 U턴을 함. 회전 중 로봇 모서리가 중심에서 약 8.4 cm까지 휩쓸어 벽이나 옆 노드(15.5 cm)의 로봇에 닿는 것으로 계산되어 RPP 컨트롤러가 충돌로 판단하고 정지. AMR 노드는 통행 락을 쥔 채 같은 구간을 무한 재시도.
- **수정:** (`frybot_sim/amr_node.py`)
  - 구간을 Nav2에 넘기기 전에 AMR 노드가 직접 다음 노드 쪽으로 회전.
  - Nav2가 같은 구간을 3번 실패하면 그 구간만 직접 주행(`driving it directly` 경고). 간격은 Task Manager의 노드 락이 보장.
  - 이후 후진 주행 도입(T-07 참고)으로 U턴 자체를 줄임. RPP는 `allow_reversing: true`, `use_rotate_to_heading: false`.
- **검증:** 손님 3팀 데모에서 모든 임무 완료, 3대 모두 충전·대기 위치 복귀. 점유 대기 128회 → 21회.
- **남은 점:** 직접 주행 구간은 라이다·costmap을 쓰지 않음. 실기에서는 RPP 충돌 판정 완화가 더 적절.

## T-06 양보한 로봇이 앞뒤로 왕복해 상대가 못 빠져나감

- **증상:** pinky2가 한 칸 물러났다가 pinky3보다 먼저 다시 들어오기를 20초 주기로 반복(같은 `RETREAT`가 17회 이상). pinky3은 계속 `held_by=pinky2`. 이후 pinky1도 같은 증상.
- **원인 두 가지:**
  1. 비켜 선 자리(N22_37)가 상대가 지나가야 할 노드(N22_24)와 13 cm 거리 — 안전거리 15.5 cm보다 가까워 **비켜도 여전히 길을 막음**. 후보에서 제외할 때 상대 경로 노드만 보고 그 주변 충돌 노드는 보지 않았음.
  2. 비켜 선 로봇이 **고정 시간(4~7초) 뒤 무조건 재출발**. 상대가 재계획을 마치기 전에 다시 들어와 자리를 되찾음.
- **수정:** (`frybot_control/fleet_core.py`)
  - `_retreat`: 상대 경로 노드뿐 아니라 그 노드와 안전거리 안에 있는 노드도 회피 대상에 포함.
  - `_yield_done` 추가: 양보한 로봇은 상대가 비워 준 노드 구역을 **지나갈 때까지**(또는 상대 임무 종료, 최대 30초) 재출발하지 않음. 그동안 재계획 요청도 보류.
- **검증:** 같은 조건(independent_astar, rush) Gazebo 재실행에서 양보 23회 → 4회, 각 양보 후 8.7~37초 대기한 뒤 재출발, 어떤 로봇도 33초 넘게 멈추지 않음.

## T-07 양보 후진이 너무 길거나 제자리에서 반 바퀴 돎

- **증상 A:** 양보할 때 비켜 서는 곳을 찾아 통로 4칸(약 50 cm)을 후진해 통로를 오래 막음.
- **원인 A:** 후보 정렬에서 "비켜 서는 곳·대기 위치"를 거리보다 무조건 우선.
- **수정 A:** 비켜 서는 곳은 "2칸 더 가까운 것"으로만 쳐서, 가까운 빈 노드가 있으면 그쪽을 선택. (`fleet_core.py`)
- **증상 B:** 노드에 4 cm 못 미쳐 멈춘 로봇이 양보 경로의 첫 지점(방금 가려던 노드)을 향해 180° 돌고 나서 전진으로 비킴.
- **원인 B:** 양보 모드는 모든 구간을 후진으로 처리해, 4 cm 앞의 점까지도 뒤를 돌려 후진하려 함.
- **수정 B:** 5 cm 미만 구간은 회전 없이 가까운 방향으로 이동. 양보는 첫 실제 구간이 로봇 뒤쪽이면 후진, 앞쪽이면 전진. (`amr_node.py`)
- **검증:** 재실행의 양보 4회 중 3회는 순수 후진(전진 0), 1회는 짧은 전진 보정 후 후진. 도달 4~8초.

## T-08 SciPy가 사용자 NumPy 2.x와 맞지 않음

- **증상:** `A NumPy version >=1.21.6 and <1.28.0 is required for this version of SciPy` 경고, `linear_sum_assignment` import 실패.
- **원인:** `~/.local`의 NumPy 2.5.4가 시스템 SciPy 1.11.4와 호환되지 않음.
- **조치:** 코드에 SciPy 실패 시 전수 탐색으로 대체하는 경로가 있어 로봇 3대에서는 결과·속도 영향 없음. 사용자 pip 패키지는 건드리지 않음.
- **후속(2026-11-13, T-12):** 3대 규모는 이제 SciPy 여부와 상관없이 전수 탐색을 쓰므로 이 문제는 결과에 영향을 주지 않음. 후보 배정이 2만 가지를 넘는 대규모(예: 7대)에서만 SciPy가 필요하고, 그때 SciPy가 깨져 있으면 전수 탐색으로 넘어가 배정 1회에 약 0.6초(7대·임무 10건 측정)가 걸림.
- **근본 해결(선택):** `pip uninstall numpy`로 사용자 NumPy를 지우거나 SciPy를 올림.

## T-09 `gz-sim-lamp-control-system` 로드 실패

- **증상:** Gazebo 로그에 `Failed to load system plugin [gz-sim-lamp-control-system]`.
- **원인:** Pinky의 램프 효과 플러그인(`pinky_gz_sim`)을 빌드하지 않음(`frybot_bringup`이 의존하지 않음).
- **조치:** 주행·센서와 무관해 그대로 둠. 필요하면 `colcon build --packages-select pinky_gz_sim`.
- **후속(2026-11-17):** 로봇 모델을 `frybot_description`으로 옮기면서 이 플러그인 참조를 xacro에서 지움. 메시지는 더 나오지 않고 Gazebo의 램프 효과는 없음.

## T-10 목적지 노드 위에서 임무를 받은 로봇이 영원히 대기

- **증상:** 알고리즘 비교 180회 중 12회가 임무 1~2건을 남긴 채 끝나지 않음. 로봇이 퇴식 임무의 목적지 노드 위에 서 있는데 팔 동작으로 넘어가지 않고, 그 노드를 지나야 하는 다른 로봇도 `held_by`로 대기.
- **원인:** 복귀 경로를 달리던 로봇이 서 있는 노드가 새 임무의 첫 목적지일 때, "이미 도착" 판정이 "활성 경로 없음" 조건 때문에 건너뛰어짐. 대신 노드 1개짜리 경로를 보내는데, 진행 보고는 현재 인덱스보다 큰 값만 인정해 도착이 처리되지 않음. 플래너·스케줄러와 무관한 Task Manager 공통 버그.
- **수정:** (`frybot_control/fleet_core.py`) `_run_phase`에서 목적지 위에 서 있으면 남은 경로를 취소하고 다음 단계로 진행. `_adopt`에서 출발지 = 목적지인 경로는 보내지 않고 즉시 도착 처리.
- **검증:** 180회 재실행에서 모두 완료(수정 전 168회). Gazebo에서는 아직 따로 확인하지 않음.

## T-11 재배정이 같은 임무를 두 로봇 사이에서 무한히 주고받음

- **증상:** `min_cost_eta_rh` + `sipp` 90회 시험 중 1회(bottleneck, 시드 15)가 끝나지 않음. 두 로봇이 제자리에서 2초마다 방향만 바꾸고, 경로 버전이 200을 넘게 증가.
- **원인:** `min_cost_eta_rh`의 롤링 호라이즌 재배정이 "아직 첫 지점에 닿지 않은 임무"를 2초마다 다시 평가함. 임무를 넘겨받은 로봇이 방향을 돌리면 두 로봇의 도착 예상 시각 비교가 다시 뒤집혀(5초 이상 이득) 되돌려 주기를 반복.
- **수정:** (`frybot_control/fleet_core.py`) 한 임무의 재배정을 최대 2회로 제한하고, 배정 후 6초 안에는 재배정 대상에서 제외. `Task.rebalanced` 추가.
- **검증:** 수정 후 20개 조합 180회, 확인 실험 360회 모두 완료. 재배정 횟수는 실행당 4.8회 → 0.8회로 줄었고 전달 평균은 121.2초 → 121.0초로 거의 같음. Gazebo에서는 따로 확인하지 않음.

## T-12 스케줄러 이름 `hungarian`이 실제 풀이 방식과 다름

- **증상:** 배정 스케줄러 `hungarian`, `hungarian_eta`, `hungarian_eta_rh`가 이름과 달리 헝가리안 방법으로 풀지 않음. 시험 환경에서는 SciPy를 불러오지 못해(T-08) 전수 탐색으로 돌았고, SciPy가 되는 환경에서는 Jonker-Volgenant 방식으로 돌아 동점 상황의 배정이 환경마다 달라질 수 있었음(27회 중 1회 차이).
- **원인:** 배정 문제(최소 비용 1:1 짝짓기)의 대표 해법 이름을 스케줄러 이름으로 붙였음. 실제 풀이는 SciPy `linear_sum_assignment`(Jonker-Volgenant 변형)를 먼저 시도하고, 실패하면 전수 탐색으로 넘어가는 구조였음. 어느 풀이가 쓰일지는 설계가 아니라 실행 환경이 정했음.
- **수정:**
  - 이름을 방법이 아니라 푸는 문제로 바꿈: `min_cost`, `min_cost_eta`, `min_cost_eta_rh` (`frybot_control/schedulers/__init__.py`, 런치 2개, `task_manager_node.py`, `rmf_task.py`, README, 문서 3종). `LEGACY_NAMES`로 옛 이름도 받으며, 원시 기록(CSV, Gazebo 로그)은 실행 당시 이름 그대로 둠.
  - 풀이 방식을 규모로 정함: 현재 로봇 3대에서는 가능한 배정이 많아야 720가지(임무 10건)라 전수 탐색이 0.5 ms 안에 정확한 최적해를 내고, 외부 라이브러리가 필요 없으며, 동점일 때도 늘 같은 배정을 고름. 그래서 3대 규모의 풀이로 전수 탐색을 선택함. 경우의 수는 로봇 수에 따라 계승으로 늘어 7대·임무 10건이면 60만 가지가 넘으므로, 로봇이 늘어나면 O(n³)에 푸는 헝가리안 계열 방법이 유효함. 후보가 2만 가지(`MAX_EXHAUSTIVE`)를 넘으면 SciPy로 전환하도록 함.
- **검증:** 오프라인 시험(시나리오 3종 × 3회, `sipp`)을 SciPy가 깨진 기본 환경과 SciPy가 되는 환경(`python3 -I`)에서 각각 돌려 두 환경 모두 전달 평균 122.8 / 121.2 / 121.0초, 9/9 완료로 기존 보고서와 같음. 옛 이름 3개가 새 이름으로 매핑되는 것 확인. 7대·임무 10건은 SciPy 경로로 약 0.13초(첫 import 포함). Gazebo에서는 다시 돌리지 않음(배정 결과가 바뀌지 않으므로 필요 없음).

## T-13 유선 랜이 끊기자 시뮬레이션 전체가 멈춤

- **증상:** (2026-11-12) Gazebo에서 노멀 시나리오를 돌리던 중 시작 85초쯤부터 로봇 3대가 통행 허가를 받고도 8분 넘게 움직이지 않음. 런치 로그에 `Exception sending a multicast message:Network is unreachable`가 약 5만 9천 번.
- **원인:** PC의 유선 랜(enp3s0) 링크가 14:58:39에 끊겼다가 15:06:35에 복구됨(시스템 로그 `Link is Down` / `Link is Up`). Gazebo 통신과 ROS 통신이 그 인터페이스 주소에 묶여 있어, 한 PC 안에서만 도는 시뮬레이션인데도 통신이 끊김. 코드 문제 아님.
- **조치:** 런치 인자 `net:=local`을 추가함(`GZ_IP=127.0.0.1`, `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`로 통신을 PC 내부에 고정). **검증하지 못해 기본값은 `net:=lan`(이전 동작)으로 둠.** `net:=local`로 한 번 띄웠을 때 Nav2가 3대 중 1대만 활성화됐는데 원인은 확인하지 않음.
- **추가(2026-11-18, T-29):** 원인을 확인함. LOCALHOST 탐색으로 Gazebo(프로세스 52개)를 띄우면 노드가 33개만 서로 보여 `map → base_footprint` TF가 이어지지 않음. 기본값을 시뮬 전용 도메인(`net:=sim`)으로 바꿈. Gazebo 통신은 계속 `GZ_IP=127.0.0.1`로 묶지만, ROS 통신은 다시 LAN 인터페이스를 쓰므로 랜이 끊겼을 때의 동작은 예전 `net:=lan`과 같을 것으로 봄(확인 필요).
- **대처:** 실행 중 랜이 끊기면 `scripts/stop_all.sh`로 전부 종료한 뒤 다시 실행.

## T-14 노멀 시나리오에서 안내 임무가 끝나지 않고 멈춤

- **증상:** (2026-11-13) 터미널에서 `gazebo.launch.py`를 띄우고 `scenario --scenario normal`을 돌리면 손님 5팀이 입장한 뒤 진행이 멈춤. 안내 임무 3건이 12분 넘게 끝나지 않고, 순서 뒤집기 102회, 계획 실패 50회, 한 로봇의 경로 번호가 150을 넘김. 손님 3팀인 `demo`에서는 나타나지 않았음.
- **원인:**
  1. 손님을 안내하던 로봇이 입구 근처(다른 로봇이 16 cm 옆 노드에 있음)에서 Nav2의 "전방 충돌" 판정으로 움직이지 못함.
  2. 다른 로봇들이 계획에 실패할 때마다 순서를 뒤집어 이 로봇을 다시 계획시켰고, Task Manager는 6초마다 **같은 경로를 새 번호로** 다시 보냄.
  3. AMR 노드의 "Nav2가 같은 구간을 3번 실패하면 직접 주행" 안전장치(T-05)는 실패 횟수를 (경로 번호, 구간)별로 세고 있어서, 경로가 다시 올 때마다 0으로 돌아가 끝내 작동하지 않음. 게다가 Nav2 목표가 실패 판정(8초) 전에 매번 취소돼 실패로 세어지지도 않음.
- **수정:**
  - `frybot_sim/amr_node.py`: 실패 횟수와 직접 주행 상태를 경로 번호가 아니라 **목표 노드 좌표** 기준으로 관리. 같은 노드를 향해 15초 동안 2 cm도 전진하지 못하면 직접 주행으로 전환(`no progress toward ... for 15 s under Nav2, driving it directly`).
  - `frybot_control/fleet_core.py` `_adopt`: 로봇이 구간을 주행 중이고 새 계획의 노드 순서가 지금 경로와 같으면, 경로를 다시 보내지 않고 도착·출발 시각만 갱신.
  - `frybot_sim/scenario_runner.py`: 기본 제한 시간을 900초 → 2400초로 늘림(화면을 켠 Gazebo에서 노멀이 20~25분 걸려 900초로는 정상 진행 중에도 "시간 초과"가 찍힘).
- **검증:** 오프라인 회귀 108회(스케줄러 3종 × 플래너 4종 × 시나리오 3종 × 3회) 모두 완료. 터미널 탭 2개(런치, 시나리오)로 노멀 시나리오 3회:

| 회차 | 결과 | 시간(s) | 임무 완료 | 착석 평균(s) | 전달 평균(s) | 양보 | 직접 주행 |
|---|---|---|---|---|---|---|---|
| 1 | 임무 18건·테이블 6개 모두 완료, 로봇 복귀 중 제한 1500초 도달 | 1500 | 18 | 217 | 577 | 20 | 52 |
| 2 | 시나리오 완료 | 1356 | 18 | 177 | 473 | 9 | 37 |
| 3 | 시나리오 완료 | 1227 | 18 | 218 | 378 | 6 | 31 |

- **남은 문제:** 멈추지는 않지만 매우 느림. 전달 평균이 378~577초로 오프라인 시험(약 95초)의 4~6배. 화면을 켠 Gazebo가 실제 시간의 약 58 % 속도로 도는 것과, 실행당 직접 주행 31~52회·양보 6~20회로 드러나는 Nav2 주행 단계의 정체가 원인으로 보임. 개선하지 않았음.

## T-15 테이블 앞 정차 위치에서 Nav2가 주행을 거부함

- **증상:** Confluence 맵을 반영한 뒤 Gazebo `rush` 1회에서 "직접 주행" 전환이 35회 발생(이전 배치는 12~20회). 대부분 테이블 앞 정차 위치와 3번 테이블 오른쪽 세로줄 (150,50)으로 가는 구간. 컨트롤러 로그에 `detected collision ahead`가 반복.
- **원인:** 정차 위치를 좌석 구역에서 8 cm에 두었는데, 길이 12 cm 로봇이 머리부터 들어가면 앞머리와 테이블 사이가 2 cm가 됨. Nav2 컨트롤러의 충돌 검사가 이 접근을 매번 막았고, AMR 노드가 3회 실패 뒤 코스트맵 없이 직접 몰았음. (150,50)도 3번 테이블 좌석 구역에서 9 cm라 같은 문제.
- **수정:** `layout.py`의 `STOP_GAP`을 8 → 11 cm, 오른쪽 세로줄 `GAP_R`을 150 → 153으로 변경.
- **검증:** 수정 전 헤드리스 `rush` 1회: 직접 주행 35회. 수정 후 화면 켠 `rush` 1회: 8회, 테이블 정차 위치에서는 1회. 남은 전환은 비켜 서는 곳 (114,6)과 대기 위치에서 발생하며 아직 고치지 않음. `frybot_mobile`로 옮긴 뒤 헤드리스 `rush` 1회: 20개 임무 완료, 478초, 직접 주행 3회(대기 위치 2회, 비켜 서는 곳 1회), 주문→전달 평균 164.1초(수정 전 헤드리스 191.5초).

## T-16 정지 자세가 벽과 나란하지 않음 → 아루코 마커 정밀 도킹 추가

- **증상:** 충전소·수령 지점·테이블 앞에 섰을 때 방향이 정해지지 않음. 위치도 목표에서 최대 1.5 cm 벗어남.
- **원인:** Nav2 구간 주행은 위치 1.5 cm만 확인하고 방향은 검사하지 않음(`yaw_goal_tolerance: 6.3`). RPP는 후진 허용(`allow_reversing`)과 도착 후 회전(`use_rotate_to_heading`)을 함께 쓸 수 없어 파라미터만으로는 해결되지 않음.
- **수정:**
  - `frybot_control/layout.py`: `docks()`에 도킹 지점 14곳 정의. 충전소 3·수령 2·퇴식구 1은 벽면 아루코 마커(DICT_4X4_50, 4 cm, 중심 높이 5 cm, ID 1·2·3·11·12·13), 테이블 정차 위치 8곳은 마커 없이 지도 좌표.
  - `frybot_sim/gz_world_gen.py`: 마커를 흰 판 + 검은 칸 상자로 월드에 배치(텍스처 파일을 쓰지 않아 좌우가 뒤집힐 일이 없음). `urdf_tools.py`: 시뮬레이션 카메라를 640×360, 10 Hz, 근접 한계 2 cm로 조정.
  - `frybot_mobile/aruco_dock_detector.py`(신규): 전방 카메라에서 목표 마커를 찾아 로봇이 서야 할 자세를 `detected_dock_pose`로 발행. 마커가 화면에서 사라져도 4초간 마지막 값을 유지.
  - `frybot_mobile/config/nav2_store.yaml`: `docking_server` 추가(`marker_dock`, `pose_dock`). 도크 근처 코스트맵 무시는 `controller.dock_collision_threshold: 0.33`(도착 전 마지막 8 cm).
  - `frybot_mobile/mobile_controller.py`: 경로의 마지막 노드가 도킹 지점이면 바로 앞 노드에서 도킹 방향으로 회전 → 도킹 서버 호출 → 방향 보정. 도킹 지점이 정면이 아니거나(옆에서 진입) 도킹이 실패하면 Nav2 구간 주행 후 방향만 보정.
- **구현 중 만난 문제와 해결:**
  - 도킹 서버는 목표를 도크 25 cm 뒤에 두고 `docking_threshold` 안에 들어와야 멈춤. 옆으로 몇 mm 벗어나면 그대로 지나쳐 벽으로 감 → 컨트롤러가 도크와 나란해진 시점(남은 거리 6 mm)에 접근을 끝냄.
  - 접근 거리가 5~16 cm로 짧아 기본 게인(`k_phi 3`, `k_delta 2`)으로는 좌우 오차가 2/3 남음 → `k_phi 8`, `k_delta 4`.
  - Nav2가 노드 1.5 cm 앞에서 멈춰 도킹 시작 시 좌우 오차가 됨 → 도킹 전에 2 cm/s로 노드까지 직진 보정.
  - 제자리 회전 중 마커 방향이 4.6° 틀림(영상과 오도메트리 시각 차 0.1초) → 영상 시각의 오도메트리 자세로 계산.
  - 인식 노드가 대기 중에도 CPU 60%를 써서 3대 실행 시 Nav2 기동과 도킹이 실패 → TF 수신과 시뮬레이터 시계 구독을 없애고 도킹 중에만 영상·오도메트리 구독(약 3%).
- **검증(Gazebo 헤드리스):** 1대로 6종 지점, 3대 동시로 6회 도킹. 모두 정지 오차 7 mm 이내, 방향 오차 1.2° 이내, 직접 주행 전환 0회. 마커 인식 위치 오차 ±3 mm. 옆에서 진입한 경우(수령 지점 사이 이동)도 2 mm, 1° 이내.
- **확인하지 않은 것:** 주문 시나리오 전체(`rush` 등) 실행, 화면을 켠 Gazebo에서의 마커 모습, 실제 카메라에서의 인식. 실기기에서는 카메라 보정값과 영상 토픽이 필요([REAL_ROBOT_GUIDE.md](REAL_ROBOT_GUIDE.md) 참고).

## T-17 마커 추가 후 Gazebo 화면과 RViz가 뜨지 않음

- **증상:** `gazebo.launch.py` 실행 시 Gazebo 창과 RViz가 나오지 않음. 로그에 `rviz2: Could not load the Qt platform plugin "xcb" in ".../site-packages/cv2/qt/plugins"` 후 `process has died`, 이어서 `gz-1: process has finished cleanly`.
- **원인:** T-16에서 `gz_world_gen.py`가 마커 무늬를 만들려고 `cv2`를 불러옴. pip로 설치된 OpenCV는 불러오는 순간 `QT_QPA_PLATFORM_PLUGIN_PATH`를 자기 Qt 플러그인 폴더로 바꾸는데, 이 모듈이 런치 프로세스 안에서 실행되므로 RViz와 Gazebo 화면이 그 환경 변수를 물려받아 Qt 초기화에 실패함. 헤드리스(`gui:=false rviz:=false`)로만 검증해 놓쳤음.
- **수정:** `gz_world_gen.py`의 `marker_bits()`가 OpenCV를 별도 자식 프로세스에서 실행해 무늬만 받아 옴. 런치 프로세스는 `cv2`를 불러오지 않음.
- **검증:** 런치 모듈을 불러온 뒤 `cv2`가 로드되지 않았고 `QT_QPA_PLATFORM_PLUGIN_PATH`가 설정되지 않음을 확인. 마커 6개 생성 확인. 화면을 켠 실행은 사용자 확인 대기.

## T-18 `frybot_sim`의 의존성 누락, README의 옛 Nav2 설정 경로

- **증상:** 패키지 구조 점검 중 발견. (1) `frybot_sim/customer_ui_node.py`가 `from frybot_web.httpd import serve`를 쓰는데 `frybot_sim/package.xml`에 `frybot_web`이 없음. `colcon build --packages-up-to frybot_sim`처럼 일부만 빌드하면 `customer_ui` 실행 시 `ModuleNotFoundError`. 지금까지는 `frybot_bringup`이 `frybot_web`을 함께 빌드해 드러나지 않음. (2) `src/frybot/README.md`의 "Gazebo + Nav2 구조"가 Nav2 설정 파일을 `frybot_bringup/config/nav2_amr.yaml`로 안내하는데, 이 파일은 2026-11-14 `frybot_mobile` 분리 때 옮겨져 없음.
- **원인:** (1) 손님 시뮬레이터가 웹 서비스의 HTTP 도우미를 재사용하면서 의존성 선언을 빠뜨림. (2) 패키지 분리 때 README 한 곳을 갱신하지 않음.
- **수정:** `frybot_sim/package.xml`에 `<exec_depend>frybot_web</exec_depend>` 추가. README 경로를 `frybot_mobile/config/nav2_store.yaml`(행동 트리는 `segment_bt.xml`)로 수정.

## T-19 실기기에서 노드를 벗어난 로봇이 그대로 멈춤

- **증상:** (2026-11-16, `test_map_v001`, 2대) 구간 중간에서 `NAV2_FAILED`가 난 뒤 재시도해도 0.6초 만에 다시 실패하고, 이동 명령은 "노드에서 6cm 이내" 조건으로 거절됨.
- **원인:** 제어기의 Nav2 실패 표시가 지워지지 않아 이후 모든 경로가 즉시 실패. 관제는 노드 밖 로봇의 출발을 허용하지 않았고, 보류된 임무가 있으면 새 명령도 받지 않음.
- **수정:** 실패 표시 초기화와 구간 재시도, 가장 가까운 빈 노드로의 자동 복귀(`REJOIN`), 주행 실패 자동 재계획(`ROUTE_RETRY`). 상세는 [CHANGES_2026-11-16.md](CHANGES_2026-11-16.md) 1장.
- **검증:** 관제 코어 모의 실행. 실기기 미확인.

## T-20 동선이 겹치면 양보 없이 크게 우회

- **증상:** 한 로봇이 다른 로봇을 피해 반대편 통로로 돌아감. 서 있는 로봇은 비켜 주지 않음.
- **원인:** 도착 시각만 최소화하는 계획, 일 없는 로봇을 고정 장애물로 취급, 실측 지도에서 후진 미사용.
- **수정:** 우회가 길 때 서 있는 로봇 비켜 주기 → 최단 경로에서 대기 → 옆 노드로 비켜 서기 순으로 양보. 실기기 `YIELD` 구간은 라이다로 뒤를 확인하며 후진. 상세는 [CHANGES_2026-11-16.md](CHANGES_2026-11-16.md) 2장.
- **검증:** 모의 실행에서 우회 2.14 m → 1.30 m 등. `fleet_bench` 회귀 72회 완료 수 동일. 실기기 미확인.

## T-21 로봇마다 접속해 따로 실행해야 함, 코드 리뷰 0순위 R0-1~7

- **수정:** `real.launch.py` 하나로 등록된 로봇(`frybot_bringup/config/robots.yaml`)을 SSH로 함께 기동. 생존 신호·비상 정지 채널(`FleetHeartbeat`), 허가 재발행, 겹치지 않는 경로 번호, 상태 보고의 오류 필드 등 R0-1~7 반영. 상세는 [CHANGES_2026-11-16.md](CHANGES_2026-11-16.md) 3~4장.
- **검증:** 경량 시뮬레이션에서 관제 강제 종료 시 로봇이 2초 안에 `WAIT_FMS`로 정지, 비상 정지 채널 동작, SSH 접속 3대 확인. 로봇 배포와 실기동은 미실행.

## T-22 양보 후진 중 경로가 취소되면 정지 명령이 나가지 않음 (R1-1)

- **증상:** (2026-11-17 코드 리뷰 1순위에서 발견, 실제 발생은 미확인) 실측 지도에서 양보 후진 중인 로봇의 경로가 취소되거나 새 경로로 바뀌면 로봇이 마지막 속도로 계속 후진할 수 있음.
- **원인:** `mobile_controller.py`의 `_stop()`이 `drive=nav2`일 때 Nav2 목표만 취소함. 양보 후진과 도킹 creep은 Nav2를 거치지 않고 `cmd_vel`을 직접 내는데, 멈출 때 0 속도를 보내지 않음. `pinky_bringup`의 `twist_callback`에는 명령 시간 초과가 없어 마지막 속도가 유지됨. 비상 정지와 `WAIT_FMS`는 0 속도를 따로 보내 해당 없음.
- **수정:** `_stop()`이 `drive != kinematic`이면 항상 0 속도를 한 번 발행.
- **검증:** `frybot_mobile` 빌드. 실기기 미확인(로봇 배포 전).

## T-23 실기기에서 양보처럼 움직였는데 로그에 양보가 없음

- **증상:** (2026-11-16 실기기, `archive/runs_2026-11-16_18/run_20261116_175751`, pinky1·pinky3, 이동 명령 28건) 동선이 겹치는 명령을 주면 한 대가 기다렸다 지나가는 것처럼 보였지만 로그에 `YIELD_WAIT`, `RETREAT`가 0건.
- **원인:**
  1. 양보 기능은 실행되지 않았음. 양보는 우회가 최단 거리의 1.4배를 넘고 0.4 m 이상 길 때만 시도하는데(`fleet_core._long_way`), 그날 명령 중 이 조건에 든 것이 없었음. 예: 646초에 C2에 서 있는 pinky3 때문에 pinky1(B4→A7)이 우회했는데 최단 1.03 m, 우회 1.27 m, 기준 1.43 m.
  2. 양보처럼 보인 것은 기본 교통 계층임. SIPP가 상대 예약을 피해 대기가 든 계획을 세우고, 실행 중에는 상대의 락에 막혀 서 있다가(`ZONE_REQUEST`) 3초 뒤 정체 재계획(`REPLAN`)을 거쳐 통과. 계획에 든 대기는 지표(`planned_wait`)만 올리고 이벤트를 남기지 않았음.
  3. 계획의 시간 모델이 실기기와 다름. 실제 구간 147개를 맞추면 구간 시간 = 2.27초 + 거리 ÷ 0.135 m/s. 계획은 거리 ÷ 0.072 m/s에 지연 0초. 실제 소요는 계획 ETA의 1.76배(중앙값). 그래서 시간 예약이 실행과 어긋나 겹칠 때마다 락 대기와 재계획으로 넘어감. 충돌 방지는 락이 하므로 안전 문제는 아님.
- **수정:**
  - `fleet_core.py`: 채택한 계획에 1초 넘는 대기가 있으면 `PLAN_WAIT`(어느 노드에서 몇 초, 누구 때문), 다른 로봇 때문에 우회하면서 양보하지 않으면 `YIELD_SKIP`(이유와 우회·최단·기준 거리)을 기록. 기록만 추가했고 계획과 양보 판단은 그대로.
  - `frybot_control/replay_run.py`(신규, `ros2 run frybot_control replay_run <실행 폴더>`): 실제 로그의 이동 명령을 같은 관제 코어와 모의 로봇으로 다시 실행해 비교. `--find-yield --map-id <지도>`는 양보가 일어나는 명령 조합을 찾음.
  - `analyze.py`: 요약에 양보 관련 건수 추가.
- **검증:**
  - 재현 결과(같은 명령 28건):

    | | 실제 | 기존 시뮬 모델(지연 0, 0.08 m/s) | 실측 모델(2.27초 + 거리 ÷ 0.135) |
    |---|---|---|---|
    | 소요 시간(실제 대비 중앙값) | 1.00 | 0.53 | 1.01 |
    | `ZONE_REQUEST` | 9 | 1 | 11 |
    | `REPLAN` | 10(4건은 Nav2 실패 재시도) | 1 | 7 |
    | 경로가 실제와 같은 명령 | - | 22/24 | 21/24 |

    기존 시뮬 모델은 로봇이 실제의 약 2배 속도로 끝나 겹침 자체가 거의 생기지 않음. 실측 모델에서는 실제와 같은 종류의 대기·재계획이 나옴.
  - `fleet_bench --scenario rush` 20개 조합이 수정 전후 동일(`plan_ms` 제외).
  - `test_map_v001`에서 양보가 일어나는 조합 확인(모의): 비켜 주기, 대기 양보. [REAL_ROBOT_GUIDE.md](REAL_ROBOT_GUIDE.md) "양보 시험" 참고.
- **확인하지 않은 것 / 남은 일:** 실기기에서 양보 세 종류가 실제로 실행되는지. 계획 시간 모델을 실측값으로 바꾸는 것과 양보 기준값 조정은 하지 않음(주행 순서가 달라지는 변경). 실측 지도에서 서 있는 로봇이 길을 막는 조합의 41%는 기준 미만이라 비켜 주지 않고 우회함. 실측 모델은 실행 1건으로 맞춘 값임.
- **추가(2026-11-18, 작업 지시서 2 W6, R5-4):** 계획 시간 모델에 구간 지연을 넣음.
  - **수정:**
    - `planners/base.py`의 `PlanRequest.overhead`(기본 0.0). 구간 시간 = 지연 + 거리 ÷ 속도.
    - `sipp.py`, `cooperative_astar.py`가 이 식을 씀. `independent_astar`는 시각을 계획하지 않아 그대로.
    - `fleet_core.py`의 `plan_overhead`를 배정 비용(최단 경로 구간 수 × 지연), 계획 요청, 구간 중간 출발 시각, 물러날 때의 시간에 반영.
    - `task_manager` 파라미터와 런치 인자 `plan_overhead`(sim·gazebo·real, 기본 0.0).
    - `fleet_bench --plan-overhead`, `replay_run --plan-overhead --plan-speed`.
  - **검증:** (모의만)
    - 지연 0.0에서 fleet_bench rush·bottleneck 평균과 replay_run 출력이 수정 전과 같음.
    - pytest 7건 통과(`frybot_control/test/test_plan_overhead.py`).
    - 실측 실행 모델에서 보정값(0.135 m/s, 2.27초)을 쓰면 계획 ETA 대비 실제 소요가 1.6배에서 1.00~1.10으로 내려가고, 점유 대기가 줄어듦.
    - 전체 소요는 거의 같고, 30초 정지는 계획 대기·양보 대기로 옮겨 가 줄지 않음.
    - 기존 실행 모델에 보정값을 쓰면 전체 소요가 10~35% 늘어, 경량 시뮬 기본값은 0.0으로 둠.
    - 수치는 `docs/IMPROVEMENT_PLAN_2026-11-18.md` 9.6, 원본은 `archive/mock_compare_2026-11/w6/`.
  - **확인하지 않은 것:** 보정한 계획으로 실기기 주행(실기기 확인 필요). 11-16 로그 재생에서는 REPLAN·ZONE_REQUEST가 실제보다 적게 나옴. 실제 로그가 보정 전 계획으로 달린 기록이라 이 비교로는 검증되지 않음.

## T-24 로봇 3대가 서로 길을 막거나 계획을 무효화해 임무가 끝나지 않음

- **증상:** (2026-11-17 모의, `test_map_v002`, 로봇 3대, 실측 시간 모델) 홈에서 무작위 목적지 3곳으로 동시에 이동시키면 900건 중 4건이 400초 안에 끝나지 않음.
  - 조합 `pinky1→B5, pinky2→B7, pinky3→W3`: pinky3이 1초마다 `PLAN_FAIL`만 반복.
  - 조합 `pinky1→B2, pinky2→A3, pinky3→A5`: pinky2와 pinky3이 1초마다 번갈아 `REPLAN`/`PLAN_FAIL`(한 건에서 재계획 258회), 둘 다 움직이지 않음.
- **원인:** 지도나 노드 좌표가 아니라 `fleet_core.py`의 양보·재계획 로직.
  1. `_make_way`는 이동 로봇의 최단 경로 위에 선 유휴 로봇만 비키게 하고, 비킬 자리를 그 경로 밖에서만 찾음. 유휴 로봇(`B5`)의 출구(`B6`, `W3`)가 모두 경로 위이고 그 너머(`B7`)에 다른 유휴 로봇이 서 있으면 후보가 없어 포기. 경로 밖의 유휴 로봇은 비키라는 요청을 받지 않음.
  2. `_resolve_stall`은 상대가 이미 나에게 양보해 물러나는 중인지 보지 않음. 상대가 노드를 비우기 0.6초 전에 나도 물러났고, 둘 다 "상대가 지나갈 때까지" 30초를 기다림(`_yield_done`).
  3. `_start_move`의 우선순위 뒤집기(`_table(optimistic=True)`)에 순위 규칙이나 재시도 간격이 없음. 마주 본 두 로봇이 1초마다 서로 뒤집어 상대 경로를 취소시킴. 한 구간을 출발하는 데 2.27초가 걸려 아무도 출발하지 못함.
- **수정:** (`fleet_core.py`)
  - `_clear_exit`(신규): 비킬 자리가 없는 유휴 로봇의 가장 가까운 출구를 찾고, 그 길을 막고 선 다른 유휴 로봇부터 비키게 함. `_make_way`에서 `_retreat`가 실패하면 호출.
  - `_resolve_stall`: 상대가 나에게 양보 중(`yield_to == r.id`)이고 아직 물러나는 경로가 남아 있으면 물러나지 않고 기다림.
  - `_start_move`: 우선순위를 뒤집으면 뒤집힌 로봇은 `FLIP_HOLD`(8초) 동안 되뒤집지 못함(`Robot.no_flip_until`).
- **검증:**
  - 3대 모의 무작위 이동(씨앗 7, 11, 23, 각 300건): 완료 896/900 → 900/900. 평균 소요 47.4초 → 47.5초. `REPLAN` 합계 1,747 → 923.
  - 위 두 조합 모두 완료(120초 이내).
  - 2대 양보 시험 `replay_run --find-yield --map-id test_map_v002 --limit 150`: 수정 전과 동일.
  - `fleet_bench --scenario rush`(20개 조합): 모두 완료, `min_sep` 0.16 유지. 순서가 달라져 16개 조합의 수치가 바뀜. 기본 조합(`min_cost_eta_rh` + `sipp`) 5회 평균은 rush `makespan` 378.4 → 374.3초, bottleneck 425.9 → 423.8초, `plan_fail`은 0.4 → 2.0, 0.6 → 4.8(되뒤집기가 막힌 로봇이 1초 뒤 다시 계획).
- **확인하지 않은 것 / 남은 일:** 실기기 3대 주행. 로봇 4대 이상에서 유휴 로봇이 세 겹 이상 막는 경우(연쇄는 한 단계만 처리). 마주 본 두 로봇이 서로 30초씩 기다리는 경우가 남아 최대 소요는 약 220초 그대로.

## T-25 실측 지도를 경량 시뮬로 띄우면 로봇이 계속 오프라인

- **증상:** (2026-11-17) `FRYBOT_MAP_ID=test_map_v001 ros2 launch frybot_bringup sim.launch.py`로 띄우면 로봇 노드는 "ready"를 찍지만 관제에는 3대 모두 `online: false`로 남고 이동 명령을 받지 못함.
- **원인:** `mobile_controller.py`의 `_publish`는 실측 지도에서 위치 추정값을 받기 전(`have_truth`가 거짓)에는 상태를 보내지 않음. 실기기가 AMCL 자세를 받기 전에 홈 좌표를 보고하지 않게 하려는 조건인데, 경량 시뮬(`drive=kinematic`)에는 위치 추정원이 없어 `have_truth`가 끝내 참이 되지 않음.
- **수정:** (`mobile_controller.py` `__init__`) `drive == 'kinematic'`이고 실측 지도이면 `have_truth`를 참으로 시작. 경량 시뮬은 자세를 직접 움직이므로 그 값이 참값임. 실기기(`drive=nav2`)와 Gazebo는 이 분기를 타지 않음.
- **검증:** 위 명령으로 실행 후 `/api/state`에서 3대 모두 `online: true`. `MOVE_TO_VERTEX` 2건(pinky1 `A2→B5`, pinky2 `W3→A4`)이 30초 안에 목적 노드 좌표에 도착.
- **확인하지 않은 것 / 남은 일:** 실기기(코드 경로는 그대로지만 다음 `--deploy` 때 이 파일이 배포됨). 실측 지도에서 `world` 노드가 `KeyError: 'FRY_PICKUP'`으로 종료하는 것은 그대로 둠(매장 도면 전용 노드). 실행 명령은 [COMMANDS.md](COMMANDS.md) 3장.

## T-26 실측 지도에서 길을 비켜 준 로봇이 원래 노드로 돌아가지 않음

- **증상:** (2026-11-17 경량 시뮬, `test_map_v002`) pinky2를 `B3`로 보낸 뒤 pinky1을 `B5`로 보내면 pinky2가 `C2`로 비켜 주고(`RETREAT ... idle_makes_way`) 그 자리에 계속 남음. 운영자가 세워 둔 위치가 바뀜.
- **원인:** 임무 중에 양보한 로봇은 `pending_goal`로 원래 목적지를 이어 가지만, 서 있다가 비켜 준 로봇(`_retreat`의 `stay=True`)은 비킨 자리가 최종 위치였음. 가상 매장 도면에서는 `tick`이 대기 위치(`park`)로 돌려보내는데, 실측 지도에는 대기 위치가 없어 그 처리가 빠져 있었음.
- **수정:** (`fleet_core.py`, 실측 지도에만 적용)
  - `_make_way` → `_retreat(..., back=True)`: 비켜 준 로봇에 "서 있던 노드로 복귀"를 `pending_goal`로 걸고, 상대가 지나가면(`_yield_done`) 돌아감. 상대의 목적지가 그 노드이거나 `SAFE_DIST` 안이면 걸지 않음.
  - 돌아가는 로봇은 다른 로봇을 비키게 하거나 우선순위를 뒤집지 않음(`_start_move`의 `quiet`). 처음에는 이 제한이 없어, 이동을 마친 로봇과 돌아가는 로봇이 서로 끝없이 자리를 바꿨음.
  - 돌아갈 길이 막혀 있으면 다시 시도하지 않고 노드 위에 남음(`YIELD_STAY no_way_back`). 구간을 달리는 중이면 허가받은 노드까지 가서 판단함.
  - `_yield_done`: 임무 중인 상대의 남은 길이 내 원래 노드를 지나면 아직 지나간 것으로 보지 않음. `YIELD_BACK_WAIT`(60초)을 넘으면 돌아가지 않고 남음(`YIELD_STAY timeout`).
  - `_move_to_vertex`: 비키는 중이거나 복귀를 기다리는 로봇도 새 이동 명령을 받고, 새 명령이 복귀를 대신함.
- **검증:** (모의, 로봇 3대, 실측 시간 모델 2.27초 + 거리 ÷ 0.135 m/s, 씨앗 7·11·23 각 300건)
  - 한 대만 이동(나머지는 무작위 노드에 서 있음): 비켜 준 로봇 중 원래 노드로 돌아온 비율 `test_map_v002` 204/240, `test_map_v001` 157/220. 나머지는 위 조건으로 남음.
  - 400초 안에 끝난 건수는 수정 전과 같음: v002 900/900(동시 이동), 900/900(한 대 이동), v001 888/900, 898/900. 수정 전에 끝나지 않던 조합만 그대로 끝나지 않음.
  - 평균 소요(복귀 포함): v002 한 대 이동 17.7 → 19.1초, 동시 이동 35.5 → 37.2초. v001 24.8 → 27.1초, 49.3 → 52.6초.
  - 경량 시뮬(`sim.launch.py map_id:=test_map_v002`)에서 위 증상 조합: pinky2가 `B1`으로 비켰다가 `B3`로 복귀.
  - `fleet_bench --scenario rush`(가상 매장, 20개 조합): 수정 전과 같음. `replay_run archive/runs_2026-11-16_18/run_20261116_175751`: 이전과 같음.
- **확인하지 않은 것 / 남은 일:** 실기기. 돌아가는 수 초 동안은 그 로봇에 새 이동 명령이 거절됨(기존의 "이동 중 명령 거절"과 같은 조건). `_clear_exit`로 비킨 로봇(다른 유휴 로봇의 출구를 열어 준 경우)은 돌아가지 않음. `test_map_v001`의 동시 이동 12건, 한 대 이동 2건이 400초 안에 끝나지 않는 것은 이번 수정과 무관하게 남아 있음. 시험표는 [REAL_ROBOT_GUIDE.md](REAL_ROBOT_GUIDE.md) "양보 시험".

## T-27 로봇이 연결됐는데 관리자 화면 지도에 나오지 않음

- **증상:** (2026-11-17, 사용자 보고) 로봇이 연결됐는데 관리자 화면의 지도에 나오지 않고, 브라우저에서 페이지를 새로 고치면 나옴.
- **원인(추정):** `admin.html`이 지도 목록(`/api/maps`의 `active`)을 페이지를 열 때 한 번만 받음. 지도에는 "선택한 지도 = 관제가 쓰는 지도"일 때만 로봇을 그리므로, 페이지를 열어 둔 채 관제를 다른 `map_id`로 다시 띄우면 화면이 기억한 `active`가 옛 값이라 로봇과 이동 명령 폼이 나오지 않음. 페이지를 열 때 웹 서비스가 아직 뜨지 않았으면 목록을 받지 못한 채로 남는 것도 같은 결과. 사용자의 화면에서 이 경로였는지는 확인하지 못함.
- **수정:** (`frybot_web/static/admin.html`)
  - 지도 도구 줄(경로·노드 버튼 옆)에 **새로고침** 버튼 추가: 지도 목록, 지도 그림, 로봇 상태를 다시 받음.
  - 0.5초 갱신(`tick`)에서 실행(`run_id`)이 바뀌었거나, 관제의 `map_id`가 화면의 `active`와 다르거나, 목록을 받지 못한 상태면 3초 간격으로 스스로 다시 받음(`checkCatalog`).
- **검증:** 헤드리스 Chrome으로 `/admin`을 열어 지도 목록 2개, "관제 사용 중", 로봇 3대가 이동 명령 폼에 나오는 것과 스크립트 오류가 없는 것을 확인. 버튼을 누르는 동작과 "페이지를 열어 둔 채 다른 지도로 다시 띄우기"는 브라우저에서 직접 해 보지 못함.
- **확인하지 않은 것 / 남은 일:** 실기기에서 같은 증상이 다시 나오는지. 다시 나오면 그때의 `/api/state`(`fms.robots[].online`, `fms.map_id`)와 `/api/maps`를 함께 확인.

## T-28 UR 대조에서 나온 누락 (UR-03, 15, 17~19, 21, 22)

- **증상:** (2026-11-17, `주제1 - UR 수정본 v2`와 대조)
  - 손님 동행 확인이 시뮬 전용 `/sim/world_state`의 손님 좌표를 직접 읽어, 실기기에서는 확인 없이 안내함. 실측 지도에서는 안내 구간을 후진하지 않음.
  - 사용 중지(`CLOSED`)한 테이블을 다시 열어도 DB(`dining_table`)에는 `CLOSED`로 남음. 화면에는 사용 중지 버튼이 없음.
  - 관리자 화면에 일시 중단, 이력의 기간·결과 필터, 임무 가용 여부가 없고, 알람의 발생 시각이 현재 시각으로 찍힘. 실기기는 홈 노드에 서 있기만 해도 "충전 중"으로 보고.
  - 로봇팔의 상태·오류가 관제로 올라오는 통로가 없음.
- **원인:** 시뮬 우선으로 만든 부분이 실기기 입력을 갖지 않았고, `restaurant.admin`의 `CLOSED → AVAILABLE` 분기에 `_save_table` 호출이 빠져 있었음.
- **수정:**
  - `frybot_interfaces`: `GuestTrack.msg`(`/frybot/guest_track`), `ArmStatus.msg`(`/fleet/arm_status`) 추가, `FleetCommand`에 `PAUSE`.
  - `frybot_mobile/mobile_controller.py`: 동행 확인을 `/frybot/guest_track` 기준으로 바꿈(`_guest_away`), 실측 지도의 안내 구간을 Nav2로 후진(구간마다 `controller_selector`로 제어기 선택), 서빙 팔 상태 발행, 실기기 충전 판정(`_real_charging`).
  - `frybot_mobile/config/nav2_store.yaml`, `segment_bt.xml`: 후진 전용 제어기 `FollowPathReverse` 추가(`controller_plugins` 이전 값 `["FollowPath"]`), 행동 트리에 `ControllerSelector` 추가. 실측 지도에서 `FollowPath`가 전진 전용으로 덮어써지기 때문.
  - `frybot_sim/ai_server.py`, `central_control_node.py`: 카메라 대역의 `guide` 프레임 → `GUEST_TRACK` → 토픽.
  - `frybot_arm/arm_controller.py`: 조리 팔 상태 발행.
  - `frybot_control`: `fleet_core`에 `PAUSE`, `on_arm_status`, 이상 시작 시각(`fault_since`), 가용 여부와 사유. `restaurant.py`에 저장 누락 수정.
  - `frybot_web`: `/api/events`에 `since`, `until`, `result`. 관리자 화면에 일시 중단·재개, 부착 팔·충전·가용 표시, 테이블 사용 중지·재개, 이력 기간·결과 필터.
- **검증:** (경량 시뮬, 가상 매장, `run_20261117_171315`)
  - `colcon build --packages-up-to frybot_bringup` 통과. `fleet_bench --scenario rush`는 수정 전과 같음(계획 시간 열 제외).
  - `scenario --scenario demo` 256초에 완료(접수 3, 전달 4, 회수 3). 안내 중 손님을 멈추게 하면 `/frybot/guest_track`의 거리가 0.30 m를 넘고 로봇이 `PAUSED_GUEST`로 섬.
  - 안내 중 `PAUSE` → 로봇 `PAUSED`, 임무 `SUSPENDED/PAUSED`, 4초간 이동 0 m. `RESUME` → 안내가 이어져 착석.
  - `SET_TABLE 1 CLOSED` → 다음 접수가 2번으로 배정, DB `CLOSED`. `AVAILABLE` → DB `AVAILABLE`. 이용 중인 테이블은 거절.
  - `/fleet/arm_status`에 오류를 실어 보내면 서빙 팔(`GRIPPER_ERROR`)과 조리 팔(`ERR_004`)이 상태에 나타나고 시작 시각이 기록됨.
  - Gazebo + Nav2(`gazebo.launch.py gui:=false robots:=1`, `scenario single`): 253초에 완료, Nav2 목표 68건 성공, 직접 주행 전환 0건. 안내 구간 1.17 m 전부 후진, 구간마다 `FollowPath` ↔ `FollowPathReverse`가 번갈아 선택됨. 수정 뒤 경량 시뮬 demo도 224초에 완료.
  - `/api/events`: `result=fail` 5건, 기간 지정 시 실행 18개에서 조회. 헤드리스 Chrome으로 관리자 화면 세 탭에 새 항목이 그려지고 스크립트 오류가 없는 것을 확인.
- **확인하지 않은 것 / 남은 일:**
  - 실기기 전부: 실측 지도의 Nav2 후진 안내(전진 전용 `FollowPath`와 함께 쓰는 구성은 시뮬로 재현하지 못함), 충전 판정 임계값.
  - 화면 없는 Gazebo에 로봇 3대를 띄운 실행은 부하 평균이 17~21까지 올라 Nav2가 활성화되지 못했음(`map → base_footprint` TF 대기 시간 초과). 로봇 1대로는 정상. 이번 수정 전에도 그랬는지는 확인하지 못함. 실측 지도에 테이블이 없어 안내 임무를 낼 수 없음.
  - 실기기용 손님 추적(카메라 영상 전송, 추적 모델)과 실제 팔 제어기는 없음. 토픽만 정의됨.
  - `RESUME` 직후 로봇이 아직 정지 목록을 보고 있어 첫 경로를 `E_STOP`으로 돌려주고 1.5초 뒤 다시 계획함(`ROUTE_RETRY` 1회). 비상 정지 해제 때도 같은 기존 동작이며 고치지 않음.

## T-29 사람 안전·정지 묶음 (A1, A2, A3, B3, B4, D4, D6, G2, G4)

`docs/CHANGES_AND_CODE_REVIEW.md`의 권장 순서 1번에서 9건을 고쳤습니다. 수정 전 계획과 수정 후 코드를 Codex(GPT-6.1-Sol)가 교차 검토했고, 지적 사항을 반영했습니다.

- **증상 / 원인:** (2026-11-17, 코드 리뷰에서 확인)
  - A1: `pinky_driver`가 `cmd_vel`을 받을 때만 모터에 값을 보냄. 다이나믹셀은 속도 모드라, 보내는 쪽(Nav2, `mobile_controller`, 네트워크)이 죽으면 마지막 속도로 계속 감.
  - A2: 시뮬 런치의 기본값이 실기기와 같은 도메인(73)이라, 켜져 있는 Pinky가 시뮬 관제의 경로를 받을 수 있음.
  - A3: 로봇의 보고가 끊겨도 관제가 통행 허가를 계속 냄. 끊김 판정이 실측 지도에서만 돌아 시뮬로는 볼 수 없었음.
  - B3, B4: `mobile_controller`의 기본값이 시뮬 값(`kinematic`, `gz`)이고, `real.launch.py`는 `map_id`를 빠뜨리면 가상 매장으로 뜸.
  - D4: `_tf_pose`가 TF의 시각을 보지 않아 AMCL이 죽어도 굳은 위치로 주행하고 보고함.
  - D6: 웹 서비스가 `Access-Control-Allow-Origin: *`를 내고 관리자 명령에 접근 통제가 없음.
  - G2: 가용 판정이 로봇이 보고한 오류를 보지 않아 `DRIVE_ERROR` 로봇에도 임무를 배정함.
  - G4: 실기기 런치가 손님 추적 값 없이도 안내 구간(후진)을 출발함.
- **수정:**
  - A1 `frybot_mobile/pinky_driver.py`: `cmd_vel_timeout`(0.5초) 넘게 명령이 없으면 30 Hz 주기에서 0 RPM을 보냄. 0 RPM 전송이 실패하면 다음 주기에 다시 보냄.
  - A2 `frybot_bringup/sim_net.py`(신규), `sim.launch.py`, `gazebo.launch.py`: `net` 기본값 `lan` → `sim`(시뮬 전용 도메인 `sim_domain`, 기본 74). 처음에는 `local`(LOCALHOST)을 기본으로 했으나 Gazebo에서 Nav2가 주행하지 못해 바꿈(T-13의 원인).
  - A3 `frybot_control/fleet_core.py`: 끊김 판정(2초)을 지도와 무관하게 함. 끊긴 로봇에는 허가·재계획·재배정을 하지 않고 락은 유지. 10초(`offline_hold`)를 넘기면 임무를 `SUSPENDED(OFFLINE)`로 두고 `RETRY_TASK`로 재개. `ROBOT_OFFLINE`, `ROBOT_ONLINE` 이벤트 추가.
  - B3 `mobile_controller.py`: 기본값 `drive=nav2`, `pose_source=tf`. `sim.launch.py`가 `pose_source: gz`를 명시.
  - B4 `real.launch.py`: `map_id`가 없거나 `proto`이거나 없는 지도면 런치를 멈춤. 도달할 수 없게 된 조리 팔·AI 대역 분기와 `sim_cooking` 인자 삭제.
  - D4 `mobile_controller.py`: 최신 TF가 `tf_stale_sec`(1.0초)보다 오래되면 주행을 세우고(`WAIT_LOC`) `SENSOR_ERROR`를 보고. 갱신이 돌아오면 이어서 감. `except`를 `TransformException`으로 좁힘.
  - D6 `frybot_web/httpd.py`, `web_service_node.py`, `static/admin.html`: CORS 헤더와 OPTIONS 응답 삭제. POST는 `application/json`만 받고 다른 출처의 요청을 거절. `/api/admin`은 관제 PC(localhost)는 그대로 받고, 다른 주소는 `admin_token`이 맞을 때만 받음. 실기기 런치는 토큰이 없으면 관제 PC에서만 받음(`admin_local_only`). 시뮬은 전과 같음.
  - G2 `fleet_core.py`: 로봇 오류나 서빙 팔 오류가 있으면 배정하지 않음(`_fault`). 관리자의 이동·홈 복귀는 `DRIVE_ERROR`만 허용(`_movable`). 화면의 불가 사유에 `ERROR` 추가.
  - G4 `frybot_mobile/launch/robot.launch.py`: `guest_track_required` 기본 `true`.
- **검증:** (2026-11-17~18, 실기기 없음)
  - 빌드: `colcon build --symlink-install --packages-select frybot_bringup frybot_mobile frybot_control frybot_web` 통과.
  - `fleet_bench --scenario rush`: 15개 조합 모두 수정 전과 같음(계획 시간 열 제외).
  - A1: 가짜 모터 드라이버로 6건 통과(20 Hz 주행 중 0 RPM 없음, 끊긴 뒤 0.50초에 0 RPM 1회, 전송 실패 3회 뒤 재시도 성공, 0 명령 실패 뒤 0.01초에 재시도, 5 Hz 명령은 유지).
  - A3, G2: `FleetCore`를 직접 구동해 22건 통과(`test_map_v001`, `v002`). 끊김 중 허가 0건·락 유지, 10초 뒤 보류, 재연결 뒤 자동 재개 없음, `RETRY_TASK`로 재개, 4초 끊김은 보류 없이 진행.
  - A3 실행 확인: 실측 지도 경량 시뮬에서 주행 중인 pinky1의 제어기를 강제 종료 → 2초 뒤 `ROBOT_OFFLINE`, 락(`B4`, `B4_B5`) 유지, 10초 뒤 `TASK_SUSPEND OFFLINE`(`run_20261117_235838`).
  - D4: 가짜 TF로 7건 통과(끊긴 뒤 1초 넘으면 `WAIT_LOC` + `SENSOR_ERROR`, 5초 묵은 시각의 TF는 거부, 복구되면 이어짐). 처음 구현은 감지가 2초로 늦어 판정을 고침.
  - D6: `Access-Control-Allow-Origin` 없음, OPTIONS 501, `text/plain` 415, 다른 출처·`null` 출처 403, 같은 출처 200. `real.launch.py admin_token:=...`에서 localhost 200, LAN 주소는 토큰 없음·틀림 403, 맞으면 200. 토큰 없이 띄우면 LAN 주소는 403. 접수·상태 조회는 LAN에서도 200. 헤드리스 Chrome으로 관리자 화면이 스크립트 오류 없이 그려지는 것 확인(토큰 입력 창은 눌러 보지 못함).
  - B4: `map_id` 없음, `proto`, 없는 지도 모두 런치가 오류로 멈추고 남는 프로세스 없음. `map_id:=test_map_v001 remote:=false`는 관제 3개 노드가 정상 기동.
  - 경량 시뮬 가상 매장 `scenario demo`: 252초에 완료, 임무 10건 완료·중단 0(`run_20261117_235326`). 실측 지도 시뮬: 이동 명령 3건 도착.
  - Gazebo + Nav2(`gazebo.launch.py gui:=false rviz:=false`, 로봇 3대, `scenario single`): `net:=local` 기본에서는 TF 시간 초과로 33개 구간이 모두 직접 주행으로 넘어가 540초 안에 끝나지 않음 → `net:=sim`으로 바꾼 뒤 194초에 완료, TF 시간 초과 0건(`run_20261118_001655`). 테이블 앞 두 구간에서 "Nav2 3회 실패 → 직접 주행"이 4번 있었음(가상 매장의 기존 대체 동작, 이번 수정 전에도 그랬는지는 확인하지 못함).
  - 도메인 분리: 시뮬이 도는 동안 도메인 73 터미널에서 시뮬 토픽 0개, 도메인 74에서 노드 65개.
- **확인하지 않은 것 / 남은 일:**
  - **실기기 전부.** A1(주행 중 제어기를 죽였을 때 0.5초 안에 서는지, 정상 주행에서 오탐이 없는지), D4(`tf_stale_sec` 1.0초가 Pinky의 AMCL 갱신 주기에서 오탐을 내지 않는지), A3(끊긴 사이 취소가 닿지 않은 로봇이 재연결 뒤 어떻게 움직이는지). 새 코드는 `robot_remote --all --deploy`로 로봇에 배포해야 적용됨.
  - D4에서 주행을 세울 때 Nav2 목표를 취소하고 복구 뒤 같은 구간을 다시 보냄. 취소한 목표의 늦은 응답이 새 목표와 섞일 수 있는 기존 구조(`_nav2_accepted`)는 그대로임.
  - D6: AI 결과 수신 포트(8100)는 그대로 열려 있음. 토큰은 평문 HTTP로 전달됨.
  - G2: 기기별 상태 흐름의 운용 제외(`OUT_OF_SERVICE`) 전이는 아직 없음.
  - 이 PC의 Python 환경에서 `tf_transformations`가 numpy 2와 맞지 않아 `pinky_driver`를 그대로는 불러올 수 없음(시험에서는 대역으로 대체). 로봇 쪽 환경은 확인하지 못함.

## T-30 SSH 비밀번호가 든 로봇 등록부가 패키지 안에 있음 (R7-2)

- **증상:** (2026-11-18, 작업 지시서 W1) `src/frybot/frybot_bringup/config/robots.yaml`에 SSH 비밀번호와 로봇 주소가 평문으로 있음. git에 아직 올라가지 않았지만 `.gitignore`에도 없어 `git add` 한 번으로 저장소에 들어갈 수 있었음. 빌드하면 `install/.../share`에도 링크로 설치됨. 또 등록부 파일이 없으면 `real.launch.py`·`robots.launch.py`는 아무 말 없이 관제만 띄우고, `robot_remote`는 traceback으로 끝남.
- **원인:** 등록부를 패키지 설정 파일로 두었고(`config/robots.yaml`), `~/.config/frybot/robots.yaml`을 먼저 읽는 기능은 있었지만 쓰지 않았음. `remote.registered()`가 `OSError`를 삼켜 빈 목록을 돌려주고, `robot_remote.main()`은 파일 존재를 확인하지 않음.
- **수정:**
  - 등록부를 `~/.config/frybot/robots.yaml`(폴더 700, 파일 600)로 옮김. 내용은 그대로. 패키지 사본과 `build/`·`install/`의 링크를 지움.
  - `frybot_bringup/config/robots.example.yaml` 추가(비밀번호 빈 값, 예시 주소, 복사 방법).
  - `.gitignore`에 `src/frybot/frybot_bringup/config/robots.yaml` 추가.
  - `robot_remote.py`: `registry_missing()` 추가. 등록부가 없으면 찾은 경로와 예시 파일 위치를 한 줄로 알리고 종료 코드 1.
  - `remote.py`: `registry_notice()` 추가. `real.launch.py`(`remote`가 켜져 있을 때), `robots.launch.py`가 등록부가 없으면 같은 안내를 로그로 남김. 동작은 전과 같이 관제만 기동.
  - 문서: `src/frybot/README.md`, `docs/REAL_ROBOT_GUIDE.md`, `docs/CODE_REVIEW_CHECKLIST.md`(R7-2 조치).
- **검증:** (2026-11-18)
  - `colcon build --symlink-install --packages-select frybot_bringup` 통과. 설치 폴더에는 `robots.example.yaml`만 있음.
  - `git status --short`에 `robots.yaml`이 나오지 않음. `git check-ignore -v`가 `.gitignore`의 새 줄로 무시한다고 답함.
  - `load_registry()`가 새 경로를 읽고, 옮기기 전과 같은 로봇 3대(pinky1~3)와 같은 설정 키를 돌려줌.
  - 없는 경로(`--robots-file /nonexistent/robots.yaml`)로 `robot_remote --all --check` → 안내 한 줄, 종료 코드 1. `registry_notice()`는 등록부가 없을 때 `LogInfo` 1개, 있을 때 0개.
  - `robot_remote --all --check`(새 경로): pinky1, pinky3 접속·점검 OK. pinky2는 `No route to host`(전원 꺼짐으로 보임).
- **확인하지 않은 것 / 남은 일:**
  - pinky2 접속, `real.launch.py`로 실제 기동(실기기 확인 필요). 런치 안내 로그는 함수 단위로만 확인했고 런치를 띄워 보지는 않음.
  - 점검에서 pinky3에 `frybot_description`이 없다고 나옴(MISSING). 이번 수정과 무관하며 `robot_remote --all --deploy`가 필요함.
  - 문서(`CHANGES_2026-11-16.md`, `CHANGES_2026-11-17_MAPS.md`, `REAL_ROBOT_GUIDE.md`)에 로봇의 사설 IP가 남아 있음. 지울지는 사용자 판단. docs에 비밀번호 값 자체는 없음을 확인함.
  - 로봇에 SSH 키를 등록하면 비밀번호 항목을 지울 수 있음(로봇 설정 변경이라 사용자가 직접).

## T-31 같은 입력에도 관제 판단이 실행마다 다름 (R5-9)

- **증상:** (2026-11-18, 작업 지시서 2 W5) 모의 비교에서 같은 씨앗이 실행마다 다른 결과를 냄. moves2 씨앗 19는 해시 씨앗에 따라 끝나기도 하고 끝나지 않기도 함.
- **원인:**
  1. `fleet_core._blocker`가 노드를 막는 로봇을 `graph.conflict[node]`(문자열 집합)를 도는 순서대로 찾아, 처음 걸린 로봇을 돌려줌. 집합 순서는 `PYTHONHASHSEED`에 따라 달라짐. 해시 씨앗 1과 3을 비교했을 때 moves3 씨앗 1(`independent_astar`)에서 29.4초의 `ZONE_REQUEST A5 held_by=`가 pinky3/pinky1로 갈렸음.
  2. 물러난 뒤 다시 시도하는 시각에 전역 `random.uniform`을 써서, 씨앗을 줄 방법이 없었음.
  3. `_park_goal`에서 빈 충전대를 `graph.home_nodes`(집합)에서 골라, 거리가 같으면 순서에 따라 달라질 수 있었음.
- **수정:**
  - `_blocker`는 `sorted(conflict)` 순서로 봄. `home_nodes`도 정렬해 고름. 락 해제·예약 추가처럼 순서가 결과에 영향을 주지 않는 순회는 그대로 둠.
  - `FleetCore(rng_seed=None)`와 `self.rng`. 기본은 지금처럼 매번 다르고, 모의 도구는 씨앗을 줌.
  - 모의 도구가 해시 씨앗을 0으로 고정해 다시 실행하던 것(`fix_hash_seed`)을 지움. 남겨 두면 같은 문제가 다시 생겨도 가려짐.
- **검증:** (모의)
  - 해시 씨앗 재실행을 지운 상태에서 `PYTHONHASHSEED` 1·2·3으로 moves2·moves3·rush를 씨앗 20개씩 돌린 결과가 같음(`plan_ms` 제외).
  - 180개 조합(작업 부하 4 × 씨앗 20 × 시간 모델 2 + indep 20개)을 해시 씨앗 1과 3으로 비교했고, 다른 것은 0건(수정 전 1건).
  - pytest `test_determinism.py` 4건 통과.
  - 새 기준 표: `archive/mock_compare_2026-11/baseline_w8/`.
    - 기본 조합(rh+sipp)과 fifo+sipp는 W0 표와 같음.
    - indep 조합만 바뀜. 예: bottleneck fifo+indep 688.5 → 669.7초, rush fifo+indep 662.3 → 664.5초.
    - replay_run(0.53, 1.01)과 `--find-yield` 출력은 그대로.
- **확인하지 않은 것:** 실기기에서 같은 상황이 재현되는지. 관제 코어 밖(웹, 로봇 노드)의 순서 의존은 보지 않음.

## T-32 막다른 자리에 서 있는 로봇 쪽으로 뒤 로봇이 들어와 둘 다 멈춤 (R5-10)

- **증상:** (2026-11-18, W5) 실측 지도 이동 명령 모의에서 미완료 8회. pinky2가 마지막 명령으로 막다른 대기 위치 W3에 서 있는데, pinky1이 W3로 가는 계획을 세워 길목 B7까지 들어온 뒤 1,380초 동안 1.1초마다 계획에 실패함.
- **원인:**
  - `_hold_estimate(at_goal=True)`가 이동 중인 로봇은 목적지에 도착하고 4초 뒤 떠난다고 예약함. 이동 명령(MOVE)은 단계가 이동 하나뿐이라 도착하면 계속 서 있으므로, 뒤 로봇의 SIPP가 4초 뒤 W3가 빈다고 보고 계획함.
  - `_move_to_vertex`는 목적지가 다른 로봇의 목적지와 겹치는지 보지 않음.
- **수정:**
  - `_hold_estimate`: 지금 이동이 MOVE 임무의 마지막 단계면 도착 뒤 점유를 무한대로 예약.
  - `_move_to_vertex`: 다른 로봇이 같은 목적지나 그와 동시에 점유할 수 없는 노드(`graph.conflict`)로 가는 중이면 거절하고 이유를 알림(`_heading_near`). 목적지에 임무 없는 로봇이 서 있는 경우는 지금처럼 받음(비켜 주기가 처리).
  - 모의 작업 부하(`fleet_bench --scenario moves`)는 거절된 명령을 1초 간격 60번(1분) 다시 시도한 뒤 건너뜀(전에는 10번). 거절된 시도는 `refused`, 건너뛴 명령은 `rejected`로 셈.
- **검증:**
  - 가상 매장 rush·bottleneck 평균이 W8-1 기준 표와 같음.
  - W5의 W3 유형 미완료 8회를 다시 실행: 8회 모두 끝남. 같은 목적지라 거절된 시도는 3~58회(재시도 한도 60번에서 다시 잰 값).
  - moves2·moves3 전체(8개 조건 × 씨앗 30개, 기본 조합 sipp)
    - 완료: moves2 236 → 240, moves3 231 → 240(전부)
    - 전체 소요 중앙값: moves2 220 → 217초, moves3 274 → 286초. 앞 로봇이 도착하기를 기다리는 시간만큼 늘어남.
    - moves3에서 60번 거절돼 건너뛴 명령은 10건.
  - 경량 시뮬 실측 지도(`sim.launch.py map_id:=test_map_v001 robots:=2`, `run_20261118_134141`): pinky1을 W3로 보낸 직후 pinky2를 W3로 보내자 "pinky1이(가) W3 또는 바로 옆 노드로 가는 중입니다"로 거절됨.
- **확인하지 않은 것:** 실기기(실기기 확인 필요). 관리자 화면에서 거절 메시지가 보이는 모습은 API 응답으로만 확인함.

## T-33 계획 실패가 끝없이 반복돼도 임무 보류·알림이 없음 (R5-11)

- **증상:** (2026-11-18, W5) 계획 실패가 1,380초 동안 반복돼도 임무가 `SUSPENDED`가 되지 않아 관리자 알람이 나가지 않음.
- **원인:** 계획이 실패하면 1초 뒤 다시 시도할 뿐(`pending_goal`) 횟수·시간 제한이 없었음.
- **수정:**
  - `fleet_core.PLAN_FAIL_SUSPEND_SEC = 20.0`. 로봇별로 같은 목적지 계획 실패 묶음(`Robot.plan_fail`)을 기억하고, 계획 성공이나 목적지 변경, `RETRY_TASK`에서 지움. W4의 묶음 정의와 같음.
  - 20초를 넘으면, 임무가 있으면 `_suspend(임무, 'PLAN_FAIL')`와 `PLAN_FAIL_SUSPEND` 로그를 남김. 다시 시도 예정과 락은 A3(끊김 보류)처럼 그대로 두고 `RETRY_TASK`로 재개함. 임무가 없으면 묶음마다 `PLAN_FAIL_ALERT` 한 번만 남기고 다시 시도를 계속함. 손님 안내·음식 적재 임무에도 같은 규칙을 적용함.
  - `mock_fleet`의 20초 지표가 이 상수를 씀. 모의 작업 부하는 보류가 나면 바로 끝내고 `suspended`를 셈.
  - `TaskEvent.msg`의 SUSPENDED reason 설명에 PLAN_FAIL을 추가함(필드 변경 없음). `FleetCommand.srv`·`AdminCommand.srv`는 RETRY_TASK가 이미 있어 바꾸지 않음.
  - 관리자 화면 알람 문구에 "(20초 넘게 길이 막힘)"을 붙임.
- **검증:**
  - pytest `test_plan_fail_suspend.py` 2건 통과. 비상 정지 로봇이 W3를 막은 상태에서 20초 뒤 `SUSPENDED(PLAN_FAIL)`가 나고, Restaurant가 incident와 ALERT를 남김. `RETRY_TASK`로 RESUMED가 된 뒤, 길이 계속 막혀 있으면 20초 뒤 다시 보류됨.
  - 가상 매장 normal·rush·bottleneck(기존 모델 흔들림 0, 실측 모델 흔들림 0.2, 씨앗 30개, 4개 조합)의 결과가 W8-3 전후 같음.
  - moves 전체 조건의 결과도 W8-3 전후 같음. W8-2 뒤에는 20초 넘는 계획 실패가 없어 보류가 0건.
  - W5의 미완료 13회는 모두 보류 없이 끝남.
  - 경량 시뮬 실측 지도(`run_20261118_134141`)
    - pinky1을 W3에서 비상 정지시킨 뒤 pinky2를 W3로 보내자 20.3초 뒤 `TASK_SUSPEND PLAN_FAIL`, `EVT_SUSPENDED`, `ALERT`가 기록됨.
    - 관리자 화면 알람에 "이동 임무 M0002 중단 (20초 넘게 길이 막힘) — 복구 대기"가 보임(헤드리스 Chrome).
    - `RESUME pinky1` 뒤 `RETRY_TASK M0002`를 보내자 pinky1이 비켜 주고 pinky2가 20초 뒤 W3에 도착함.
- **팀 확인 필요:** Restaurant는 E_STOP·PAUSED가 아닌 보류를 incident 출처 `DEVICE_ERROR`로 기록함. 논리 데이터 모델의 출처 값은 `DEVICE_ERROR`, `ADMIN_STOP` 둘뿐이라 길 막힘에 맞는 값이 없어 그대로 둠.
- **확인하지 않은 것:** 실기기(실기기 확인 필요).

## T-34 런치 없이 띄운 노드가 시뮬 기본값으로 뜸 (실기기 정리 P1)

- **증상:** (2026-11-18 재검토, `docs/REAL_FIRST_PLAN_2026-11-18.md` 3장) 노드를 런치 없이 띄우면 시뮬 값으로 뜸.
  - `ros2 run frybot_web web_service`: 관리자 명령(`RESUME`, `MOVE_TO_VERTEX` 등)을 같은 네트워크의 아무 기기에서나 받음(`admin_local_only` 기본 False)
  - `task_manager`: 로봇 3대, 대기 위치 사용, 자동 홈 이동 끔
  - `central_control`: 실행 기록의 `simulation`이 true, 로봇 3대
  - 지도를 쓰는 노드는 `FRYBOT_MAP_ID`가 없으면 아무 안내 없이 가상 매장 도면(proto)으로 뜸
  - `navigator.launch.py`의 `mode` 기본이 `sim`
  - `robot.launch.py`는 `map:=`만 주면 그래프가 proto로 뜸
- **원인:** 처음에 시뮬로 개발해 노드 기본값이 시뮬 값으로 남았음. 실기기 런치가 값을 넘겨 실기기에서는 드러나지 않았음.
- **수정:**
  - 노드 기본값을 실기기 값으로 바꿈.
    - `web_service`: `admin_local_only` True
    - `task_manager`: `robot_ids` [pinky1], `use_standby` False, `auto_home` True
    - `central_control`: `scenario` real, `robot_ids` [pinky1]
    - `navigator.launch.py`: `mode` real
    - `navigator_nodes()`: `real`이 필수 인자
  - 시뮬 런치(`sim.launch.py`, `gazebo.launch.py`)에 예전 값을 명시함(`admin_local_only: False`, 가상 매장 `auto_home: False`, `navigator_nodes(rid, real=False)`). `FleetCore` 생성자 기본값은 그대로(오프라인 도구가 씀).
  - 지도 이름: `map_catalog.require_map_id()`를 지도를 쓰는 노드 5개(central_control, task_manager, web_service, mobile_controller, aruco_dock_detector)가 시작할 때 부름. `FRYBOT_MAP_ID`가 없으면 쓸 수 있는 지도 이름을 알리고 멈춤. 오프라인 도구와 pytest는 지금처럼 빈 값을 proto로 읽음.
  - `navigator.launch.py`: `map_id` 값으로 `FRYBOT_MAP_ID`를 넣음. 없으면 proto를 넣고 "map_id 가 없어 가상 매장 도면(proto)의 그래프·도크를 씁니다"를 로그에 남김.
  - `robot.launch.py`(D7, 사용자 결정): `map_id:=`가 필수. 없으면 쓸 수 있는 지도 이름을 안내하고 멈춤.
- **검증:** 기준 자료는 `archive/real_first_2026-11-18/baseline/`, 수정 뒤는 `p1/`.
  - fleet_bench rush·bottleneck(씨앗 5, 4개 조합)과 `--scenario moves --map-id test_map_v001 --robots 2`의 평균·원본이 기준과 같음(`plan_ms` 제외). pytest 16건 통과.
  - `FRYBOT_MAP_ID=proto ros2 run frybot_web web_service`에 이 PC의 LAN 주소(192.168.0.20)로 `POST /api/admin`을 보내면 "관리자 명령은 관제 PC 에서만 보낼 수 있습니다"로 거절됨
  - `FRYBOT_MAP_ID` 없이 `ros2 run frybot_control task_manager`를 실행하면 RuntimeError로 멈추고 쓸 수 있는 값을 알림
  - `robot.launch.py robot_id:=pinky1`(map_id 없음)은 "robot.launch.py 에는 map_id:= 가 필요합니다"로 멈춤. `navigator.launch.py mode:=sim`(map_id 없음)은 proto 안내를 남김.
  - `sim.launch.py` + demo: 251.0초에 완료, 임무 10건, 중단 0건, `manifest.simulation` true(기준 250.9초·219.8초)
  - `sim.launch.py map_id:=test_map_v001 robots:=2`: 이동 명령 M0001(W1 → W3) 27.0초에 완료(기준 27.2초)
  - `gazebo.launch.py gui:=false rviz:=false robots:=1`: Nav2(controller·planner·bt_navigator) active, 손님 1팀 시나리오에서 구간 56개 통과, 임무 2건 완료
- **실기기 확인 필요:** `real.launch.py` 기동, 로봇의 `robot_remote` 기동이 전과 같이 뜨는지

## T-35 로봇에서 단독 실행한 제어기·도킹 검출기의 TF 프레임 기본값이 시뮬 이름 (P1)

- **증상:** `mobile_controller`의 `base_frame` 기본이 `{로봇}/base_footprint`, `aruco_dock_detector`의 세 프레임 기본이 `{로봇}/...`(시뮬의 공유 /tf 이름). 로봇에서 런치 없이 실행하면 TF를 찾지 못해 위치를 얻지 못함(1초 뒤 `SENSOR_ERROR`).
- **원인:** 시뮬 이름이 기본값이었고, 실기기 이름은 `robot.launch.py`와 `navigator.py`가 넘겼음.
- **수정:** 기본을 실기기 이름(`base_footprint`, `front_camera_link`, `odom`)으로 바꿈. 시뮬은 `sim.launch.py`가 `base_frame: {로봇}/base_footprint`를, `navigator.py`가 시뮬일 때만 `{로봇}/...` 프레임을 넘김. 단독 실행에는 여전히 `/tf → tf`, `/tf_static → tf_static` 리맵과 `FRYBOT_MAP_ID`가 필요함(파라미터로 줄 수 없음, 머리말에 적음).
- **검증:** 시뮬 3종(T-34 검증과 같은 실행)이 기준과 같은 수준. Gazebo에서 도킹 검출기가 오류 없이 떴음(종료 신호로만 끝남).
- **실기기 확인 필요:** 로봇에서 `mobile_controller` 단독 실행 시 TF 수신

## T-36 실기기 제어기가 가짜 바퀴 관절값을 내고 시뮬 토픽을 구독 (R1-4, 실기기 정리 P3)

- **증상:** 실기기의 `mobile_controller`가 `/pinkyN/joint_states`에 가짜 바퀴 관절값(`l_wheel_joint` 등, 항상 0)을 10 Hz로 냄. 같은 토픽에 `pinky_driver`가 실제 값(`left_wheel_joint`)을 내서 두 값이 섞임. 실기기에서도 `/sim/world_state`를 구독함(`mobile_controller`, `web_service`).
- **원인:** 시뮬 전용 입력·출력이 제어기 한 클래스 안에 조건 없이(또는 시뮬 조건으로) 섞여 있었음.
- **수정:**
  - `frybot_mobile/sim_backend.py`(신규)로 옮김: `/gz/model_poses` 구독과 map → odom 보정, map → base TF, 가짜 배터리·충전대 좌표 충전 판정, 가짜 바퀴 관절값, `/sim/world_state`와 안내 카메라 프레임 대역(`_guide_frame`)
  - 제어기는 시뮬 값(`drive=kinematic` 또는 `pose_source`가 tf가 아님)일 때만 붙임. 각 출력의 예전 조건(TF는 `drive != nav2`, gz는 `pose_source != tf`이고 `drive`가 cmd_vel·nav2, 가짜 배터리는 배터리 토픽이 없을 때)은 백엔드 안에 그대로 둠
  - `web_service`: `sim_world` 파라미터(기본 False)일 때만 `/sim/world_state` 구독. `sim.launch.py`가 켬
  - 주행·비상 정지 안의 `drive == 'kinematic'` 분기는 옮기지 않음(D8, 실기기 확인 뒤 검토)
  - 바뀌는 동작: `drive=nav2`·`pose_source=tf`인데 배터리 토픽이 없는 구성(실기기 런치에는 없음)은 가짜 배터리 대신 `battery` 파라미터 값에 머묾
- **검증:** (`archive/real_first_2026-11-18/p3/`)
  - fleet_bench 세 가지가 기준과 같고(`plan_ms` 제외), pytest 16건 통과
  - 실기기 조건으로 단독 실행한 `/pinky1/mobile_controller`(`drive=nav2`, `pose_source=tf`, 배터리 토픽 있음)는 `/pinky1/battery/percent`, `/pinky1/tf`만 구독하고 `/pinky1/arm/joint_states`만 발행. `/sim/world_state`, `/gz/model_poses`, `/pinky1/joint_states` 없음
  - `sim.launch.py` + demo: 218.4초에 완료, 임무 10건, 중단 0건. 토픽 목록이 기준과 같음
  - 실측 지도 시뮬: 이동 명령 27.0초 완료, 토픽 목록이 기준과 같음
  - Gazebo(1대): `/pinky1/joint_states`에 `l_wheel_joint` 등이 전처럼 나옴, Nav2 active, 구간 54개 통과, 임무 2건 완료
  - 참고: Gazebo를 `stop_all.sh`로 끝낼 때 경로 실행 중이던 제어기가 컨텍스트가 닫힌 뒤 0 속도를 내려다 `RCLError`가 남. P1 때 로그에도 같은 오류가 있어 이번 수정과 무관함(R1-5 종료 처리와 같은 곳)
- **실기기 확인 필요:** RViz 로봇 모델의 바퀴 표시(`pinky_driver` 값만 남음), 양보 후진·비상 정지 동작이 전과 같은지(T-22, T-28)

## T-37 11-17 드라이버 사본의 포트가 로봇과 달라 모터·라이다가 뜨지 않음

- **증상:** (2026-11-18 실기기 실험 R1) `robot.launch.py` 기본(`drivers:=true`, frybot 내장 드라이버)으로 띄우면 다음과 같이 실패함.
  - `pinky_driver`: `could not open port /dev/ttyAMA4: No such file or directory`로 죽음
  - 라이다 `sllidar_node`: `Error, unexpected error, code: 80008004`로 죽음
  - 로봇은 움직이지 않음
- **원인:**
  - 11-17(pinky_pro 의존 제거)에 `frybot_mobile/pinky_driver.py`와 `robot.launch.py`의 라이다 설정을 PC의 `src/pinky_pro`(커밋 014a09f)에서 복사했음. 그 버전의 포트는 모터 `/dev/ttyAMA4`, 라이다 `/dev/ttyAMA0`
  - 로봇에 설치된 `~/pinky_pro/src/pinky_pro/pinky_bringup`(11-16에 쓰던 것, pinky1·pinky2 같음)은 모터 `/dev/ttyAMA5`, 라이다 `/dev/ttyS0`. 로봇의 `config.txt`(`dtoverlay=uart5`)와 맞는 것은 이쪽임
  - 처음에는 로봇 OS 설정이 바뀐 것으로 잘못 추정했음(`docs/REAL_TEST_2026-11-18.md` 찾은 문제 1)
- **확인:**
  - `drivers:=pinky_pro`(로봇의 원래 드라이버)로 띄우면 라이다(health OK, 10 Hz)와 모터(엔코더 응답)가 정상
  - 로봇의 원래 드라이버 파일을 읽어 와 비교함(`archive/real_test_2026-11-18/robot_drivers/`). 다른 점은 포트 두 개와 배터리 모듈의 위치뿐이었음. 배터리는 로봇의 `pinky_bringup/pinky_battery.py`와 `pinkylib.Battery`의 코드가 같아 고치지 않음
- **수정:**
  - `pinky_driver.py`: 모터 포트 기본을 `/dev/ttyAMA5`로 바꾸고 `serial_port` 파라미터로 받음
  - `robot.launch.py`: 라이다 포트를 `/dev/ttyS0`으로 바꾸고, 모터·라이다 포트를 런치 인자 `motor_port`(기본 `/dev/ttyAMA5`), `lidar_port`(기본 `/dev/ttyS0`)로 받음
- **검증:** 실기기 확인(2026-11-18)
  - pinky1·pinky2(16:37~): 모터 `Serial port: /dev/ttyAMA5`, 엔코더 응답, 라이다 health OK
  - pinky3(17:34·17:47): 원래 드라이버와 같은 포트(`port_check_p3.py`), 라이다 health OK, 모터 `started successfully`
