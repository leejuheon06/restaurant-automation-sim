# FryBot 명령어 모음

실행 이력: [2026-11-20 실기기 기록](2026-11-20_REAL_TEST.md)에 당시 입력 명령과 실행별 결과가 있습니다. 이 문서의 현재 사용법·시험 초안과 구분해 읽습니다.

상황별로 바로 복사해 쓰는 명령입니다. 전체 구조는 [패키지 README](../src/frybot/README.md), 날짜별 실측과 결정 기록은 [문서 안내](README.md)를 참고합니다.

- 작성: 2026-11-17
- 갱신: 2026-11-19 — 현재 런치·스크립트의 인자와 C6 실기기 결과 반영. 카메라 녹화(5장) 추가. 아래 명령은 소스와 대조했으며, 이번 문서 갱신 중 로봇 기동·이동 명령은 실행하지 않았습니다.
- 모든 명령은 관제 PC의 `~/frybot_ws`에서 실행합니다.
- `<run_id>`, `<관제 PC 주소>`처럼 꺾쇠로 적은 부분은 실제 값으로 바꿉니다.

## 0. 터미널을 열 때마다

```bash
cd ~/frybot_ws && source install/setup.bash
```

| 환경 | 값 |
|---|---|
| `ROS_DOMAIN_ID` | 73 (`~/.bashrc`). 관제 PC와 Pinky 3대가 같은 값 |
| `RMW_IMPLEMENTATION` | 설정하지 않음 (ROS 2 Jazzy 기본 미들웨어) |

시뮬레이션(`sim.launch.py`, `gazebo.launch.py`)은 기본으로 **시뮬 전용 도메인 74**에서 돕니다(`net:=sim`, 2026-11-17 변경). 실기기와 관제 PC는 73이라 Pinky가 켜져 있어도 시뮬의 `/pinky1..3`과 서로 보이지 않습니다. 시뮬에 다른 터미널에서 `ros2` 명령(`ros2 topic list` 등)을 쓸 때는 그 터미널에서 먼저 다음을 실행합니다. 시나리오 실행기(`ros2 run frybot_sim scenario`)와 화면은 HTTP만 쓰므로 필요 없습니다.

```bash
export ROS_DOMAIN_ID=74
```

이 값이 남아 있는 터미널에서는 실제 로봇의 토픽이 보이지 않습니다. 실기기로 돌아갈 때는 다음처럼 도메인을 명시합니다.

```bash
export ROS_DOMAIN_ID=73
```

실기기 등록부는 저장소의 `src/frybot/frybot_bringup/config/registry/robots*.yaml`입니다(2026-12-18 작업 지시 92, 비밀번호 포함, 예전 위치 `~/.config/frybot/`). `real.launch.py`가 설정한 `ROS_STATIC_PEERS`는 다른 터미널에 자동으로 전달되지 않습니다. 별도 터미널에서 로봇이 검색되지 않으면 등록부의 실제 주소를 확인해 `ROS_STATIC_PEERS`를 설정합니다.

| `net` | 동작 |
|---|---|
| `sim` (기본) | 시뮬 전용 도메인(`sim_domain:=74`). Gazebo 통신은 이 PC 안에 묶음 |
| `local` | 도메인은 그대로 두고 탐색을 이 PC로 제한(LOCALHOST). 이 PC에서 Gazebo를 이렇게 띄우면 노드가 서로를 다 찾지 못해 Nav2가 주행하지 못함(T-13, T-29) |
| `lan` | 예전 기본값. 실기기와 같은 도메인이므로 Pinky가 켜져 있으면 쓰지 않음 |

## 1. 빌드

| 하려는 것 | 명령 |
|---|---|
| 전체 빌드 | `colcon build --symlink-install --packages-up-to frybot_bringup` |
| 패키지 하나 | `colcon build --symlink-install --packages-select frybot_control` |
| 빌드 뒤 환경 다시 읽기 | `source install/setup.bash` |

옵션 없는 `colcon build`는 외부 저장소(`mycobot_ros2`)에서 실패합니다.

## 2. 실기기 (Pinky)

### 배포와 점검

| 하려는 것 | 명령 |
|---|---|
| 접속·설치 상태 점검 | `ros2 run frybot_bringup robot_remote --all --check` |
| 코드와 지도를 모든 로봇에 배포 | `ros2 run frybot_bringup robot_remote --all --deploy` |
| 일부 로봇만 배포 | `ros2 run frybot_bringup robot_remote pinky2 pinky3 --deploy` |
| 로봇에 남은 프로그램 정지 | `ros2 run frybot_bringup robot_remote --all --stop` |
| 실제로 실행될 내용만 출력 | `ros2 run frybot_bringup robot_remote pinky1 --deploy --dry-run` |

코드나 지도를 고쳤으면 빌드 → 배포 → 점검 순서로 합니다. 로봇 프로그램이 돌고 있을 때는 배포하지 않습니다.

### 기동

로봇 3대, W1·W2·W3에 놓고 -x 방향(180°)을 향한 경우:

```bash
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v001 poses:=pinky1:W1:180,pinky2:W2:180,pinky3:W3:180
```

한 대만:

```bash
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v001 robots:=pinky1 poses:=pinky1:W1:180
```

두 대를 골라서:

```bash
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v001 robots:=pinky1,pinky3 poses:=pinky1:W1:180,pinky3:W3:180
```

`poses`는 실제 배치와 방향에 맞춰 바꿉니다. 0°는 +x, 180°는 -x입니다. `poses`의 우선순위(2026-12-16 작업 지시 67, 그 전에는 비우면 스캔으로 찾음): 비우면 등록부에 초기 자세가 없는 로봇만 홈에서 벽을 보는 자세로 시작하고, 등록부에 있으면 그 값(`launch_args.initial_pose`가 `initial_pose`보다 우선)을 씁니다. `로봇:노드:방향`으로 적은 로봇은 그 값이 등록부보다 우선하고, 방향을 빼면 0°입니다. 목록에서 빠진 로봇과 `poses:=auto`의 로봇은 등록부 값을 쓰고, 그것도 없으면 실측 지도·Nav2·TF에서 `auto_localize`가 켜져 있을 때 라이다 스캔으로 찾습니다.

벽 쪽 방향은 지도의 앞 노드 → 홈 방향입니다(v07 은 pinky1·2·3 = H1·H2·H3, 모두 0°). 로봇이 다른 자리나 방향에 있으면 `poses`에 `로봇:노드:방향`을 채우거나 `poses:=auto`로 띄웁니다. 값이 빈 `poses:=`는 생략한 것과 같습니다. 비웠을 때 등록부에 자세가 없는 로봇의 홈이 지도에 없거나 홈의 이웃 노드가 하나가 아니면 기동 오류가 납니다. `remote:=false`면 따로 띄운 로봇에 이 값을 넘기지 않으므로 그 로봇의 `initial_pose`로 줍니다.

스캔으로 찾을 때는 로그 `auto localisation OK`·`OK_SAVED`·`OK_HOME`이면 성공이고, `failed: AMBIGUOUS/NO_MATCH`이면 RViz 2D Pose Estimate로 정합니다. `auto_home` 기본은 2026-11-20부터 `false`(연결된 로봇은 제자리 대기)입니다.

| 인자 | 기본값 | 내용 |
|---|---|---|
| `map_id` | 없음 | 항상 적습니다 |
| `robots` | 등록된 로봇 전부 | `2` 또는 `pinky1,pinky3` |
| `poses` | 없음(홈에서 벽 쪽) | `로봇:노드[:방향(도)]`. 로봇이 실제로 서 있는 노드. 비우면 등록부 값, 없으면 홈에서 벽을 보는 자세(2026-12-16 작업 지시 67). `auto`면 등록부 값, 없으면 스캔 위치 추정(T-49). 자세한 우선순위는 위 설명. 스캔이 실패하면 RViz의 2D Pose Estimate로 지정 |
| `guest_follow_check` | `true` | `false`면 GUIDE 중 손님 동행 여부에 따른 대기와 `GUEST_LOST` 처리를 건너뜀(시험용, 2026-12-16 작업 지시 67). 비상 정지·허가·라이다 정지는 그대로. 기본 `true`는 로봇에 넘기지 않아 등록부 `launch_args`의 `false`가 남을 수 있음. `remote:=false`면 로봇을 띄울 때 직접 줌 |
| `rviz` | `true` | 전역·지역 코스트맵·로봇 모델 표시. `false`면 RViz와 `fleet_rviz` 중계 노드를 함께 끔 |
| `rviz_wait` | `false` | `true`면 모든 로봇의 첫 상태 보고 뒤 RViz 시작. Nav2 active 완료를 기다리는 것은 아님. 초기 자세가 빠진 로봇이 있으면 즉시 시작(T-40) |
| `rviz_wait_sec` | `120` | 지연 시작의 최대 대기 시간(초). 시간 초과 시에도 RViz 시작 |
| `auto_home` | `false` | 2026-11-20부터 기본 `false`(이전 `true`). `true`면 위치가 잡힌 로봇이 출발 노드로 한 번 이동 |
| `discovery` | `peers` | `peers` 또는 `subnet`. 기본은 관제–로봇 직접 탐색 |
| `robots_file` | 빈 값 | 기본 등록부 사용. 다른 등록부는 경로 지정 |
| `speed` | `0.08` | 관제 계획 속도(m/s) |
| `greet_wait_sec`, `greet_turn_tol_deg` | `10.0`, `25.0` | 입구에서 손님 쪽으로 돌기(2026-12-21, T-152). 앞은 입구 옆 자리(v08: C3·B4)가 비기를 기다리는 상한(초), 넘으면 돌지 않고 바로 인사(막은 로봇도 입구로 들어오려는 중이면 10초를 채우지 않음). 뒤는 손님 쪽에서 이만큼(도) 넘게 벗어났을 때만 도는 기준. 방향은 지도의 `stations.greet_yaw_deg`이고 지금은 v08 에만 있음(없으면 돌지 않음) |
| `guide_start_hold`, `guide_arrive_hold` | `4.5`, `2.0` | 안내 시작의 happy(3.4초)와 문구 1초(2026-12-21에 3.5 → 4.5), 자리 도착 문구를 위해 관제가 로봇을 세워 두는 시간(초). 0 이면 그 대기를 건너뜀. 화면과 별개라 `voice:=false`여도 서 있으므로 그때는 0 을 줌 |
| `serve_lead_sec` | `0.0` | 음식이 완성되기 몇 초 전에 서빙 로봇을 조리대 옆(N1·N2)으로 보낼지(2026-12-17, T-135). 0 이면 완성된 뒤 보냄. 조리대 대기 줄이 있는 지도(v08)에서만 동작. 켜면 DB 의 서빙 임무 생성·배정 시각이 완성 시각보다 앞서므로 사용자 결정 전에는 켜지 않음 |
| `person_stop` | `false` | `true`면 안내가 아닌 임무로 전진할 때, 사람이 보이고 앞끝에서 30 cm 안이면 감속, 10 cm 안이면 정지(2026-12-17, T-137). 10초 넘으면 알람, 30초 넘으면 경로를 돌려받아 다시 보냄. 카메라 영상 송신과 AI 서버가 있어야 동작. 앞의 것이 모두 다른 로봇이나 지도 벽과 맞으면 감속만 함(관제도 2026-12-17 판이어야 함. 예전 관제면 로봇 앞에서도 섬). 로봇이나 벽에서 3~4 cm 안에 붙은 손은 구분하지 못함. 한 대로 확인하기 전에는 켜지 않음 |
| `incident_file` | 실기기 `~/frybot_ws/runs/incidents.json`, 시뮬 빈 값 | 사고 잠금을 저장하는 파일(2026-12-17, T-139). 관제를 다시 켜도 "사고 종료" 전에는 풀리지 않게 함. 빈 값이면 저장하지 않음. 손으로 지우지 말고 화면에서 사고를 종료 |
| `collision` | `log` (실기기) | 충돌 감지(2026-12-17, T-140·T-149). `off` 끔, `log` 로봇 로그에 `충돌 판정`만 남김, `stop` 강한 충격(11 m/s² 이상)과 넘어짐에 로봇이 서고 사고로 등록. 기준값을 실기기로 정하기 전에는 `stop`을 쓰지 않음. `imu:=false`면 감지하지 못함 |
| `plan_overhead` | `0.0` | 계획의 구간 지연(초). 보정 후보 `2.27`은 기본값이 아님 |
| `prefer_yield` | `true` | `false`면 양보 없이 우회 |
| `remote` | `true` | `false`면 관제만 띄움. 이때 `robots:=`를 반드시 적음 |

충전소에서 뒤로 나오던 로봇은 뒤 물체가 라이다에서 16 cm 안이면 절반 속도로 가고 12 cm(뒤끝에서 2.4 cm)에서 섭니다. 6초 안에 비키면 다시 나오고, 넘으면 `REAR_BLOCKED`로 경로를 돌려줍니다(2026-12-17, T-138, 실기기 확인 필요). 런치 인자는 없습니다.

옆 홈에 로봇이 서 있고 홈 앞 자리의 로봇이 홈 반대쪽으로 돌아 나가야 하면, 다음 자리까지 후진한 뒤 거기서 돕니다(v08 의 예: B5 → B4, A5 → A4). 이 후진 구간에서 뒤가 막히면 돌지 않고 `YIELD_BLOCKED`로 서 있다가 30초(`person_stop_limit` 기본값)를 넘으면 `NAV2_FAILED`로 경로를 돌려줍니다(2026-12-21, T-153, 실기기 확인 필요). 런치 인자는 없습니다.

종료는 런치 터미널에서 Ctrl-C입니다. 로봇 쪽도 함께 멈춥니다.

<!-- [수정 2026-11-23] T-55: 천장 카메라 위치 판정 준비 -->
<!-- [수정 2026-11-26] T-60: 바퀴 값을 줄자 기준으로 갱신 -->
### 로봇별 바퀴 치수 (2026-11-24 T-58, 2026-11-26 T-60 줄자 기준으로 갱신)

세 대의 바퀴 반지름·간격이 조금씩 달라 같은 명목값(0.027·0.0961 m)을 쓰면 오도메트리가 로봇마다 어긋납니다(pinky3 직진 2.4% 짧게, 회전 ±1%). 등록부 `src/frybot/frybot_bringup/config/registry/robots*.yaml`의 로봇 항목에 실측값을 적습니다.

```yaml
robots:
  pinky3:
    host: ...
    wheel_radius: 0.02737      # m
    wheel_separation: 0.0983   # m
```

| 로봇 | `wheel_radius` | `wheel_separation` | 근거(2026-11-26, 1 m 직진 줄자÷odom 3회 평균, 360도 회전 ICP÷odom 좌/우) |
|---|---|---|---|
| pinky1 | 0.02743 | 0.0966 | 0.9990, 1.00029/0.99987 |
| pinky2 | 0.02735 | 0.0977 | 1.0015, 1.00079/1.00168 |
| pinky3 | 0.02737 | 0.0983 | 1.0011, 1.00015/1.00003 |

- 근거 자료: `runs/20261126_01_hwfinal_wheel_verify/report.md`. 이전 값(2026-11-24 MT-3, 정지 스캔 맞춤 기준) 0.02706·0.0953, 0.02685·0.0960, 0.02763·0.0992는 라이다로 잰 이동의 로봇별 치우침이 들어가 줄자와 어긋났습니다(1 m 줄자÷odom 1.0096·1.0108·0.9956, T-60).
- 계산: 직진은 반지름 = 지금 반지름 × (줄자÷odom). 간격도 같은 비율로 바꿔 회전 보정(간격÷반지름)을 유지합니다. 회전만 어긋나면 간격만 바꿉니다(간격 = 지금 간격 × (odom 회전÷실제 회전)).
- 확인: `ros2 run frybot_bringup robot_remote pinky3 --map-id test_map_v05 --dry-run` 출력에 `[pinky3] 바퀴 치수(등록부): ...`와 `wheel_radius:=0.02737 wheel_separation:=0.0983`이 보입니다. 로봇 기동 로그에는 `[pinky3] wheel_radius 0.02737 m, wheel_separation 0.0983 m (robot value)`, `pinky_driver`의 `Wheel radius: 0.02737`이 찍힙니다(2026-11-26 T3 에서 세 대 확인). 키가 없으면 `(nominal)`입니다.
- 손으로 띄울 때: `ros2 launch frybot_mobile robot.launch.py robot_id:=pinky3 map_id:=test_map_v05 wheel_radius:=0.02737 wheel_separation:=0.0983`. 한 번만 바꿔 볼 때는 `robot_remote ... --arg wheel_radius:=...`(등록부 값을 덮어씀).
- 명목값에서 10% 넘게 벗어나거나 숫자가 아니면 로봇 런치가 멈춥니다(cm·mm 단위 실수 방지). `drivers:=pinky_pro`이면 외부 드라이버를 쓰므로 이 값은 쓰이지 않습니다(로그에 ignored). `bringup.launch.py`(드라이버만, teleop용)는 아직 명목값입니다.
- 다시 재는 법(바퀴가 돌므로 배치·여유 확인 뒤): 직진은 바닥 줄자로 잽니다. 로봇을 줄자 옆에 놓고 1 m 를 0.08 m/s 로 3번 전진하며 매번 출발·도착 눈금을 mm 로 읽어 줄자÷odom 평균이 1±0.003 인지 봅니다(측정 스크립트 `runs/20261126_01_hwfinal_wheel_verify/scripts/hw_line.sh`, `--start-hold 15 --first-hold 30 --hold-all`, 바퀴 값을 인자로 넘김). 라이다(ICP·앞벽)로 잰 직진 거리는 로봇마다 0~1.3 % 짧게 나와 바퀴 값의 기준으로 쓰지 않습니다(T-60). 회전은 정지 스캔 ICP 로 잽니다(같은 폴더의 `scripts/mt6_v1.sh <robot> <prefix> <반지름> <간격> --reps 0 --turn-reps 1`, 목표 1±0.003).

### cmd_vel 감시 시간 (2026-11-24, 기본 0.3 s는 2026-11-25 MT-7)

`pinky_driver`는 `cmd_vel`이 `cmd_vel_timeout`(기본 0.3 s, 2026-11-25부터. 이전 0.5 s) 넘게 끊기면 0 RPM을 보냅니다. 판정은 30 Hz 타이머라 실제로는 0~33 ms 늦습니다. 끊긴 뒤 0.08 m/s에서 더 가는 거리는 0.3 s일 때 3.3~3.7 cm(MT-6 실측, 세 대), 0.5 s일 때 약 5 cm(MT-3 실측)입니다.

- 바꿔 띄우기(예: 예전 값 0.5 s): `ros2 run frybot_bringup robot_remote pinky1 --map-id test_map_v05 --arg cmd_vel_timeout:=0.5`, 또는 등록부 로봇 항목의 `launch_args: {cmd_vel_timeout: "0.5"}`. 손으로 띄울 때는 `robot.launch.py ... cmd_vel_timeout:=0.5`.
- `real.launch.py`는 이 인자를 넘기지 않습니다. 관제와 함께 바꾸려면 등록부 `launch_args`를 쓰거나, `real.launch.py remote:=false robots:=...`로 관제만 띄우고 로봇은 `robot_remote <로봇> --arg cmd_vel_timeout:=...`로 하나씩 띄웁니다.
- 확인: 로봇 기동 로그 `[pinky1] cmd_vel_timeout 0.5 s (launch arg)`(인자가 없으면 `0.3 s (node default)`). 0 이하는 감시를 끄므로 `WARNING ... watchdog is OFF`가 찍힙니다. 2 s를 넘거나 숫자가 아니면 런치가 멈춥니다.
- 시간 초과로 섰을 때 드라이버 로그: `cmd_vel silent for 0.32 s: motors stopped`(0.5 s 때는 0.53 s 정도).
- 기본값을 0.3 s로 정한 근거(2026-11-25, MT-6): 세 대 동시 20회 왕복을 0.5 s·0.3 s로 각각 돌려 로봇 안에서 기록한 `cmd_vel` 간격이 최대 67 ms, 0.3 s를 넘은 간격·`cmd_vel silent` 모두 0회(runs/20261125_02_mt6_v2_cmdvel_onboard_t05, runs/20261125_03_mt6_v3_cmdvel_t03 의 report.md).

### 바퀴 막음 `drive_ok` (2026-12-17, T-134, 실기기 확인 필요)

`robot.launch.py`의 기본(`drivers:=true`)으로 띄운 로봇은 제어기가 `/<로봇>/drive_ok`를 true 로 계속 보낼 때만 바퀴가 돕니다. 처음 true 를 받기 전에도 막혀 있습니다. 서서 쉬는 중에도 관제 신호가 정상이면 true 입니다. `drivers:=pinky_pro`·`false`에는 이 기능이 없습니다.

| 원인 | 막는 기준(기본값) |
|---|---|
| 제어기가 죽거나 프로세스 전체가 멈춤 | 드라이버가 마지막 true 뒤 0.8초(`drive_ok_timeout`) 동안 `drive_ok`를 못 받음 |
| 비상 정지 | false 를 받는 즉시 |
| 관제 끊김 | 로봇이 마지막 생존 신호를 받은 뒤 1초(`fms_timeout`)가 지나면 false |
| 제어기의 주행 반복문만 굳음 | 주행 중 반복문이 2초 동안 돌지 않으면 false |

- 확인: `ros2 topic echo /pinky1/drive_ok`, `ros2 topic hz /pinky1/drive_ok`(10 Hz).
- 드라이버 로그: 막힐 때 `drive_ok 0.81초 끊김: 바퀴를 막고 세움`, 풀릴 때 `drive_ok 받음: 바퀴 막음을 풂`.
- **관제 없이 바퀴를 돌릴 때**(수동 조종, `dock` 명령을 직접 보내는 시험): `bringup.launch.py`로 드라이버만 띄우거나, `robot.launch.py`에 `drive_ok_timeout:=0`을 줍니다. 0 이면 제어기가 죽어도 바퀴가 계속 돌 수 있습니다.
- 관제 로그의 `생존 신호가 0.7초 만에 나감` 같은 경고는 관제가 생존 신호를 0.5초 넘는 간격으로 냈다는 뜻입니다. 그사이 가장 긴 계산 시간을 함께 적지만, 계산이 원인이라고 정해진 것은 아닙니다. 로봇이 서는지는 각 로봇이 신호를 **받은** 간격과 그 로봇의 `fms_timeout`(기본 1초)으로 정해집니다.

### 천장 카메라 위치 판정 준비 (2026-11-23, 실기기 확인 필요)

로봇 자동 위치 추정이 모호할 때(대칭 자리) 관제 PC의 천장 카메라로 후보를 고릅니다(`ceiling_locator`, `real.launch.py`에서 기본으로 뜸). 카메라는 맵 전체가 보이는 지금 자리의 천장 USB 카메라를 씁니다. 기본 장치는 `/dev/v4l/by-id/usb-LKZC_USB_Camera_200901010001-video-index0`입니다(2026-12-01 작업 지시 24 F5: 이 PC는 `/dev/video0`·`video1`이 내장 웹캠이고 천장 카메라는 꽂는 순서에 따라 번호가 바뀜). 판정 근거와 한계는 TROUBLESHOOTING T-55에 있습니다.

| 하려는 것 | 명령 |
|---|---|
| 빈 바닥 기준 화면 저장(맵 안에 로봇·사람이 없을 때, 처음 한 번) | `ros2 run frybot_control ceiling_tool reference --map-id test_map_v05` |
| 지금 화면으로 후보 점수 확인 | `ros2 run frybot_control ceiling_tool check --map-id test_map_v05 --at 0.091,-0.552 1.641,0.192` |
| 바닥 마커 인쇄 파일(한 변 8 cm, 이미 만든 것: `archive/ceiling_markers_2026-11-23/`) | `ros2 run frybot_control ceiling_tool print-markers --out <폴더>` |
| 붙인 마커의 지도 좌표(roadmap.json 에 넣을 조각) | `ros2 run frybot_control ceiling_tool markers --map-id test_map_v05` |
| 천장 카메라 판정 없이 띄우기(로봇도 카메라를 기다리지 않음, T-57) | `ros2 launch frybot_bringup real.launch.py map_id:=test_map_v05 ceiling_camera:=false` |
| 로봇 한 대를 직접 띄울 때 카메라 문의 끄기 / 대기 상한 바꾸기 | `ros2 run frybot_bringup robot_remote pinky1 --map-id test_map_v05 --arg localize_camera:=false` / `--arg localize_camera_wait_sec:=45.0` |

- 기준 화면은 `~/.frybot/ceiling/<map_id>/reference.png`에 저장됩니다. 없으면 노드는 `NO_REFERENCE`로 답하고 로봇은 예전 규칙(저장 자세 → 홈)으로 갑니다.
- 가구(테이블·의자)를 옮겨도 기준 화면은 2분마다 자동으로 따라갑니다. 다만 관제가 띄운 로봇이 모두 위치가 잡힌 채 서 있고, 화면에 움직임이 없고, 각 로봇이 보고한 자리에 카메라로도 보일 때만입니다. 로봇 자리는 옛 화소를 둡니다. 꺼진 채 맵 안에 놓인 로봇은 관제가 모르므로, 그런 로봇이 있으면 `reference`로 다시 저장합니다.
- 마커 붙이기: DICT_4X4_50의 40~43을 바닥 네 모서리 근처에 붙입니다(로봇이 지나지 않는 곳, 평평하게). 오른쪽 위 바닥 모서리는 카메라 화면 밖이라, 41번은 오른쪽 벽에서 약 25 cm 안쪽에 둡니다. 붙인 뒤 `markers`의 출력 조각을 `frybot_control/frybot_control/maps/<map_id>/roadmap.json`에 넣고 다시 빌드합니다. 4개 이상 보이면 매번 마커로 대응을 구하고, 아니면 벽 바닥선 수동 대응을 씁니다(로그·`reason`의 `calib=`).
- 노드 로그: 요청마다 `spot check <로봇>: [후보] -> ok=... [점수] <이유>`. 로봇 로그는 `auto localisation OK_CAMERA ...` 한 줄에 `camera [...]`(점수와 이유)가 붙습니다.
- <!-- [수정 2026-11-23] T-57 --> 로봇은 모호할 때 노드가 뜬 뒤 35초(`localize_camera_wait_sec`)까지 서비스를 찾고 답을 기다리며, 응답이 3초 안에 없으면 다시 요청합니다. 세 대를 함께 띄우면 기동 중인 로봇이 서비스를 찾는 데 20~28초 걸렸습니다(T-57). 로봇 로그 `camera: waiting for ...`, `camera: service found after ...`, `camera: answer after ...` 세 줄로 걸린 시간을 봅니다. 기다리는 동안 관리자 화면 상태는 '기동·초기 점검 중'(`LOCALIZING`)입니다.

<!-- [수정 2026-11-20] 서빙 팔 시험 순서 초안 -->
### 서빙 팔 시험 (pinky1 + jetcobot1, `test_map_v04`) — 초안, 실기기 확인 필요

아직 실기기에서 돌려 보지 않은 순서입니다. 현재 `LOAD`·`UNLOAD`는 밑동을 좌우 30도로 움직이는 시험용 동작이며 실제 음식 전달 자세가 아닙니다.

<!-- [수정 2026-11-20] rest 를 주행용 접은 자세로 바꿈 -->
<!-- [수정 2026-11-20] rest J5 74 → 0(유지 발열), 속도 기본 10 → 70 -->
<!-- [수정 2026-11-20] 속도 기본 70 → 60(70 에서 육안 흔들림, 사용자 결정) -->
<!-- [수정 2026-11-26] 작업 이름 통일(HOME = 0도 home, REST = rest)과 자세 연동 -->
`rest`는 주행용 접은 자세 `[0, 122, -148, 143, 0, 60]`이고 그리퍼는 닫습니다(`rest_gripper: 0`). `home`은 0도 자세 `[0, 0, 0, 0, 0, 0]`(충전소 대기)입니다. 작업 이름은 2026-11-26에 `REST`(rest로 감, 예전 `HOME`)와 `HOME`(0도로 감)으로 바뀌었습니다. 자세가 있는 작업은 `home` → 작업 자세 → `rest`로 끝나고, 속도 기본은 60입니다. 측정 근거는 [2026-11-20_SERVING_ARM_REST_POSE.md](2026-11-20_SERVING_ARM_REST_POSE.md)에 있습니다.
실물 팔은 평평한 테이블 위에서 동작하며, 판단 기준은 유지 발열·재현성·왕복 시간·자기 간섭입니다(2026-11-21 전제 정정). AMR 탑재 주행 안정성·라이다 간섭은 검증 대상에서 제외합니다.
- 실물에서 확인한 것(`send_angles` 직접 호출): 0도 ↔ `rest` 왕복, 간섭 없음, J5 0도 유지 발열, 이전 J5 74도 자세에서 속도 20~70의 관측 가능한 구간의 목표 초과·발열. 새 J5 0도 자세에서는 속도 20 접기 한 번과 속도 70·60 왕복을 측정했고, 70에서 육안 흔들림이 있어 60으로 정했습니다(측정 문서 7.1절).
- 아직 확인하지 못한 것: 구동부 액션을 거친 `REST`·`HOME`·작업 앞 0도·작업 끝 접기, 속도 80 이상, 음식을 든 상태.
- 구동부는 기동할 때 자동으로 접지 않습니다. `serving_arm:=real`로 띄운 로봇은 주행 전에 `mobile_controller`가 `REST`를 보내 접고, 자기 충전소에 도착하면 1초 뒤 `HOME`으로 폅니다(2026-11-26, 경량 시뮬 확인, 실기기 확인 필요). 손으로 접을 때는 `REST` 작업을 보냅니다: `ros2 action send_goal /pinky1/arm_job frybot_interfaces/action/ArmJob "{task_id: 'a01', arm_id: 'pinky1', job: 'REST', duration: 3.0, params_json: '{}'}"`.
- 구동부가 없으면(팔 Pi 꺼짐) 주행 전 접기가 `ARM_OFFLINE`으로 실패해 로봇이 출발하지 않습니다. 팔 없이 주행 시험을 할 때는 `serving_arm`을 비워 띄웁니다.
- 액션의 `REST`·`HOME`·작업 성공 여부와 실물 관절 자세를 확인합니다. RViz의 AMR 팔 모델은 별도 대역 자세를 사용하므로 실제 접힘 완료 표시가 아닙니다.

1. 배포: `ros2 run frybot_bringup robot_remote pinky1 --deploy` (팔 Pi는 `frybot_interfaces`, `frybot_mobile`만 직접 복사·빌드, 배포 기능 없음)
2. 팔 Pi 명령 확인: `ros2 run frybot_bringup robot_remote jetcobot1 --arm-command --mount pinky1` → 출력된 한 줄을 `ssh jetcobot@<팔 주소>` 안에서 실행. 팔이 `rest` 자세에 있고 주변이 비어 있는지 먼저 확인
3. 관제 + pinky1 기동: `ros2 launch frybot_bringup real.launch.py map_id:=test_map_v04 robots:=pinky1 poses:=pinky1:W1:<방향>`. 등록부 `arms`에 `enabled`인 팔의 `mount`에 pinky1이 있으면 `serving_arm:=real`과 팔 주소가 자동으로 붙음(로그 `[pinky1] 서빙 팔 jetcobot1 ...`). `mount`에는 팔이 지금 올라가 있는 로봇만 적으므로, 팔을 pinky2로 옮길 때는 등록부 `mount`를 `[pinky2]`로 고치고 기존 팔 구동부를 종료한 뒤, 2단계에서 `--mount pinky2`로 생성한 명령으로 다시 실행합니다. 3단계의 `robots:=pinky2`와 `poses:=pinky2:<실제 노드>:<방향>`도 함께 바꾸고, 4단계 액션 이름은 `/pinky2/serving_arm/arm_job`으로 확인합니다. `mount`에는 실물 팔이 지금 올라가 있는 로봇만 적습니다. 서빙은 `mount`와 상관없이 모든 로봇에 배정되므로(2026-12-21, T-154), 실물 팔 로봇만 받게 하려면 `serving_robots:=pinky1`을 줍니다. 기동 로그 `serving robots (SERVE, COLLECT): all`(또는 준 목록)로 확인
4. 연결 확인: `ros2 action list | grep serving_arm` 에 `/pinky1/serving_arm/arm_job`
5. 임무: `ros2 service call /fms/submit_task frybot_interfaces/srv/SubmitTask "{task_type: 'SERVE', table_id: 1, menu: 'FRIED'}"`
6. 결과: `grep -E "TASK_|ARM_" runs/<run_id>/events.csv`, pinky1 로그의 `docked at D1_STOP` 줄(남은 거리·옆 오차·방향 오차)
7. 비상 정지는 3장의 `ESTOP`. 구현상 팔 작업 중이면 팔 쪽 목표를 취소해 정지를 요청합니다. 실제 팔의 정지 여부·응답 시간은 실기기 시험에서 확인해야 합니다.

### 관제 → Master → 조리 팔 (작업 지시 20, 2026-12-01, 실기기 확인 필요)

배포(로봇·팔은 움직이지 않음, 팔 구동부와 로봇 스택이 꺼진 상태에서):

```bash
ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml --all --check
ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml --all --deploy
ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml jetcobot1 jetcobot2 jetcobot3 --deploy
```

팔 Pi 배포는 등록부 `role`별 패키지만 복사·빌드합니다(서빙 팔 `frybot_interfaces`·`frybot_mobile`, 조리 팔 `frybot_interfaces`·`frybot_arm`, 약 1분).

현장 기동 명령 출력(관제 PC, 실기기 도메인에서. 실행하지 않고 출력만):

```bash
export ROS_DOMAIN_ID=73
ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml jetcobot1 --arm-command --mount pinky1
ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml jetcobot2 --arm-command --cook-arm cook_arm_b
ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml jetcobot3 --arm-command --cook-arm cook_arm_a
```

명령 끝의 `fms_required:=true`는 작업을 받았을 때 관제 신호를 그때까지 한 번도 못 받았으면 3초 기다려 보고, 그래도 없으면 시작하지 않고 `FMS_LOST`로 돌려준다는 뜻입니다(구동부를 켠 때부터 세는 시간이 아님). 받은 적이 있는 신호가 끊긴 경우의 기준 `fms_timeout`과는 다른 값입니다. 관제 없이 **이 구동부만** 띄워 시험할 때는 `false`로 고쳐 칩니다. `real.launch.py`가 띄우는 Master 는 이 명령과 관계없이 늘 켜져 있습니다(2026-12-17, T-134).

출력된 한 줄을 각 팔 Pi(`ssh jetcobot@<주소>`)에서 사용자가 직접 실행합니다(팔이 움직임). 조리 팔은 자기 안과 관제 PC만 탐색합니다(`ROS_STATIC_PEERS=<관제 PC>`).

관제 PC(Master Controller 포함):

```bash
export ROS_DOMAIN_ID=73
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v06b robots_file:=$HOME/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml rviz:=false cooking:=true run_id:=YYYYMMDD_NN_real_cook_link
# 다른 터미널: 볶음밥 접수
ros2 service call /fms/submit_task frybot_interfaces/srv/SubmitTask "{task_type: COOK, menu: FRIED_RICE, table_id: 1}"
```

<!-- [수정 2026-12-11] 작업 지시 47 C-10: 2026-12-10(작업 지시 42)부터 셀 작업 하나 -->
기대 순서(`events.csv` 의 `COOK_STEP`): `cook_cell` COOK_FRIED_RICE(Master 가 자세 50개를 팔마다 보냄) → `COOK_READY`. 예전 5단계(STIR_FRY → STIR_ASSIST → STIR_FRY → PLATE → PLACE_HANDOFF)는 2026-12-11 작업 지시 48 E(T-115)로 지웠습니다. 한 팔이 없거나 끊기면 셀 작업이 `ARM_OFFLINE`으로 끝나고 COOK은 보류(`SUSPENDED`) + 관리자 알람.

### 실기기 매장 흐름: 접수 → 볶음밥 주문 → 서빙 → 회수 (작업 지시 21, 2026-12-01, 실기기 확인 필요)

시작 위치: pinky1 H1, pinky2 H2, pinky3 H3(충전소, 마커 전진 주차라 벽을 봄. 후진 도킹은 2026-12-17 삭제, T-133). 입구(안내 시작) B5, 음식 받는 곳·퇴식구 D1_STOP. 서빙·회수는 모든 로봇(2026-12-21 부터, T-154. 한 대만 맡기려면 `serving_robots:=pinky1`. jetcobot1 은 바닥).

1. 팔 3대: 위 '관제 → Master → 조리 팔' 절의 출력 명령을 각 팔 Pi 에서 실행(jetcobot1 서빙 팔, jetcobot2 cook_arm_b, jetcobot3 cook_arm_a).
2. 관제 PC:

```bash
export ROS_DOMAIN_ID=73
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v06b robots_file:=$HOME/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml rviz:=false store:=true guest_track_required:=false run_id:=YYYYMMDD_NN_real_store_flow
```

   로봇마다 카메라 허브와 마커 도킹 프로그램도 켭니다. 켜지 않으면 충전소로 돌아가지 못합니다(T-133). 명령은 아래 [카메라 허브와 마커 도킹](#카메라-허브와-마커-도킹-toolsmarker_dock-2026-12-16-작업-지시-64-실기기-확인-필요) 절에 있고, **도킹 프로그램은 명령을 받으면 로봇을 움직이므로** 그 절의 주의를 먼저 읽습니다.

3. 화면(관제 PC 브라우저): 관리자 http://localhost:8080/admin , 접수 http://localhost:8080/reception , 테이블 http://localhost:8080/table?id=N (관리자 명령은 관제 PC 에서만, 접수·주문·이용 종료는 다른 기기에서도 됨).
4. 순서와 기대 이벤트(`runs/<run_id>/events.csv`):

| 누를 것 | 기대 이벤트 |
| --- | --- |
| 접수 화면에서 인원 선택 | `CHECKIN`(배정 테이블) → `TASK_ASSIGN`(GUIDE) → B5 도착 `EVT_AT_START` → 테이블 정지 노드로 후진 안내 → `SEATED`(안내 도착, 테이블은 착석 확인 대기) |
| 손님이 앉음(자리 점유 카메라 3초) 또는 관리자 화면 테이블 카드 "착석 확인" | `SEAT_CONFIRMED`(`OCCUPANCY` 또는 `ADMIN`) → 테이블 `IN_USE`, 테이블 화면에 메뉴. 확인 전 주문은 `ORDER_REJECT`(2026-12-05, T-102) |
| 테이블 화면(배정 번호)에서 볶음밥 1 → 주문 | `ORDER` → `COOK_STEP`(cook_cell COOK_FRIED_RICE, 2026-12-10부터. 작업 지시 47에서 표 정정) → `COOK_READY` |
| (자동) 서빙 | `TASK_ASSIGN`(SERVE, pinky1) → D1_STOP `ARM_START` LOAD → `EVT_LOADED` → 테이블 `ARM_START` UNLOAD → `EVT_DELIVERED` → `RETURN_HOME` |
| 테이블 화면에서 이용 종료 | `END_USE` → `TASK_ASSIGN`(COLLECT, pinky1) → 테이블 `ARM_START` COLLECT_DISHES → `EVT_COLLECTED` → D1_STOP `ARM_START` RETURN_DISHES → `EVT_RETURNED` → `TABLE_AVAILABLE` |

5. 막혔을 때: 관리자 화면 알람(보류 임무 사유, 임무 요청 거절 `TASK_REJECTED`), `events.csv` 의 `TASK_SUSPEND`·`TASK_REJECT`·`ROUTE_FAIL`·`PLAN_FAIL`·`ARM_DONE`(result FAIL, reason NO_POSE·ARM_OFFLINE), 관제 런치 터미널의 `[pinkyN]` 로봇 로그(`could not fold the arm`, `NAV2_FAILED`), Master 로그(`sub-goal`·`sub-result`), 팔 Pi 터미널.

### 이동 없이 상태·부하를 관찰할 때

실제 위치와 방향을 맞춘 뒤 자동 홈 이동과 RViz를 끄고 기동합니다. 별도의 이동 명령은 보내지 않습니다.

```bash
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v001 robots:=pinky1,pinky2,pinky3 poses:=pinky1:W1:180,pinky2:W2:180,pinky3:W3:180 auto_home:=false rviz:=false
```

필요할 때 다른 터미널에서 RViz를 붙입니다(0장의 실기기 도메인 설정 적용).

```bash
ros2 launch frybot_bringup fleet_rviz.launch.py robots:=pinky1,pinky2,pinky3
```

전역 코스트맵 **표시**는 현재 기본 켬입니다. C6-C에서 켬/끔 각 3회 비교 시 끊김은 20/17건, 2초 초과는 8/7건으로 뚜렷한 차이를 확인하지 못해 사용자 결정으로 다시 켰습니다. 기동 시간 비교는 배터리 때문에 하지 않았습니다. 표시를 끄는 것과 Nav2 코스트맵 계산을 끄는 것은 다릅니다. 자세한 조건은 [C6 실측 기록](2026-11-19_REAL_TEST.md)의 C6-C절을 참고합니다.

`rviz_wait`는 C4에서 RViz 시작 직후 최대 7.8초 끊김이 관찰돼 기본 `false`로 복귀했습니다. 지연 시작을 비교하려는 경우에만 기동 명령에 `rviz_wait:=true rviz_wait_sec:=120`을 붙입니다.


### 그 밖의 실기기 명령

| 하려는 것 | 명령 |
|---|---|
| 로봇 쪽만 SSH로 기동 (관제 없이) | `ros2 launch frybot_bringup robots.launch.py map_id:=test_map_v001` |
| 로봇 한 대만 SSH로 기동 | `ros2 run frybot_bringup robot_remote pinky1 --map-id test_map_v001` |
| 예전 드라이버(`pinky_pro`)로 기동 | `ros2 run frybot_bringup robot_remote pinky1 --map-id test_map_v001 --arg drivers:=pinky_pro` |
| RViz만 따로 띄우기 (`robots`를 비우면 등록된 로봇 전부) | `ros2 launch frybot_bringup fleet_rviz.launch.py robots:=pinky1,pinky2,pinky3` |
| 로봇을 노드에 놓고 자세 다시 맞추기 (임시 도구, `test_map_v001`만) | `python3 scripts/relocalize.py pinky1:B1 pinky3:A1 --send` |
| Pinky 안에서 직접 기동 | `ros2 launch frybot_mobile robot.launch.py robot_id:=pinky1 map_id:=test_map_v001` |
| Pinky 안에서 드라이버만 기동 (로봇 모델·라이다·모터·배터리, Nav2·제어기 없음. 수동 조종·센서 점검용, 2026-11-24) | `ros2 launch frybot_mobile bringup.launch.py robot_id:=pinky1` (`robot.launch.py`와 함께 띄우지 않음. 종료는 Ctrl-C) |
| 키보드 수동 조종 (관제 PC, 위 드라이버가 떠 있을 때) | `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/pinky1/cmd_vel -p speed:=0.08 -p turn:=0.5` |

### 상태 확인

| 확인할 것 | 명령 |
|---|---|
| 로봇 상태 보고 | `ros2 topic echo /fleet/robot_status --once` |
| 라이다 주기 | `ros2 topic hz /pinky1/scan` |
| Nav2 기동 여부 (`active`면 정상) | `ros2 lifecycle get /pinky1/bt_navigator` |
| 관제 생존 신호 (5 Hz) | `ros2 topic hz /fms/heartbeat` |
| 바퀴 허용 신호 (10 Hz, 2026-12-17) | `ros2 topic echo /pinky1/drive_ok` |
| 통행 허가 | `ros2 topic echo /fms/traffic_grant` |
| 배터리 | `ros2 topic echo /pinky1/battery/percent --once` |
| IMU 주기(30 Hz)와 값 (기본 켬, 사용자 결정 2026-12-15. 끄기 `imu:=false`. 실기기 확인 필요) | `ros2 topic hz /pinky1/imu_raw`, `ros2 topic echo /pinky1/imu_raw --once` |
| <!-- [수정 2026-12-11] 작업 지시 47 B(T-108) --> 관제가 본 배터리(원값·판단값=최근 60초 상위 10 %·충전·낮음, 1초마다) | `column -s, -t < runs/<run_id>/battery.csv \| tail`, 요약 `ros2 run frybot_control analyze_run runs/<run_id>` |
| <!-- [수정 2026-12-11] 작업 지시 47 E --> 서빙 팔 구동부 확인 (실물 `serving_arm_driver` 또는 대역 `serving_arm_sim`) | `ros2 action list \| grep /pinkyN/serving_arm/arm_job` |
| <!-- [수정 2026-12-11] 작업 지시 47 D(T-110) --> 서빙 팔 상태 보고 (2 Hz, 없으면 관리자 화면 "서빙 팔 연결 안 됨", 재배포 뒤) | `ros2 topic echo /pinkyN/serving_arm/status --once` |
| 로봇의 런치 로그 (Pinky 안에서) | `tail -f ~/.frybot/robot_launch.log` |

### 손님 추적 AI 서버 (2026-11-24, 실기기 안내 주행 확인 필요)

Pinky 카메라 영상을 관제 PC(노트북)가 직접 받아 YOLO로 사람을 찾고 `GUEST_TRACK`을 `central_control`(:8100)로 보냅니다. 처음 한 번 `python3 -m venv ~/venv/yolo && ~/venv/yolo/bin/pip install ultralytics`로 가상 환경을 만듭니다(2026-11-24: ultralytics 8.4.218, torch 2.15 + CUDA). 가중치는 `~/.frybot/models/`에 처음 실행 때 내려받습니다.

| 상황 | 명령 |
| --- | --- |
| Pinky에서 카메라 송신 (로봇에 배포 뒤) | `ros2 launch frybot_mobile camera_streamer.launch.py` (기본 640×480 15 fps·품질 70, TCP 8554) |
| 관제 PC에서 손님 추적 (등록부의 모든 로봇) | `ros2 launch frybot_ai guest_tracker.launch.py` |
| 일부 로봇만 / 회전 지정 | `... cameras:=pinky1=192.168.0.9,pinky2=192.168.0.29@180` |
| 추적기 바꾸기 (시험 C) | `... tracker:=botsort` / `tracker:=bytetrack` (기본 `botsort_reid`) |
| 모델 바꾸기 | `... model:=yolo11s.pt` / `model:=yolo26s.pt` (기본 `yolov8s.pt`) |
| 관제 없이 화면만 | `... central_url:=none` |
| 모델 비교용 원본 프레임 녹화 | `... record:=<폴더>` (`<폴더>/pinky1/NNNNNN.jpg`, `frames.csv`) |

- 확인 화면: http://127.0.0.1:8095 (주황 상자가 손님, 거리 표시), 결과 JSON: http://127.0.0.1:8095/detections
- pinky1·2·3 카메라는 거꾸로 달려 있어 기본 `rotate:=180`입니다(2026-11-24 세 대 화면 확인). 로봇마다 다르면 등록부에 `camera_rotate: cw` 등을 적습니다.
- 손님 고정: 안내 시작 때 가장 앞 사람으로 고정, 자리 안내 완료 때 해제. `central_control`이 `ai_guides_url`(기본 `http://127.0.0.1:8095/guides`, `none`이면 끔)로 목록을 보냅니다.
- 세 대를 30 fps·품질 93으로 보내면 Wi-Fi가 약한 로봇에서 수 초 지연이 쌓였습니다(2026-11-24). 지연이 보이면 로봇에서 `ss -tni sport = :8554`의 Send-Q(송신 대기)를 봅니다.
- 카메라 스트림에는 한 번에 하나만 붙습니다. `guest_tracker`가 붙어 있으면 다른 뷰어는 연결되지 않습니다.

### 카메라 허브와 마커 도킹 (`tools/marker_dock`, 2026-12-16 작업 지시 64, 실기기 확인 필요)

로봇에서 실행합니다. 런치가 띄우지 않고 배포 목록에도 없어 파일을 따로 두고 손으로 켭니다.

> **주의:** 아래 터미널 2는 실제 도킹을 켭니다. 관제와 `mobile_controller`가 이미 떠 있으면 그 명령에 바로 반응해 로봇이 움직일 수 있습니다. 화면만 확인할 때는 터미널 1만 켭니다.

```bash
# 터미널 1: 전면 카메라 허브(카메라는 이 프로그램만 엶, 영상은 TCP 8554)
python3 camera_hub.py
# 터미널 2: 마커 도킹 프로그램. ROBOT_ID 는 꼭 줌
CAMERA_HUB=1 ROBOT_ID=pinky2 python3 aruco_dock_counter.py
```

- **도킹 프로그램을 켜지 않으면 로봇이 충전소에 들어가지 못합니다.** 홈 앞 노드(A5·C3·B5)에서 멈추고 관리자 화면에 "도킹 프로그램 꺼짐" 알람이 뜹니다. 통로를 막으므로 프로그램만 꺼져 있었으면 켜기만 하면 되고, 환경변수로 껐으면 값을 되돌린 뒤 `mobile_controller`도 다시 켜야 합니다(기동 때 읽음). 그다음 홈 복귀나 재시도를 누릅니다. 도킹 중 실패·시간 초과는 홈 앞이 아니라 들어가던 자리에 설 수 있고 "마커 도킹 실패" 알람이 뜹니다(2026-12-17, T-133, 실기기 확인 필요). 조리대는 도킹 프로그램이 꺼져 있으면 원래 도킹으로 들어가고, 도킹 중 실패하면 거의 움직이지 않았고 벽 가까이에서 끊긴 것도 아닐 때만 원래 도킹으로 이어 갑니다.
- `camera_streamer.launch.py`와 함께 켜지 않습니다(카메라 충돌).
- `ROBOT_ID`를 빼면 전역 토픽을 써서 새 `mobile_controller`의 도킹 명령을 받지 못합니다(경고가 나옴).
- 도킹 명령을 직접 보낼 때는 `/<로봇>/dock/cmd`에 `dock <마커>`, `stop`을 보냅니다. **`dock`은 로봇을 움직입니다.**
- 바퀴를 움직이지 않는 확인 순서와 환경변수: [tools/marker_dock/README.md](../tools/marker_dock/README.md)

### 세 대 20분 시나리오 (`scripts/fleet_run.py`, 2026-12-16 작업 지시 67, 20분 전체는 실기기 확인 필요)

녹화, 카메라 허브, 관제·로봇 프로그램, 도킹 프로그램을 순서대로 켜고, 안내·서빙·회수를 겹치게 내면서 감시·기록합니다. **20분은 새 임무를 내는 시간**이고, 그 뒤 남은 임무를 마치고 모두 홈으로 돌아갑니다. 주행과 마커 도킹은 실기기이고, 서빙 팔은 대역이며, 조리·매장·손님 동행 확인은 끕니다.

**`dock`과 `full`은 `go`를 치면 로봇이 움직입니다.** `go`를 치기 전 조건:

- 로봇이 홈에서 벽을 보고 서 있음(도구가 보고된 자세와 라이다 스캔으로도 확인).
- 앞 단계가 통과함(`ready` → `dock` → `full`).
- 현장 담당자가 로봇 옆에서 **즉시 손으로 세우거나 전원을 끌 준비**가 됨. 통신이 끊기면 아래 정지 명령이 닿지 않을 수 있습니다.

```bash
# 실행 폴더 이름(날짜_순번). 이미 있는 폴더면 시작하지 않으므로 단계마다 새 이름
DAY=$(date +%Y%m%d)
# 1) 켜고 확인만. 도구는 주행·도킹 임무를 내지 않음. Enter 를 치면 끔
python3 scripts/fleet_run.py real --stage ready --run-dir runs/${DAY}_11_ready
# 2) 한 대씩 조리대와 충전소에 도킹(한 대만: --robots pinky1)
python3 scripts/fleet_run.py real --stage dock --run-dir runs/${DAY}_12_dock
# 3) 20분 시나리오
python3 scripts/fleet_run.py real --stage full --run-dir runs/${DAY}_13_full
# 전체 정지 요청(다른 터미널)
python3 scripts/fleet_run.py estop
# 도구가 죽어 로봇에 프로그램이 남았을 때(설정 파일의 로봇 전부)
python3 scripts/fleet_run.py cleanup
# 로봇 없이: 빠른 모의 / 시뮬(도메인 74)
python3 scripts/fleet_scenario.py --runs 1
python3 scripts/fleet_run.py sim --run-dir archive/sim_runs_$(date +%F)/${DAY}_01_fleet
```

`ready`도 관제·로봇·도킹 프로그램을 띄우므로, 같은 도메인의 다른 명령(관제 화면 등)을 받으면 로봇이 움직일 수 있습니다.

정지 방법과 확인 범위:

| 방법 | 하는 일 | 하지 않는 일 |
|---|---|---|
| `estop` | 도메인 73의 `/fms/command`에 `ESTOP ALL`을 보내고(최대 5번) 관제가 받으면 끝남 | 로봇이 섰는지 확인, 도킹 프로그램에 직접 `stop` |
| 실행 중인 도구의 자동 정지·Ctrl-C | `ESTOP ALL` 뒤 관제의 `all_stopped`를 확인하고, 도킹 중이면 `stop`을 다시 보내고, 듣지 않으면 SSH로 도킹 프로그램을 끔 | 통신이 끊겼을 때의 정지 보장 |
| `cleanup` | 설정 파일의 **모든** 로봇에 SSH로 접속해 프로그램을 끔(`--robots`로 한 대만 돌렸어도 같음) | 비상 정지를 대신하지 않음 |

- **마커 도킹 중에 관제 PC나 통신이 끊기면 로봇이 스스로 서지 않고 계속 움직일 수 있습니다. 기다리지 말고 바로 손으로 세웁니다.** 2026-12-17에 끊기면 약 1초 뒤 서도록 고쳤지만(T-131) 로봇 배포와 실기기 확인 전이므로 이 주의는 그대로 지킵니다. (도킹 프로그램의 동작 제한은 70초이지만 안전 시간이 아닙니다.)
- 도구가 전체 정지를 요청하는 조건: 로봇 상태 보고가 5초 넘게 없음(2026-12-16 사용자 결정, 이전 2초. 2초를 넘으면 알림만), 운전 중 관제 상태가 2초 넘게 없음, 두 로봇 몸체 사이 간격이 1 cm 미만(2026-12-17 사용자 결정, 이전에는 중심 사이 14 cm 미만. 1 cm 이상 3 cm 미만은 알림만. 같은 쌍은 4 cm 이상 벌어진 뒤에 다시 알림. 보고된 위치·방향과 `nav2_store.yaml`의 footprint로 계산하고 방향을 모르면 가장 먼 모서리 12.7 cm 원으로 봄, T-132), 로봇 온도 85 ℃ 이상, 지금 주파수 제한(`0x2`)·스로틀(`0x4`) 중이거나 시작 뒤 그 이력(`0x20000`·`0x40000`)이 새로 생김. 온도 상한 표시(`0x8`, 이력 `0x80000`)는 로봇마다 한 번 알리기만 하고, 처음 뜬 때와 온도를 `report.md`·`result.json`(`heat`)에 남깁니다(2026-12-17 사용자 결정, T-136. 전에는 이것으로도 전체 정지).
- 새 임무만 멈추는 조건: 임무 보류, 온도·속도 제한 값이 비거나 30초 넘게 끊김, 위치를 모르는 로봇이 있음. `full`은 남은 임무와 복귀를 이어가고, 600초 안에 끝나지 않으면 전체 정지를 요청합니다. `dock`은 바로 끝내고 정리합니다(정리할 때 전체 정지). 자동으로 다시 시작하지 않습니다.
- IMU는 켠 채로 주행합니다(2026-12-17 사용자 결정, 전에는 이 도구만 `imu:=false`). 2026-12-16 세 대 주행의 CPU·온도는 IMU를 끈 값이라, 비교할 때 이 차이를 함께 적습니다(`pinky_imu`는 2026-12-15 실측에서 코어 하나의 9~11 %). 세 대의 `imu_raw` 약 30 Hz는 실기기 확인 필요.
- 조리대 마커 도킹은 v08에서는 D1_IN에 온 뒤, v07에서는 A1·B1에서 벽 쪽으로 방향을 맞춘 뒤 시작합니다(T-128, T-135). v08은 도킹이 실패하면 원래 도킹으로 이어 가지 않고 멈춥니다. 조리대에 이미 도킹한 로봇이 다음 서빙을 받으면, 조리대 한 노드 경로를 움직이지 않고 도착으로 처리해 적재 단계로 넘어갑니다(실기기 확인 때 적재는 서빙 팔 대역. 로그 `already parked at D1_STOP`, T-129).
- 실기기 확인(2026-12-16): 세 대 모두 조리대·충전소 마커 도킹 완료(`runs/20261216_02_dock_pinky1`, `03_dock_pinky23`). 세 대 20분 연속 주행은 아직 확인하지 못함: 04는 상태 보고 끊김, 05는 임무 보류 뒤 사용자 중단, 06은 pinky2의 온도 속도 제한 이력(`0x80000`)으로 시나리오 약 84초에 전체 정지(T-129).
- 설정(시간, 테이블 순서, 공유기, 등록부, 정지 기준): `scripts/fleet_scenario_v08.yaml`(기본, 지도 `test_map_v08`. 2026-12-17 사용자 결정). 예전 v07로 돌리려면 `--config scripts/fleet_scenario_v07.yaml`을 붙입니다. 두 파일은 지도만 다르고, 쓴 지도는 `result.json`의 `map_id`에 남습니다.
- 기록: `report.md`(임무·겹침·CPU·통신 표), `timeline.png`, `timeline.csv`, `probe.jsonl`, 천장 영상 `camera_*.mp4`

## 3. 관제 화면과 이동 명령

| 화면 | 주소 |
|---|---|
| 관리자 (통합 관제, 테이블·주문, 알람·이력, 설정) | http://localhost:8080/admin |
| 입구 접수 | http://localhost:8080/reception |
| 테이블 주문 | http://localhost:8080/table?id=1 |
| 손님 시뮬레이터 (가상 매장 시뮬에서만) | http://localhost:8090 |

다른 기기에서는 `localhost` 대신 관제 PC 주소를 씁니다. 실기기의 관리자 명령은 기본으로 관제 PC에서만 허용하며, 다른 기기의 명령에는 런치에서 설정한 `admin_token`을 `X-Admin-Token` 헤더로 전달해야 합니다. 접수와 테이블 주문은 가상 매장(`proto`)에서만 동작합니다.

이동 명령은 관리자 화면의 운영 지도에서 로봇과 목적 노드를 고르고 **이동 명령**을 누릅니다. 터미널에서는:

```bash
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"MOVE_TO_VERTEX","target":"pinky1","arg":"B5"}' http://localhost:8080/api/admin/operations
```

개별 로봇 비상 정지와 재개(관제 PC에서 실행):

```bash
# pinky2 비상 정지
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"ESTOP","target":"pinky2"}' http://localhost:8080/api/admin/operations
# 정지 원인을 확인하고 주행을 재개할 때
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"RESUME","target":"pinky2"}' http://localhost:8080/api/admin/operations
```

C6-B에서 개별 비상 정지 시 odom 정지까지 0.34~0.41초가 측정됐습니다. 이는 당시 조건의 실측이며 모든 조건의 정지 시간을 보장하는 값은 아닙니다.

<!-- [수정 2026-12-05] 작업 지시 32 R05-05~07: 전체 비상 정지 뒤 조리 재개 절차 -->
전체 비상 정지와 조리 재개(2026-12-05 T-96·T-97, 실기기 확인 필요). 관리자 화면 머리줄의 **전체 비상 정지**·**전체 재개** 버튼과 같습니다.

```bash
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"ESTOP","target":"ALL","arg":"admin"}' http://localhost:8080/api/admin/operations
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"RESUME","target":"ALL"}' http://localhost:8080/api/admin/operations
# 현장 확인 뒤 조리 임무 하나를 멈춘 공정부터 다시(또는 CANCEL_TASK)
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"RETRY_TASK","target":"C0001"}' http://localhost:8080/api/admin/operations
```

1. 전체 재개는 그 전체 정지가 세운 로봇만 풀고 로봇 임무만 이어 갑니다. 조리는 자동으로 다시 시작하지 않고 보류(`E_STOP`)로 남으며, 응답에 "조리 보류 유지 N건(확인 뒤 RETRY_TASK: <임무> <멈춘 공정>)"이 붙습니다. 관리자 화면 알람은 "조리 임무 <임무> 중단 (멈춘 공정 <공정>) — 팔 자세·주걱·접시 확인 뒤 재시도(RETRY_TASK) 또는 취소"입니다. 보류된 조리가 잡은 팔·웍·받는 곳 칸은 그대로 잡혀 있어 다른 조리가 그 팔을 쓰지 않습니다.
2. 조리 임무를 재시도하기 전에 현장에서 확인·정리합니다.
   - 두 팔이 서로·웍과 닿아 있지 않은지. 볶음밥 도구 동작 도중 멈췄으면 오른팔이 도구를 쥔 채 웍 근처에 있을 수 있으니, 도구를 손으로 빼 거치대에 두고 아래 6번(대기 자세 복귀) 뒤 재시도(예전 5단계의 젓기 `STIR_ASSIST` 는 2026-12-11 작업 지시 48 E 로 지움)
   - 담기·내놓기(`PLATE`·`PLACE_HANDOFF`)에서 멈췄으면 접시가 어디 있는지 보고, 받는 곳에 반쯤 놓인 접시는 치우거나 바로 놓음(재시도하면 그 공정을 다시 함). 정지 중 그 공정이 끝났다는 결과가 왔으면 재시도는 다음 공정부터이고, 마지막 공정(내놓기)이 끝난 경우는 팔이 움직이지 않고 조리 완료(READY)만 냄
   - 웍 안 음식 상태. 버릴 것이면 재시도 대신 `CANCEL_TASK`(내놓기를 보낸 뒤 취소하면 받는 곳 칸은 비우지 않으므로 접시를 치운 뒤 관리자가 확인)
3. 재시도가 "팔 정지 결과 대기 중"으로 거절되면 팔 작업의 정지 결과가 아직 오지 않은 것입니다. 결과가 오거나 전체 정지 후 10초(`COOK_CANCEL_WAIT`)가 지나면 받습니다. 10초가 지나도록 결과가 없었으면 기록에 `COOK_STOP_WAIT`이 남으니 팔 구동부·Master 가 살아 있는지 먼저 봅니다.
   <!-- [수정 2026-12-14] 작업 지시 54(T-122) -->
   조리 임무가 사유 `SHUTDOWN`으로 보류됐으면 조리 팔 구동부나 Master 가 종료 신호로 꺼진 것입니다(팔은 그 자리에 섬). 구동부를 다시 띄우고 관리자 화면 "연결 두절"이 풀린 뒤 `ARM_RECOVER`(대기 자세로) → `RETRY_TASK` 순서로 이어 갑니다(T-122).
4. 서빙 팔(로봇의 LOAD·UNLOAD) 작업을 정지로 취소했으면 전체 재개 뒤 그 작업의 정지 결과가 올 때까지(최대 10초) 로봇 임무 재개를 미룹니다. 응답·기록은 "팔 정지 결과 대기"(`ARM_STOP_WAIT`)·`ARM_STOP_RESULT`(2026-12-11 작업 지시 48 B, T-112). 정지가 풀린 뒤에도 로봇이 같은 목적지로 `E_STOP` 결과를 20초 넘게 돌려주면 임무를 보류하고 알람 `ESTOP_STUCK`(T-111): 로봇 생존 신호·정지 목록을 확인한 뒤 `RETRY_TASK`.
5. 전체 정지 중에는 개별 `RESUME`·`RETRY_TASK`가 "전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요."로 거절됩니다.
6. <!-- [수정 2026-12-11] 작업 지시 47 C-1 --> 볶음밥 도구 동작(`COOK_FRIED_RICE`, 2026-12-10부터 기본)은 재시도하면 처음 자세부터 다시 합니다. 그래서 두 팔이 대기 자세(`cook_arm_poses.yaml`의 `base`, 관절마다 3도 미만)에 있을 때만 받고, 아니면 "먼저 '대기 자세로'(ARM_RECOVER)를 누르세요. (<팔> 대기 자세에서 N도 벗어남)"로 거절합니다. 관절값(`/cook_arm_a/joint_states`·`/cook_arm_b/joint_states`)이 3초 넘게 안 오면 "관절값 보고 없음"으로 거절. 순서: 현장 확인 → 아래 `ARM_RECOVER ALL` → `RETRY_TASK`. 두 팔·웍 간섭 검사는 없음(실기기 확인 필요)

<!-- [수정 2026-12-05] 작업 지시 35 B·C: 관리자 화면 버튼과 조리 팔 대기 자세 복귀 -->
관리자 화면에서는 통합 관제의 대상 목록에서 **튀김 로봇팔**·**웍 로봇팔**을 고르면, 보류된 조리의 사유·멈춘 공정과 **재시도**·**취소** 버튼이 상세에 나옵니다(2026-12-05 작업 지시 35, 확인 대화상자 뒤 전송, 거절 문구는 화면 위 알림).

조리 팔 대기 자세 복귀(`ARM_RECOVER`, 2026-12-05 작업 지시 35, 실기기 확인 필요). 팔이 공정 중간 자세에 멈춰 있을 때 기본 자세(`base`)로 되돌립니다. 관리자 화면 조리 팔 상세의 **대기 자세로**(그 팔)·**두 팔 대기 자세로**(`ALL`)와 같습니다.

```bash
curl -s -X POST -H 'Content-Type: application/json' -d '{"command":"ARM_RECOVER","target":"ALL","arg":"admin"}' http://localhost:8080/api/admin/operations
```

1. 먼저 손으로 확인·정리합니다: 오른팔이 쥔 주걱은 빼 둡니다(복귀는 그리퍼를 먼저 열어 쥔 것이 그 자리에 떨어짐), 받는 곳·웍 위 접시를 치우고 팔 주변에 사람·물건이 없는지 봅니다.
2. 복귀는 지금 자세에서 기본 자세로 관절을 곧게(속도 20) 움직이며, 두 팔끼리·웍과의 간섭은 검사하지 않습니다. 2026-12-05 실기기에서 사람이 두 번 손으로 기본 자세로 되돌렸을 때는 닿지 않았지만, 이 명령의 실물 동작은 아직 확인하지 않았습니다. 간섭이 걱정되면 `ALL` 대신 한 팔씩 보냅니다.
3. `ALL`은 오른팔(`cook_arm_a`)이 끝난 뒤 웍 팔(`cook_arm_b`)을 보냅니다. 앞 팔이 실패하면 뒤 팔은 보내지 않습니다(`SKIPPED`). 결과는 관리자 화면 "대기 자세 복귀" 줄과 기록 `ARM_RECOVER`.
4. 거절: 팔이 작업 중, 그 팔을 잡은 조리가 진행 중(`IN_PROGRESS`), 전체 정지 중(전체 재개 먼저), 이미 복귀 중, <!-- [수정 2026-12-11] 작업 지시 47 C-6 --> 다른 팔이 작업 중("<팔> 작업 중: 다른 팔 작업이 끝난 뒤 다시", 예: 튀김 중 웍 팔 복귀). 보류된 조리는 받으며, 복귀 뒤에도 보류 그대로입니다(그 사이 `RETRY_TASK`는 "조리 팔 복귀 중"으로 거절). 이어서 할지 버릴지는 위 2번처럼 확인한 뒤 `RETRY_TASK` 또는 `CANCEL_TASK`.
5. 복귀 중에도 정지 목록·생존 신호 끊김·`ESTOP ALL`로 팔은 그 자리에 섭니다.

| 확인할 것 | 명령 |
|---|---|
| 관제 상태(JSON) | `curl -s http://localhost:8080/api/state` |
| 지도 목록 | `curl -s http://localhost:8080/api/maps` |
| 최근 이벤트 | `curl -s http://localhost:8080/api/events` |

`test_map_v001`의 노드: `A1`~`A8`, `B1`~`B7`, `C1`~`C3`, `W1`~`W3`과 중간 노드(`B4_B5` 등). 출발 노드는 pinky1 `W1`, pinky2 `W2`, pinky3 `W3`입니다.

### 사고와 사고 종료 (2026-12-17 작업 지시 78, T-139, I/F 승인 전, 실기기 확인 필요)

관리자 화면(`http://localhost:8080/admin`)에서 로봇을 고르고 "사고"를 누르면 로봇이 서고 그 자리가 막힙니다. 바닥과 사람을 확인한 뒤 "사고 종료"에 처리자와 메모를 적으면 풀립니다. 그 전에는 재개·전체 재개·재시도·재할당·홈 복귀·이동 명령이 모두 거절됩니다.

```bash
# 화면을 못 쓸 때
ros2 service call /frybot/admin frybot_interfaces/srv/AdminCommand "{command: INCIDENT, target: pinky1, arg: '넘어짐'}"
ros2 service call /frybot/admin frybot_interfaces/srv/AdminCommand '{command: INCIDENT_END, target: pinky1, arg: "{\"by\": \"처리자\", \"memo\": \"바닥 닦음\"}"}'
```

- 음식을 싣고 있던 서빙은 종료할 때 취소됩니다. 로봇 위 음식을 치우고 재조리 여부는 사람이 정합니다.
- 관제를 껐다 켜도 잠금이 남습니다. "사고 기록 파일을 읽지 못해 모든 로봇을 잠금"이 뜨면 로봇마다 사고 종료를 합니다.
- 재개·전체 재개·사고 종료로 로봇이 움직일 때는 "다시 움직입니다."가 먼저 나옵니다(최대 2초).

#### 자동 충돌 감지 (2026-12-17 작업 지시 82, T-140, I/F 승인 전, 실기기 확인 필요)

기본 `collision:=log`는 로봇 로그에 `충돌 판정 COLLISION:<번호>:<크기>:<쪽>:<거리 cm> 강함(회전 5.1 rad/s) 기록만`처럼 남깁니다. `collision:=stop`이면 강한 충격과 넘어짐에만 로봇이 바로 서고 알람이 뜹니다(2026-12-17 작업 지시 85, T-149).

- 세기: 5~11 m/s² 는 "약함"(기록만), 11 이상은 "강함", 45도 넘게 0.5초 기울면 "넘어짐". 손으로 친 두 번의 값으로 정한 추정입니다.
- 로봇끼리 천천히 닿은 것은 잡지 못합니다.
- 로봇을 들어 옮길 때는 먼저 정지를 누릅니다. 그러면 기울여도 기록만 남습니다.
- 의심값의 원본은 로봇의 `~/.ros/imu_hits.csv`에 남습니다(합쳐 4 MB 까지).

- "사고 … 자동 감지": 위의 사고와 같습니다. 처리자와 메모로 종료합니다.
- "충돌 확인 필요": 충격은 있었는데 라이다에 가까운 물체가 없을 때입니다. 로봇을 보고 "사고"나 "이상 없음"을 누릅니다. "이상 없음"이면 하던 일을 이어 갑니다.

```bash
# 화면을 못 쓸 때의 "이상 없음"
ros2 service call /frybot/admin frybot_interfaces/srv/AdminCommand "{command: INCIDENT_CLEAR, target: pinky1}"
```

## 4. 시뮬레이션

### 가상 매장 (`proto`, 접수부터 서빙까지)

터미널 1:

```bash
ros2 launch frybot_bringup sim.launch.py
```

터미널 2:

```bash
ros2 run frybot_sim scenario --scenario demo
```

- 시나리오는 `demo`(약 4분), `normal`, `rush`, `single`입니다.
- `map_id`를 생략하면 `proto`입니다.

### 실측 지도 (노드 간 이동만)

```bash
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v001
```

- 관제와 가상 로봇 3대, 그 지도만 표시하는 RViz가 뜹니다. 매장·손님·조리 팔·AI 서버와 8090 화면은 뜨지 않습니다.
- 이동 명령은 3장과 같습니다.
- 자세를 직접 움직이는 방식이라 Nav2·라이다·AMCL을 거치지 않고, 소요 시간이 실기기와 다릅니다.
- 다른 지도: `map_id:=test_map_v002`

<!-- [수정 2026-12-01] v06b 실측 지도 매장 시뮬 -->
### 실측 지도 매장 시뮬 (`test_map_v06b`, 2026-12-01)

실기기와 같은 지도·로드맵·출발 위치(H1~H3)에서 접수 → 안내 → 주문 → 조리 → 서빙 → 이용 종료 → 식기 회수(D1_STOP 반납)까지 돌립니다. 지도의 `roadmap.json` 에 `store` 키가 있으면 매장 기능이 켜집니다.

```bash
# 터미널 1
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v06b run_id:=<실행 이름> scenario_name:=demo
# 터미널 2
ros2 run frybot_sim scenario --scenario demo
ros2 run frybot_control analyze_run runs/<실행 이름>
# 끝나면 실행 폴더를 archive/sim_runs_<날짜>/ 로 옮김
```

- 화면: 관리자 http://localhost:8080/admin (실측 지도 위에 테이블·조리 팔·손님), 손님 시뮬레이터 http://localhost:8090, 접수 http://localhost:8080/reception, 테이블 http://localhost:8080/table?id=1
- 테이블 배치는 가정입니다. 좌석 구역은 v06b pgm 의 장애물 사각형이고, 테이블 번호는 `proto` 를 180도 돌린 배치입니다. 정지 노드: T1 B2, T2 A2, T3 A2·B2, T4 A4·B4, T5 B4, T6 A4.
- 음식 받는 곳(튀김·웍)과 퇴식구는 모두 `D1_STOP` 입니다.
- 예전 구성(노드 간 이동만): `store:=false`
- 실기기(`real.launch.py`)에서는 켜지지 않습니다(`store_ops`·`cooking` 기본 거짓).

<!-- [수정 2026-12-15] 작업 지시 59: 단계별 음성·표정·LED -->
<!-- [수정 2026-12-16] 작업 지시 63: LCD 는 안내 시작·서빙 완료에만 -->
<!-- [수정 2026-12-16] 작업 지시 66: 자리 도착 문구, 화면 동안 서 있기 -->
### 단계별 음성 안내·LCD 표정·LED (`voice`, 2026-12-15, LCD는 2026-12-16 변경·실기기 확인)

```bash
# 시뮬: 관제 안내 + 이 PC 스피커(기본으로 켜짐)
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 run_id:=<실행 이름>
# 소리와 안내를 끄고 띄우기(real.launch.py 도 같음)
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 voice:=false run_id:=<실행 이름>
# 소리 대신 기록으로 확인(다른 터미널)
ROS_DOMAIN_ID=74 ros2 topic echo /voice_event
# 실기기: PC 소리 + 원격 기동한 로봇의 표정·LED. 먼저 로봇에 배포(--deploy)해야 표정·LED가 나옴
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v07 ...
# 소리만 확인: 안내 이름 하나 보내기
ros2 launch frybot_voice voice.launch.py
ros2 topic pub --once /voice_event std_msgs/msg/String "{data: 'serve_arrive'}"
# 로봇 한 대의 LCD·LED만 바꿔 보기(로봇에서 expression:=true 일 때)
# guide_follow: happy 1회 뒤 "저를 따라와주세요!", guide_resume: 문구만
# guide_arrive: "좋은 시간 보내세요!" 2초 뒤 꺼짐
# serve_arrive: happy 1회 뒤 꺼짐, 표의 나머지 안내(go_home 등): LCD 꺼짐
ros2 topic pub --once /voice_event std_msgs/msg/String '{data: "{\"event\": \"guide_follow\", \"robot_id\": \"pinky1\", \"speak\": false}"}'
ros2 topic pub --once /voice_event std_msgs/msg/String '{data: "{\"event\": \"go_home\", \"robot_id\": \"pinky1\", \"speak\": false}"}'
```

- LCD 는 평소 꺼져 있고 로봇의 `robot_expression`이 직접 그립니다(2026-12-16 작업 지시 63). 자기 `robot_id`가 든, 표에 있는 안내를 받은 때만 바뀝니다. 관제 생존 신호(`/fms/heartbeat`)가 3초(`robot_expression`의 `fms_timeout`, 0 이하면 감시 안 함) 넘게 끊기면 꺼집니다(2026-12-17 작업 지시 68, 실기기 확인 필요). 관제를 켰다 끈 뒤 손으로 보낸 문구도 보낸 때부터 약 3초 뒤 꺼집니다
- 입구에 도착하면 필요한 경우(손님 쪽 -90도에서 25도 넘게 벗어났고 옆 자리를 잡았을 때) 돈 뒤 happy 를 재생합니다(v08, 2026-12-21 작업 지시 93, PC·시뮬 확인, 실기기 확인 필요). 안내 시작에서 4.5초(happy 3.4초 + 문구 1초 + 전달 지연), 자리 도착에서 2초 동안 관제가 로봇을 세워 둡니다(2026-12-16 작업 지시 66, 시작은 12-21에 3.5 → 4.5). 화면이 끝났는지는 확인하지 않습니다. 시간은 런치 인자 `guide_start_hold:=`·`guide_arrive_hold:=`로 바꾸고, 도착 문구를 보이는 시간은 `expressions.py`의 `TIMED_STILLS`를 함께 맞춥니다
- `guide_resume`은 손님을 만난 뒤(`AT_START`) 자리 도착(`ARRIVED`) 전에 보류된 안내 임무를 재개할 때만 나옵니다. 입구에서 서 있던 중이어도 happy 없이 문구만 띄웁니다. 자리 도착 뒤의 재개는 `idle`이라 도착 문구와 음성을 다시 내지 않고 남은 대기만 이어 갑니다. 손님을 기다리며 잠깐 선 것(`PAUSED_GUEST`)은 새 안내 없이 문구가 그대로 남습니다
- `pinky_emotion`의 `emotion_server`는 띄우지 않습니다. 손으로 함께 띄우면 두 프로그램이 LCD 를 같이 써 화면이 깨질 수 있습니다
- 문구나 표정 그림을 바꾸려면 `frybot_voice/lcd/make_images.py`를 고쳐 PC 에서 돌린 뒤 빌드·배포합니다
- LCD 화면·LED 색은 `frybot_voice/frybot_voice/expressions.py`의 표에서, 단계별 안내는 `frybot_control/voice_events.py`의 표에서 바꿉니다
- 예전 `voice_robot_id:=` 인자는 지웠습니다(주어도 무시됨)
- 기본값은 `true`입니다(2026-12-15 사용자 결정, 이전 `false`). 실기기에서는 원격 기동한 로봇의 LCD·LED 노드도 함께 켜지고, `voice:=false`면 이 런치가 관제 안내·`voice_player`·로봇의 LCD·LED 노드를 띄우지 않습니다(따로 띄운 노드에는 적용되지 않음). `gazebo.launch.py`도 `sim.launch.py`를 쓰므로 소리가 납니다(끄기: `voice:=false`)

<!-- [수정 2026-12-05] 작업 지시 28 10.3: 자리 점유 기반 안내 -->
### 자리 점유 기반 안내 (`occupancy_guide`, 2026-12-05, 실기기 확인 필요)

자리 점유 카메라의 테이블 착석 인원(`TABLE_OCCUPANCY`)을 접수 배정에 씁니다. 자리 점유 카메라는 로봇 위치 판정 카메라(`ceiling_locator`, LKZC)와 다른 별도 USB 카메라 Logitech C920 입니다(준비는 아래 "자리 점유 카메라 준비"). 켜면 사람 있는 테이블은 배정하지 않고, 사람 없음이 확인된 테이블을 먼저, 관측이 없거나 오래된(`occupancy_valid_sec` 초과) 테이블은 그다음에 고릅니다. 배정 뒤(ASSIGNED·안내 중) 그 테이블에 3초(`occupancy_hold_sec`) 넘게 사람이 있으면 관리자 알람(`GUIDE_TABLE_OCCUPIED`, "배정한 N번 테이블에 사람 있음")만 내고 안내 목적지는 바꾸지 않습니다(2026-12-11 작업 지시 48 D, T-114: 자동 테이블 바꾸기 삭제, 관리자가 처리).

```bash
# 시뮬(v07, 세 대): 대역 AI 서버가 1초마다 테이블별 인원을 보냄(앉은 손님 수)
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 occupancy_guide:=true run_id:=<실행 이름>
# 사람 있음 주입: 파일의 {"테이블 번호": 더할 인원}을 매 프레임 다시 읽음
echo '{"1": 2}' > /tmp/occ_extra.json
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 occupancy_guide:=true occupancy_extra:=/tmp/occ_extra.json
# 시뮬 + 실물 카메라(대역 ai_server 의 자리 점유 송신은 끔, 작업 지시 33. 2026-12-10 부터 occupancy_lab 송신기)
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 occupancy_guide:=true sim_occupancy:=false occupancy_camera:=true
# 실기기(관제 PC): 송신기 occupancy_lab_sender 가 아래 형식으로 :8100 에 보냄(2026-12-10)
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v07 store:=true occupancy_guide:=true occupancy_camera:=true ...
curl -X POST http://127.0.0.1:8100/ai/result -H 'Content-Type: application/json' \
  -d '{"kind":"TABLE_OCCUPANCY","table_id":1,"seats":4,"occupied_seats":2}'
```

- 기록: `CHECKIN` 사유에 `occupancy=empty`/`occupancy=unknown`, 거절 사유 `occupied`(사람 없는 빈 테이블 없음)/`no_table`, `GUIDE_TABLE_OCCUPIED`(배정 테이블에 사람, 알람만), `TABLE_OCCUPIED_UNASSIGNED`(배정 안 된 테이블에 사람, 상태는 그대로), `OCCUPANCY_LOST`(3 × 유효 시간 넘게 관측 없음)·`OCCUPANCY_RESTORED`- 관리자 화면 테이블 카드에 "자리 점유 카메라: 사람 없음 / 사람 N명 / 모름"과 "사람 있음(미배정)" 표시
- `occupancy_unknown_ok`(central_control 노드 파라미터, 기본 true)를 false 로 주면 관측 없는 테이블도 배정하지 않음
- `occupancy_gate`(식기 회수·테이블 비우기 전 확인)는 이것과 따로 켭니다
- 이용 종료(빈자리) 판정도 같은 관측으로 합니다(2026-12-05, 의자 QR `SEAT_QR` 삭제). 스위치와 무관하게 관측이 오면, 이용 중 테이블에 착석 5초 뒤부터 사람 없음이 `vacant_sec`(기본 8초) 이어지면 이용 종료(출처 `OCCUPANCY`, 예전 기록은 `QR`). 관측이 끊기면 판정을 거두고, 송신이 없는 실기기는 화면·관리자 `END_USE` 로 끝냅니다
- 실기기에서 `occupancy_camera:=true`를 주면 이 자동 종료(`vacant_sec`)가 처음 켜집니다. 카메라가 앉은 손님을 잠깐 놓치면 이용 중 테이블이 끝나고, 주문 전이면 다음 손님에게 배정될 수 있습니다(R05-11, 결정 보류). 첫 시험에서는 이용 중 테이블에 `END_USE`(출처 `OCCUPANCY`)가 뜻하지 않게 나오는지 `events.csv`와 occupancy_lab 의 `/live` 화면으로 봅니다
- 경량 시뮬 손님은 실물 카메라에 보이지 않으므로, 실물 카메라로 시뮬을 돌리면 착석 약 13초 뒤 '사람 없음'으로 이용 종료됩니다(작업 지시 33 실행 46에서 확인, 정상 동작)

<!-- [수정 2026-12-10] 작업 지시 43: occupancy_cam 을 지우고 tools/occupancy_lab 으로 바꿈 -->
### 자리 점유 카메라 준비 (`tools/occupancy_lab`, 2026-12-10 작업 지시 43, 실기기 확인 필요)

판정은 팀의 독립 프로그램 `tools/occupancy_lab`(PR #23, 포트 5174, 자체 `.venv`)이 하고, 관제 런치의 송신기 `frybot_ai occupancy_lab_sender`가 그 결과(`GET :5174/api/monitor`)를 1초마다 테이블별 `TABLE_OCCUPANCY`로 `:8100/ai/result`에 보냅니다. 의자 이름 `좌석 N-M`의 N 이 테이블 번호입니다. 2026-12-05의 `occupancy_cam`(C920 빈 매장 기준 화면 차이)은 지웠습니다.

```bash
# 1) occupancy_lab 띄우기(관제 런치가 띄우지 않음. 처음이면 .venv 를 만들고 설치)
# (run_lab.sh 에 실행 권한이 없어 bash 로 실행. 2026-12-10 확인)
cd ~/frybot_ws/tools/occupancy_lab && bash run_lab.sh 2
# 2) 브라우저: http://127.0.0.1:5174/setup 에서 C920 선택·좌석 영역(이름 '좌석 N-M'),
#    /setup/lab 에서 빈 의자 기준 촬영(매장을 비운 상태), /live 에서 판정 확인
# 3) 보내지 않고 변환 결과만 한 번 보기
ros2 run frybot_ai occupancy_lab_sender --once --dry-run
# 4) 관제와 함께: occupancy_camera:=true 가 송신기를 띄움(store:=true 일 때)
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v07 store:=true occupancy_camera:=true occupancy_guide:=true ...
```

- 기본으로 C920(`/dev/video2`)을 640x480 으로 엽니다(2026-12-10 확인, 좌석 영역 없이 `seats: []`). 좌석 영역·빈 기준은 `tools/occupancy_lab/lab-data/`(git 밖)에 저장됩니다. 카메라나 테이블 위치가 바뀌면 다시 만듭니다.
- 보내지 않는 경우: 5174 가 응답하지 않음(송신기가 5초마다 경고), 응답의 `generated_at`이 2초 넘게 오래됨, 테이블의 의자 중 하나라도 현재 판정이 없음(`AVAILABLE`·`OCCUPIED`가 아니거나 `judged_age_s`가 null, 예: `PENDING_*`·`UNKNOWN`·`UNCALIBRATED`). 그 테이블은 0명으로 보내지 않고, 관제는 `occupancy_valid_sec`(5초) 뒤 '모름'으로 봅니다.
- 같은 의자가 두 카메라에 있으면 둘 다 판정이 있어야 하고, 하나라도 `OCCUPIED`면 사람 있음으로 셉니다. 이름에서 테이블 번호(1~6)를 못 읽는 의자는 경고 한 번 뒤 무시합니다.
- 같은 USB 카메라를 다른 프로그램과 동시에 열 수 없습니다. 천장 카메라(LKZC)는 주행 녹화(`cam_record.py`)·`ceiling_locator`용이고 C920 은 판정 전용입니다.
- 2026-12-10 C920 위치가 12-05 와 다릅니다(12-05 기준 화면과 화면 차이 37 %, 작업 지시 41). 좌석 영역은 지금 위치에서 새로 그려야 합니다.

<!-- [수정 2026-12-15] 작업 지시 55: 송신기 입력에 OneView 융합 판정 추가 -->
### 융합 판정(C920 + 천장 카메라)으로 자리 점유 보내기 (OneView, 2026-12-15 작업 지시 55, 실기기 확인 필요)

위 방법은 자리 점유 카메라(C920) 한 대만 봅니다. 팀의 OneView(`tools/occupancy_lab/oneview`, 포트 5185)는 C920 과 천장 카메라(LKZC)를 함께 보고, 한쪽이 가려져도 다른 쪽으로 의자 16개를 판정합니다. `occupancy_source:=oneview`를 주면 같은 송신기가 5174 대신 5185 의 `GET /poses`를 읽어 같은 형식의 `TABLE_OCCUPANCY`로 보냅니다. 기본은 `lab`(위 방법)이고, 둘을 함께 보내지는 않습니다.

> 아직 실제 카메라로는 돌릴 수 없습니다. 5185 는 `127.0.0.1:5174`의 `/preview/C920`·`/preview/LKZC`(640x360 JPEG)를 받아야 하는데, 이 영상을 주는 프로그램이 저장소에 없습니다. 2026-12-15 확인은 가짜 5185 로 한 것입니다(`archive/sim_runs_2026-12-15/wo55_oneview`).

```bash
# 1) 5174 에 /preview/C920, /preview/LKZC 를 주는 프로그램 (아직 없음)
# 2) OneView 띄우기(관제 런치가 띄우지 않음)
cd ~/frybot_ws/tools/occupancy_lab/oneview/scripts && python3 table_pose_server.py
# 3) 보내지 않고 변환 결과만 한 번 보기
ros2 run frybot_ai occupancy_lab_sender --source oneview --once --dry-run
# 4) 관제와 함께(store:=true 일 때)
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v07 store:=true occupancy_camera:=true occupancy_source:=oneview occupancy_guide:=true ...
# 시뮬
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 sim_occupancy:=false occupancy_camera:=true occupancy_source:=oneview
```

- 아무 테이블도 보내지 않는 경우: 5185 가 응답하지 않거나 503, `objects`가 null(분석 실패), `ts`가 2초 넘게 오래됨. 송신기가 5초마다 경고합니다.
- 그 테이블만 보내지 않는 경우: 의자 하나라도 `AVAILABLE`·`OCCUPIED`가 아님(`PENDING`·`UNKNOWN`)이거나 빠져 있음. 관제는 5초 뒤 그 테이블을 '모름'으로 봅니다.
- 추정값(`estimates`·`last_known`)은 쓰지 않습니다.
- OneView 는 처음 빈자리를 12초, 새 점유를 4초 본 뒤에 확정합니다. 띄운 직후 12초쯤은 빈자리가 있는 테이블이 '모름'입니다.

<!-- [수정 2026-11-20] 실측 지도 서빙 시험(test_map_v04) -->
### 팀 손님 화면(frontend)으로 접수·주문 (작업 지시 44, 2026-12-10, 실기기 확인 필요)

관제(`web_service` :8080)가 떠 있을 때 팀 frontend → backend(FastAPI :8000) → 관제로 접수·주문·이용 종료가 갑니다. 착석 확인은 자리 점유 카메라나 관리자 "착석 확인"(`SEAT_CONFIRM`)으로 합니다. 경량 시뮬 v07 확인: `archive/sim_runs_2026-12-10/20261210_08_wo44_frontend_flow`.

착석 확인 전에는 테이블 화면의 "주문 확인"이 꺼져 있고 "자리에 앉으신 것이 확인되면 주문할 수 있어요"가 보입니다. 주문이 거절되면 backend·관제가 보낸 이유 문구를 그대로 보여 줍니다(2026-12-11, 작업 지시 45, T-105).

관리자 화면의 조리 팔이 "연결 안 됨"이면 관제가 그 팔의 보고(`/fleet/arm_status`)를 한 번도 받지 못한 것입니다. 팔 Pi 에서 조리 팔 구동부(`cook_arm_driver`)가 떠 있는지, 탐색 상대에 관제 PC 가 들어 있는지 확인합니다. 한 번 받은 뒤 끊기면 "연결 두절"입니다(2026-12-11, T-104).

```bash
# 1) MySQL (이 PC, sudo 없이 사용자 폴더, 127.0.0.1:3306). 끌 때 ~/opt/mysql80/stop.sh
~/opt/mysql80/start.sh
# 2) backend (계정은 ~/frybot_ws/backend/api/backend_local.env, 권한 600)
cd ~/frybot_ws/backend/api && set -a && . ~/frybot_ws/backend/api/backend_local.env && set +a && \
  FRYBOT_ROS_WEB_URL=http://127.0.0.1:8080 ~/venv/frybot_backend/bin/uvicorn main:app --host 127.0.0.1 --port 8000
# 3) frontend (5173 은 다른 vite 가 쓰는 중이면 다른 포트)
cd ~/frybot_ws/frontend && BACKEND_URL=http://127.0.0.1:8000 npx vite --port 5180 --strictPort
```

- 화면: 입구 키오스크 `http://<관제 PC>:5180/kiosk`, 테이블 `http://<관제 PC>:5180/table/<번호>`. 관제 관리자 화면은 그대로 :8080/admin
- 관제 런치를 다시 띄우면(세션 바뀜) 진행 중인 웹 방문은 연결이 끊김(안내 EXCEPTION). 새 손님부터 다시 접수
- 웹 DB 에는 관제 지도의 테이블 번호가 모두 있어야 함(팀 시드는 1~3번뿐, 이 PC 로컬 DB 는 `archive/sim_runs_2026-12-10/wo44_checks/local_tables_v07.sql`로 1~6번)
- `FRYBOT_ROS_WEB_URL`을 빼면 예전처럼 MySQL 만 씀(로봇은 움직이지 않음)

### 실측 지도 서빙 시험 (`test_map_v04`, 2026-11-20)

`test_map_v04`는 `roadmap.json`에 `stations`(음식 받는 곳 = `D1_STOP`, 테이블 1 = `B4`)와 `docks`(`D1_STOP`, 마커 없음)가 있어 서빙 임무를 받습니다. 흐름: W1 → D1_STOP(도킹) → LOAD → B4 → UNLOAD.

```bash
# 터미널 1
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v04 robots:=1 rviz:=false
# 터미널 2 (export ROS_DOMAIN_ID=74 먼저)
ros2 service call /fms/submit_task frybot_interfaces/srv/SubmitTask "{task_type: 'SERVE', table_id: 1, menu: 'FRIED'}"
grep -E "TASK_|ARM_" runs/<run_id>/events.csv
```

- 서빙 팔 전달을 시험하려면 런치에 `serving_arm:=real`을 붙이고 `/pinky1/serving_arm/arm_job` 액션 서버(가짜 서버 또는 실물 `serving_arm_driver`)를 띄웁니다. 가짜 서버는 대역 노드를 그대로 쓸 수 있습니다: `ros2 run frybot_mobile serving_arm_sim --ros-args -p robot_id:=pinky1`(2026-12-01). `serving_arm`을 비우면 런치가 로봇마다 이 대역을 띄웁니다. 서버가 없으면 LOAD가 `ARM_OFFLINE`으로 끝나고 임무가 `SUSPENDED`가 됩니다.
- 팔 작업 중 비상 정지: `ros2 service call /fms/command frybot_interfaces/srv/FleetCommand "{command: 'ESTOP', target: 'pinky1', arg: ''}"`. 팔 쪽 목표가 취소됩니다.
- 경량 시뮬은 자세를 직접 움직여 도킹 단계를 실제로 거치지 않습니다. 실기기 도킹은 확인 필요입니다.

<!-- [수정 2026-11-20] test_map_v05 2대 시험(T-46, T-47) -->
### 실측 지도 2대 시험 (`test_map_v05`, pinky1 팔 있음 + pinky2 팔 없음, 2026-11-20)

`test_map_v05`는 v04에서 오른쪽 도크 쪽을 지우고 D1_STOP을 벽에서 4 cm 물린 지도입니다(README 지도 표). D1_STOP에 로봇이 서 있으면 교차점 D1_IN이 잠깁니다.

```bash
# 경량 시뮬: SERVE 는 pinky1 에만
ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v05 robots:=2 rviz:=false serving_robots:=pinky1
# 실기기: 비우면 모든 로봇이 받으므로(2026-12-21, T-154) 실제 장착 로봇 pinky1 을 명시
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v05 robots:=pinky1,pinky2 poses:=pinky1:W1:<방향>,pinky2:W2:<방향> serving_robots:=pinky1
# 스캔으로 자세를 찾게 할 때(T-49, 등록부에 초기 자세가 있으면 그 값). 연결된 로봇은 제자리 대기
ros2 launch frybot_bringup real.launch.py map_id:=test_map_v05 robots:=pinky1,pinky2 poses:=auto serving_robots:=pinky1
# 오프라인 비교
ros2 run frybot_control fleet_bench --scenario moves --map-id test_map_v05 --robots 2 --check
```

- 관제 로그 `serving robots (SERVE, COLLECT): ['pinky1']`, 이벤트의 `TASK_ASSIGN`이 모두 pinky1인지 확인합니다. pinky1이 바쁘면 다음 서빙은 pinky2가 놀고 있어도 기다립니다.
- 2026-11-20 `fleet_bench --scenario moves --map-id test_map_v05 --robots 2 --check`는 기본 조합(`sipp`)이 **실패**합니다(20초 넘는 의도된 대기 18건, 최대 39초, 전체 소요 641초. 같은 조건 v04는 164초로 통과). 당시 기준선 A*(2026-12-15 작업 지시 56으로 지움)만 통과했습니다. 주행 시험 전에 확인이 필요합니다.
- 도킹·막다른 곳 전진 출발의 앞 라이다 정지(T-46)는 로봇 로그 `stopped by the front lidar`, `docked at D1_STOP (...) front lidar NN mm`로 봅니다.

### Gazebo + Nav2 (가상 매장 전용)

```bash
ros2 launch frybot_bringup gazebo.launch.py
```

화면 없이 돌리려면 `gui:=false rviz:=false`를 붙입니다.

### 조리 팔 대역만

```bash
ros2 launch frybot_arm cooking.launch.py
```

### 시뮬 런치 인자

| 인자 | 기본값 | 내용 |
|---|---|---|
| `map_id` | `proto` | 지도 이름 (`sim.launch.py`) |
| `net` | `sim` | 시뮬 전용 도메인 사용. `local`, `lan`의 차이는 0장 참고 |
| `sim_domain` | `74` | `net:=sim`일 때 시뮬 도메인 |
| `robots` | `3` | 로봇 대수. 실측 지도는 3대까지, 가상 매장은 7대까지 |
| `rviz` | `true` | RViz 표시 |
| `scheduler` | `min_cost_eta_rh` | `min_cost`, `min_cost_eta`, `priority_greedy`, `fifo_nearest` |
| `planner` | `ccbs` | `sipp`, `ccbs`, `cbs`, `od_id`, `mstar` (뒤의 둘은 2026-12-15 작업 지시 56의 비교용. 기본은 2026-12-09 T-103부터 `ccbs`. `cooperative_astar`는 2026-12-11 작업 지시 48로 지움) |
| `standby` | `true` | 유휴 로봇의 대기 위치 사용 |
| `cook_time_scale` | `20` | 조리 시간 축소 |
| `sim_cook_time` | `real` | <!-- [수정 2026-12-11] 작업 지시 47 C-10 --> 볶음밥 셀 작업의 대역 팔 재생 시간. `real`(계획 시간, 약 90초) 또는 `fast`(약 15초) |
| `undercooked_prob` | `0.25` | 덜 익음 판정 확률 |
| `gui` | `true` | Gazebo 화면 (`gazebo.launch.py`) |
| `drive` | `nav2` | `gazebo.launch.py`는 `nav2`만(2026-12-11 작업 지시 48 T-118로 `cmd_vel` 직선 주행 삭제, 다른 값이면 런치 오류) |
| `serving_arm` | 없음 | `real`이면 서빙 팔 작업을 `/<로봇>/serving_arm/arm_job`의 구동부로 넘김 (`sim.launch.py`, 2026-11-20). 비우면 로봇마다 대역 `serving_arm_sim`을 띄움(2026-12-01, `gazebo.launch.py`에도 같은 인자) |
| `serving_robots` | 없음 | SERVE·COLLECT를 맡길 로봇(쉼표). 비우면 모든 로봇 (`sim.launch.py`, 2026-11-20, T-47. `real.launch.py`도 2026-12-21부터 같음, T-154) |
| `serving_arm_always_online` | `true` | 로봇이 서빙 팔 끊김(OFFLINE)을 보고해도 관제가 온라인(대기)으로 봄. 켜져 있는 동안 팔의 미연결·끊김·복귀는 `events.csv`의 `SERVING_ARM_LINK`로 확인. `false`면 "연결 안 됨"·"연결 두절"을 보이고 그 로봇에 SERVE·COLLECT를 주지 않음. `serving_robots`의 기본값은 바뀌지 않으므로 비어 있으면 여전히 모든 로봇이 후보. 실물 팔 로봇의 구동부가 꺼져 있으면 서빙이 배정된 뒤 팔 작업이 `ARM_OFFLINE`으로 보류되고, 음식 받는 곳을 막아 다른 로봇의 서빙도 멈출 수 있음(시뮬에서 확인). 구동부를 먼저 켜거나 `serving_robots`에 서빙을 맡길 로봇만 적음. `sim.launch.py`·`real.launch.py` (2026-12-21, T-154) |
| `occupancy_guide`, `occupancy_gate`, `occupancy_valid_sec` | `false`, `false`, `5.0` | 자리 점유를 접수 배정에 씀 / 식기 회수·비우기 전에 확인 / 관측 유효 시간(초). `real.launch.py`에도 같은 인자 (2026-12-05) |
| `occupancy_extra` | 없음 | 대역 AI 서버가 매 프레임 읽어 착석 인원에 더할 JSON 파일(`{"1": 2}`, 주입 시험용, `sim.launch.py`) |
| `sim_occupancy` | `true` | `false`면 대역 AI 서버가 `TABLE_OCCUPANCY`를 보내지 않음(실물 카메라와 함께 쓸 때, 2026-12-05 작업 지시 33) |
| `imu` | 없음 | 시뮬에는 없음. 실기기 런치(`real.launch.py`·`robot.launch.py`)만 기본 `true`(사용자 결정 2026-12-15) |
| `voice` | `true` | 단계별 음성 안내(위 "단계별 음성 안내", 2026-12-15). 끄기: `voice:=false` |
| `occupancy_camera`, `occupancy_lab_url` | `false`, `http://127.0.0.1:5174` | 자리 점유 송신기 `occupancy_lab_sender`를 띄움 / occupancy_lab 주소(위 "자리 점유 카메라 준비", 2026-12-10 작업 지시 43. 예전 `occupancy_device`·`occupancy_show`·`occupancy_show_geometry`는 `occupancy_cam`과 함께 지움) |
| `occupancy_source`, `occupancy_oneview_url` | `lab`, `http://127.0.0.1:5185` | 송신기 입력. `lab`은 자리 점유 카메라(C920) 판정, `oneview`는 융합 판정(C920 + 천장 카메라) / OneView 주소(위 "융합 판정" 절, 2026-12-15 작업 지시 55, 실기기 확인 필요) |

## 5. 결과 확인

| 하려는 것 | 명령 |
|---|---|
| 최근 실행 폴더 | `ls -t runs \| head -3` |
| 지표 요약 | `ros2 run frybot_control analyze_run runs/<run_id>` |
| 실기기 기록을 모의 실행과 비교 | `ros2 run frybot_control replay_run runs/<run_id> -v` |
| 실측 시간 모델로 비교 | `ros2 run frybot_control replay_run runs/<run_id> --model measured -v` |
| 양보가 일어나는 명령 조합 찾기 | `ros2 run frybot_control replay_run --find-yield --map-id test_map_v001` |
| 구간 지연을 넣은 계획으로 재생 (2026-11-18, W10에서 인자 의미 변경: `--plan-speed`는 런치의 `speed:=`와 같음) | `ros2 run frybot_control replay_run runs/<run_id> --model measured --plan-overhead 2.27 --plan-speed 0.135` |
| 양보·복귀·재시도 이벤트만 보기 | `grep -E "YIELD\|RETREAT\|PLAN_WAIT\|REJOIN\|ROUTE_RETRY" runs/<run_id>/events.csv` |
| 막힌 길 기록만 보기(2026-12-14, T-121) | `grep -E "BLOCK_WAIT\|BLOCK_RETRY\|BLOCK_CLEAR\|PATH_BLOCKED\|ROUTE_RETRY" runs/<run_id>/events.csv` |

- `analyze_run`에는 폴더 경로를 반드시 넘깁니다. 인자 없이 실행하면 이름순 마지막 폴더를 고르고, `--help`는 지원하지 않습니다.
- 실행 기록은 `runs/<run_id>/events.csv`에 쌓입니다.

### IMU 기록과 회전각 비교 (2026-12-15 작업 지시 60, 실기기 확인 필요)

IMU를 위치 추정에 섞을지 판단하려고 자이로·바퀴 odom·AMCL의 회전각을 비교합니다. 지금은 기록과 비교에만 쓰고 주행·위치 추정에는 쓰지 않습니다. 로봇은 기동할 때 IMU를 함께 켭니다(끄기 `imu:=false`). 이 기능을 배포한 로봇이어야 `imu_raw`가 나옵니다.

| 하려는 것 | 명령 |
|---|---|
| 함께 기록 (실행 폴더 안, Ctrl+C로 끝냄) | `ros2 bag record -o runs/<run_id>/imu_bag --topics /pinky1/imu_raw /pinky1/odom /pinky1/amcl_pose /pinky1/cmd_vel` |
| 회전각 비교 | `python3 scripts/yaw_compare.py runs/<run_id>/imu_bag --robot pinky1 --csv runs/<run_id>/yaw.csv` |

- 기록을 켠 뒤 **3초 이상 세워 두고** 출발합니다. 그 구간의 평균으로 자이로 치우침을 뺍니다(길이는 `--still`).
- 시각은 로봇이 찍은 `header.stamp`를 쓰므로 PC까지의 지연은 결과에 들어가지 않습니다. IMU가 0.5초 넘게 비면 안내가 나옵니다.
- 차이는 AMCL을 기준으로 계산합니다. AMCL도 참값은 아니므로 천장 카메라 녹화를 함께 남기면 좋습니다.

### 카메라 녹화 (2026-11-19 추가)

테스트나 주행 장면을 USB 카메라로 녹화해 실행 폴더에 함께 저장합니다. ROS 없이 단독으로 돌며, 런치와 다른 터미널에서 실행합니다.

| 하려는 것 | 명령 |
|---|---|
| 지금 도는 실행 폴더에 녹화 (런치를 띄운 뒤) | `python3 scripts/cam_record.py --run-id latest` |
| 실행 폴더 이름을 정해 녹화 | `python3 scripts/cam_record.py --run-id <run_id>` |
| 새 폴더(`runs/cam_YYYYMMDD_HHMMSS`)에 녹화 | `python3 scripts/cam_record.py` |
| 60초만, 미리보기 창 없이 | `python3 scripts/cam_record.py --run-id latest --duration 60 --no-preview` |

- 멈추기: 미리보기 창에서 `q`, 또는 터미널에서 Ctrl-C. 어느 쪽이든 파일을 정상으로 닫습니다.
- 저장 파일: `runs/<run_id>/camera_HHMMSS.mp4`(기본 1280×720, 30 fps, 영상 왼쪽 위에 시각 표시)와 `camera_HHMMSS_frames.csv`(프레임 번호, unix 초). 시각은 `events.csv`의 `timestamp`와 같은 기준이라 이벤트 시각으로 프레임을 찾을 수 있습니다.
- `latest`는 `runs/`에서 가장 최근에 바뀐 폴더입니다. 런치가 실행 폴더를 만든 뒤에 시작합니다.
- 기본 장치는 천장 USB 카메라의 by-id 경로(`/dev/v4l/by-id/usb-LKZC_USB_Camera_200901010001-video-index0`)입니다(`--device`로 바꿈, 2026-12-01 작업 지시 24 F5). 내장 웹캠(이름 `HD Webcam`)을 주면 열지 않고 오류를 냅니다. 카메라 하나에 장치가 두 개 잡히는데, 둘째는 메타데이터용이라 영상이 나오지 않습니다. 다른 프로그램이 카메라를 쓰고 있으면 열리지 않습니다.
- 그 밖의 인자: `--width`, `--height`, `--fps`, `--no-stamp`(시각 표시 안 함), `--runs-dir`.
- 720p 기준 1분에 약 80 MB입니다. `runs/`는 git에서 제외되어 있습니다.
<!-- [수정 2026-12-05] 작업 지시 33 추가: 화면 녹화의 두 모니터 전체 -->
- 관리자 화면 녹화는 `python3 scripts/screen_record.py --run-id <run_id>`(기본 노트북 모니터 eDP-1)입니다. `--monitor all`은 연결된 모니터 전체(지금 PC HDMI-1-0 + eDP-1 = 3840×1080)를 찍습니다. 10초 시험(실행 45)에서 한 모니터는 실제 10.7 fps·10초 약 4.9 MB, 두 모니터는 6.4~6.8 fps·10초 약 4~7 MB였습니다(설정 15 fps보다 낮음, 화면 잡기 속도 한계).
<!-- [수정 2026-11-23] T-55: 천장 카메라 판정과 장치 공유 -->
- 녹화하는 동안 0.5초마다 원본 프레임을 `~/.frybot/ceiling/latest.jpg`에 남깁니다. 녹화가 카메라를 잡고 있어도 관제의 `ceiling_locator`가 이 파일(2초 안의 것)로 판정합니다. `--latest ''`로 끄면 녹화 중에는 `CAMERA_BUSY`로 답합니다.

## 6. 알고리즘 비교 (ROS 없이)

| 하려는 것 | 명령 |
|---|---|
| 한 시나리오의 모든 조합 | `ros2 run frybot_control fleet_bench --scenario rush` |
| 조합을 골라 3회 평균, CSV 저장 (2026-11-18부터 `--csv`는 씨앗당 한 줄, 평균은 `--csv-mean`) | `ros2 run frybot_control fleet_bench --scenario bottleneck --seeds 3 --schedulers min_cost min_cost_eta_rh --planners sipp ccbs --csv raw.csv --csv-mean mean.csv` |
| 실측 시간 모델 + 보정한 계획, 통과 판정 | `ros2 run frybot_control fleet_bench --scenario rush --seeds 30 --time-model measured --plan-speed 0.135 --plan-overhead 2.27 --check --jobs 8` (W10의 보정 후보를 사용한 모의 비교. 현재 실기기 런치 기본값과 다름) |
| 실측 지도 이동 명령 비교 | `ros2 run frybot_control fleet_bench --scenario moves --map-id test_map_v001 --robots 3 --seeds 30 --schedulers min_cost_eta_rh --planners sipp ccbs --jobs 8` |
| 씨앗 하나만 다시 실행 | `ros2 run frybot_control fleet_bench --scenario rush --only-seed 7 --schedulers min_cost_eta_rh --planners sipp` |
| 로봇 대수 바꾸기 | `ros2 run frybot_control fleet_bench --scenario normal --robots 5` |
| 모든 조합을 시나리오마다 N회, 매 실행 기록 | `python3 scripts/bench_all.py --runs 3 --robots 3 --out bench_raw.csv` |

- 시나리오는 `normal`, `rush`, `bottleneck`입니다.
- 관제 로직이나 스케줄러·플래너를 고쳤으면 `fleet_bench --scenario rush` 결과를 고치기 전과 비교합니다.

## 7. 지도

| 하려는 것 | 명령 |
|---|---|
| 가상 매장 지도 파일 다시 만들기 (`layout.py`를 고친 뒤) | `ros2 run frybot_control export_map --proto` |
| 지도를 고친 뒤 PC에 반영 | `colcon build --symlink-install --packages-select frybot_control frybot_web` |
| 지도를 로봇에 반영 | `ros2 run frybot_bringup robot_remote --all --deploy` |

- 지도 폴더는 `src/frybot/frybot_control/frybot_control/maps/<map_id>/`입니다(`proto`, `test_map_v001`, `test_map_v002`, `test_map_v03`, `test_map_v04`, `test_map_v05`, `test_map_v06`, `test_map_v06b`, `test_map_v07`).
<!-- [수정 2026-11-26] test_map_v06 과 roadmap.json 의 dock_backwards -->
- `test_map_v06`(2026-11-26): 바뀐 매장을 pinky1 SLAM 매핑으로 만든 지도. 조리대 도크 `D1_STOP`, 충전소 `H1`~`H3`(홈·대기), 테이블 1 정지 노드 `B2`. `"dock_backwards": true`는 기존 도킹(Nav2)의 진입 방향과 조리대 마커 도킹의 시작 방향에 쓰는 값. 실기기는 조리대에 마커 도킹으로 전진해 들어가 180도 돌고, 못 하면 조건에 따라 후진 도킹으로 이어가거나 경로를 실패로 끝냄([조건](../tools/marker_dock/README.md)). 충전소는 마커 전진 주차만 씀(2026-12-17, T-133). 경량 시뮬은 도킹 프로그램 대역이 도크 자세로 옮김. 경량 시뮬: `ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v06 robots:=2 serving_robots:=pinky1 rviz:=false`.
<!-- [수정 2026-11-28] T-61: test_map_v06b 추가 -->
- `test_map_v06b`(2026-11-28, T-61): `test_map_v06` 을 모양·좌표 그대로 1 cm 칸으로 쪼갠 지도(노드·도크·stations 같음). Nav2 AMCL 의 반 칸 치우침(5 cm 칸 → 2.5 cm)을 0.5 cm 로 줄이려는 것이며, 같은 날 `nav2_store.yaml` 의 AMCL `sigma_hit: 0.05`(이전: 기본 0.2)와 함께 씀.
  - 실기기(2026-11-28 확인 방식): 로봇 `ros2 run frybot_bringup robot_remote pinky1 --map-id test_map_v06b --arg guest_track_required:=false --arg 'initial_pose:=1.681 -0.036 3.14159'`(pinky3 은 `1.681 0.439 3.14159`, pinky2 는 `1.681 0.2015 3.14159`), 관제 `ros2 launch frybot_bringup real.launch.py map_id:=test_map_v06b robots:=pinky1,pinky3 remote:=false serving_robots:=pinky1 rviz:=true run_id:=<실행 이름>`(`export ROS_DOMAIN_ID=73`, `ROS_STATIC_PEERS` 에 로봇·팔 주소). 새 map_id 라 로봇에 저장 자세가 없으므로 첫 기동은 `initial_pose`(또는 `poses:=`)로 줌.
  - 되돌리기: `map_id:=test_map_v06` 으로 띄우고 `nav2_store.yaml` 의 `sigma_hit` 줄을 지운 뒤 `robot_remote --all --deploy`.
  - 1 cm 지도라 AMCL 기동(지도 수신)이 2~3 s 늘어남. 2026-11-28 pinky1 첫 기동에서 AMCL lifecycle 실패 1회("Failed to change state for node: amcl")가 있었고 그 로봇만 `robot_remote <로봇> --stop` 뒤 다시 띄워 정상(TROUBLESHOOTING T-61). 실기기 확인 필요.
<!-- [수정 2026-12-04] 작업 지시 25 추가 1·2: test_map_v07 추가 -->
<!-- [수정 2026-12-05] 작업 지시 27: D1_STOP·D1_IN 을 v06b 자리로 되돌리고 test_map_v07b 삭제 -->
- `test_map_v07`(2026-12-03, 2026-12-05 실기기 실험 지도): `test_map_v06b` 에서 조리대 쪽(−x) 벽만 10 cm 바깥으로 옮긴 1 cm 지도(통로 1.900 → 2.000 m, 원점 x −0.301). 노드·도크·stations·store 테이블은 v06b 와 같아 벽–`D1_STOP` 지도 거리가 21.5 cm(v06b 11.5 cm). 12-04 에 `D1_STOP`·`D1_IN` 을 벽 쪽으로 옮겼다가 12-05 사용자 결정으로 v06b 자리로 되돌림. 2026-12-05 당시에는 로봇에 v07 저장 자세가 없어 첫 기동에 `poses`를 채워 줌. 2026-12-16부터는 홈에서 벽을 보고 서 있으면 비워도 됨(위 '기동' 절). 실기기 확인 필요.
  - 배포(로봇 3대, 팔 Pi 3대): `ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml --all --deploy`, `ros2 run frybot_bringup robot_remote --robots-file ~/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml jetcobot1 jetcobot2 jetcobot3 --deploy`
  - 관제(매장 흐름): `export ROS_DOMAIN_ID=73` 후 `ros2 launch frybot_bringup real.launch.py map_id:=test_map_v07 robots_file:=$HOME/frybot_ws/src/frybot/frybot_bringup/config/registry/robots_509.yaml rviz:=false store:=true guest_track_required:=false poses:=pinky1:H1,pinky2:H2,pinky3:H3 run_id:=YYYYMMDD_NN_real_store_flow_v07`
  - 경량 시뮬: `ros2 launch frybot_bringup sim.launch.py map_id:=test_map_v07 run_id:=<실행 이름> scenario_name:=demo`
- `roadmap.json`의 `"dock_backwards"`: 그 지도의 도크에 기존 도킹(Nav2)으로 들어갈 때 뒤로 들어갈지. 조리대 마커 도킹의 벽 쪽 시작 방향 계산에도 씁니다. 충전소 마커 주차에는 쓰지 않습니다(방향은 `MARKER_DOCK_CHARGER_YAW_DEG`, 기본 0°). 키가 없으면 실측 지도는 `true`, `test_map_v04`·`test_map_v05`는 `false`(전진). 바꾼 뒤에는 PC 빌드와 로봇 `--deploy`가 필요합니다(로봇의 `mobile_controller`·`docking_server`가 기동 때 읽음).
- 서빙 팔 rest 연동 시뮬(가짜 팔 + 실제 `serving_arm_driver`, P1~P3 판정): `cd ~/frybot_ws && bash archive/sim_runs_2026-11-26/20261126_integ2_rest_sim/scripts/run.sh <run_id>`. 결과는 `runs/<run_id>/rest_report.md`, 끝나면 `archive/sim_runs_<날짜>/`로 옮깁니다.
- `export_map`은 `--help`를 지원하지 않습니다. `--proto` 외의 첫 인자는 출력 폴더 이름으로 받아들여 그 이름의 폴더를 만듭니다.

## 8. 종료

| 하려는 것 | 명령 |
|---|---|
| 실기기 런치 종료 | 런치 터미널에서 Ctrl-C |
| 로봇에 남은 프로그램 정지 | `ros2 run frybot_bringup robot_remote --all --stop` |
| 이 셸과 같은 도메인의 FryBot 런치 종료 | `./scripts/stop_all.sh` (끌 대상만 보기: `--dry-run`) |
| 실행 하나만 종료 | `./scripts/stop_all.sh <run_id>` (명령줄에 `run_id:=<run_id>`가 든 런치만) |

`stop_all.sh`(2026-12-01 작업 지시 24 F6에서 다시 씀)는 이렇게 동작합니다.

- 이 사용자가 띄운 `ros2 launch frybot_bringup …` 런치 중 런치를 띄운 셸의 `ROS_DOMAIN_ID`가 지금 셸과 같은 것과 그 자손만 끕니다. 런치에 SIGINT를 보내 최대 20초 기다리고(실기기 런치는 이때 `robot_remote`가 로봇 쪽 정지를 처리), 남은 자손에 SIGINT → 5초 → SIGTERM → 3초 → SIGKILL 순서입니다.
- 이름으로 끄지 않으므로 다른 세션의 벤치·배포·RViz나 다른 프로젝트의 Nav2·Gazebo는 끄지 않습니다. 런치가 띄우지 않은 것(`cam_record`, `screen_record`, `guest_tracker`, 다른 터미널에서 직접 띄운 노드)도 끄지 않습니다.
- 시뮬은 런치가 노드를 도메인 74로 띄우지만, 비교하는 값은 런치를 실행한 셸의 `ROS_DOMAIN_ID`입니다. 런치를 띄운 셸과 같은 설정의 셸에서 실행합니다.
- 실기기는 지금도 런치 터미널에서 Ctrl-C로 끄는 것을 먼저 쓰고, 로봇이 남았으면 `robot_remote --all --stop`을 씁니다. 실기기 런치를 `stop_all.sh`로 끈 경우의 로봇 쪽 정지는 확인 필요입니다.

## 9. 하지 말 것

| 하지 말 것 | 이유 |
|---|---|
| 옵션 없는 `colcon build` | 외부 저장소에서 실패하고 설치 방식이 섞임 |
| `map_id` 없이 `real.launch.py` | 런치가 오류로 멈춤(2026-11-17부터. 실측 지도 이름이 필요하고 `proto`도 받지 않음) |
| Pinky가 켜진 상태에서 `net:=lan`으로 시뮬레이션 | 같은 도메인에서 `/pinky1..3` 이름이 겹쳐 실제 로봇이 시뮬 관제의 경로를 주행할 수 있음. 기본값(`net:=sim`)은 도메인이 달라 해당 없음 |
| 실기기와 함께 `pinky_rmf_bringup sim.launch.py` | 같은 이유 (Open-RMF 시뮬도 `/pinky1`, `/pinky2`를 씀) |
| 로봇 프로그램이 도는 중에 `--deploy` | 실행 중인 코드가 바뀜 |
| `export_map --help`, `analyze_run --help` | 도움말이 아니라 `--help`를 경로로 받아들임 |
