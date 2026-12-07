# FryBot 트러블슈팅 기록: T-46~T-57

[TROUBLESHOOTING.md](TROUBLESHOOTING.md)에서 2026-11-29에 나눈 파일입니다(2026-11-20~23). 내용은 나누기 전 그대로이고, 전체 표와 최근 항목은 TROUBLESHOOTING.md에 있습니다. 새 항목은 이 파일이 아니라 TROUBLESHOOTING.md 맨 아래에 추가합니다.

## T-46 도킹 중 벽에 닿음(test_map_v04 D1_STOP, 앞 여유 1.3 cm)

- **증상:** (2026-11-20 실기기, pinky1, 사용자 관찰) "도킹할 때 벽에 박았다". v04 D1_STOP 은 지도상 벽에서 7.5 cm, 로봇 앞끝까지 1.3 cm 여유(지도 해상도 5 cm)
- **분석:** 로그 `up_pinky1_s5.log` 의 `docked at D1_STOP` 4회와 천장 카메라 영상(각 도킹 시각의 프레임을 같은 구역으로 잘라 비교)
  - 1회(s5 12:19:21) +3 mm 덜 감 / 옆 -4 mm, 2회(s5 12:22:27, 관제가 나란함으로 보고 취소) -2 / -32 mm, 3회(full 12:33:22) +13 / -7 mm, 4회(full 12:36:24) +15 / -31 mm
  - 영상에서 4회가 다른 세 번보다 벽 쪽으로 약 2 cm 이상 더 들어가 로봇 윗판이 벽면에 붙음(12:36:25.4~25.9). 1~3회는 벽 앞에서 멈춤. 로그(지도 좌표)는 4회가 오히려 15 mm 덜 갔다고 기록 -> 위치 추정(AMCL)이 도킹 축 방향으로 2 cm 넘게 틀렸던 것으로 봄
  - 도킹 서버(pose_dock)는 시작할 때의 위치 추정으로 도크 자세를 오도메트리 좌표로 바꾼 뒤 오도메트리로만 다가가 6 mm 안에서 멈춤. 그래서 실제 정지 위치는 시작 때 AMCL 오차만큼 어긋나고, 벽까지의 실제 거리는 아무도 보지 않음. 앞 여유 1.3 cm 는 AMCL 흔들림(s4 서 있는 동안 4 cm)과 지도 벽 위치 오차(셀 5 cm)보다 작음
  - 마무리 회전(trim)은 원인이 아님: 끝난 방향 오차 0.1~0.3 도. 사각 footprint(앞 6.2 cm, 반폭 5.7 cm)의 모서리는 회전각 θ 일 때 앞으로 약 5.7·sinθ cm 더 나오므로 0.3 도면 0.3 mm. 단 v04 처럼 벽까지 7.5 cm 인 자리에서 13 도 넘게 제자리 회전하면 모서리(중심에서 8.4 cm)가 닿음. v05 D1_STOP(벽에서 11.5 cm)은 한 바퀴 돌아도 3 cm 남음. 정렬 회전(align)은 도크 앞 노드에서 하므로 해당 없음
  - 옆 오차 3 cm 도 원인이 아님(막다른 곳 옆벽까지 10 cm 이상)
- **수정:** `frybot_mobile/frybot_mobile/mobile_controller.py` (로봇 쪽, 배포 필요)
  - 앞쪽 라이다 정지 추가. 로봇 앞 ±6.5 cm(`front_half_width`, 반폭 5.7 + 0.8) 직사각형, 앞 ±60 도 안의 점 중 라이다 기준 앞 거리가 `front_stop_dist`(0.10 m) 미만이면 정지. 라이다는 중심보다 1.7 cm 뒤(URDF `rplidar_mount`)라 앞끝까지 7.9 cm, 0.10 이면 앞끝 2.1 cm 앞(10 Hz 스캔 지연 x 0.05 m/s = 5 mm 더 감). v05 D1_STOP 정상 정지 때 라이다-벽 약 13 cm 라 오검출 없음. v04 D1_STOP 은 약 9 cm 라 항상 먼저 섬
  - 검사 구간: 도킹 서버가 미는 구간(docking 단계), 도크 노드로 기어가는 creep, 막다른 노드에서 `cmd_vel` 로 전진해 나가는 첫 구간. 스캔은 이 구간에서만 평가(Pinky CPU)
  - 도킹 중 막히면(또는 새 스캔이 1초 넘게 없으면) 도킹 목표를 취소하고 **그 자리를 도착으로 처리**, trim 회전도 하지 않음. 실패로 돌려주어도 로봇은 같은 자리에 서 있고 임무만 보류되므로 얻는 것이 없고, 음식 받는 곳이라 벽에 닿지 않는 것이 우선. 정지 위치가 팔 작업에 맞는지는 실기기 확인 필요
  - 막다른 곳 전진 출발이 막히면 트일 때까지 서서 기다림(상태 `FRONT_BLOCKED`, `RobotStatus.msg` 주석 추가). 20초 넘으면 기존 무진행 감시가 `NO_PROGRESS` 로 돌려줌
  - `docked at` 로그에 `front lidar NN mm` 를 붙여 실제 벽 거리를 남김(`front_stop_dist` 조정용)

    수정 전(docking 단계):

    ```python
            if k['stage'] == 'docking':
                self.nav_state = 'DOCKING'
                if k['state'] == 'SUCCEEDED':
                    k['stage'] = 'trim'
    ```

    수정 후:

    ```python
            if k['stage'] == 'docking':
                self.nav_state = 'DOCKING'
                front = self._front_clear()
                if k['state'] == 'ACTIVE' and (
                        front is False or front is None
                        and time.time() - self.front_since > 1.0):
                    if k['handle'] is not None:
                        k['handle'].cancel_goal_async()
                    self.pub_cmd.publish(Twist())
                    ...  # 경고 로그
                    k.update(stage='trim', state='', handle=None,
                             front_stop=True)       # trim 회전 생략
                elif k['state'] == 'SUCCEEDED':
                    k['stage'] = 'trim'
    ```

- **검증:** 단위 확인(2026-11-20, 실제 `_navigate`·`_dock_segment`·`_creep`·`_front_clear` 를 돌리고 도킹 서버·cmd_vel·스캔만 가짜, test_map_v05)
  - 도킹 접근 중 앞 8 cm -> 경고 `stopped by the front lidar (80 mm < 100 mm)` 뒤 도착 처리, 회전 없음 / 앞 50 cm -> 도킹 서버 성공으로 끝(경고 없음) / 스캔 없음 -> 1.1초 뒤 정지
  - W1(90 도) -> B1 전진 출발, 앞 8 cm -> 상태 `FRONT_BLOCKED`, 3초 무진행으로 `NO_PROGRESS` / 앞 트임 -> `cmd_vel` 전진 / W1(-90 도) 후진 출발은 앞 검사 안 함
  - creep: 앞 8 cm·스캔 없음 -> 움직이지 않음, 앞 50 cm -> 0.02 m/s 전진
  - `colcon build --symlink-install --packages-select frybot_interfaces frybot_control frybot_mobile frybot_bringup` 통과
  - 실기기 확인 필요: Pinky 라이다가 로봇 자신(서빙 팔·카메라 지지대)을 앞 구역 안에서 보는지, 실제 정지 거리, Gazebo 가상 매장 도크(같은 코드)에서 오검출 여부도 확인 안 함

## T-47 팔 없는 로봇에도 서빙(SERVE·COLLECT)이 배정됨

- **증상:** (보고 3 의 제안 1) 관제는 어느 로봇에 서빙 팔이 있는지 몰라, pinky1(팔 있음) + pinky2(팔 없음)로 띄우면 SERVE 가 pinky2 에 갈 수 있음. 등록부가 pinky2 를 `serving_arm:=real` 로 띄우면 팔 구동부가 없어 `ARM_OFFLINE` 로 임무가 보류됨(실기기 full 12:33 의 `ARM_OFFLINE` 은 팔 구동부를 띄우기 전이라 다른 경우)
- **수정:**
  - `frybot_control/frybot_control/fleet_core.py`: `serving_robots`(비면 모든 로봇 = 예전 동작). 배정 비용에서 팔 없는 로봇의 SERVE·COLLECT 에 큰 값(`NO_ARM_COST`)을 더하고, 그래도 짝지어지면 배정하지 않고 대기. 롤링 재배정도 팔 없는 로봇으로 넘기지 않음. 팔 있는 로봇이 관제에 하나도 없으면 `submit_task` 가 거절(`no robot with a serving arm`). 있으면 그 로봇이 빌 때까지 기다림(바쁜 동안 다른 로봇이 놀아도 대기). GUIDE·MOVE 는 그대로
  - `task_manager_node.py`: 파라미터 `serving_robots`(쉼표 문자열), 기동 로그 `serving robots (SERVE, COLLECT): [...]`
  - `frybot_bringup/remote.py` `serving_robots()`, `real.launch.py`: 등록부 `arms` 에서 켜진 서빙 팔의 `mount` 를 넘김(런치에 든 로봇으로 줄이지 않음 -> 팔 있는 로봇이 런치에 없으면 SERVE 거절). 인자 `serving_robots:=pinky1` 로 덮어쓰고 `all` 이면 제한 없음. `sim.launch.py` 에도 같은 인자(기본 비움)

    수정 전(`_schedule` 끝):

    ```python
            for t, r in self.scheduler.assign(pend, free, cost, self.now):
                self._assign(t, r)
    ```

    수정 후:

    ```python
            for t, r in self.scheduler.assign(pend, free, cost, self.now):
                if self._can_take(r, t):     # 팔 없는 로봇과 짝지어지면 대기
                    self._assign(t, r)
    ```

- **검증:** PC·시뮬 확인(2026-11-20). 실기기 확인 필요
  - pytest 16 통과, `fleet_bench --scenario rush` 기준 결과와 같음(plan_ms 제외 20개 조합, 비어 있으면 동작 불변)
  - FleetCore 직접 호출(test_map_v05, pinky1·pinky2): `serving_robots` 비움·`[pinky1]` -> SERVE 접수, `[pinky3]` -> 거절
  - `real.launch.py` 의 `setup()` 만 호출(기동 없음): 등록부 기준 `pinky1`, `serving_robots:=all` -> 빈 값, `serving_robots:=pinky2` -> `pinky2`
  - 경량 시뮬 test_map_v05 robots:=2 serving_robots:=pinky1 (`archive/sim_runs_2026-11-20/20261120_t47_serving_robots_v05_sim`): SERVE 2건 연속 접수 -> S0001 pinky1, S0002 는 pinky2 가 놀고 있어도 37.2초 대기 뒤 pinky1(S0001 완료 직후) -> 둘 다 완료(40.0초, 91.2초) -> RETURN_HOME -> HOME(W1)

## T-48 노드에서 벗어나 서 있는 로봇 옆 노드를 다른 로봇에게 허가해 두 로봇이 11 cm 까지 가까워짐

- **증상:** (2026-11-20 실기기, test_map_v05, `runs/20261120_07_two_robot_v05`) 첫 이동(pinky2 W2 -> B1)에서 pinky2 가 B1 에 도착한 뒤 두 로봇의 실제 중심 거리가 약 11 cm(스캔 맞춤 pinky1 (0.095, -0.475), pinky2 (0.12, -0.365)). 기획 패널 감시가 ESTOP(`1-setup separation 0.084`). pinky2 의 Nav2 충돌 경고 0건
- **원인:** `frybot_control/frybot_control/fleet_core.py`
  - 기획 패널이 기동 뒤 스캔 맞춤 자세를 `/pinky1/initialpose` 로 다시 넣어, 이동 명령 전 관제(`/api/state`)는 pinky1 을 x 0.097, y -0.478, yaw 88도, node W1 로 받고 있었음. 즉 W1(0.091, -0.552)에서 B1 쪽으로 7.5 cm 벗어난 보고 위치를 알고 있었음(기동 직후 `AUTO_HOME off=0.01m` 는 재설정 전 값)
  - 그런데 점유(락)는 가장 가까운 노드(W1) 하나에만 잡히고, 허가 판단(`_blocker`)은 락과 conflict(SAFE_DIST 15.5 cm 안의 노드 락)만 봄. W1-B1 은 15.7 cm 라 W1 락은 B1 을 막지 않고, pinky1 의 실제 위치는 B1 에서 8 cm 였음 -> B1 허가
  - 처음 넣은 초기 자세(`poses`, 0.082 -0.543 -98도)가 실제(87도)와 크게 달랐던 것도 뒤에 있음(T-49)
- **수정:** `fleet_core.py`
  - `_stray(o)`: '노드에서 벗어나 서 있는' 로봇 = 위치 보고가 있고, 허가받은 구간 주행 중(granted > idx >= 0)이 아니며, 자기 노드·잡은 락 노드 모두에서 `off_node_dist`(6 cm) 넘게 떨어짐. 주행 중 로봇은 지나는 두 노드의 락으로 덮이므로 제외(노드를 떠나는 정상 통과를 막지 않음). 6 cm 안의 흔들림도 제외(W1-B1 15.7 cm 가 위치 추정 흔들림만으로 잠기지 않게)
  - `_blocker(node)`: 기존 락·conflict 검사 뒤 `_pos_blocker`: stray 로봇의 보고 위치가 node 에서 SAFE_DIST 안이면 그 로봇이 막음. 락을 새로 쓰지 않는 파생 점유라 REJOIN·held 관리와 충돌 없음. 끊긴 로봇도 마지막 위치로 봄(락과 같은 원칙). `_blocker` 를 쓰는 허가·REJOIN 후보·대기 자리 고르기에 모두 적용. `ZONE_REQUEST` 사유에 ` off_node`
  - 예약표(`_table`): stray 로봇의 보고 위치 SAFE_DIST 안 노드를 서 있는 동안 점유로 넣음. 넣지 않으면(모의 비교) pinky2 가 B2 까지 와서 3초마다 재계획을 끝없이 반복(알람 없음). 넣으면 출발하지 않고 PLAN_FAIL 20초 뒤 SUSPENDED(PLAN_FAIL) + 관리자 알람(T-33). 해소는 관리자가 벗어난 로봇을 MOVE_TO_VERTEX 로 노드에 올리거나 비켜 줌(자동으로 움직이지 않음)
  - `frybot_bringup/launch/real.launch.py`: `auto_home` 기본 `false`(이전 `true`). 연결된 로봇은 제자리 대기(사용자 요청)

    수정 전:

    ```python
            for n in (node, *sorted(self.graph.conflict[node])):
                o = self.locks.get(n)
                if o not in (None, rid):
                    return o
            return None
    ```

    수정 후:

    ```python
            for n in (node, *sorted(self.graph.conflict[node])):
                o = self.locks.get(n)
                if o not in (None, rid):
                    return o
            return self._pos_blocker(node, rid)   # 노드에서 벗어난 로봇의 보고 위치
    ```

- **검증:** PC·시뮬 확인(2026-11-20). 실기기 확인 필요
  - `src/frybot/frybot_control/test/test_off_node_block.py`(신규): pinky1 을 오늘 위치(W1 에서 7.7 cm)에 두고 pinky2 를 B1 으로 -> 최소 거리 0.675 m, B1 허가 없음, 20초 뒤 SUSPENDED(PLAN_FAIL). pinky1 이 W1 위면 예전처럼 B1 도착. 수정을 끄면(`_stray` 항상 False) 첫 시험 실패(최소 거리 0.080 m, 오늘 재현)
  - pytest 23 통과, `fleet_bench --scenario rush` 기준 결과와 같음(plan_ms 제외 20개 조합). moves 2대: v04 sipp·ccbs·independent 통과(전과 같음), v05 는 전과 같이 sipp·ccbs 실패(지도 구조, 보고 10)
  - 경량 시뮬 v05 2대(`archive/sim_runs_2026-11-20/20261120_t48_off_node_v05_sim`): SERVE(pinky1) + MOVE pinky2 W2->A3 동시 -> 둘 다 완료, pinky1 W1 복귀

## T-49 초기 자세를 잘못 주면 AMCL 이 정지 상태에서 고치지 못함 -> 기동 때 스캔으로 자동 위치 추정

- **증상:** (2026-11-20 실기기 07) pinky1 의 초기 자세(`poses`)가 (0.082, -0.543, -98도)였는데 실제는 (0.095, -0.475, 87도). AMCL 은 로봇이 서 있으면 갱신하지 않아 틀린 자세가 그대로였고, 기획 패널이 `scan_fit.py` 로 찾은 자세를 손으로 다시 넣음. 사용자 요청: 관제를 띄우고 로봇이 연결되면 로봇이 자기 위치를 스스로 찾고 그 자리에서 대기
- **수정:** `frybot_mobile` (로봇 쪽, 배포 필요)
  - `scan_match.py`(신규, ROS 없이 쓰는 계산부): map_id 의 지도로 1 cm 거리장(`cv2.distanceTransform`). 점수 = 스캔 점마다 벽까지 거리를 10 cm(`dist_cap`)에서 자른 평균(다른 로봇·사람에 맞은 점의 영향 제한). 벽에서 5 cm 넘게 떨어진 빈 칸을 4 cm·5도 격자로 훑고 상위 후보 20개를 패턴 탐색으로 다듬음. 저장 자세도 후보로 검증. 모호 판정: 최선과, 20 cm 또는 30도 넘게 다른 다음 후보의 점수 차가 `localize_margin`(6 mm) 미만 -> 저장 자세 30 cm·30도 안 후보가 있으면 그것, 없으면 자세 없음. 최선 점수가 `localize_max_score`(4 cm) 초과면 맞는 자세 없음. 시간 상한 `localize_budget_sec`(30 s)
  - `auto_localize.py`(신규): 실기기 라이다 구동(nav2 + AMCL, 실측 지도)에서만 붙음(경량 시뮬 kinematic 에는 없음). `initial_pose` 가 없고 `auto_localize`(robot.launch 기본 true)면 첫 스캔과 라이다 장착 TF 를 받은 뒤 별도 스레드에서 한 번만 찾고 `/<robot>/initialpose` 로 넣음(3번). 그동안 상태 `LOCALIZING`, 실패하면 `NOT_LOCALIZED` + `SELF_CHECK_ERROR`(RViz 2D Pose Estimate 로 정하면 풀림). 위치가 잡힌 동안 5초마다(1 cm 넘게 움직였거나 60초)와 종료 때 `~/.frybot/last_pose/<map_id>/<robot>.json` 에 저장
  - `mobile_controller.py`: 위치를 모르는 동안 위 상태로 보고(전에는 보고 없음 = OFFLINE). `robot.launch.py`: `auto_localize`, `initial_pose` 를 넘김
  - 관제: `fleet_core.on_robot_status` 가 `LOCALIZING`·`NOT_LOCALIZED` 는 상태·오류만 기록(위치·노드 점유·배정·허가에 쓰지 않음). `device_state`: 둘 다 `INITIALIZING`(기동·초기 점검 중), 실패는 `SELF_CHECK_ERROR`. `RobotStatus.msg` 주석
- **검증:** PC 확인(2026-11-20). 실기기 확인 필요(실제 스캔·지도 오차에서 점수, Pi 의 탐색 시간)
  - 가짜 스캔(test_map_v05 광선 추적, 360 광선, 잡음 1 cm, 점 5% 누락, PC 기준 시간)

    | 자세 | 결과 | 오차 | 최선 / 다음 후보 점수 | 시간 |
    |---|---|---|---|---|
    | W1·W2(90도), B1·B4·C1·D1_IN·A3(0도) | OK | 0.2~0.9 cm, 0.5도 이하 | 0.004~0.006 / 0.014~0.021 | 0.26~0.33 s |
    | W1·W2(30도), B1-B2 중간(180도), 오늘 자리(0.095, -0.475, 87도) | OK | 0.8 cm, 1도 이하 | 0.004 / 0.012~0.030 | 0.3 s |
    | W3(90도·30도), 저장 자세 없음 | AMBIGUOUS(자세 없음) | - | 0.004 / 0.007(180도 대칭 자리 (0.18, 0.20, -91도)) | 0.3 s |
    | W3, 저장 자세 W3 / W1(옮겨진 경우) | OK_SAVED / AMBIGUOUS | 0.3 cm / - | | 0.3 s |
    | W1 + 다른 로봇이 B1 에 섬(가림) | AMBIGUOUS, 저장 자세 W1 이면 OK_SAVED(1.1 cm) | | 0.019 / 0.021 | 0.3 s |
    | C1 + 다른 로봇 20 cm 앞 | OK | 0.7 cm | 0.014 / 0.020 | 0.26 s |
    | W1·B1·C1·D1_IN·A3, 잡음 2 cm | OK | 0.6~1.4 cm, 4도 이하 | 0.006~0.010 | 0.3 s |

  - Pi 4 는 numpy 가 PC 의 약 10배 느리다고 보고 3~4초로 추정(시간 상한 30 s, 한 번만 실행)
  - ROS 통합(도메인 75, 실기기 설정의 mobile_controller + 가짜 라이다·TF·AMCL): W2 -> 상태 LOCALIZING -> `initialpose` (0.768, -0.555, 90도)(실제 0.766, -0.552) -> 정상 보고, 자세 파일 저장. W3 저장 자세 없음 -> AMBIGUOUS, `NOT_LOCALIZED/SELF_CHECK_ERROR`, initialpose 없음. W3 저장 자세 있음 -> OK_SAVED (1.544, -0.557, 90도)
  - 단위 시험 `src/frybot/frybot_mobile/test/test_scan_match.py`(3건), `src/frybot/frybot_control/test/test_localizing_status.py`(2건) 통과

## T-50 주행 중 위치 추정(AMCL)이 25도 틀어진 뒤 회복하지 못하고 갇힘, 첫 기동 자동 위치 추정이 모호로 끝남

- **증상:** (2026-11-20 실기기, test_map_v05, `runs/20261120_08_two_robot_v05`)
  - 자동 위치 추정: 두 로봇 모두 3.5초에 맞는 자세를 찾았으나 AMBIGUOUS. pinky1 best 0.0007 / 대칭 후보 (1.661, 0.225, -92도) 0.0051, pinky2 0.0036 / (0.901, 0.215, -91도) 0.0091. 차이 4.4·5.5 mm < 기준 6 mm, 저장 자세 없는 첫 기동
  - pinky1 이 비켜 주며 C1 -> D1_IN -> A2 -> A3 -> C2 -> B3 -> B2 로 돌아 복귀하다 B2 근처에서 `collision ahead` 409줄, `Controller patience exceeded`, NAV2_FAILED 3회 -> ROUTE_FAIL, 이후 MOVE 도 같은 자리에서 SUSPENDED. 그때 AMCL (0.342, -0.428, 7도) 대 스캔 맞춤 (0.405, -0.425, 32도): 방향 25도·위치 6 cm 틀림(트인 통로, 벽 접촉 없음, 제자리 회전 여러 번 뒤)
- **원인:**
  - 모호: 실제 스캔은 가짜 스캔보다 맞는 자세 점수가 훨씬 낮고(0.0007·0.0036) 대칭 후보와의 비율은 2.5~7배로 뚜렷했지만, 절대 차이(mm) 기준만 써서 모호로 판정. 홈 위치라는 정보를 쓰지 않았음
  - 갇힘: 로봇 쪽에 위치 추정이 맞는지 확인하는 장치가 없음. AMCL 방향이 틀리면 전역 경로·지역 비용지도가 실제와 어긋나 RPP 가 앞에 장애물이 있다고 보고 서고(`collision ahead`), Nav2 재시도도 같은 틀린 자세로 반복. 틀어진 이유(추정)는 아래 '분석'
- **수정:** `frybot_mobile` (로봇 쪽, 배포 필요)
  - `scan_match.py`: `localize(home=...)`: 저장 자세가 없고 모호하면 자기 홈 노드 30 cm 안 후보를 고름(`OK_HOME`). 홈 노드엔 방향이 없어 거리만 봄. `local_search`(+-20 cm, +-45도, 2 cm·3도 격자 + 다듬기), `recheck`(지금 점수가 `pose_check_score` 1.2 cm 이하면 그대로, 나쁘면 근처 탐색 뒤 5 mm 넘게·0.6배 이하로 좋을 때만 보정 자세를 냄)
  - `auto_localize.py`: 감시. 자세를 찾은 뒤에도 스캔 구독을 유지하고, 오도메트리가 2초 정지한 동안 8초마다 `check_now('standing')`. 보정하면 `/initialpose` 2번 + `pose corrected` 경고(30도 넘으면 오류 로그). 보정 뒤 20초 간격. 위치를 못 찾은 상태·주행 중에는 하지 않음
  - `mobile_controller.py`: Nav2 구간 실패 처리에서 재시도 전에 `check_now('Nav2 failed the segment to ...')`, 보정했으면 1초 기다린 뒤 재시도. 파라미터 `localize_home_prior`, `pose_monitor`, `pose_check_period_sec` 8, `pose_check_score` 0.012, `pose_fix_improve` 0.005, `pose_fix_interval_sec` 20, `pose_fix_warn_deg` 30(근거는 코드 주석)

    수정 전(Nav2 실패 재시도):

    ```python
                    self._stop()
                    self.n2.update(...)
                    tries[tgt] = tries.get(tgt, 0) + 1
    ```

    수정 후:

    ```python
                    self._stop()
                    self.n2.update(...)
                    if self.locz is not None and self.locz.check_now(
                            f'Nav2 failed the segment to {route[tgt].node_id}'):
                        time.sleep(1.0)            # AMCL 이 새 자세를 내도록
                    tries[tgt] = tries.get(tgt, 0) + 1
    ```

- **분석(왜 틀어지는지, 의견):** 로그에는 구간 시작의 AMCL 위치만 있고(bt_navigator 'Begin navigating', 방향 없음) 오도메트리·방향이 없어 어느 회전에서 벌어졌는지 특정하지 못함. 경로는 직각 전환 6번(C1->D1_IN 후 동쪽, A3 에서 남쪽, B3 에서 서쪽 등). A2->A3 구간이 이미 6초 넘게 걸려 (0.71, 0.02)에서 끊겼다 재시도한 것이 첫 이상 징후. 의심 순서:
  1. AMCL 레이저 모델이 너무 완만함: `sigma_hit`·`z_hit`·`z_rand` 를 지정하지 않아 기본값(0.2 m, 0.5, 0.5). 2 m x 1 m 지도·32 cm 통로에서 0.2 m 는 넓어 방향 오차를 바로잡는 힘이 약함. 제안(미적용): `sigma_hit` 0.2(기본) -> 0.05, `z_hit` 0.5 -> 0.9, `z_rand` 0.5 -> 0.1
  2. 빠른 제자리 회전: `_rotate`·`_step_toward` 최대 1.5 rad/s, 라이다 10 Hz 라 스캔 한 장 동안 약 8.6도 돌고, `update_min_a` 0.1 이라 회전 중 일그러진 스캔으로 갱신함. 바퀴 미끄러짐으로 오도메트리 방향도 틀어짐. 제안(미적용): 최대 회전 1.5 -> 0.8 rad/s 로 낮춰 비교, 또는 회전 중 AMCL 갱신을 줄이도록 `update_min_a` 0.1 -> 0.3
  3. 운동 잡음 `alpha1`~`alpha4` 0.2: 90도 회전에 sigma 약 0.7 rad 로 넓어 원인 가능성은 낮음
  - 먼저 할 것(제안): 구간마다 오도메트리 방향과 AMCL 방향을 같이 기록하고, 제자리 360도 회전 시험으로 오도메트리 방향 오차를 재서 1과 2 중 무엇인지 가림
- **모호 기준 6 mm 재검토(의견):** 실제 첫 기동 두 번은 맞는 자세 0.0007·0.0036 대 대칭 0.0051·0.0091(비율 7.3배·2.5배, 차이 4.4·5.5 mm). 가짜 스캔의 대칭 W3 은 0.0036 대 0.0065(1.8배, 2.9 mm). '차이 3 mm 이상 그리고 2배 이상'으로 바꾸면 실제 두 번은 통과하고 가짜 W3 은 모호로 남음. 다만 실제 표본이 2개뿐이라 잘못된 자세를 받아들일 위험이 있어 이번에는 6 mm 를 두고 홈 근처 우선으로 풂. 로그에 두 점수가 남으니 표본을 더 모은 뒤 비율 기준을 검토하는 것을 권함
- **검증:** PC·가짜 스캔 확인(2026-11-20). 실기기 확인 필요
  - 가짜 스캔(v05, 잡음 1~2 cm, PC) `recheck`: B2 25도·6 cm 틀림 0.0618 -> 보정 오차 0.5 cm·0.5도, B1-B2 중간 -25도·6 cm 0.8 cm·0.2도, 오늘 상황(실제 0.405,-0.425,32도 / AMCL 0.342,-0.428,7도) 0.0494 -> 0.3 cm·0.5도, C1 0.8 cm·0.3도, 다른 로봇이 B1 에 있을 때 B2 틀림도 0.9 cm·1.2도로 보정. 맞는 자세(잡음 2 cm, 1 cm·2도 어긋남, 다른 로봇 20 cm 앞·B1 가림)는 7건 모두 보정 안 함. 탐색 0.04~0.09 s(PC), 점수만 볼 때 1 ms 수준
  - 홈 근처 우선: W3 저장 자세 없음 + 홈 W3 -> OK_HOME, 홈 W1 -> AMBIGUOUS
  - ROS 통합(도메인 75, 실기기 설정 mobile_controller + 가짜 라이다·TF·AMCL·odom): AMCL 이 B2 에서 25도·6 cm 틀린 자세를 내면 서 있는 동안 `pose corrected (standing): (0.488, -0.395, 155 deg) score 0.0608 -> (0.428, -0.400, -180 deg) score 0.0052 (6.0 cm, +25 deg)`, 맞는 자세면 initialpose 0번
  - 실제 `_navigate` 하네스: B1 구간 Nav2 실패 3회마다 재시도 전에 `check_now` 호출
  - colcon build(frybot_mobile, frybot_control) 통과, pytest 26 통과(`test_scan_match.py` 6건), `fleet_bench --scenario rush` 기준 결과와 같음

## T-51 사람이 로봇을 홈으로 옮겨 놓으면 저장 자세가 어긋나 홈 근처 우선이 걸리지 않음

- **증상:** (2026-11-20 실기기 09) 두 로봇 모두 AMBIGUOUS. pinky1 best (0.069, -0.530, 90도) 0.0028 / 대칭 후보 (1.661, 0.208, -91도) 0.0056, 저장 자세 (0.390, -0.439, 46도). pinky2 best (0.699, -0.527, 82도) 0.0032 / (0.946, 0.180, -90도) 0.0078, 저장 자세 (0.111, -0.501, -58도). 사람이 로봇을 홈으로 옮겨 놓아 저장 자세가 어느 후보와도 맞지 않음
- **원인:** `frybot_mobile/frybot_mobile/scan_match.py` `localize` 가 홈 근처 우선(T-50)을 '저장 자세가 없을 때만'(`elif`) 써서, 저장 자세가 있지만 맞지 않는 경우는 바로 AMBIGUOUS
- **수정:** 모호할 때 (1) 저장 자세 30 cm·30도 안 후보(OK_SAVED) (2) 없으면(저장 자세가 없거나 어느 후보와도 맞지 않으면) 홈 노드 30 cm 안 후보(OK_HOME) (3) 그것도 없으면 AMBIGUOUS

    수정 전: `elif home is not None:` (저장 자세가 있으면 건너뜀)

    수정 후: `if home is not None:` (저장 자세 근처 후보가 없을 때도)

- **모호 기준(차 3 mm 이상 그리고 2배 이상) 재검토(의견):** 실제 표본 4개 (차, 비율) = (4.4 mm, 7.3배), (5.5, 2.5), (2.8, 2.0), (4.6, 2.4). 이 기준이면 09 의 pinky1(2.8 mm, 2.0배)은 여전히 모호. 가짜 스캔의 대칭 W3 이 (2.9 mm, 1.8배)라 맞는 경우와 대칭 경우의 차이가 0.2배·0.1 mm 수준으로 붙어 있어 점수만으로 가르기 어려움. 그래서 기준은 6 mm 그대로 두고, 이 지도의 대칭은 저장 자세·홈이라는 사전 정보로 푸는 것을 권함. 점수로 풀려면 지도에 비대칭 지형(벽 쪽 상자·표식)을 두는 쪽이 확실함
- **검증:** PC 확인(2026-11-20). 실기기 확인 필요
  - 단위 시험 `test_home_prior_when_saved_pose_matches_nothing`: W3 에 선 로봇, 저장 자세 B2(46도) + 홈 W3 -> OK_HOME(1.5 cm 안), 홈 W1 -> AMBIGUOUS, 저장 자세 W3 -> OK_SAVED
  - 09 수치로 따져 보면: pinky1 best 가 홈 W1 에서 3 cm, pinky2 best 가 홈 W2 에서 7 cm 라 둘 다 OK_HOME, 대칭 후보는 홈에서 멀어 고르지 않음
  - `colcon build --symlink-install --packages-select frybot_mobile` 통과, pytest 27 통과

## T-52 서 있는 로봇이 노드에서 6 cm 미만 벗어나면 옆 노드가 열림, 이동 명령 거절 이유를 알 수 없음, 위치 추정 감시 동작을 로그로 알 수 없음

- **증상:** (2026-11-20 실기기 09, `runs/20261120_09_two_robot_v05`)
  - pinky1 이 W1 에서 B1 쪽으로 5.9 cm 벗어난 채 온라인. off_node_dist(6 cm) 미만이라 '노드 밖'으로 보지 않아 B1(실제 9.9 cm)이 허가될 상태(기획 패널이 수동으로 W1 에 다시 세움). 같은 노드로 다시 세우는 MOVE_TO_VERTEX 는 '이미 해당 노드에 있습니다'로 거절
  - 3·4단계 첫 시도에서 MOVE_TO_VERTEX pinky1 이 두 번 '로봇이 이동 가능한 대기 상태인지 확인하세요.'로 거절
  - pinky2 의 B2 -> B1 구간 Nav2 실패(collision ahead, Controller patience exceeded, 3회 실패 2번). 위치 추정 감시(T-50) 로그가 없어 동작 여부를 알 수 없음
- **원인:**
  - 보고 위치 점유(T-48)를 노드에서 6 cm 넘게 벗어난 로봇에만 적용. 서 있는 로봇의 실제 거리 기준이 없었음
  - 이동 명령 거절: `_move_to_vertex` 가 `_movable`(온라인, 비상 정지, 임무, 팔, 배터리, 로봇 오류, 팔 오류)·route·pending_goal·보고 상태를 한 문장으로 거절. 이벤트: 첫 거절(2073.06 B2) 직후 2074.19 ROBOT_OFFLINE(상태 보고가 2072.2 쯤부터 끊김), 둘째 거절(2096.83 B5)은 오프라인 중(2094.99~2098.12). 둘째는 '연결 끊김'이 확실, 첫째는 관제가 아직 온라인으로 보던 0.9초 사이라 오류 보고(예: 위치 추정 TF 끊김의 SENSOR_ERROR) 쪽으로 추정(로그로 확정 못 함). 로봇은 서 있을 때 WAIT_FMS 를 보고하지 않으므로 그 경우는 아님
  - Nav2 실패: 두 번 모두 B2 근처(x 0.39~0.44, y -0.37~-0.38, 통로 중심보다 2~3 cm 북쪽)에서 이동 직후. 첫째 때 pinky1 은 C1(B1 에서 22 cm), 둘째 때는 A3 로 멀었음. 지도에서 그 근처 벽까지 여유는 10 cm 이상. RPP `max_allowed_time_to_collision_up_to_carrot` 0.3 s(0.08 m/s 에서 2.4 cm)라 'collision ahead' 는 지역 비용지도에서 footprint 바로 앞 2~3 cm 안에 장애물이 있다는 뜻 -> 지도에 없는 물체(사람·케이블·삼각대 등)·라이다 잡음, 또는 위치 추정 오차로 통로 벽이 경로에 겹친 것 중 하나. 감시 로그가 없어 위치 추정이 맞았는지 가를 수 없음 -> **수정 없음(의견)**, 다음 실험에서 아래 로그로 가림
- **수정:**
  - `frybot_control/frybot_control/fleet_core.py`: 서 있는 로봇(허가 구간 주행 중이 아님)은 모두 보고 위치로 봄(`_stray` 의 6 cm 문턱 제거). 노드와 보고 위치 거리 < `pos_block_dist` 0.12 m 면 허가·예약 안 함. 근거: SAFE_DIST 0.155 - 서 있을 때 위치 추정 흔들림 여유 0.035(AMCL +-2~3 cm). W1-B1 15.7 cm 에서 노드 위 3 cm 흔들림은 12.7 cm 라 막지 않고, 09 의 5.9 cm(9.9 cm)·07 의 7.7 cm(8 cm)는 막음. 기존 락·conflict(노드 사이 SAFE_DIST)는 그대로이고 이것은 그 위의 파생 점유
  - `_unmovable_reason`: 거절 이유를 하나씩(연결 끊김, 비상 정지, 임무 중, 팔 작업, 배터리, 로봇 오류 이름, 서빙 팔 오류, 경로 실행 중, 복귀 대기, 보고 상태) 메시지와 이벤트 `MOVE_REJECT` 에 남김
  - 같은 노드로 다시 세우기: 노드에서 1.5 cm(`RESETTLE_MIN`, Nav2 도착 허용 오차) 넘게 벗어났으면 받음. 노드 복귀(REJOIN)처럼 heading 을 그 노드로 둬 경로 첫 노드까지 들어가게 함(노드 하나짜리 경로를 건너뛰는 `_run_phase` 규칙을 피함)
  - `frybot_mobile/frybot_mobile/auto_localize.py`: 감시 집계(확인 횟수·마지막 점수·보정 횟수·건너뛴 이유별 횟수), 60초마다와 종료 때 한 줄 요약 `pose monitor: ...`. Nav2 실패 때는 결과를 항상 한 줄(`pose check (...): score ..., no correction needed / no clearly better pose nearby; nearest scan point N cm at A deg`) 또는 건너뛴 이유로 남김

    수정 전(`_stray` 끝):

    ```python
            near = min(math.dist((o.x, o.y), self.graph.nodes[n])
                       for n in (o.node, *o.held) if n in self.graph.nodes)
            return near > self.off_node_dist
    ```

    수정 후(서 있으면 True, 거리 판단은 `_pos_blocker` 에서 `pos_block_dist` 로):

    ```python
            return True
    ...
                if o.id != rid and self._stray(o) \
                        and math.dist(xy, (o.x, o.y)) < self.pos_block_dist:
                    return o.id
    ```

- **검증:** PC·시뮬 확인(2026-11-20). 실기기 확인 필요
  - `src/frybot/frybot_control/test/test_off_node_block.py` 4건 추가: W1 에서 5.9 cm 벗어남 -> B1 허가 없음, 노드 위 3 cm 흔들림 -> pinky2 B1 도착, 4 cm 벗어난 로봇을 W1 로 다시 세움(1 cm 안 도착) / 1 cm 면 '이미' 거절, 비상 정지·SENSOR_ERROR 거절 메시지에 이유 포함. 기존 7.7 cm·노드 위 시험도 통과
  - pytest 31 통과, `fleet_bench --scenario rush` 기준 결과와 같음(plan_ms 제외 20개 조합), moves 2대 v04·v05 전과 같음
  - 경량 시뮬 v05 2대(`archive/sim_runs_2026-11-20/20261120_t52_pos_block_v05_sim`): SERVE(pinky1)·MOVE pinky2 W2->A3 완료, pinky1 W1 복귀, Traceback 0
  - ROS 통합(도메인 75, mobile_controller + 가짜 라이다·TF·AMCL): 60초 요약 `pose monitor: checks 7, last score 0.0052 (6 s ago), corrections 0, skipped -, state OK`, 종료 때 `checks 8 ...`

## T-53 관리자 화면 '남은 거리'가 누적 주행 거리를 보여 줌

- **증상:** (2026-11-20, 사용자 보고) 관리자 화면 장치 상세의 '남은 거리'가 주행할수록 커지고 정지해도 줄지 않음. 목적지에 도착해도 0 이 되지 않음
- **원인:** `fleet_core.on_robot_status` 가 보고마다 `r.dist += hypot(새 위치 - 이전 위치)` 로 누적한 총 주행 거리를 snapshot 의 `dist` 로 내고, `frybot_web/static/admin.html` 이 그 값을 '남은 거리'로 표시. 남은 거리를 계산하는 곳이 없었음
- **수정:**
  - `frybot_control/frybot_control/fleet_core.py`: `_remaining(r)` 추가, snapshot 로봇 항목에 `remaining`(m) 추가. 보고 위치 → 아직 도착하지 않은 다음 경로 노드(`idx + 1`, `idx = -1` 이면 `route[0]`)까지 직선 거리 + 그 노드부터 경로 마지막 노드까지 통로 길이 합(같은 노드가 이어진 대기 스텝은 0). 경로가 없거나 마지막 노드에 도착했으면 0. 누적이 아니라 매 snapshot 마다 다시 계산하므로 새 경로를 받으면 그 경로 기준이 됨. 기준은 화면의 '목적지'(현재 경로의 마지막 노드)이고 임무 전체(픽업 → 테이블 → 홈)가 아님
  - 누적 `r.dist` 와 snapshot `dist` 키는 그대로 둠(`offline_bench.py` 의 총 주행 거리 지표이자 화면 '누적 주행 거리' 항목, 사용자 확정)
  - `frybot_web/static/admin.html`: '남은 거리'에 `remaining` 사용, 경로가 없으면 '—'. 누적 주행 거리는 별도 항목 '누적 주행 거리'(snapshot `dist`, m)로 표시(사용자 요청)

    수정 전(`admin.html`):

    ```js
    '<div><dt>남은 거리 · 배터리</dt><dd>' + (r.dist || 0).toFixed(2) + ' m · ' + ...
    ```

    수정 후:

    ```js
    '<div><dt>남은 거리 · 배터리</dt><dd>' + (r.route && r.route.length && r.remaining != null ? r.remaining.toFixed(2) + ' m' : '—') + ' · ' + ...
    '<div><dt>누적 주행 거리</dt><dd>' + (r.dist || 0).toFixed(2) + ' m</dd></div>' +
    ```

    추가(`fleet_core.py`):

    ```python
    def _remaining(self, r: Robot) -> float:
        if not r.route:
            return 0.0
        k = max(r.idx + 1, 0)
        if k >= len(r.route):
            return 0.0
        nodes = [s.node for s in r.route[k:]]
        rest = sum(self.graph.dist(a, b)
                   for a, b in zip(nodes, nodes[1:], strict=False) if a != b)
        return math.dist((r.x, r.y), self.graph.nodes[nodes[0]]) + rest
    ...
                        # [수정 2026-11-20] T-53: remaining = 현재
                        # 경로의 남은 거리(m). dist 는 누적 주행 거리
                        # (벤치 지표, 화면 '누적 주행 거리' 항목)
                        'remaining': round(self._remaining(r), 2),
                        'dist': round(r.dist, 2)} ...
    ```

- **검증:** PC·시뮬 확인(2026-11-20)
  - `src/frybot/frybot_control/test/test_off_node_block.py` 에 `test_remaining_follows_current_route` 추가(같은 test_map_v05·MockFleet·`_world` 재사용, 새 파일 없음): 왕복 W1 → B5 → W1 의 각 편도에서 배정 직후 = 경로 길이(1.607 m, 오차 2 cm 이내), 주행 중 늘지 않고 감소, 도착 뒤 0. 복귀 도착 뒤 누적 `dist` 3.21 m(±5 cm)
  - pytest 32 통과, `fleet_bench --scenario rush --check` CSV 가 수정 전과 같음(plan_ms 제외 20개 조합. 종료 코드 1 은 수정 전과 같은 cooperative_astar 5조합의 '의도된 대기 20초 1')
  - 경량 시뮬 v05 2대(`archive/sim_runs_2026-11-20/20261120_t53_remaining_v05_sim`, 웹 포트만 8180 으로 바꾼 scratchpad 런치 사본): `/api/state` 의 pinky1 `remaining` 1.60 → 1.45 → 1.08 → 0.73 → 0.36 → 0.05 → 0.0(B5 도착), 그동안 `dist` 0.01 → 1.61. 새 명령 B5 → W1 뒤 1.61 → 1.26 으로 다시 감소(`api_remaining.txt`). 종료 때 Traceback 1건은 경로 주행 중 런치를 끈 기존 종료 오류(`RCLError: feedback publisher is invalid`, 체크리스트 1순위 2026-11-18 발견)
  - 관리자 화면(`archive/sim_runs_2026-11-20/20261120_t53_remaining2_admin_v05_sim/admin_dom.txt`, headless Chrome 으로 /admin 을 띄워 JS 실행 뒤 DOM 확인): pinky1 W1 → B5 중 '남은 거리' — → 1.39 → 1.06 → 0.78 → 0.48 → 0.20 m → 도착 뒤 —, '누적 주행 거리' 0.00 → 0.22 → 0.55 → 0.83 → 1.13 → 1.40 → 1.61 m. 이 실행은 도착 뒤 끄고 Traceback 0

## T-54 analyze_run 의 '알고리즘 변경' 줄에 변경이 없을 때 '-' 가 나오지 않음

- **증상:** (2026-11-20, 전체 리뷰 R16-15) `ros2 run frybot_control analyze_run runs/<run_id>` 에서 스케줄러·플래너 변경(SET_*)이 없는 실행도 '알고리즘 변경: ' 뒤가 빈 칸으로 나옴. 의도는 '-'
- **원인:** `frybot_control/frybot_control/analyze.py:44` 의 식 `f'알고리즘 변경: ' + ', '.join(...) or '-'` 에서 `+` 가 `or` 보다 먼저 계산돼 왼쪽이 항상 빈 문자열이 아님(AST 의 BoolOp 왼쪽이 BinOp). 자리표시자 없는 f 접두어(ruff F541)도 붙어 있었음
- **수정:** 괄호로 `join(...) or '-'` 를 먼저 계산하고 f 접두어를 뺌

    수정 전:

    ```python
            f'알고리즘 변경: ' + ', '.join(f'{r["event"]}={r["result"]}' for r in rows if r['event'].startswith('SET_')) or '-',
    ```

    수정 후:

    ```python
            '알고리즘 변경: ' + (', '.join(
                f'{r["event"]}={r["result"]}' for r in rows
                if r['event'].startswith('SET_')) or '-'),
    ```

- **검증:** PC 확인(2026-11-20). 경량 시뮬 demo(`archive/sim_runs_2026-11-20/20261120_t16_s3_demo_sim`)의 analyze_run 출력이 '알고리즘 변경: -'. ruff F541 0건

## T-55 대칭 자리에 놓고 켜면 저장 자세·홈 우선이 틀린 자세를 AMCL 에 넣고, 그 자세가 다시 저장됨

- **증상:**
  - (2026-11-23, 작업 지시 17-B 2번) pinky1 을 오른쪽 위, W1 의 대칭점 (1.64, 0.19)에 놓고 기동함
    - auto_localize 가 맞는 자세 best (1.576, 0.075, −95°) 0.0005 를 찾았으나, 대칭 후보 (0.109, −0.412, 85°) 0.0010 과 차이가 0.5 mm 라 모호로 판정함
    - 저장 자세가 W1 근처였으므로 `OK_SAVED` 가 틀린 W1 쪽 자세를 AMCL 에 넣음
    - 종료 때 그 틀린 자세가 다시 저장돼 다음 기동(17-B 3·4번)으로 이어짐
  - (2026-11-23, 18-T 2회차) 같은 자리에서 이번에는 `OK_HOME` 이 틀린 W1 쪽 (0.164, −0.400, 85°)을 넣음
    - 저장 자세 −60° 가 후보 방향과 맞지 않아 홈 근처 우선으로 넘어간 경우
    - 천장 카메라 판정으로 다시 넣지 않았다면 반대편에 있다고 믿고 주행했을 상황
- **원인:**
  - test_map_v05 는 180° 대칭에 가까워 스캔 점수만으로는 맞는 자리와 대칭 자리를 가르지 못함(T-50·T-51)
  - 모호할 때 쓰는 저장 자세·홈 우선(`scan_match.localize`)은 '로봇이 전에 있던 곳(또는 홈)에 그대로 있다'는 가정임
  - 사람이 로봇을 대칭 쪽으로 옮겨 놓으면 그 가정이 틀리고, 틀린 자세가 저장 자세로 굳음
- **수정(작업 지시 18):** 모호할 때 관제 PC 의 천장 카메라에 먼저 물음
  - `frybot_interfaces/srv/SpotCheck.srv` 신규
  - `frybot_control/ceiling_view.py`(계산부, ROS 없음), `ceiling_locator_node.py`(서비스 `/frybot/spot_check`), `ceiling_tool.py`(기준 화면·마커 등록·인쇄·점검) 신규
  - 로봇 쪽(`scan_match.localize`)
    - 모호하면 best 와 margin 안의 서로 다른 후보들을 `chooser` 로 넘김
    - `auto_localize._ask_camera` 가 서비스 발견·응답을 각각 `localize_camera_timeout_sec`(3 s)까지 기다림
    - `pick_by_camera` 가 고르면 `OK_CAMERA`. 못 고르거나 서비스가 없으면 예전 규칙(저장 자세 → 홈)
  - 고르는 조건
    - 한 후보만 점수 0.15 이상, 나머지 0.05 이하, 서로 30 cm 넘게 떨어짐
    - 점수 = 후보 둘레 20 cm 정사각형에서 빈 바닥 기준 화면과 Lab 색 차이 40 을 넘는 화소 비율
    - 근거(17-A·B, 18-T): 로봇이 선 자리 0.168~0.574, 빈 자리 0.000~0.050
    - 고르면 안 되는 경우: 가운데 C2 앞뒤 혼동 0.294/0.146(두 후보 11 cm), 다른 로봇이 대칭 자리 15 cm 옆 0.314/0.228(17-A #26)
  - 다른 로봇: 위치가 잡힌 다른 로봇이 20 cm 안에 있는 후보는 점수 −1(설명됨)이라 카메라가 고르지 않음
  - 영상 ↔ 지도 대응
    - 바닥 ArUco(DICT_4X4_50, id 40~43, roadmap.json `ceiling_markers`)가 4개 이상 보이면 그 프레임에서 호모그래피
    - 아니면 벽 바닥선 수동 대응(방사 왜곡 k=0.288)
  - 카메라 공유: `cam_record.py` 가 0.5 s 마다 원본 프레임을 `~/.frybot/ceiling/latest.jpg` 에 남기고, 노드는 장치가 바쁘면 2 s 안의 그 파일을 씀
  - 런치: `real.launch.py ceiling_camera:=true`(기본), `ceiling_device:=/dev/video0`

    수정 전(`scan_match.localize` 의 모호 처리 첫머리):

    ```python
            # 모호: 저장 자세 근처이면서 best 와 점수 차 margin 안인 후보 우선
            if saved is not None:
    ```

    수정 후:

    ```python
            camera = ''
            if chooser is not None:
                amb: list[Candidate] = []
                for c in cands:
                    if c.score < best.score + margin and all(not _close(
                            c, a, distinct_dist, distinct_yaw) for a in amb):
                        amb.append(c)
                pick, camera = chooser(amb)
                if pick is not None:
                    return MatchResult(amb[pick], best, second, 'OK_CAMERA',
                                       time.monotonic() - t0, camera)
            # 모호: 저장 자세 근처이면서 best 와 점수 차 margin 안인 후보 우선
            if saved is not None:
    ```

- **카메라가 없을 때의 한계(그대로 남음):** 이 결함은 카메라가 답할 때만 막힘
  - ceiling_locator 가 없거나(`ceiling_camera:=false`), 빈 바닥 기준 화면이 없거나(NO_REFERENCE), 카메라가 바쁘거나 읽히지 않거나(CAMERA_BUSY·CAMERA_FAIL), 장면이 크게 바뀌었거나(SCENE_CHANGED), 3 s 안에 답하지 않으면 예전과 똑같이 저장 자세·홈 우선이 틀린 자세를 넣을 수 있음
  - 가운데 자리처럼 위치가 같고 방향만 다른 모호성은 카메라로 풀지 못함(그대로 AMBIGUOUS)
  - 기준 화면 자동 갱신은 관제에 없는 로봇(꺼진 채 맵 안에 놓인 로봇)을 알 수 없어, 그 로봇이 기준 화면에 들어갈 수 있음
- **검증:** PC 확인(2026-11-23). 실기기 확인 필요
  - 단위(`frybot_mobile/test/test_ceiling_pick.py`, 실제 천장 프레임 `test/data/ceiling`)
    - 17-B 1·2·3번과 18-T 1·2회차는 실제 자리를 고름, 17-B 4번(C2)은 고르지 않음
    - 17-A #26 은 다른 로봇이 설명해 고르지 않음
    - 가짜 스캔(오른쪽 위, 저장 자세 W1): 카메라 없이는 `OK_SAVED` 가 틀린 W1, 카메라로는 `OK_CAMERA` 가 실제 자리, 카메라가 답하지 않으면 `OK_SAVED`(예전 그대로)
  - 단위(`frybot_control/test/test_ceiling_view.py`, 합성 영상): 수동 대응 k 0.288, 마커 4개 대응이 수동과 1 cm 안, 3개 이하면 수동, NO_REFERENCE·CAMERA_FAIL·SCENE_CHANGED, 다른 로봇 설명, 기준 화면 갱신
  - 통합(도메인 76, localhost)
    - 구성: 실기기 설정의 mobile_controller + 가짜 라이다·TF·AMCL + 녹화 프레임(17-B 2번)을 입력으로 받는 ceiling_locator, 저장 자세 W1
    - 가짜 스캔이 실제보다 깨끗해 `localize_margin:=0.03` 으로 실기기처럼 모호하게 만듦
    - 노드 있음: 후보 8곳 중 실제 자리 0.369, 나머지 0.000 → `OK_CAMERA`, initialpose (1.576, 0.080, −95°)
    - 노드 없음: `OK_SAVED` → 틀린 W1 (0.149, −0.439, 86°)(예전 규칙 그대로)
    - 처음에는 서비스 발견을 1 s 만 기다려 기동 직후 'no /frybot/spot_check service' 로 넘어갔음 → 발견·응답을 각각 3 s 까지 기다리게 고침
  - 카메라 공유(실제 /dev/video0)
    - 장치 직접: ok, W1 0.479 / 대칭 0.000
    - cam_record 녹화 중: 최신 프레임 파일로 ok 0.480 / 0.000, 녹화 30.1 fps 유지
    - 녹화 중 + 최신 파일 없음: CAMERA_BUSY
  - 18-T 실물 수동 재현(작업 지시 18-T, runs/20261123_02~04): 카메라 후보 판정이 5번 모두 실제 자리 쪽(0.31~0.40 대 0.000)

## T-56 Nav2 구간 실패 뒤 위치 점검에서 예외가 나 경로 결과가 사라지고 관제가 임무를 IN_PROGRESS 로 계속 잡음 (R16-50)

- **증상:**
  - (2026-11-23, 18-T 2회차 runs/20261123_03) B3→B2 구간에서 Nav2 가 collision ahead → Controller patience exceeded 로 실패함
  - 직후 mobile_controller 에 `Error raised in execute callback: 'NoneType' object has no attribute 'yaw'`, `Goal state not set, assuming aborted` 가 찍힘
  - 재시도·NAV2_FAILED 이벤트가 없음
  - 로봇 상태는 MOVING, 관제의 M0001 은 IN_PROGRESS 로 남음
  - MOVE_TO_VERTEX 가 '임무 M0001 수행 중'으로 거절돼 관제까지 재기동해야 했음
- **원인:**
  - `auto_localize.check_now` 의 Nav2 실패 분기(`fix is None and not standing`)가 결과를 로그로 남긴 뒤 return 하지 않음
  - 그대로 내려가 `fix.yaw`(fix=None)에서 AttributeError 가 남
  - 예외가 `mobile_controller._navigate`(경로 액션 실행 콜백) 밖으로 나가 경로 결과 없이 액션이 끝남
  - 2026-11-20 전체 리뷰에서 R16-50 으로 찾았으나 고치지 않았던 결함
- **수정:**
  - (1) `check_now`: 그 분기 끝에 `return False`
  - (2) `_navigate` 의 `check_now` 호출을 `(AttributeError, TypeError, ValueError, IndexError)` 로 감싸고 오류 로그 뒤 재시도로 진행
    - 근거: 위치 점검은 보조 진단임. 그 안의 계산(None 값, 스캔 배열 모양, numpy 의 ValueError 계열)이 실패해도 재시도 → NAV2_FAILED 반환은 반드시 이어져야 함. 결과가 사라지면 관제가 임무를 영구히 붙잡음
    - 맨 except·이유 없는 except Exception 은 쓰지 않음

    수정 전(`auto_localize.check_now`):

    ```python
                if fix is None and not standing:
                    ...
                    n.get_logger().warn(
                        f'{n.rid}: pose check ({why}): score {score:.4f} at '
                        f'({x:.3f}, {y:.3f}, {math.degrees(yaw):.0f} deg), '
                        f'{verdict}; {self._nearest(s)}')
                elif fix is None:
    ```

    수정 후:

    ```python
                        f'{verdict}; {self._nearest(s)}')
                    return False
                elif fix is None:
    ```

    수정 전(`mobile_controller._navigate`):

    ```python
                    if self.locz is not None and self.locz.check_now(
                            f'Nav2 failed the segment to {route[tgt].node_id}'):
                        time.sleep(1.0)            # AMCL 이 새 자세를 내도록
    ```

    수정 후:

    ```python
                    fixed = False
                    if self.locz is not None:
                        try:
                            fixed = self.locz.check_now(
                                f'Nav2 failed the segment to '
                                f'{route[tgt].node_id}')
                        except (AttributeError, TypeError, ValueError,
                                IndexError) as err:
                            self.get_logger().error(
                                f'{self.rid}: pose check failed ({err!r}), '
                                'going on with the Nav2 retry')
                    if fixed:
                        time.sleep(1.0)            # AMCL 이 새 자세를 내도록
    ```

- **검증:** PC 확인(2026-11-23). 실기기 확인 필요
  - 단위(`frybot_mobile/test/test_check_now.py`): Nav2 실패 + fix 없음이면 False 와 로그, 잠금 해제. fix 가 있으면 예전처럼 initialpose 2번
    - 수정 전 코드(임시 복사본)에서는 `AttributeError: 'NoneType' object has no attribute 'yaw'` 로 실패, 수정 후 통과
  - 통합(도메인 76): task_manager + 실기기 설정 mobile_controller + 가짜 라이다·AMCL + 목표를 모두 실패시키는 가짜 Nav2, B2 → B3 이동
    - 수정 후: 'pose check ... no correction needed' → 'retry 1/2', 'retry 2/2' → 'giving the route back (NAV2_FAILED)'. 관제 경로 재시도 2번 뒤 M0001 `SUSPENDED`, 로봇 IDLE
    - 수정 전(임시 복사본): 첫 실패에서 위 예외, 임무 `IN_PROGRESS`·로봇 MOVING 으로 남음(실기기와 같음)
  - 위치 점검 안에서 이 네 가지가 아닌 예외가 나는 경우는 여전히 경로 결과를 잃을 수 있음(확인 필요)

## T-57 세 대를 함께 띄우면 로봇이 천장 카메라 서비스(/frybot/spot_check)를 3초 안에 찾지 못함

- **증상:** (2026-11-23, 작업 지시 19 1회차 runs/20261123_05_ceiling_loc_3robots_home)
  - pinky1·2·3 을 W1·W2·W3 에 놓고 `real.launch.py` 로 함께 띄움. 세 대 모두 라이다 판정이 모호했음
  - 세 대 모두 `camera no /frybot/spot_check service in 3.0 s` 로 카메라에 묻지 못하고 `OK_HOME` 으로 감(이번에는 맞는 자리)

    ```
    pinky1: auto localisation OK_HOME in 6.4 s, best (0.084, -0.495, 95 deg) score 0.0018, next distinct (1.656, 0.135, -90 deg) score 0.0062, saved (0.087, -0.525, -90 deg), camera no /frybot/spot_check service in 3.0 s -> (0.084, -0.495, 95 deg)
    ```

  - ceiling_locator 는 로봇이 묻기 약 25 s 전에 떠 있었고 PC 에서는 서비스가 보였음. 요청은 한 건도 오지 않음
  - 같은 순간의 프레임을 `ceiling_tool check` 로 판정하면 세 대 모두 실제 자리 0.58·0.37·0.40, 대칭 자리 0.0 이라 고를 수 있었음
- **원인(19-B 진단, 실측):** 로봇에서 robot_remote 와 같은 탐색 환경(ROS_STATIC_PEERS=PC[;팔], LOCALHOST)으로 임시 rclpy 노드를 만들어 SpotCheck 클라이언트의 발견·응답 시간을 잼

  | 조건 | 노드를 만든 때 | 서비스 발견 | 응답 |
  |---|---|---|---|
  | 관제만, 로봇 스택 없음(4회) | - | 즉시(0 s) | 0.9~1.1 s |
  | 관제 + pinky1 한 대 기동 중(3회) | - | 즉시 | 1.0~1.2 s. 이때 pinky1 의 실제 기동도 `OK_CAMERA` |
  | 세 대 동시 기동, 런치 전에 만든 노드(3대) | 런치 전 | 런치 뒤 1.6~1.7 s | 1.0~2.5 s |
  | 세 대 동시 기동, 기동 중 만든 노드(3회) | 런치 뒤 21~30 s | 만든 뒤 20.5·25.1·28.3 s(런치 뒤 44~58 s) | 1.3·3.6 s. 1회는 15 s 안에 응답 없음(관제에 약 14 s 늦게 도착) |

  - 탐색 설정(peers/LOCALHOST)은 문제가 아님(런치 전에 만든 노드는 1.6 s 에 봄)
  - 세 대가 함께 뜰 때, 기동 중에 새로 생긴 참가자(mobile_controller 포함)는 PC 와 서로 발견하는 데 20~28 s 걸림. 발견 직후 첫 요청도 늦게 도착할 수 있음
  - mobile_controller 는 런치 뒤 20~35 s 에 뜨고 스캔 매칭 4~14 s 뒤에 물으므로, 3 s 대기로는 모자랐음
  - 같은 시간대에 로봇 SSH 연결 시간 초과·끊김(pinky1, pinky2)도 있었음. Wi-Fi 혼잡(T-38·T-40 부류)으로 추정, 확인 필요
  - 실제 기동 4회 × 3대 모두 'no service in 3 s' 였음(1회는 'no answer in 3 s')
  - 클라이언트는 이미 `AutoLocalizer` 초기화 때 만들어지고 있었음(모호 판정 뒤에 만드는 것이 아님)
  - 탐색 지연 자체(20~28 s)는 이번에 고치지 않음(T-40 부류, 수치만 기록)
- **수정:**
  - (1) `auto_localize._ask_camera`: 발견·응답을 각각 3 s 기다리던 것을, 클라이언트 생성 뒤 `localize_camera_wait_sec`(35 s)까지로 바꿈. 35 s 는 실측 최댓값 28.3 s 에 여유를 둔 값(기획 승인)
    - 응답이 `localize_camera_timeout_sec`(3 s) 안에 없으면 남은 시간 안에서 다시 요청함. 먼저 온 응답을 쓰며, 늦게 도착한 앞 요청의 응답도 받음
    - 상한을 넘겨 불렸어도 최소 3 s 는 기다림
    - 대기 시작·발견·응답 시각을 로그 한 줄씩 남김
    - 기다리는 동안 상태는 `LOCALIZING`(탐색 스레드가 끝날 때까지 그대로)
    - `localize_budget_sec`(30 s)는 지금도 스캔 매칭에만 걸림(카메라 문의는 매칭 뒤)
  - (2) `mobile_controller`: 파라미터 `localize_camera_wait_sec`(35.0)
  - (3) `robot.launch.py`: 인자 `localize_camera`(true), `localize_camera_wait_sec`(35.0)를 내보냄. `robot_remote --arg` 로 넘길 수 있음
  - (4) `real.launch.py` + `remote.remote_bringup(extra_args=...)`: `ceiling_camera:=false` 면 로봇에 `localize_camera:=false` 를 넘겨, 카메라를 끈 운용에서는 기다리지 않음
    - `robot_remote` 로 직접 띄우면 기본은 켬. 카메라 노드가 없으면 모호할 때마다 노드 생성 뒤 35 s 까지 기다린 뒤 예전 규칙으로 감

    수정 전(`auto_localize._ask_camera`):

    ```python
            t = float(self.p['camera_timeout'])
            if not self.cli.wait_for_service(timeout_sec=t):
                return None, f'no /frybot/spot_check service in {t:.1f} s'
            ...
            fut = self.cli.call_async(req)
            fut.add_done_callback(lambda _: done.set())
            if not done.wait(t):
                fut.cancel()
                return None, f'no answer in {t:.1f} s'
            r = fut.result()
    ```

    수정 후:

    ```python
            t = float(self.p['camera_timeout'])
            t_ask = time.monotonic()
            end = max(self.cli_t + float(self.p['camera_wait']), t_ask + t)
            log.info(f'{rid}: camera: waiting for /frybot/spot_check '
                     f'(node up {t_ask - self.cli_t:.1f} s, '
                     f'wait up to {end - t_ask:.1f} s)')
            if not self.cli.wait_for_service(timeout_sec=end - t_ask):
                return None, (f'no /frybot/spot_check service in '
                              f'{time.monotonic() - t_ask:.1f} s')
            ...
            while True:
                fut = self.cli.call_async(req)
                fut.add_done_callback(lambda _: done.set())
                futs.append(fut)
                left = end - time.monotonic()
                if done.wait(max(min(t, left), 0.0)) or left <= t:
                    break
            if not done.is_set():
                for f in futs:
                    f.cancel()
                return None, (f'no answer in {time.monotonic() - t_found:.1f} s '
                              f'({len(futs)} requests)')
            r = next(f.result() for f in futs if f.done())
    ```

    수정 후(`real.launch.py`):

    ```python
            extra = ([] if g('ceiling_camera') == 'true'
                     else ['localize_camera:=false'])
            nodes += remote_bringup(robots, map_id, robots_file=g('robots_file'),
                                    poses=poses,
                                    discovery=discovery, extra_args=extra)
    ```

- **검증:** PC 확인(2026-11-23). 실기기 확인 필요
  - 단위(`frybot_mobile/test/test_camera_wait.py`, 가짜 클라이언트) 6건:
    - 서비스가 늦게 보임
    - 첫 요청 유실 뒤 재요청
    - 늦게 온 첫 응답 사용
    - 끝까지 서비스 없음(상한에서 포기)
    - 응답 없음(상한에서 포기, 요청 취소)
    - 상한을 넘겨 불림(최소 3 s)
    - 수정 전 코드(임시 복사본)에서는 6건 중 4건 실패, 수정 후 6건 통과. 전체 pytest 68 passed
  - 가짜 통합(도메인 76): 가짜 라이다·AMCL과 실제 천장 프레임 파일을 쓰고, `localize_margin` 0.016 으로 모호하게 만듦
    - ceiling_locator 를 12 s 늦게 띄움: 'waiting ... (node up 0.8 s, wait up to 34.2 s)' → 'service found after 11.8 s' → 'answer after 0.3 s (1 requests)' → `OK_CAMERA` (0.091, -0.557, 91 deg)
    - ceiling_locator 없음: 'no /frybot/spot_check service in 34.3 s' 뒤 `OK_HOME`
    - `localize_camera:=false`: 기다리지 않고 바로 `OK_HOME`
    - `remote_bringup` 명령: `ceiling_camera:=false` 일 때만 `--arg localize_camera:=false` 가 붙음
  - 실기기(2026-11-23, 이동 없음, 홈 W1·W2·W3, 모두 +y)
    - 두 대(runs/20261123_06_ceiling_loc_2robots_home_retry, pinky1·3): 둘 다 서비스 즉시 발견, 응답 0.1·0.3 s, `OK_CAMERA`(실제 자리 0.515·0.426, 대칭 자리 0.000)
    - 세 대(runs/20261123_07_ceiling_loc_3robots_home_retry): 세 대 모두 `OK_CAMERA`. 노드 생성부터 응답까지 pinky1 26.7 s(6.8 s 에 발견, 응답은 요청 7번째에 19.8 s 뒤), pinky2 31.4 s(22.1 s 에 발견, 요청 3번, 9.2 s), pinky3 26.3 s(24.6 s 에 발견, 1.8 s). 35 s 상한에 대한 여유는 pinky2 가 3.6 s 로 가장 작음
    - 넣은 자세와 천장 화면 위치(덩어리 중심)의 차이는 5.0~5.4 cm
    - 2회차 임의 자리(runs/20261123_08_ceiling_loc_3robots_moved): pinky1·3 `OK_CAMERA`(대칭 자리 0.000), pinky2 는 모호하지 않아 `OK`. 노드 생성부터 응답까지 pinky1 28.8 s(19.9 s 에 발견, 요청 2번), pinky3 32.1 s(31.5 s 에 발견) -> 35 s 상한까지 2.9 s 남음(지금까지 가장 빠듯함)
