# FryBot 전체 코드 리뷰 체크리스트

작성: 2026-11-16. 대상은 `src/frybot`의 6개 패키지입니다. `frybot_sim`은 실기기 운영에서 쓰는 대역만 포함합니다.
순위 기준: ① 실물이 움직이거나 다칠 수 있는가 ② 실기기에서 검증되지 않았는가 ③ 다른 코드가 얼마나 기대는가.
경로는 `src/frybot/` 기준이고, 줄 수는 작성 시점 값입니다. 결과는 각 항목 아래에 `- 발견:` 줄로 적고, 수정한 내용은 `docs/TROUBLESHOOTING.md`에 기록합니다.

> 체크 표시는 파일을 검토했다는 뜻이며 결함 수정·실기기 검증 완료를 뜻하지 않습니다. A~H 항목별 정정·조치는 [17일 리뷰 통합](2026-11-17_CODE_REVIEW.md)을 참고합니다. 본문의 코드 줄 수와 위치는 당시 값입니다.

## 0순위: 통신 규격 (먼저 읽기, 약 140줄) — 리뷰 완료 2026-11-16

- [x] `frybot_interfaces/msg/Waypoint.msg` (5): `not_before`의 시간 기준(unix 초), 시뮬 시계와 벽시계가 섞이지 않는지
  - 발견(R0-5, 낮음): 로봇이 `not_before`를 읽지 않음. 출발 시각은 관제가 허가를 늦게 내는 방식으로만 지켜짐. 정의 주석과 실제가 다름
  - 조치(2026-11-16): 정의를 실제 동작에 맞춤(참고용 값, 출발 시각은 관제가 허가로 지킴)
- [x] `frybot_interfaces/msg/TrafficGrant.msg` (5): `granted_index`와 `plan_version`의 의미, 옛 버전 허가를 무시하는지
  - 발견(R0-1, 높음): 로봇은 허가를 `plan_version`별로만 저장하고(`mobile_controller._grant`) 지우지 않음. 관제의 `plan_version`은 0부터 다시 셈(`fleet_core.Robot.plan_version`). Task Manager만 재시작하면 새 경로 pv=1에 옛 pv=1의 큰 `granted_index`가 적용되어, 허가받지 않은 구간까지 전진할 수 있음
  - 조치(2026-11-16): 경로 번호를 시각 기반 값에서 시작, 로봇은 옛 허가를 버리고 관제 재시작을 감지
  - 발견(R0-2, 높음): 허가는 락을 잡을 때 한 번만 발행되고(`fleet_core._drive`) 다시 보내지 않음. 메시지가 유실되거나 로봇 구독자가 아직 연결되지 않았으면 로봇은 `WAIT_GRANT`로 계속 서 있음. 관제는 그 노드 락을 계속 잡고 있어 다른 로봇도 막힘. QoS가 RELIABLE이지만 TRANSIENT_LOCAL은 아님
  - 조치(2026-11-16): 진행 중인 경로의 허가를 0.5초마다 재발행
  - 발견(R0-7, 낮음): `task_id`는 로봇이 쓰지 않음
  - 조치(2026-11-16): 기록용임을 정의에 명시
- [x] `frybot_interfaces/msg/RobotStatus.msg` (14): 상태 문자열 목록이 `device_state.py`와 일치하는지, 배터리 단위(0~100)
  - 발견(R0-4, 중간): 실제 `state` 값은 IDLE/MOVING/WAIT_GRANT/PAUSED_GUEST/CHARGING과 팔 작업 이름(LOAD 등). 주석의 ARM_BUSY와 E_STOP은 보내지 않음. `node_id`, `error`는 채우지 않음 → 로봇 쪽 오류(Nav2·도킹 실패, 드라이버 이상)가 상태 보고에 나타나지 않고, 액션 결과로만 전달됨
  - 조치(2026-11-16): `node_id`, `error`를 채우고 주석의 상태 목록을 실제 값으로 수정
  - 실기기 배터리 토픽의 단위(0~1인지 0~100인지)는 2순위에서 `pinky_bringup`과 대조
- [x] `frybot_interfaces/msg/TaskEvent.msg` (11): 상태 문자열을 정리한 곳(주석의 "see docs")이 실제로 있는지
  - 발견(R0-6, 낮음): 참조할 문서가 없음. 실제로 발행되는 RETURNED, RESUMED, REASSIGNED, COOKING이 주석에 없음
  - 조치(2026-11-16): 상태 전체 목록을 메시지 정의에 기재
- [x] `frybot_interfaces/action/NavigateRoute.action` (16): mode 값(NORMAL/GUIDE/YIELD), 결과 reason 목록, 피드백 상태
  - 발견(R0-6, 낮음): mode 주석에 YIELD가 없음. reason에 NAV2_FAILED(로봇)와 REJECTED(관제가 만들어 냄)가 없고, E_STOP은 실제로 보내지 않음
  - 조치(2026-11-16): 주석 수정. `E_STOP`은 비상 정지 채널로 실제 전송됨
- [x] `frybot_interfaces/action/ArmJob.action` (11): job 목록, `params_json`의 형식
  - 발견(R0-7, 낮음): `params_json` 형식이 정해져 있지 않음(현재 `table_id`, `menu`). 서빙 팔 액션 서버는 취소를 받지 않아(cancel_callback 없음) 비상 정지가 팔 작업을 멈추지 못함. 실물 팔이 붙으면 중간 이상
  - 조치(2026-11-16): 키 정의, 서빙 팔 액션 취소 지원, 비상 정지 시 팔 작업 취소. 조리 팔 대역은 미지원
- [x] `frybot_interfaces/srv/*.srv` (6개, 41): `AdminCommand`와 `FleetCommand`의 역할 구분, 실패 응답 규칙
  - 발견(R0-6, 낮음): `AdminCommand` 주석의 CANCEL_VISIT는 구현이 없어 "unknown command"가 돌아옴. 구현된 END_USE, SET_STANDBY, MOVE_TO_VERTEX는 주석에 없음. `FleetCommand`에도 SET_STANDBY, MOVE_TO_VERTEX가 없음
  - 조치(2026-11-16): 두 서비스의 명령 목록을 구현대로 수정
- [x] `frybot_interfaces/CMakeLists.txt`, `package.xml`: 문제 없음
- 규격 밖 관찰(R0-3, 중간): 로봇에게 가는 비상 정지 전용 채널이나 관제 생존 신호가 없음. ESTOP은 액션 취소(`cancel_route`)로만 전달됨. 목표가 아직 수락되지 않은 순간에는 취소할 핸들이 없어 목표가 남음(허가가 없어 로봇은 서 있음). 관제나 네트워크가 끊기면 로봇은 이미 허가받은 구간까지는 계속 감. 1순위에서 로봇 쪽 처리를 이어서 확인
  - 조치(2026-11-16): `FleetHeartbeat`(`/fms/heartbeat`) 추가. 상세는 `docs/2026-11-16_CHANGES.md` 4장

## 1순위: AMR 제어기 (`mobile_controller.py`, 690줄) — 리뷰 2026-11-17 (도킹은 4순위에서)

- [x] 파라미터와 초기화(`__init__`): `drive`, `pose_source`, `battery_topic` 등 실기기용 기본값
  - 발견: 실기기 값은 `robot.launch.py`가 지정(`drive=nav2`, `pose_source=tf`, `battery_topic`). 문제 없음. 배터리 단위는 R2-3
- [x] 위치 입력(`_odom`, `_tf_pose`, `_initial_pose`, `_gz_pose`): TF를 못 받을 때 동작, AMCL 초기 자세 전송 시점
  - 발견(R1-2, 중간): `_tf_pose`가 최신 TF를 시각 확인 없이 씀. AMCL이 죽어도 옛 자세로 직접 주행(양보 후진)을 계속함. `navigator.py`의 `bond_timeout: 0.0`이라 lifecycle manager도 알아채지 못함. 한계는 뒤쪽 라이다 0.10 m 검사뿐. `except Exception`은 `tf2_ros.TransformException`으로 좁힐 수 있음
- [x] 경로 실행(`_navigate`): 허가 받은 구간까지만 전진하는지, 취소·선점 처리, `plan_version` 비교
  - 발견(R1-6, 낮음): `route[0]`까지는 허가 없이, 거리 제한 없이 이동(`reached = -1`일 때 `tgt = 0`). 관제가 1 m 이내 노드만 주므로(`rejoin_max_dist`) 실제로는 제한되지만 로봇 쪽 방어는 없음
  - 조치(2026-12-05): 로봇 쪽 방어는 그대로(실기기 재배포 없이). 관제 쪽에서 허가 없는 첫 노드가 허가만 받고 떠나지 못한 노드가 되던 경우를 막음(T-100: 출발 전 실패 뒤, T-101: 정지·재시도 뒤 경로 시작). 경로 첫 노드는 이제 서 있는 노드이거나, 구간 중간·노드 밖이면 그 구간의 앞 노드·`_rejoin` 노드(예전과 같음)
  - 발견(낮음): 선점 시 옛 실행 스레드의 `_stop()`이 새 경로가 막 보낸 Nav2 목표를 취소할 수 있음(`self.n2` 공유). 새 루프가 다시 보내므로 스스로 회복
- [x] 허가 수신(`_grant`): 다른 로봇·옛 계획의 허가 무시
  - 발견: 문제 없음. 다른 로봇·옛 `plan_version` 허가를 버리고, 유실은 0.5초 재발행으로 메움
- [x] 직접 주행(`_step_toward`, `_rotate`, `_creep`): Nav2를 거치지 않는 경로. 장애물 검사가 없는 상태에서 속도와 거리 한계
  - 발견(R1-1, 높음): `drive=nav2`에서 `_stop()`이 Nav2 목표만 취소하고 0 속도를 보내지 않음. 실측 지도의 양보 후진(`_step_toward`로 `cmd_vel` 직접 발행) 중 경로가 취소·선점되면 마지막 속도가 남음. `pinky_bringup/bringup.py`의 `twist_callback`에 `cmd_vel` 시간 초과가 없어 허가받지 않은 구간으로 계속 후진할 수 있고, 이때 뒤쪽 라이다 검사도 돌지 않음. 도킹 `_creep`(start/settle 단계)도 같음(실측 지도에는 도크가 없어 시뮬에만 해당). 확인 필요: 모터 드라이버 자체의 명령 시간 초과
  - 조치(2026-11-17): `_stop()`이 `drive != kinematic`이면 항상 0 속도를 한 번 발행(T-22). 실기기 미확인
  - 발견(낮음): `_rotate`(도킹 회전·트림)에 시간 제한이 없음. `_creep`은 4초 제한 있음
- [x] Nav2 연동(`_nav2_segment`, `_nav2_accepted`, `_nav2_result`, `_nav2_cancel`, `_refresh_costmap`, `_set_speed_limit`): 3회 실패 후 직접 주행으로 바뀌는 조건
  - 발견: 실측 지도에서는 직접 주행으로 바꾸지 않고 구간 재시도(`nav2_retries`) 뒤 `NAV2_FAILED`를 돌려줌. "3회 실패 후 직접 주행"은 시뮬 지도에만 해당. 문제 없음
- [x] 도킹(`_dock_segment`, `_detected`, `_dock_accepted`, `_dock_result`, `_dock_cancel`): 4순위에서 다시 봄
  - 발견(2026-11-20): 4순위 항목에서 함께 봄(아래 4순위 참고)
- [x] 손님 안내(GUIDE): 후진 속도, 손님 이탈(`follow_pause_dist`, `guest_timeout`) 처리
  - 발견(R1-3, 낮음): 손님 이탈 검사가 `/sim/world_state`에 의존해 실기기에서는 검사 없이 후진 안내만 함. `REAL_ROBOT_GUIDE.md` "아직 없는 것"에 이미 적혀 있음
  - 조치(2026-11-17): 검사를 `/frybot/guest_track` 토픽 기준으로 바꾸고 실측 지도 안내 후진 추가(T-28). 실기기 추적 입력은 아직 없음
- [x] 비상 정지와 통신 끊김: 관제와 연결이 끊기거나 비상 정지가 오면 `_stop`이 반드시 불리는지
  - 발견: 비상 정지와 `WAIT_FMS`는 0 속도를 따로 보내 정상. 일반 취소·선점은 R1-1
  - 발견(R1-5, 낮음): 노드 종료(`main`) 때 0 속도를 보내지 않음. 직접 주행 중 노드가 죽으면 마지막 속도가 남음
  - 발견(2026-11-18, 낮음): `stop_all.sh`로 끝낼 때 경로 실행 중이던 제어기가 컨텍스트 종료 뒤 `_stop()`의 0 속도 발행에서 `RCLError`(publisher's context is invalid)를 냄. P1(실기기 정리) 전부터 있음(Gazebo 로그). 미수정
- [x] 팔 작업(`_arm_job`): 실기기 서빙 팔이 없을 때의 동작
  - 발견(낮음): 실기기에 서빙 팔이 없어도 시간만 지나면 성공을 돌려줌(대역). 취소와 비상 정지는 처리함
- [x] 상태 보고(`_publish`): 주기, 상태 코드, 오류 필드
  - 발견(R0-8, 낮음): `YIELD`, `YIELD_BLOCKED` 상태를 보내는데 `RobotStatus.msg` 주석의 상태 목록에 없음
  - 발견(R1-4, 낮음): 실기기에서도 가짜 바퀴 관절값(`l_wheel_joint` 등)을 `/pinkyN/joint_states`에 10 Hz로 발행. `pinky_bringup`도 같은 토픽에 `left_wheel_joint`를 냄. 확인 필요: RViz 모델 영향
  - 조치(2026-11-18): 가짜 바퀴 관절값, map → base TF, 가짜 배터리, `/gz/model_poses`, `/sim/world_state`를 `sim_backend.py`로 옮겨 시뮬 값일 때만 냄(T-36). 실기기 RViz 표시는 실기기 확인 필요

## 2순위: 로봇 기동과 Nav2 설정 (약 390줄)

- [x] `frybot_mobile/launch/robot.launch.py` (58): `pinky_bringup` 네임스페이스 씌우기, TF 토픽 분리, `drivers:=false`, 맵 경로
  - 발견: 문제 없음
- [x] `frybot_mobile/launch/navigator.launch.py` (31): `mode:=real`의 시계와 프레임 이름
  - 발견: 문제 없음
- [x] `frybot_mobile/frybot_mobile/navigator.py` (58): 노드 목록, lifecycle, 임시 파라미터 파일 생성
  - 발견(낮음): `bond_timeout: 0.0`으로 Nav2 노드가 죽어도 감지하지 않음(R1-2와 연결). 임시 파라미터 폴더(`mkdtemp`)를 지우지 않음
- [x] `frybot_mobile/config/nav2_store.yaml` (230): 속도·가속, footprint, 목표 허용 오차, costmap 레이어와 inflation, AMCL, 도킹 게인
  - 발견(R2-1, 낮음): 주석이 실제와 다름. `amcl.set_initial_pose`의 "제어기가 초기 자세를 보냄"은 실측 지도에서 해당 없음. 머리말의 "시뮬과 실기기에서 그대로 사용"과 달리 `navigator.py`가 실측 지도에서 `use_rotate_to_heading`, `allow_reversing`을 덮어씀
  - 조치(2026-11-18): 머리말과 `amcl.set_initial_pose` 주석을 실제 동작에 맞춤(실기기 정리 P1)
  - 발견(R2-2, 낮음): 지도 해상도 5 cm(`test_map_v001.yaml`)에 `xy_goal_tolerance` 1.5 cm. 전역 costmap `resolution: 0.01`은 static layer에서 무시됨. 확인 필요: 실기기 도착 판정 지연
- [x] `frybot_mobile/config/segment_bt.xml` (12): 회복 동작이 없는 설계가 실기기에서 안전한지
  - 발견: 회복 동작 없음은 설계대로. 실기기 안전성은 확인 필요
- [x] `frybot_mobile/package.xml` (27), `setup.py`: 로봇 설치 의존성
  - 발견(R16-30, 낮음): 기존 G17 여전함. `geometry_msgs`·`nav_msgs`·`sensor_msgs`·`std_msgs`·`tf2_msgs`·`launch`·`launch_ros`·`ament_index_python`·`python3-yaml` 미선언, test_depend `python3-pytest` 없음. setup.py 의 `config/*` 설치는 정상
- [ ] 대조: `pinky_pro/pinky_bringup`이 실제로 내는 토픽과 프레임 이름(수정하지 않고 확인만)
  - 발견(일부만 대조): `cmd_vel` 시간 초과 없음(R1-1), 바퀴 관절 이름 `left_wheel_joint`/`right_wheel_joint`(R1-4)
  - 발견(R2-3, 낮음): `battery/percent`가 0~100인지 확인하지 못함. 0순위의 메모가 그대로 남음
  - 발견(2026-11-20): 이번에도 대조하지 않음(외부 저장소, 실기기 확인 필요)

## 3순위: 공용 기하 정보 (약 560줄)

- [x] `frybot_control/frybot_control/layout.py` (294): 치수 변환 `m()`, `SAFE_DIST`, 로드맵 `build_roadmap()`, `docks()`, 마커 ID·크기·높이, `HOME_SPOTS`, `Graph`
  - 발견(R16-31, 낮음): `m()`·`SAFE_DIST`·`build_roadmap()`·`docks()`·마커·`HOME_SPOTS`·`Graph` 문제 없음. `ROBOT_W, ROBOT_L`(:12) 참조 0건(삭제 후보 D-08). 머리말 "single source of truth" 는 실측 지도 이후 맞지 않음(주석 오류 목록)
- [x] `frybot_control/frybot_control/map_catalog.py` (52): 활성 맵 선택, 맵별 좌표계
  - 발견(R16-32, 낮음): `selected_map_id()`(:19-25) 호출 0건(삭제 후보 D-09), 이를 쓴다는 주석(:30-31)이 틀림
- [x] `frybot_control/frybot_control/maps/test_map_v001/` (`roadmap.json` 151, `.yaml` 6, `.pgm`): 원점, 해상도, 로드맵과 맵의 일치
  - 발견(2026-11-20): 실측 지도 6개 모두 노드가 빈 칸 위(pgm 값 100 이상), homes·waiting 노드 존재. `docking_candidates` 키는 읽는 코드 0곳(README 형식 표에만 있음, 확인 필요)
- [x] `frybot_control/frybot_control/store_map.py` (52): `export_map` 출력이 실기기 map_server와 맞는지
  - 발견(2026-11-20): proto 출력과 maps/proto 의 키·크기 일치. 머리말 "the real robots load the exported file" 은 실측 지도를 쓰는 지금과 다름(주석 오류 목록)
- [x] `frybot_control/setup.py`: 맵 파일이 `package_data`로 설치되는지
  - 발견(2026-11-20): json·yaml·pgm 이 package_data 로 설치됨, entry point 6개 정상. test_depend `python3-pytest` 없음(낮음)

## 4순위: 정밀 도킹 (약 220줄 + 1순위의 도킹 부분)

- [x] `frybot_mobile/frybot_mobile/aruco_dock_detector.py` (216): 카메라 보정값 출처, 영상 시각과 오도메트리 맞추기, 마커를 놓쳤을 때 4초 유지, 잘못 인식한 경우
  - 발견(R16-20, 낮음): 보정값은 `camera_info` 가 없으면 hfov 이상 핀홀·왜곡 0. 실측 지도 도크에 마커가 없어 실기기에서는 뜨지 않음(시뮬 전용). 잘못 인식 방어는 id 일치 + 법선 방향뿐(재투영 오차·지도 위치 차이로 거르지 않음). 영상 시각 보간·4초 유지는 정상. 파라미터 `robot_id`(:58) 선언만 함
- [x] `mobile_controller.py`의 `_dock_segment` 이하: 도킹 실패와 시간 초과, 벽 쪽으로 계속 미는 경우
  - 발견(R16-21, 중간, [안전] 확인 필요): 도킹 단계에서 앞 라이다 스캔이 1초 넘게 없을 때(`front is None`)도 도킹을 취소하고 도착(성공)으로 침(:1009-1024, 1064-1065, 1100). 멈추는 방향이라 충돌은 없으나 관제는 OK 를 받고 다음 작업(LOAD)을 시작. 실패 사유로 돌려줄지 판단 필요
  - 발견(R16-22, 중간, [안전] 확인 필요): 도킹 실패·지나침 뒤 Nav2 대체 경로(`drive` 단계, :1033-1048)에는 T-46 앞 라이다 검사가 없음(costmap 충돌 검사만)
  - 발견(R16-23, 중간, 확인 필요): pose_dock(실기기 D1_STOP) 접근 종료 `along <= 0.006`, 지나침 `along < -0.02` 를 AMCL 자세로 판정. cm 단위 흔들림이 mm 판정을 좌우(실기기 정차 오차 측정 필요)
  - 발견(R16-24, 낮음): align/turn 회전(:976, 989)에 시간 제한 없음(trim 은 `dock_trim_timeout` 생김). 선점된 옛 스레드의 `_dock_cancel()` 이 새 도킹 상태 `self.dk` 를 지움(새 루프가 처음부터 다시 해 회복). `r.status == 4` 숫자 대신 `GoalStatus.STATUS_SUCCEEDED` 권장
- [x] `nav2_store.yaml`의 `docking_server` 부분
  - 발견(2026-11-20, 낮음): `max_retries 0`·`dock_approach_timeout 20`·`initial_perception_timeout 4` 는 제어기의 대체 흐름과 맞음. `wait_charge_timeout` 은 충전 도크가 아니라 무의미(무해). "server aims 0.25 m behind" 주석은 opennav_docking 소스와 대조 못 함(확인 필요)

## 5순위: 관제의 실기기 입력 처리 (약 1,200줄)

- [x] `frybot_control/frybot_control/task_manager_node.py` (141): QoS, 액션 수락 거부와 결과 유실, 서비스 콜백
  - 발견(낮음): `_submit`의 `except Exception`. 생존 신호 타이머가 `_tick`과 같은 단일 스레드라 계획이 2초 넘게 걸리면 로봇이 `WAIT_FMS`로 섬(멈추는 방향)
- [x] `fleet_core.py`의 `on_robot_status`, `on_route_progress`, `on_route_result`: 순서가 뒤바뀐 메시지, 옛 `plan_version`
  - 발견(R16-02, 중간): `on_route_result` 가 결과의 `reached` 를 쓰지 않음(:1600, 실패 분기). 진행 피드백이 유실되면 idx·node·락이 실제보다 뒤인 채로 재시도 계획(빈도 확인 필요)
  - 발견(R16-03, 낮음): 실패한 경로 뒤 `heading` 이 남음(실패 분기·`_claim_vertex` 가 지우지 않음). T-45 홈 복귀 재시도 조건 `not r.heading`(:394-397)이 다시 참이 되지 않아 복귀가 멈출 수 있음(`_move_to_vertex` 만 따로 지움 :1849)
  - 조치(2026-12-05): 작업 지시 36, T-100(3차 연동테스트 B-13). 재시도하지 않는 경로 실패 분기(`on_route_result`)에서, 로봇 보고 위치가 출발 노드에서 `off_node_dist`(6 cm) 안이면(허가만 받고 떠나지 않음) `heading` 을 지우고 허가한 노드의 락을 풂(`_claim_vertex`). 구간 중간에 선 로봇과 재시도 분기(NAV2_FAILED·REJECTED·FMS_RESTART·DOCK_*·E_STOP)는 그대로. 재시도 분기에 남는 같은 뿌리는 보고서 `archive/sim_runs_2026-12-05/20261205_wo36_REPORT.md` 4절
  - 조치(2026-12-05): 작업 지시 37, T-101. T-100 판정을 `_settle_on_node` 로 모으고 `_start_move` 에서도 부름: 경로 없이 서 있고 위치 보고가 믿을 만하며(연결·위치 추정 중 아님·1 s 안의 보고) 보고 위치가 서 있는 노드 6 cm 안이면 heading 을 지움. 몸이 SAFE_DIST 안으로 걸친 노드의 락은 남김(`_rejoin` 기준). 허가 직후 ESTOP·PAUSE 뒤 새 임무·재개, 재시도 이유(REJECTED·FMS_RESTART·DOCK_*)·해제 직후 E_STOP 의 재시도 경로가 서 있는 노드에서 시작. 보고서 `archive/sim_runs_2026-12-05/20261205_wo37_REPORT.md`
- [x] `fleet_core.py`의 `_drive`, `_blocker`, `_resolve_stall`, `_retreat`, `_yield_done`: 정체 판정 시간, 양보 반복
  - 발견(R5-3, 중간): 계획에 든 대기와 "양보하지 않고 우회"한 판단이 로그에 남지 않음. 11/16 실기기 실행에서 겹침 6번이 모두 락 대기 → 정체 재계획으로 처리됐는데 양보 이벤트는 0건(T-23)
  - 조치(2026-11-17): `PLAN_WAIT`, `YIELD_SKIP` 이벤트 추가(판단은 그대로)
  - 발견(R5-6, 중간): 상대가 이미 양보해 물러나는 중인데 `_resolve_stall`이 나도 물러나게 함. 둘이 서로 30초씩 기다림(T-24)
  - 조치(2026-11-17): 상대가 나에게 양보 중이면 물러나지 않고 기다림
  - 발견(R5-7, 중간): `_make_way`가 비킬 자리가 없으면 포기함. 유휴 로봇 둘이 겹쳐 막으면 `PLAN_FAIL`이 끝없이 반복(T-24)
  - 조치(2026-11-17): `_clear_exit` 추가. 출구를 막고 선 유휴 로봇부터 비키게 함(한 단계)
  - 발견(2026-11-20): 기존 R5-3·R5-6·R5-8 해결 상태 유지, R5-7 한 단계 처리 그대로. 주석 오류: `_yield_done` "or 30 s"(되돌아가기는 `YIELD_BACK_WAIT` 60초), `_stray`·`_pos_blocker`·`_table` 의 6 cm/SAFE_DIST 표현이 T-52 의 `pos_block_dist` 와 다름(주석 오류 목록)
- [x] `fleet_core.py`의 `_start_move`, `_adopt`, `_plan_joint`, `_stop_route`: 재계획 중 허가 일관성
  - 발견(R5-4, 중간): 계획 시간 모델(거리 ÷ 0.072 m/s, 구간 지연 0)이 실기기(2.27초 + 거리 ÷ 0.135 m/s)와 달라 실제 소요가 ETA의 1.76배. 시간 예약이 실행과 어긋남. `fleet_bench`와 경량 시뮬의 시간 수치도 같은 모델이라 실기기 근거로 쓰기 어려움(T-23). 미수정
  - 조치(2026-11-18): 계획에 구간 지연(`plan_overhead`, 기본 0.0)을 추가. 보정값(0.135 m/s, 2.27초)으로 모의의 ETA 비율이 1.6배에서 1.00~1.10이 됨. 실기기 기본값은 0.0이고 실기기 확인 필요(T-23, IMPROVEMENT_PLAN 9.6)
  - 발견(R5-5, 낮음): 양보 기준(1.4배, 0.4 m)이 실측 지도에서 검증되지 않음. 서 있는 로봇이 길을 막는 조합의 41%가 기준 미만으로 우회(`replay_run --find-yield`)
  - 발견(R5-8, 중간): 우선순위 뒤집기에 순위 규칙·간격이 없어 마주 본 두 로봇이 1초마다 서로 계획을 취소시킴(T-24)
  - 조치(2026-11-17): 뒤집힌 로봇은 8초(`FLIP_HOLD`) 동안 되뒤집지 못함. 실기기 미확인
  - 발견(R16-06, 낮음): `_request`(:1213-1222) 출발 시각에 `_start_move` 의 "노드로 돌아가는 길" 항(:814-815)이 없어 공동 계획에서 다른 로봇 출발이 조금 이르게 잡힘. 기존 R5-12(`_adopt` 가 `yield_to` 를 남김)·R5-13 여전함
- [x] `fleet_core.py`의 `command`: ESTOP, RESUME, REASSIGN, CANCEL_TASK, MOVE_TO_VERTEX
  - 발견(R5-2, 낮음): 전체 비상 정지 명령이 없음. `ESTOP`은 로봇 한 대씩만
  - 발견(R16-01, 높음, [안전] 확인 필요): 실측 지도에서 임무를 떼어 내도 로봇이 옛 목적지로 계속 갈 수 있음. `_go_home` 이 `map_id` 면 바로 return(:721-723, 직접 확인)이라 정리가 안 됨. ① `CANCEL_TASK`(:2043-2055): 경로만 취소하고 `pending_goal` 을 남겨 다음 `_drive` 가 취소된 목적지로 다시 `_start_move` ② `REASSIGN`(:2029-2041): 경로·`pending_goal` 둘 다 남김 ③ 재배정 비교(`_schedule` :546-556)에서 넘겨준 로봇이 옛 첫 지점으로 계속 감. 코드 경로 추적만, 모의 재현 안 함
  - 발견(R16-04, 낮음): `RETRY_TASK`(:2015-2027)가 로봇 온라인 여부를 보지 않음. 기존 R5-2(전체 비상 정지 없음) 여전함. PAUSE·ESTOP 분기 중복(삭제 후보 D-04)
- [x] `fleet_core.py`의 오프라인·배터리 처리(`_available`, `_go_home`, `_park_goal`, `robot_state`)
  - 발견(R5-9, 중간): 같은 입력에도 판단이 실행마다 다름. `_blocker`가 문자열 집합 순서(PYTHONHASHSEED)로 막는 로봇을 고르고, 물러난 뒤 재시도 시각에 전역 random을 씀(W5, T-31)
  - 조치(2026-11-18): 정렬된 순서로 보고 FleetCore 자체 난수(rng_seed)를 씀. 모의 도구의 해시 씨앗 재실행 삭제(T-31)
  - 발견(R5-10, 중간): 이동 명령을 끝낸 로봇의 도착 뒤 점유를 4초로 예약해, 뒤 로봇이 막다른 자리까지 들어와 둘 다 멈춤. 같은 목적지 명령도 받음(W5, T-32)
  - 조치(2026-11-18): MOVE 임무의 마지막 이동은 도착 뒤 점유를 무한대로 예약하고, 같은 목적지(또는 너무 가까운 노드)로 가는 로봇이 있으면 이동 명령을 거절(T-32). 실기기 확인 필요
  - 발견(R5-11, 중간): 계획 실패가 끝없이 반복돼도 임무 보류·알림이 없음(W5에서 1,380초, T-33)
  - 조치(2026-11-18): 같은 목적지 계획 실패가 20초를 넘으면 SUSPENDED(PLAN_FAIL)로 보류하고 알림, RETRY_TASK로 재개(T-33). 실기기 확인 필요
  - 발견(R5-12, 중간): `_adopt`가 새 경로를 받을 때 `pending_goal`만 지우고 `yield_to`를 남김. 양보하러 물러나는 중 새 임무를 받은 로봇이 계속 "양보 중"으로 보여, `_resolve_stall`의 T-24 대기 규칙으로 두 로봇이 서로 기다림(모의 rush 41초, 기본 조합 1,200회 중 36회에서 서로 가리킴). 미수정, 기획안 9.10(W12 B)
  - 발견(R5-13, 낮음): 우선순위 뒤집기의 낙관적 예약표가 경로 없이 다시 시작을 기다리는 로봇을 5초 점유로 봐, 그 로봇을 지나는 계획을 세움. 세 대가 한 줄 통로에서 맞물려 20초 보류(기존 모델 + 보정 moves3 1회). 미수정, 기획안 9.10(W12 A)
  - 발견(R5-1, 중간): 경로 도중 로봇이 끊기면 `tick`이 `online=False`만 하고 경로·락·임무를 그대로 둠. `_drive`는 `online`을 보지 않아 허가도 계속 냄. 다른 로봇이 그 락에 막힘
  - 발견(2026-11-20): 기존 R5-1 해결(A3: 끊긴 로봇에 허가 안 냄, offline_hold 뒤 보류). `_go_home` 실측 지도 return 은 R16-01. 주석 오류: `_unavailable_reason` "같은 순서"(실제 순서 다름)
- [x] `fleet_core.py`의 나머지(`_schedule`, `_run_phase`, `_cook_tick`, `snapshot`)
  - 발견(R16-05, 낮음): `_rank` 가 로봇 id 마지막 한 자리만 봄(:1424, pinky1=pinky11). 시뮬 조리: 취소된 조리 작업의 인계대 칸(`slots`)을 돌려주지 않고 팔 작업도 취소 안 함(:2101, 2124-2127, 실측 지도는 COOK 거절이라 무관). `_cook_state`/snapshot `cooking.jobs[].state` 를 읽는 곳 0건(삭제 후보 D-03)
- [x] `frybot_control/frybot_control/device_state.py` (83): 상태·오류 코드 매핑
  - 발견: 문제 없음

## 6순위: 업무 상태와 기록 (약 620줄)

- [x] `frybot_control/frybot_control/central_control_node.py` (196): AI HTTP 수신(:8100) 입력 검증, 명령 전달, 스레드와 콜백 그룹
  - 발견(R16-10, 중간): 관제가 임무를 거절하면(`_submitted` :81-87) 오류 로그만 남고 Restaurant 에 알리지 않음. T-47·stations 부족 거절 때 음식 READY·테이블 COLLECTING/ASSIGNED 에 머묾
  - 발견(R16-11, 중간, 확인 필요): `rest.admin` 의 `int(target)`(restaurant.py:261, 278)에 숫자가 아닌 값이 오면 ValueError 가 서비스 콜백 밖으로 나가 노드가 죽을 수 있음(화면은 숫자만 보냄)
  - 발견(R16-12, 낮음): `_admin` 의 `cli_fleet.call`(:125) 시간 제한 없음. HTTP 스레드가 잠금 없이 `ai_latest` 에 쓰고 `_tick` 이 잠금 밖에서 dumps(:159-160, 191-201). `ai_latest`/`ai` 키를 읽는 곳 0건(삭제 후보 D-11). 기존 R7-1(:8100 인증 없음) 여전함
- [x] `frybot_control/frybot_control/restaurant.py` (301): 상태 기계 전이, 테이블 중복 배정 방지, 반납 확인 후 해제
  - 발견(2026-11-20): 중복 배정 방지·반납 확인 후 해제 문제 없음. 발견(R16-13, 낮음): 실측 지도에서 `tables = {}`(:29)라 접수·주문 항상 거절(의도인지 확인 필요). COLLECT 가 SUSPENDED/CANCELED 로 끝나면 테이블이 COLLECTING 에 남음(SET_TABLE 로 풀 수 있음)
- [x] `frybot_control/frybot_control/db.py` (39): 스키마, 유니크 인덱스
  - 발견(R16-14, 낮음): 모든 저장이 `INSERT OR REPLACE`(:29)라 부분 유니크 인덱스 위반 때 실패 대신 기존 방문 행을 지움. `Store.insert`(:32-33) 호출 0건(삭제 후보 D-10)
- [x] `frybot_control/frybot_control/runlog.py` (45): 파일 쓰기와 동시성
  - 발견(2026-11-20, 낮음): `_commit` 의 `except Exception` 여전함. central_control 의 서로 다른 콜백 그룹이 잠금 없이 같은 csv 에 씀(섞일 가능성 낮음, 보장 안 됨)
- [x] `frybot_control/frybot_control/analyze.py` (59)
  - 발견(R16-15, 낮음): :44 `f'알고리즘 변경: ' + ', '.join(...) or '-'` 는 `+` 가 먼저라 '-' 가 나오지 않음(F541 포함, 직접 확인). `open(path)` 미닫음(:20), runs 가 비면 IndexError(:55)

## 7순위: 운영 진입점 (약 530줄)

- [x] `frybot_bringup/launch/real.launch.py` (46): `sim_cooking`, `ROS_DOMAIN_ID`, 맵 프로필
  - 발견(R7-2, 중간): 함께 쓰는 `frybot_bringup/config/robots.yaml`에 SSH 비밀번호와 로봇 IP가 있음. 아직 git에 없는 파일이라 그대로 커밋하면 저장소에 들어감. `~/.config/frybot/robots.yaml`로 옮기는 편이 나음
  - 조치(2026-11-18): 등록부를 `~/.config/frybot/robots.yaml`로 옮기고 패키지에는 비밀번호 없는 `robots.example.yaml`만 둠. `.gitignore` 추가, 등록부가 없으면 안내(T-30)
  - 조치(2026-12-18): 사용자 결정으로 비밀번호 포함 저장소로 이동(`frybot_bringup/config/registry/`, 백업 `registry/backup/`, DB 계정 `backend/api/backend_local.env`). 저장소 파일이 없으면 예전 `~/.config/frybot/robots.yaml`을 읽음(작업 지시 92, T-151)
- [x] `frybot_web/frybot_web/web_service_node.py` (101): 입력값 검증, 서비스 시간 초과, 관리자 명령 노출 범위
  - 발견(R7-1, 중간): 관리자 API가 인증 없이 `0.0.0.0`에 열림. 같은 Wi-Fi에서 `RESUME`(비상 정지 해제), `MOVE_TO_VERTEX`를 보낼 수 있음. `central_control_node.py`의 AI 수신(:8100)도 같음
  - 조치(2026-11-18): `web_service`의 `admin_local_only` 기본을 True로 바꿈. 런치 없이 띄워도 관리자 명령은 관제 PC(또는 `admin_token`)에서만 받음(T-34). AI 수신(:8100)은 그대로
- [x] `frybot_web/frybot_web/httpd.py` (64): 경로 처리, 예외 처리
  - 발견(낮음): CORS `*`, `except Exception` 2곳. 정적 파일 경로 처리(`/`와 `..` 차단)는 문제 없음
- [x] `frybot_web/static/` (`admin.html` 128, `map.js` 130, `table.html` 20, `reception.html` 10, `index.html` 7, `app.css` 25, `stations-test_map_v001.json` 8)
  - 발견(R16-40, 낮음, 확인 필요): admin.html 명령 버튼이 pointerdown·click 둘 다 보내고 800 ms 안의 click 만 버림. 길게 누르거나 `data-confirm` 대화상자로 800 ms 를 넘기면 같은 명령이 두 번 갈 수 있음(:176-187, GO_HOME ALL·CANCEL_TASK 등)
  - 발견(R16-41, 낮음): 이력 '통행' 필터의 `STALL` 접두어 이벤트 없음(:572). 서버 값 일부를 `esc()` 없이 innerHTML(:408, 437, 617). table.html 은 `?id=` 가 없으면 1번 테이블(:45). index.html 테이블 1~6·손님 시뮬 링크 고정. map.js `drawMap` 은 customer.html 만 쓰고 ui.js `drawStore` 와 중복. app.css `.big`·`.center` 안 씀. stations json 4개 문제 없음
- [x] `frybot_web/package.xml`, `frybot_bringup/package.xml`
  - 발견(R16-42, 낮음): frybot_web 에 `ament_index_python`, frybot_bringup 에 `launch`·`launch_ros`·`ament_index_python`·`ros_gz_bridge`·`ros_gz_sim` exec_depend 없음

## 8순위: 기본 알고리즘 (약 290줄)

- [x] `frybot_control/frybot_control/planners/base.py` (100): `ReservationTable`, 락 규칙, `pad`
  - 발견(2026-11-20): 문제 없음
- [x] `frybot_control/frybot_control/planners/sipp.py` (68)
  - 발견(R16-16, 낮음, 확인 필요): 출발 노드 안전 구간을 `[(t0, s_end)]` 하나로 고정(:22). 물러났다 출발 노드로 되돌아오는 계획을 못 세우거나 돌아감
- [x] `frybot_control/frybot_control/planners/__init__.py` (19)
  - 발견(2026-11-20): F401 5건은 기존 유지 결정 그대로(fleet_core.py:18 이 이 경로로 씀)
- [x] `frybot_control/frybot_control/schedulers/__init__.py` (125): `min_cost_eta_rh`, 재배정 조건
  - 발견(R16-17, 낮음, 확인 필요): 후보가 20000 을 넘으면 SciPy 사용, 비용에 inf 가 섞이면 `linear_sum_assignment` ValueError(:79, ImportError 만 잡음). 현재 규모에서는 해당 없음

## 9순위: 대역, 비교용, 시뮬 런치 (약 1,600줄)

- [x] `frybot_arm/frybot_arm/arm_controller.py` (2026-11-17 `frybot_sim/cook_arm_node.py`에서 옮김), `master_controller.py`, `frybot_sim/frybot_sim/ai_server.py` (76), `frybot_sim/package.xml`
  - 발견(R16-43, 낮음): arm_controller 는 ReentrantCallbackGroup 이라 같은 팔에 목표 두 개가 동시에 돌 수 있음(관제 자원 조율에 기댐). 기존 R0-7(조리 팔 취소 미지원) 여전함, master_controller 머리말 "취소 그대로 전달"은 실제와 다름(주석 오류). ai_server 는 `kind`·필수 키가 빠진 프레임 하나에 KeyError 로 수신 루프 전체가 죽음(:57-71). frybot_sim package.xml: `lifecycle_msgs`·`python3-opencv`·`ament_index_python` 없음, `sensor_msgs`·`tf2_ros` 는 쓰지 않음(D-14)
- [x] `frybot_mobile/frybot_mobile/arm_common.py` (50): 서빙 팔과 카메라 대역
  - 발견(2026-11-20, 낮음): `arm_pose` 의 `t` 인자 안 씀(D-07). `CameraStreamer`·`JOINTS`·`REST`·`arm_pose` 가 `frybot_arm/arm_motion.py`·`camera_streamer.py` 와 중복(D-16)
- [x] `frybot_control/frybot_control/planners/cbs.py` (90), `cooperative_astar.py` (84), `independent_astar.py` (37), `rmf.py` (191)
  - 발견(2026-11-20, 낮음): cbs `self.last_nodes`(:78) 쓰기만 함(D-12). cooperative_astar·independent_astar 문제 없음. rmf.py(확인 필요 범주): `safe_dist=0.155` 중복 기재(:40), `req.blocked` 무시, 도우미가 죽으면 ValueError 가 FleetCore 까지 올라감(:93, 비교용 경로만)
- [x] `frybot_control/frybot_control/schedulers/rmf_task.py` (73), `rmf_bridge/rmf_plan_server.cpp` (336), `rmf_bridge/CMakeLists.txt`
  - 발견(2026-11-20): 규칙 점검의 B023(지금 :63 `wait` lambda)은 같은 반복 안에서만 호출되어 버그 아님(해결로 정리 가능). 이동 시간에 `speed × plan_speed_factor` 대신 `c.speed` 를 써 비교 조건이 다름(낮음). rmf_bridge 프로토콜은 Python 쪽과 맞음
- [x] `frybot_control/frybot_control/offline_bench.py` (223)
  - 발견(R16-18, 낮음, 확인 필요): moves 가 아닌 시나리오는 `FRYBOT_MAP_ID` 를 비우지 않아 셸에 실측 지도 값이 남아 있으면 전부 CHECKIN_REJECT 로 끝남. `--map-id` 를 moves 없이 주면 조용히 무시(:814-817). replay_run `start_of` 의 `path[1]` IndexError 가능(:131), `fit_segments` 0 나눗셈(:97)
- [x] `frybot_bringup/launch/sim.launch.py` (182), `gazebo.launch.py` (120), `frybot_bringup/urdf_tools.py` (58), `rviz/sim_store.rviz`(2026-11-18 `frybot.rviz`에서 이름 바꿈)
  - 발견(R16-44, 중간, 확인 필요): gazebo.launch.py 가 sim.launch 에 `map_id` 를 넘기지 않아 셸의 `FRYBOT_MAP_ID` 가 실측 지도면 Gazebo 는 가상 매장, 관제는 실측 지도로 뜰 수 있음(:67, 106-113)
  - 발견(R16-45, 낮음): sim.launch 실측 지도 + `drive:=nav2` 는 Nav2 없이 RViz Nav2 표시만 넣음(확인 필요), 가상 매장은 `auto_home`·`serving_robots` 인자를 받고 안 씀, RViz 임시 폴더 미삭제(:185). 코스트맵 RViz 블록 두 벌 중복(D-17). urdf_tools·sim_store.rviz 문제 없음

## 규칙 준수 점검 (2026-11-17, `CLAUDE.local.md` 코딩 표준)

- ruff(`.claude/ruff.toml`) 1,978건: 80자 초과 1,599, docstring 약 260, import 순서 40. 요청 없이 전체를 다시 포맷하지 않으므로 고치는 부분만 맞춤
- 이유 없는 `except Exception` 9곳: `mobile_controller.py` `_tf_pose`, `aruco_dock_detector.py` `_camera_tf`, `task_manager_node.py` `_submit`, `central_control_node.py` `do_POST`, `httpd.py` 2곳, `runlog.py` `_commit`, `ai_server.py`, `planners/rmf.py`
- 버그 가능성(확인 필요): `schedulers/rmf_task.py:60` 루프 변수 `t`를 묶지 않은 함수(B023)
- 쓰지 않는 import·변수 11건: `planners/base.py`, `cbs.py`, `sipp.py`, `cooperative_astar.py`, `ai_server.py`
  - 조치(2026-11-17): 쓰지 않는 import·변수와 `device_state.APPLIES`, `cooperative_astar._path`의 버려지던 루프를 삭제. `planners/__init__.py`의 5건은 다른 모듈이 가져다 쓰는 다시 내보내기라 그대로 둠
- 가변 기본 인자와 `import *`는 없음
- 이번에 읽지 않은 것: `restaurant.py`, 8·9순위, `frybot_sim`, 웹 정적 파일, `store_map.py`, `analyze.py`, 시뮬 런치, 각 `package.xml`

## 리뷰 뒤 문서

- 현재 실행 명령은 [COMMANDS.md](COMMANDS.md)에 통합. `src/frybot/README.md`와의 일치 여부는 관련 코드 변경 시 확인. 삭제된 REAL_ROBOT_GUIDE.md는 새 작업 대상으로 두지 않음.

## 2026-11-20 전체 리뷰 (작업 지시 16 2단계)

위 [ ] 항목의 결과는 각 항목 아래 `발견(2026-11-20 / R16-xx)` 줄로 적었습니다. 아래는 기존 체크리스트에 없던 파일과 삭제 후보입니다. 이번 리뷰에서는 결함을 고치지 않았습니다. 고칠지는 기획 패널이 정합니다. `[안전]`은 실물이 움직이는 쪽의 결함입니다.

### 기존 목록에 없던 파일

- [x] `frybot_mobile/frybot_mobile/mobile_controller.py` 11-20 변경분(막다른 노드 출구, 앞 라이다, 무진행 감시, 서빙 팔 전달)
  - 발견(R16-25, 낮음): `_arm_job`이 동시에 들어온 두 작업을 막지 않아 `arm_state`·`arm_task`를 덮어씀(:1307-1309). 관제가 한 번에 하나만 보내면 해당 없음(확인 필요)
  - 발견(2026-11-20): 기존 R1-2 해결(`tf_stale_sec`). R1-5(종료 때 0 속도 없음)와 R1-6 여전함
- [x] `frybot_mobile/frybot_mobile/serving_arm_driver.py` (237)
  - 발견(R16-26, 낮음, [안전] 확인 필요): `/fms/heartbeat`를 보지 않음. 비상 정지는 mobile_controller가 목표를 취소하는 길로만 옴. mobile_controller가 죽거나 네트워크가 끊기면 팔은 경유 자세에 닿거나 `move_timeout` 20초가 지날 때까지 움직임(:87, 193)
  - 발견(낮음): `busy.locked()` 검사(:125)와 `with self.busy`(:139) 사이에 경쟁이 있어 거의 동시에 온 두 번째 목표가 대기로 받아짐
- [x] `frybot_mobile/frybot_mobile/auto_localize.py` (392)
  - 발견(R16-27, 낮음): `monitor=false`여도 `check_now`가 건너뛴 이유를 `'not localised'`로 셈(:288-289)
  - 발견(R16-28, 낮음, 확인 필요): 서 있을 때 보정 흐름(스캔 대기 1초 + 발행 0.6초) 사이에 경로가 시작되면 주행 중에 AMCL이 재설정될 수 있음(:296-301, 344-346)
  - 발견: `self.offset`(:74, 179)을 쓰기만 함(확인 필요 범주)
- [x] `frybot_mobile/frybot_mobile/scan_match.py` (364), `sim_backend.py` (149), `launch/navigator.launch.py`, `serving_arm.launch.py`, `config/segment_bt.xml`, `serving_arm.yaml`, `test/test_scan_match.py`: 발견: 문제 없음(주석 1건은 아래 표)
- [x] `frybot_mobile/frybot_mobile/pinky_driver.py` (276)
  - 발견(R16-29, 낮음): `Pinky()` 생성 중 예외가 나면 `main`의 `finally: node.driver.terminate()`(:272)에서 AttributeError가 남. 초기화 실패 경로에서 `terminate()`를 두 번 부름. 17일 E 표의 "초기화 실패 뒤에도 노드가 살아 있음"(:66-91)은 여전함. A1(`cmd_vel_timeout`)은 해결
- [x] `frybot_mobile/frybot_mobile/dynamixel_driver.py` (101)
  - 발견(낮음, 규칙): `from dynamixel_sdk import *`(F403 1 + F405 18 = 19건)는 import * 금지 위반. 쓰는 이름 9개(`PortHandler`, `PacketHandler`, `GroupSyncWrite`, `GroupBulkRead`, `COMM_SUCCESS`, `DXL_LOBYTE`, `DXL_HIBYTE`, `DXL_LOWORD`, `DXL_HIWORD`)를 명시 import로 바꾸는 수정 후보. 이유 없는 `except Exception`과 `print`가 있음(:52-53)
- [x] `frybot_mobile/frybot_mobile/navigator.py`: 기존 `mkdtemp` 미정리·`bond_timeout 0.0` 여전함. `open()` 두 곳에 with가 없음(낮음)
- [x] `frybot_mobile/launch/robot.launch.py`: 기존 E 표의 "`ai_host` 기본 127.0.0.1" 여전함. "실측 지도에 도크가 없는데 도킹 서버가 뜸"은 해결
- [x] `frybot_control/frybot_control/mock_fleet.py` (477)
  - 발견(낮음): 모의 로봇이 `on_route_result`를 보내지 않아 NAV2_FAILED·REJECTED·ROUTE_RETRY 처리가 오프라인 시험에서 빠짐
- [x] `frybot_control/frybot_control/replay_run.py` (395), `device_state.py`, `task_manager_node.py`, `rmf_bridge/*`, `test/*`: 위 항목과 5순위 기존 발견 외에는 문제 없음
- [x] `frybot_web/frybot_web/web_service_node.py` (266), `httpd.py` (96)
  - 발견(R16-46, 낮음): `_call`이 4초 시간 초과로 실패를 돌려줘도 보낸 요청은 취소되지 않음. 화면에 "응답 없음"이 떠도 관제가 나중에 처리할 수 있음(예: `RESUME`, :223-227)
  - 발견(낮음): 형식이 틀린 입력은 400이 아니라 500으로 돌아옴. `Content-Length`에 상한이 없음(httpd:84). httpd의 CORS `*`는 해결, `except Exception` 2곳은 여전함
- [x] `frybot_bringup/launch/real.launch.py`, `robots.launch.py`, `fleet_rviz.launch.py`, `frybot_bringup/*.py`(remote, robot_remote, fleet_rviz, wait_online, sim_net, urdf_tools), `rviz/fleet.rviz`, `config/robots.example.yaml`
  - 발견(R16-47, 낮음): `real.launch.py`는 `remote:=false`이면 등록부를 읽지 않아 로봇이 pinky1 하나가 되지만, `serving_robots`는 등록부를 읽음. 문서의 "every registered robot"과 다름(:11, 67-68, 85-87)
  - 발견(낮음): `robot_remote`에서 host 없는 로봇이 있으면 `load_registry`에서 traceback이 남(`load_arms`의 ValueError만 잡음, :563-570)
  - 그 밖에는 문제 없음. rviz가 구독하는 토픽은 모두 발행처가 있음
- [x] `frybot_sim/frybot_sim/world_node.py`, `customer_ui_node.py`, `scenario_runner.py`, `nav2_watchdog.py`, `gz_world_gen.py`, `static/customer.html`
  - 발견(낮음): world_node 마커 id가 `int(r['id'][-1])`이라 pinky1과 pinky11이 겹침(:252, 258). 나머지는 문제 없음
- [x] `frybot_interfaces/msg·srv·action` 필드별 사용처: 아래 삭제 후보 D-22. `RobotStatus.msg`의 error 목록에 실제로 보내는 `SENSOR_ERROR`가 없고, `SELF_CHECK_ERROR`는 두 번 적힘(주석 오류 표). 기존 R0-5(`not_before`는 참고용) 그대로
- [x] `frybot_description`: 메시 모두 URDF와 dae에서 참조됨. 문제 없음

### 삭제 후보 (승인 전, 아직 지우지 않음)

근거 범위는 src/frybot 전체, scripts/, docs/COMMANDS.md, README.md, src/frybot/README.md입니다. 누적 `Robot.dist`와 snapshot `dist` 키는 사용자 확정으로 제외했습니다.

| # | 파일:줄 | 무엇 | 근거(rg → 결과) | 줄 수 | 위험 |
|---|---|---|---|---|---|
| D-01 | fleet_core.py:87, 248 | `Robot.speed` 필드와 생성자의 `speed=speed`(쓰기만 함) | `rg -n 'r\.speed\|o\.speed\|robot\.speed' src/frybot` → Robot 필드를 읽는 곳 0건(rmf.py:183은 PlanRequest) | 2 | 낮음 |
| D-02 | fleet_core.py:1571 | `on_route_progress`의 `state=''` 인자(본문에서 안 씀) | 본문 `state` 0건. 호출 task_manager_node.py:94, mock_fleet.py:342, 349 | 1+호출 1 | 낮음 |
| D-03 | fleet_core.py:167-185, 2271 | `_cook_state`와 snapshot `cooking.jobs[].state`(읽는 곳 없음) | `rg -n -w _cook_state` → 2건(정의·사용). jobs를 읽는 화면(admin.html:327, 427, 513, map.js:41, 43, world_node:263)은 task·step·retries·menu만 읽음 | 약 20 | 중간: W2(v4 상태도)로 넣은 키라 확인 필요 |
| D-04 | fleet_core.py:1973-1998 | PAUSE·ESTOP 분기 중복(경로 취소, 팔 취소, 보류) | 읽어서 확인 | 약 10 감소 | 낮음 |
| D-05 | fleet_core.py:1832-1834·1876-1878, 948-950·1029·1133 | MOVE 임무 `Task(...)` 생성 중복, 계획 길이 합 계산 3곳 | 읽어서 확인 | 5 | 낮음 |
| D-06 | mobile_controller.py:629-630, 656-657, 926-927, 1165-1166 | `_stop()` 뒤 0 속도 Twist 중복 발행(T-22 뒤로 `_stop`이 이미 냄) | `_stop` 본문 :923-924, `rg -n "_dock_cancel\(" src/frybot` → 2건(정의, `_stop`) | 8 | 낮음. 정지 경로라 그대로 두어도 무방 |
| D-07 | arm_common.py:20, mobile_controller.py:1325 | `arm_pose`의 `t` 인자와 호출의 `time.time()` | `rg -n "arm_pose\(" src/frybot` → 4건, frybot_mobile 호출 1건. frybot_arm은 자기 `arm_motion.arm_pose`를 씀 | 2 | 낮음 |
| D-08 | layout.py:12 | `ROBOT_W, ROBOT_L` | `rg -n -w ROBOT_W src/frybot scripts docs/COMMANDS.md README.md` → 1건(정의) | 1 | 낮음 |
| D-09 | map_catalog.py:19-25 | `selected_map_id()` | `rg -n -w selected_map_id …` → 2건(정의, :30 주석) | 7 | 낮음(주석도 함께 정정) |
| D-10 | db.py:32-33 | `Store.insert`(upsert 별칭) | `rg -n "def insert\|\.insert\(" src/frybot/frybot_control src/frybot/frybot_web` → 정의 1건과 무관한 list.insert·cpp뿐 | 2 | 낮음 |
| D-11 | central_control_node.py:47, 159, 191, 199, 201 | `ai_latest`와 `/frybot/state`의 `ai` 키(쓰기만 함) | `rg -n -w ai_latest …` → 5건, 모두 이 파일. html·js에서 읽는 곳 0건 | 약 5 | 낮음. 토픽을 외부에서 echo로 보는지 확인 필요 |
| D-12 | planners/cbs.py:78 | `self.last_nodes`(쓰기만 함) | `rg -n -w last_nodes src/frybot` → 1건 | 1 | 낮음 |
| D-13 | frybot_sim/frybot_sim/gz_world_gen.py:98-102, setup.py:18 | `main()`과 `gz_world` 실행 파일 | `rg -n gz_world src/frybot scripts docs/COMMANDS.md README.md` → gazebo.launch.py:28(`world_sdf` import), setup.py 등록뿐 | 6 | 낮음 |
| D-14 | frybot_sim/package.xml:13, 15 | `sensor_msgs`, `tf2_ros` exec_depend(코드에서 안 씀) | `rg -n "sensor_msgs\|tf2_ros" src/frybot/frybot_sim` → package.xml 2건뿐 | 2 | 낮음 |
| D-15 | admin.html:572, app.css:13 | 이력 필터의 `STALL` 접두어(그런 이벤트 없음), `.big`·`.center` 클래스 | `rg -n "'STALL" src/frybot` → 0건. `class="…big/center…"` → 0건 | 줄 일부 | 낮음 |
| D-16 | frybot_arm/arm_motion.py:7-9·25-45, camera_streamer.py 전체 | `JOINTS`·`REST`·`arm_pose`·`CameraStreamer`가 frybot_mobile/arm_common.py:6-41과 중복 | `rg -n "class CameraStreamer" src/frybot` → 2건 | 약 40 | 낮음(합치기, 구조 제안 3과 함께) |
| D-17 | sim.launch.py:36-57, 107-139 | 코스트맵 RViz 표시 YAML 두 벌 | 읽어서 확인(들여쓰기만 다름) | 약 25 | 낮음 |
| D-18 | frybot_web/static/map.js:16-54 | `drawMap`(ui.js `drawStore`와 같은 일) | 호출은 frybot_sim/static/customer.html:26뿐 | 약 40 | 중간: 다른 포트(8090) 화면이 8080의 map.js를 불러씀 |
| D-19 | arm_controller.py:103-104, mobile_controller.py:319 | AI 서버로 보내는 `'idle'`·`'amr'` 프레임(대역 ai_server가 처리하지 않음) | `rg -n "'idle'\|'amr'" src/frybot -g '*.py'` → 송신 2곳. ai_server.py:57-71은 fryer·guide·ceiling만 처리 | 2+ | 확인 필요: 실제 AI 서버 형식 |
| D-20 | mobile_controller.py:295-296, 570-580 | `_initial_pose` 타이머(proto 지도 + `pose_source=tf`일 때만 돎) | 런치는 robot.launch.py:121(tf, 실측 지도 필수)과 sim.launch.py:258, 330(gz)뿐 | 13 | 중간: 런치 없이 proto로 단독 실행하는 경우 확인 필요 |
| D-21 | rmf_task.py:20-21 | `uses_eta = False`, `rebalance = False`(Scheduler 기본값과 같음) | `rg -n "uses_eta\|rebalance" schedulers` → 6건 | 2 | rmf 범주라 확인 필요 |
| D-22 | frybot_interfaces | 안 읽는 필드: `RobotStatus`의 `task_id`·`plan_version`·`reached_index`·`node_id`·`arm_state`, `NavigateRoute` Goal의 `robot_id`, `ArmJob` Feedback의 `phase`·`progress`, 각 msg의 `stamp` | 쓰는 곳 mobile_controller.py:1455-1458. 읽는 곳 task_manager_node.py:172 등은 id·x·y·yaw·battery·charging·state·error만 읽음 | 약 12 | 중간: 인터페이스가 바뀌면 로봇 재배포 필요. node_id는 R0-4 조치로 채운 것. `stamp`·`phase`·`progress`는 `ros2 topic/action` 확인용이라 유지 권장 |

삭제가 아닌 수정 후보: `dynamixel_driver.py` import * → 명시 import 9개(F403·F405 19건), `analyze.py:44` F541과 우선순위 버그(R16-15). 둘 다 동작 변경 없음 또는 출력 한 줄 정정.

### 문서 대조 보충 (2026-11-20)

- D-22에서 `SubmitTask.priority`는 삭제 후보에서 제외합니다. `task_manager_node.py`가 `req.priority`를 `FleetCore.submit_task`에 전달하고, 명시한 값은 `Task.priority`가 되어 스케줄러와 양보 우선순위에서 사용됩니다. 저장소의 기존 요청자가 값을 생략하는 것과 서비스 필드가 사용되지 않는 것은 다릅니다.
- D-01~D-22의 검색 결과는 기재된 저장소 범위의 근거입니다. 외부 ROS 클라이언트, CLI 실행 파일, 상태 메시지·snapshot 소비자의 사용 여부까지 입증하지 않으므로 삭제 승인을 뜻하지 않습니다. 특히 D-13 실행 파일과 D-22 인터페이스 필드는 내부 호출 검색만으로 제거를 확정하지 않습니다.
- 위 체크 표시는 해당 시점의 검토 완료이며, 발견 사항 수정 완료·실기기 검증 완료를 뜻하지 않습니다. 파일 줄 번호는 리뷰 당시 위치입니다.

### 확인 필요 후보 (삭제 금지 범주)

- `auto_localize.py:74, 179` `self.offset`(쓰기만 함), `pinky_driver.py:46, 121` `is_initialized`(쓰기만 함), `pinky_driver.py:255-256` 도달하지 않는 `current_voltage is None` 분기, `aruco_dock_detector.py:58` 파라미터 `robot_id`(navigator.py:70이 넘김)
- rmf 비교용: `rmf.py`·`rmf_task.py`·`rmf_bridge`. 코어의 `speed`·`guide_speed`·`arm_until`은 rmf_task가 읽으므로 유지
- `roadmap.json`의 `docking_candidates`(읽는 코드 0곳, README 형식 표에 있음), proto의 `alias`·`waiting`
- README·COMMANDS에 적힌 런치 인자와 관리자 명령은 모두 실제로 쓰임

### 틀린 기존 주석 (고치지 않음, 4단계 전 결정 필요)

| 파일:줄 | 주석 | 실제 |
|---|---|---|
| fleet_core.py:1316-1319 | `_stray`: off_node_dist(6 cm) 안의 흔들림 제외 | T-52에서 6 cm 문턱 제거, `pos_block_dist`로 거름 |
| fleet_core.py:1340-1341, 765-767 | `_pos_blocker`·`_table`: 보고 위치에서 SAFE_DIST 안 | `pos_block_dist`(0.12 m) 기준 |
| fleet_core.py:1389-1390 | `_yield_done`: "or 30 s went by" | 되돌아가는 경우는 `YIELD_BACK_WAIT` 60초 |
| fleet_core.py:1749-1750 | `_unavailable_reason`: `_available`과 같은 순서 | 조건은 같지만 순서가 다름 |
| fleet_core.py:1534-1537 | T-49: 노드 점유·배정·허가 없음 | 전에 잡은 락과 마지막 위치 점유는 남음(확인 필요) |
| fleet_core.py:88 | `heading`: '' when standing on node | 노드 복귀 중에는 `heading == node` |
| mobile_controller.py:8 | pose_source:=tf … sends AMCL the initial pose | proto 지도일 때만. 실측 지도는 `initial_pose`·auto_localize |
| mobile_controller.py:16 | serving arm은 아직 대역 | `serving_arm:=real`이면 실물로 넘김 |
| mobile_controller.py:267 | `self.det`: (yaw, wall time) | 값 4개: yaw, 시각, x, y |
| mobile_controller.py:943-945 | `_dock_segment` 단계 목록 | align·settle 단계가 빠짐, 앞 라이다로 서도 True |
| mobile_controller.py:391-392 | `_scan`: 후진할 때만 평가 | 앞쪽 구역도 평가(T-46) |
| serving_arm_driver.py:13-14 | 이 노드로 넘기는 연결은 아직 없음 | `_arm_forward`가 넘김 |
| pinky_driver.py:2-3 | bringup.py를 그대로 복사, 동작 안 바꿈 | `cmd_vel_timeout`·`serial_port`로 바뀜 |
| robot.launch.py:17 | `ai_host` default: none | 기본 '127.0.0.1' |
| robot.launch.py:13 | 홈 위에서 +x를 보고 시작 | T-49 뒤로 자세를 찾음(문서 의도 확인 필요) |
| auto_localize.py:57 | params: max_score, margin, budget, store_dir | monitor 관련 7개도 씀 |
| scan_match.py:47-48 | status 목록 | `'OK_HOME'`이 빠짐 |
| map_catalog.py:30-31 | 오프라인 도구가 `selected_map_id`를 씀 | 호출 0곳 |
| store_map.py:1-2 | 실기기가 export 파일을 씀 | 실기기는 실측 지도 |
| layout.py:1 | map, roadmap의 single source of truth | proto만 해당 |
| robot_remote.py:534 | `--robots-file`: 없으면 패키지 파일 | 11-18 P2에서 대체 없앰, 안내 후 종료 |
| web_service_node.py:1 | holds no state | 마지막 상태 메시지를 들고 있음(업무 상태는 없음) |
| master_controller.py:7-8 | 취소 그대로 전달 | arm_controller가 취소를 받지 않음 |
| RobotStatus.msg:19-25 | error 목록 | `SENSOR_ERROR`가 빠짐, `SELF_CHECK_ERROR` 중복 |
| real.launch.py:11 | default: every registered robot | `remote:=false`면 pinky1만 |

### 조치 (3단계 1차, 2026-11-20)

- 조치(2026-11-20): 승인된 삭제 D-01, D-02, D-07, D-08, D-09, D-10, D-12, D-13, D-14, D-15를 반영했습니다. 지운 자리마다 `# [수정 2026-11-20] 삭제: …` 주석을 남겼고, D-09는 관련 주석의 함수 이름도 함께 고쳤습니다.
- 조치(2026-11-20): `dynamixel_driver.py`의 import *를 명시 import 9개로 바꿨습니다(F403·F405 19건 해소).
- 조치(2026-11-20): `analyze.py:44` 우선순위 버그를 고쳤습니다(R16-15, T-54).
- 유지(기획 패널 결정): D-06, D-19, D-21, 확인 필요 범주 전부.
- 보류(사용자 결정 대기): D-03, D-04, D-05, D-11, D-16, D-17, D-18, D-20, D-22, R16-15를 뺀 R16-xx 전부, 틀린 기존 주석 25건, 패키지 구조 변경.
- ruff F: 25건에서 5건으로 줄었습니다. 남은 5건은 `planners/__init__.py`의 다시 내보내기로, 유지 결정에 따라 그대로 둡니다.

### 조치 (3단계 2차, 2026-11-20, 사용자 결정)

- 조치(2026-11-20): D-05를 처리했습니다. fleet_core의 경로 길이 합 계산 3곳을 `_plan_length`로, MOVE 임무를 만드는 코드 2곳을 `_new_move_task`로 모았습니다. pytest와 `fleet_bench rush --check` 결과가 기준선과 같습니다.
- 조치(2026-11-20): D-17을 처리했습니다. sim.launch.py의 코스트맵 RViz YAML 두 벌을 `_costmap_map` 하나로 합쳤습니다(380 → 369줄). `rviz_config`가 만드는 rviz 파일 내용이 예전과 바이트 단위로 같은 것을 5가지 조합에서 확인했습니다.
- 조치(2026-11-20): D-18을 처리했습니다. map.js의 `drawMap`을 지우고(140 → 103줄), 손님 시뮬레이터(customer.html)도 ui.js의 `drawStore`로 그리게 바꿨습니다. :8090 화면을 띄워 지도가 그려지는 것을 확인했습니다(headless Chrome 화면 캡처).
- 조치(2026-11-20): 틀린 기존 주석 25건을 모두 정정했습니다.
  - 일반 주석은 그 자리에서 고치고 바로 위에 `[수정 2026-11-20] 주석 정정: …` 한 줄을 달았습니다. 틀린 것이 기존 `[수정]` 주석이면 원문을 두고 바로 아래에 정정 줄을 덧붙였습니다.
  - docstring 안의 정정은 docstring 안에 정정 줄을 넣거나, def 위의 주석으로 달았습니다.
  - 코드 문자열이 바뀐 것은 robot_remote의 `--robots-file` 도움말 한 건뿐입니다. 나머지 정정은 docstring을 뺀 AST가 그대로입니다.
  - 확인 필요 2건(fleet_core T-49, robot.launch.py 머리말)은 코드로 확인한 범위만 적고, 나머지는 '확인 필요'로 남겼습니다.
- 유지·하지 않음(사용자 결정): D-03, D-04, D-11, D-16, D-20, D-22. 서빙 팔 코드는 frybot_mobile에 둡니다(아키텍처상 FrybotMobile Arm Controller). 구조 제안 3은 철회합니다.
- 보류: R16-xx 결함은 이번 작업이 끝난 뒤 사용자와 다시 논의합니다.

### 4단계(주석 보강) 중 발견 (2026-11-20, 고치지 않음, 다음 논의용)

주석 작업자들이 코드를 읽다가 찾은 것입니다. 지시대로 고치지 않고 목록만 남깁니다.

- 발견(R16-50, 중간, 확인 필요): `auto_localize.check_now`에서 Nav2 실패 때(`not standing`) `fix is None`이면 경고만 남기고 return 하지 않습니다. 그대로 `fix.yaw`로 내려가 AttributeError가 날 수 있습니다(auto_localize.py `check_now`). 예외가 나면 `mobile_controller._navigate`가 경로 액션을 빈 결과로 끝내 `nav2_retries`·`NAV2_FAILED` 처리를 건너뛸 수 있습니다. 실행으로는 확인하지 않았습니다.
  - 발견(2026-11-23): 실기기 runs/20261123_03(18-T 2회차)에서 실제로 일어남. B3→B2 구간 Nav2 실패 직후 이 예외로 경로 결과가 사라져 관제가 M0001 을 IN_PROGRESS 로 계속 잡았고, 관제까지 재기동해야 했음
  - 조치(2026-11-23): `check_now`의 그 분기 끝에 `return False`. `_navigate`의 호출을 `(AttributeError, TypeError, ValueError, IndexError)`로 감싸 위치 점검이 실패해도 재시도·NAV2_FAILED 반환으로 진행(T-56). 단위 시험은 수정 전 실패·수정 후 통과, 가짜 통합에서 NAV2_FAILED → 관제 보류(SUSPENDED) 확인. 실기기 확인 필요
- 발견(낮음): `robot_remote.check`의 원격 스크립트가 항상 0으로 끝나 패키지가 `MISSING`이어도 `OK`가 찍힐 수 있습니다. robots.example.yaml의 `baud`는 어디에서도 읽지 않습니다.
- 발견(낮음, 확인 필요): pinky_driver의 `joint_states` 바퀴 이름(`left_wheel_joint`)이 URDF(`l_wheel_joint`)와 다르고, 오른쪽 바퀴 부호도 오도메트리와 다릅니다.
- 발견(낮음): central_control 기동 로그는 `AI ingest http://127.0.0.1:port`라고 찍지만 실제로는 0.0.0.0에 열립니다.
- 발견(낮음): 홈페이지·손님 화면에서 리소스 404가 하나 납니다. favicon으로 보이지만 확인 필요입니다.
- 틀리거나 빠진 기존 주석(새로 찾은 것, 고치지 않음):

| 파일 | 주석 | 실제 |
|---|---|---|
| offline_bench.py 모듈 docstring | `--check` 통과 기준 목록 | 보류(suspended)도 실패로 침(`--help` 출력이라 안 고침) |
| task_manager_node.py `auto_home` 기본 | "실기기 값(켬)" | real.launch.py 기본은 T-48부터 false |
| restaurant.py 모듈 docstring | 테이블 상태 목록 | `CLOSED`가 빠짐 |
| test_off_node_block.py `5.9 cm(B1 까지 9.9 cm)` | 9.9 cm | 15.7 − 5.9 = 9.8 cm |
| scan_match.py `improve` | "넘게" | 코드는 `>=`(이상) |
| auto_localize.py 머리말 저장 조건 | 1 cm 또는 60 s | 방향이 0.02 rad 이상 바뀌어도 저장 |
| navigator.py:1 | 세 곳이 함께 씀 | robot.launch는 navigator.launch를 포함할 뿐임. 시뮬은 일부 함수만 씀 |
| gazebo.launch.py "localisation from the Controller" | 제어기 | T-36부터 sim_backend |
| world_node.py guests dict | 키 목록 | `party`, `table`이 빠짐 |
| mobile_controller.py `[수정 2026-11-17] UR-03` | 안내 경로면 카메라 프레임 전송 | 이 자리는 guide_goal만 둠. 프레임은 sim_backend가 시뮬에서만 보냄 |
| mobile_controller.py `_publish_arm` | "(대역: 오류 없음)" | serving_arm:=real 일 때도 같은 보고 |
| mobile_controller.py 앞 라이다 범위 | docking·creep | start 단계 creep과 turn 단계도 봄 |
| mobile_controller.py `_refresh_costmap` | 주행 중 1초마다 | 실측 지도에서는 하지 않음 |
| RobotStatus.msg state 목록 | | `WAIT_LOC`가 빠짐 |
| ArmJob.action reason 목록 | | `ARM_FAIL`이 빠짐 |

## 2026-11-27 경량화 검토와 이력 주석 정리

사용자 요청(필요 없는 코드·안 쓰는 기능·중복 삭제)으로 조회한 결과와 조치입니다. Confluence I/F v0.3 목록(24641549), SW 아키텍처 v016, 팀 저장소(roscamp-repo-1 main)의 ARCHITECTURE·SOURCE_GUIDE·REPOSITORY_REVIEW 를 함께 참고했습니다.

- 발견(2026-11-27): 참조 0건인 정의는 `ceiling_view.write_latest`(10줄)와 파라미터 `web_url`(customer_ui_node)·`grace_sec`(nav2_watchdog)뿐. ruff F 는 유지 결정한 `planners/__init__.py` 5건만 남음
- 발견(2026-11-27): 보류 중이던 D-11(`/frybot/state` 의 `ai` 키)과 D-22(`RobotStatus` 의 `task_id`·`plan_version`·`reached_index`·`node_id`·`arm_state`)는 I/F v0.3 의 31번·33번 필드 목록에 있어 삭제 대상이 아님(유지 결정과 일치)
- 발견(2026-11-27): 설계 문서에 없는 코드 묶음은 Open-RMF 비교(`planners/rmf.py`, `schedulers/rmf_task.py`, `rmf_bridge/`, 약 790줄, 도우미 빌드본 없음), 비교용 플래너(`cbs.py`, `cooperative_astar.py`), 옛 호환(`hungarian*` 이름, `drive:=cmd_vel`). 삭제 여부는 사용자 결정 대기(이번에는 지우지 않음)
  - 조치(2026-12-11): 작업 지시 48 F(사용자 결정). 비교용 플래너 `cooperative_astar`(T-117), 옛 이름 `hungarian*`(T-117), `drive:=cmd_vel`(T-118)을 지움. Open-RMF 비교 코드(`planners/rmf.py`, `schedulers/rmf_task.py`, `rmf_bridge/`)와 `cbs.py` 는 남김
- 발견(2026-11-27): `fleet_core.on_robot_status` 의 T-49 주석 정정 줄이 "2초 뒤 오프라인"이라고 적혀 있었으나 코드는 1초(`tick` 의 `now - last_status > 1.0`, 2026-11-24 변경)
- 조치(2026-11-27, 사용자 결정 "2번만 진행"): `[수정 날짜] … 삭제 …` 표기 27건과 `[수정 날짜] 주석 정정 …` 26건(합 53곳, 31개 파일)을 정리. 지운 코드의 자리 표시는 지우고, 지금 코드를 설명하는 내용은 날짜 표기 없이 남김. 주석 정정은 원문을 맞는 내용으로 고쳐 쓰고 정정 줄을 없앰(위 "2초"는 1초로 고침). 코드·문자열은 바꾸지 않음. 대상 파일 합계 12,501 → 12,442줄
  - 이번 정리는 "지운 자리에 이유를 주석으로 남김" 규칙의 예외(사용자 승인). 삭제 이유는 위 "조치 (3단계 1차·2차, 2026-11-20)"와 2026-11-17 규칙 준수 점검 절에 남아 있음
  - 확인: Python 26개 파일의 docstring 제외 AST 가 수정 전과 동일, 그 외 5개 파일(package.xml, admin.html, map.js, customer.html, RobotStatus.msg)은 주석 줄만 다름, `python3 -m pytest src/frybot` 129 passed(수정 전과 같음), `colcon build --packages-select frybot_interfaces frybot_sim` 성공, `fleet_bench --scenario rush --check` 기본 조합(min_cost_eta_rh + sipp) 통과
  - 확인하지 못한 것: map.js 문법 검사(PC 에 node 없음, diff 는 `//` 주석 줄뿐). `fleet_bench --check` 는 cooperative_astar 조합 2개가 "의도된 대기 20초 1"로 실패하는데 수정 전 결과를 떠 두지 않아 직접 비교는 못 함(AST 가 같아 이번 수정과 무관, 원인은 확인 필요)
  - 실기기: 로봇에 배포된 파일과 PC 파일의 md5 가 달라짐(mobile_controller.py, serving_arm_driver.py, pinky_driver.py, auto_localize.py, scan_match.py, arm_common.py, robot.launch.py, RobotStatus.msg). 동작 차이는 없으나 다음 배포 전까지 md5 대조는 불일치로 나옴

## 2026-12-01 실기기 매장 흐름 뒤 리뷰와 정리

실기기에서 손님 안내 → 볶음밥 조리(양팔) → 서빙 → 식기 회수 흐름이 통과한 뒤(`runs/20261201_01_real_store_flow_pinky1`, `runs/20261201_02_real_store_flow_3robots`), 사용자 요청(필요 없는 코드·안 쓰는 기능·불필요한 구조의 수정·삭제)으로 `src/frybot` 전체와 `scripts/`를 네 묶음(조리 팔, 관제, 로봇·기동, 화면·시뮬·기타)으로 읽었습니다. 리뷰는 읽기 전용이었고, 조치는 사용자 승인 범위(결함 F1~F7, 위험 낮은 삭제, 중복 정리, 틀린 주석)만 부장이 했습니다. 상세 표와 근거는 `archive/sim_runs_2026-12-01/20261201_review_cleanup_REPORT.md`에 있습니다.

읽지 못한 범위: `mobile_controller.py`의 주행·도킹 본문(약 488~1690줄), `fleet_core.py`의 계획·양보 구간(1166~1660, 1725~2075줄), `mock_fleet.py`, `offline_bench.py`, `replay_run.py`, 플래너·스케줄러, `auto_localize.py`, `scan_match.py`, `pinky_driver.py`. 이 범위는 참조 건수와 ruff 검사만 했습니다.

### 결함

- 발견(F1, 중간, [안전]): COOK 임무를 `CANCEL_TASK`해도 진행 중인 조리 팔 작업을 취소하지 않고 자원만 풂. `cooking:=true` 실기기에서 다음 COOK이 같은 팔에 새 목표를 보낼 수 있음
  - 조치(2026-12-01): 조리 팔 작업에 `cancel_arm`을 보내고 취소 결과(또는 10초)까지 팔·웍을 놓지 않음(T-71). 단위 시험 수정 전 실패·수정 후 통과, 가짜 구동부 통합에서 두 팔 `CANCELED`. 실기기 확인 필요
- 발견(F2, 중간, [안전]): `cook_arm_driver`가 종료(SIGINT) 때 실행 중인 작업 스레드를 멈추지 않아 정지 뒤 다음 `send_angles`가 나갈 수 있음
  - 조치(2026-12-01): 종료 표시를 작업 멈춤 조건에 넣고 종료 때 스레드가 끝나기를 2초 기다린 뒤 한 번 더 정지(T-72). `serving_arm_driver`는 이동 대기 루프가 0.1초마다 종료를 확인해 해당 없음. 12-01 실행에서 구동부가 SIGINT를 무시한 것은 원격에서 `setsid nohup … &`로 띄운 방식 때문(코드 원인 아님). 실기기 확인 필요
  - 조치(2026-12-14): 작업 지시 54, T-122. 12-14 실기기에서 다시 SIGINT 뒤 자세가 계속 나감. 원인은 `ssh -tt`(대화형) launch 가 SIGINT 를 자식에게 넘기지 않아 T-72 의 `finally` 에 닿지 않은 것과, SIGTERM 에서 취소 요청 없는 목표에 `canceled()`(traceback). 구동부가 신호를 직접 받아 그 자리에서 멈춤 표시·정지, 명령은 같은 잠금 안에서 멈춤 확인 뒤 보냄, 종료 중 거절, 결과 `SHUTDOWN`(abort), 4 s 강제 종료. `cook_arm.launch.py`·`serving_arm.launch.py` 가 SIGINT 를 넘김. 위 "`serving_arm_driver` 해당 없음"은 틀림(같은 증상, 함께 수정). PC 실제 SIGINT 0.1 s 안 정지·이후 명령 0·1 s 안 종료. 실기기 확인 필요
- 발견(F3, 중간, [안전]): 실측 지도에서 MOVE 임무를 취소해도 `pending_goal`이 남아 취소된 목적지로 다시 출발할 수 있음(R16-01 ①의 MOVE 잔여분)
  - 조치(2026-12-01): MOVE 취소 때 `pending_goal`·양보 상태를 지움(T-73). 단위 시험 수정 전 실패(B1까지 감)·수정 후 통과
- 발견(F4, 중간): `cook_arm_driver`가 `speed` 파라미터를 두 번 선언해 0이 아닌 값을 주면 노드가 뜨지 않음
  - 조치(2026-12-01): 한 번만 선언(T-74). `speed:=30 backend:=fake` 기동 확인
- 발견(F5, 중간): 천장 카메라 기본 장치 `/dev/video0`이 관제 PC에서는 노트북 내장 웹캠. 천장 USB 카메라는 `/dev/video2`로 잡혔음(12-01 세 대 실행 녹화)
  - 조치(2026-12-01): 기본 장치를 USB 카메라의 by-id 경로로 바꾸고(`ceiling_locator`, `ceiling_tool`, `real.launch.py`, `cam_record.py`), 장치 이름이 내장 웹캠이면 열지 않고 `CAMERA_FAIL`(T-75). 카메라가 뽑혀 있어 새 경로로 여는 것은 확인하지 못함(실기기 확인 필요). `test_map_v06b`용 기준 화면이 없어 판정은 `NO_REFERENCE`인 채이며 고치지 않음
- 발견(F6, 중간): `scripts/stop_all.sh`가 명령줄 문자열만으로 꺼서 다른 세션의 벤치·배포·RViz와 다른 프로젝트의 Nav2까지 끄고, `guest_tracker`·녹화는 끄지 못함. INT 3초 뒤 `-9`가 로봇 쪽 정지보다 빠름
  - 조치(2026-12-01): 같은 `ROS_DOMAIN_ID`의 이 사용자 `frybot_bringup` 런치와 그 자손만 끄게 교체(`run_id` 인자, `--dry-run`, T-76). 시뮬·PC 통합에서 네 번 꺼 남은 프로세스 0. 실기기 런치를 이 스크립트로 끈 경우는 확인 필요
- 발견(F7, 중간): 조리 팔 작업에 관제 쪽 시간 제한이 없어 Master가 없거나 결과가 오지 않으면 COOK이 조용히 멈춤
  - 조치(2026-12-01): 제한 시각 = max(120초, 3 × 계획 시간)을 넘으면 `cancel_arm` + `SUSPENDED`(`ARM_TIMEOUT`) + `COOK_TIMEOUT` 기록(T-77). 단위 시험만 확인
- 조치(2026-12-01, 낮음 3건): 시험 fixture의 `FRYBOT_MAP_ID` 복원, `httpd.py`의 `open`에 `with`, `arm_controller.py`의 `json.loads` 예외 처리
- 발견(낮음, 고치지 않음): 조리 팔 구동부와 Master가 `/fms/heartbeat`를 보지 않음(R16-26과 같은 구조), `cook_arm_driver`의 `busy` 검사 경쟁, Master의 목표 수락 대기에 시간 제한 없음, `cook_arm_driver`가 쉬는 중 팔 응답이 끊겨도 `IDLE`로 보고, `robot_remote --arm-command --mount`에 꺼진 로봇을 주면 traceback, `bringup.launch.py`가 바퀴 치수를 넘기지 않음, `guest_tracker`의 `/guides` 서버가 127.0.0.1에만 열림, `/api/events`가 `since`·`until`에서 형제 실행 폴더를 모두 읽음
- 발견(2026-12-01): 취소된 COOK이 받는 곳 칸(`slots`)을 돌려주지 않는 R16-05가 PC 통합 실행에서 실제로 나타남(다음 COOK이 대기). 미수정

### 삭제 (위험 낮음, 28건)

- 조치(2026-12-01): `frybot_arm` 13건(`seg_seg_dist`, 팀 동작 사본 `wok_1_to_burner.json`·`wok_3_return.json`, `EVENTS`, 안 읽는 yaml 키 2개, 쓰기만 하는 필드, 안 넘기는 인자, 빈 작업 5개, `PYMYCOBOT_LIMITS_DEG` 참고 출력), `frybot_control` 6건(`write_latest`, `mobile_state`의 `seen`, `_movable`의 `dest` 기본값, `_plan_joint`의 `goal`·`mode`, 자리 표시 주석 3곳), `frybot_mobile`·`frybot_bringup` 4건(도달하지 않는 분기 2곳, 래퍼 `_arm_job`, 중복 docstring 줄), `frybot_web`·`frybot_sim`·`frybot_ai` 5건(`minimal` 옵션, `postJSON`의 http 분기, 쓰기만 하는 필드 2개, 삭제 표기 주석). 지우기 전 참조를 다시 검색했고 참조가 나와 지우지 못한 것은 없음

### 중복 정리

- 조치(2026-12-01): `frybot_arm` 7건, `frybot_control` 5건, `frybot_mobile`·`frybot_bringup` 5건(시뮬 런치의 로봇별 블록 두 벌, `serving_arm_sim` 노드 정의 두 벌, `robot_remote`의 팔 명령 두 벌 등), `frybot_web` 3건
- 보류: `master_controller`가 실기기에서도 키프레임을 실어 보내는 것(대역 `arm_controller`가 읽음), `_battery_low`의 읽을 때 갱신(시험이 `r.battery`를 직접 바꿈), 관제 노드 파라미터 세 벌(실기기 런치), 팔 전달 루프 두 벌([안전] 취소 경로), `drawStoreOverlay`와 `drawStore` 합치기(좌표계가 다름)
- 해당 없음: `return_wait` 값(`RETURN_HOME` 기록 사유에 쓰임)

### 틀린 주석

- 조치(2026-12-01): 49건 정정(원문·정정 두 겹은 하나로, 코드·문자열은 그대로). `central_control` 로그의 127.0.0.1과 `guest_tracker --track-buffer` 도움말은 문자열이라 주석만 붙임. README·COMMANDS의 "경량 시뮬에서만" 문장, 천장 카메라 장치, `stop_all.sh` 설명을 고침

### 확인

- `python3 -m pytest src/frybot` 212 passed(수정 전 204 + 새 8, 기획이 다시 실행해 같은 결과)
- `fleet_bench --scenario rush --check` 20개 조합의 판정이 수정 전과 같음. 기본 조합 `min_cost_eta_rh + sipp` 통과, `cooperative_astar` 5개 조합은 각각 "의도된 대기 20초 1"로 실패(2026-12-04 재집계). [작업 지시 25 점검 결과](../archive/sim_runs_2026-12-04/20261204_team_branch_import_REPORT.md#2-점검)
- ruff F는 `planners/__init__.py` 5건뿐, `colcon build` 8개 성공, docstring 제외 AST와 런치 10개 조합의 노드·파라미터 비교에서 의도한 변경만
- 시뮬 회귀: `proto` demo 완료 10·중단 0, `test_map_v06b` demo 완료 10·중단 0
- PC 통합(가짜 구동부 2개): COOK 완료, 젓기 중 취소 → 두 팔 `CANCELED`, 한 팔 끔 → `ARM_OFFLINE` 보류·알람
- 실기기: 로봇 3대와 팔 3대가 꺼져 있어 재배포하지 못함(배포 필요). 실물 팔의 취소·종료 정지, 천장 카메라 판정은 실기기 확인 필요

### 보류 (사용자 결정 대기)

| # | 후보 | 판단에 필요한 것 |
| --- | --- | --- |
| Q1 | 양팔 셀의 IK·웍질·간섭 계산(`kinematics`, `wok_toss`, `cook_cell`, `choreography` 일부, 약 1,400줄). 실기기 Master가 기동 때 돌리지만 구동부는 관절 키프레임을 쓰지 않고 작업 이름·구간·정지 시간만 씀 | 실물 자세를 IK·키프레임으로 보낼지 |
| Q2 | 1단계 시뮬 도구(`cell_check`, `cell_demo`, `cell_scene`, `cook_cell.launch.py`, 메시, 약 990줄), 팀 동작 2 사본과 대조 시험, 크랭크 웍질 | Q1과 함께 |
| Q3 | `real.launch.py`의 `cooking`·`store` 인자, `cooking`·`cook_cell` 스위치(실기기에서는 늘 같은 값) | 조리 팔만 따로 시험하는 절차를 계속 쓸지 |
| Q4 | Humble·Fortress 분기(`gazebo.launch.py`, `urdf_tools.py`, `gz_world_gen.py`) | Jazzy·Harmonic 고정 여부 |
| Q5 | 옛 지도 `test_map_v002`, `test_map_v03` | 매장이 11-26에 바뀜 |
| Q6 | `scripts/agent_panel.py`, `claude_statusline_dump.py` | 로봇 코드와 무관. Claude 설정이 경로를 부르므로 저장소 밖으로 이동 |
| Q7 | `scripts/gz_compare.sh`, `relocalize.py` | 참조 없음, 임시 도구 |
| Q8 | I/F v0.2 → v0.3 이름 왕복 이력 주석(약 110줄) | 종결(2026-12-09, 작업 지시 39): 예외 승인 후 이름 왕복 이력 주석 정리 |
| Q9 | 런치가 넘기지 않는 노드 파라미터(약 45개), `FleetCore` 생성자 인자 11개, `drivers:=pinky_pro`, `navigator.launch.py`의 `mode:=sim`, `docking_candidates` 키, `/api/layout`의 안 읽는 키 | 외부에서 쓰는지 |

- 조치(2026-12-11): 작업 지시 48 E, T-115. Q1·Q2 의 IK·웍질·간섭 계산(`kinematics`, `wok_toss`, `cook_cell`, `choreography`)과 1단계 시뮬 도구(`cell_check`, `cell_demo`, `cell_scene`, 메시, 팀 동작 사본)를 지움. `cook_cell.launch.py` 는 Master + 대역·가짜 조리 팔 PC 통합용으로 남김(IK·장면 노드 뺌)
- 조치(2026-12-11): 작업 지시 49. Master 의 장면 상태 토픽 `/frybot_arm/cell_state`(받는 쪽 `cell_scene` 은 48 E 에서 지움, I/F 목록에 없음)와 그것에만 쓰이던 키프레임 이벤트 처리(`_apply_event`·`_publish_scene`·`_make_scene_pub`, `cell_types.SCENE0`·`Keyframe.event`, `cell_motion._GRIP_OBJECT`)를 지움. 동작 변경 없는 정리(T-번호 없음). 피드백 진행률은 그대로. pytest 494 passed, 가짜 조리 팔 PC 통합 결과 48 과 같음, 토픽 목록에 없음
- 조치(2026-12-11): 작업 지시 48 F, T-116. Q4 Humble·Fortress 분기 삭제(생성 파일 바이트 같음, Gazebo 기동 확인)
- 조치(2026-12-11): 작업 지시 48 F, T-117. Q7 의 `scripts/gz_compare.sh` 삭제(`relocalize.py` 는 참조가 있어 남김). Q3·Q5·Q9 는 이번에 건드리지 않음


## 2026-12-05 작업 지시 29 (품질 항목·의존성·navigator 정리)

동작이 바뀌지 않는 정리라 T-번호 없이 적습니다. 결함 수정(B-3, C-1, C-5a~c, C-7)은 TROUBLESHOOTING T-89~T-94 에 있습니다. 보고서: `archive/sim_runs_2026-12-05/20261205_wo29_REPORT.md`.

- 발견(C-6, R16-30·R16-42·R16-43): 패키지마다 실제 import·런치 참조(`wo29_checks/deps_scan.py`)와 package.xml 을 비교해 빠진 선언을 찾음
  - 조치(2026-12-05): exec_depend 추가 — frybot_mobile(geometry_msgs, nav_msgs, sensor_msgs, std_msgs, tf2_msgs, launch, launch_ros, ament_index_python, python3-yaml), frybot_sim(ament_index_python, lifecycle_msgs), frybot_web(ament_index_python), frybot_bringup(ament_index_python, launch, launch_ros, ros_gz_bridge, ros_gz_sim). test_depend 추가 — frybot_mobile(builtin_interfaces, python3-pytest), frybot_sim·frybot_control(python3-pytest). `colcon build --packages-up-to frybot_bringup` 성공, `rosdep check --from-paths src/frybot --ignore-src` "All system dependencies have been satisfied"
  - 선언하지 않고 보고만: 로봇·팔 Pi 전용 pip·외부 저장소(pinkylib, dynamixel_sdk, pymycobot, tf_transformations, pinky_bringup, sllidar_ros2), AI 가상 환경(ultralytics), 배정 후보가 많을 때만 쓰는 python3-scipy, setuptools. 선언됐으나 코드에서 못 찾은 것(지우지 않음): frybot_mobile nav2_navfn_planner·nav2_regulated_pure_pursuit_controller(Nav2 플러그인으로 설정 파일이 씀), xacro(frybot_mobile·frybot_bringup·frybot_description), frybot_bringup openssh-client·rsync(robot_remote 가 명령으로 씀)
- 발견(Q-1): 이유 없는 `except Exception` 이 8곳 남음(ai_server `post` 포함 9곳, 2026-11-17 목록)
  - 조치(2026-12-05): 좁힘 — `aruco_dock_detector._camera_tf` → `tf2_ros.TransformException`(lookup_transform 의 Lookup·Connectivity·Extrapolation), `dynamixel_driver` 재부팅 → `OSError`(pyserial SerialException, 실기기 확인 필요), `planners/rmf.py close` → `OSError`(이미 끝난 프로세스의 kill), `runlog._commit` → `(OSError, subprocess.SubprocessError)`(git 없음·저장소 밖·2초 초과), `ai_server.post` → `(OSError, http.client.HTTPException)`, `task_manager_node._submit` → 거절은 `ValueError`(코어가 내는 거절)
  - 조치(2026-12-05): 넓게 두고 이유 주석·로그 — `httpd.py` GET·POST 2곳(처리 함수가 낼 예외가 정해지지 않은 HTTP 경계, `traceback.print_exc()` 추가), `central_control_node` AI 결과 수신(HTTP 경계, 로그에 예외 종류), `task_manager_node._submit` 의 ValueError 밖 예외(서비스 콜백 밖으로 나가면 executor 가 멈춰 관제가 죽음, 거절로 돌리고 오류 로그). `except Exception` 은 이제 이유 주석이 붙은 4곳뿐(`# noqa: BLE001`)
- 발견(Q-2): `_unmovable_reason` 문구 "상태 보고 2초 넘게 없음"(실제 기준 1초), `Robot.online` 주석도 2초
  - 조치(2026-12-05): `fleet_core.STATUS_TIMEOUT_SEC = 1.0` 을 만들어 끊김 판정과 문구가 같이 쓰게 함(문구는 `f'{STATUS_TIMEOUT_SEC:g}초'`), 주석 정정. 문구를 비교하는 시험·화면 없음(rg 확인)
- 발견(Q-3, R16-05 일부): `_rank` 와 world_node 마커 id 가 로봇 id 끝 한 자리만 봄(pinky1 = pinky11)
  - 조치(2026-12-05): `fleet_core.robot_number()`(끝 숫자 전체, 없으면 0)를 두 곳에서 씀. world_node 는 예전에 숫자로 끝나지 않는 id 면 ValueError 였고 이제 0. 단위 `test_robot_number.py` 7건. `fleet_bench rush --check` 20개 조합 판정·수치가 10.7 최종(alt107b)과 같음(다른 열은 계산 시간 `plan_ms` 뿐)
- 발견(Q-4): `device_state` 의 `RECOVERY_CHECK`(STA_010)·`OUT_OF_SERVICE`(STA_011), `GRIPPER_ERROR`·`CHARGING_ERROR`·`BATTERY_ERROR`(ERR_005~007)를 내는 코드 없음
  - 조치(2026-12-05): Confluence "State Diagram(UML_STATE_MACHINE)_(V1.0)"(13697058, v19, 조회만)의 요약 상태 표("조치·사용 제한")와 오류 표에 모두 정의돼 있어 지우지 않고 "정의만 있고 아직 내지 않음" 주석을 닮
- 발견(Q-5): `.claude/ruff.toml` known-first-party 에 frybot_ai, frybot_arm 없음
  - 조치(2026-12-05): 추가
- 발견(Q-6): ruff B023 1건(`rmf_task.py`), B007 1건(`world_node.py`, 기획 문서의 3건 중 2건은 이미 없음), E731 14건
  - 조치(2026-12-05): B023 은 `def wait(i, t=t)`(같은 반복 안에서만 불러 동작 같음), B007 은 `.values()` 로, E731 14건은 `def` 로(robot_remote 2, real·robots·sim·navigator·robot 런치의 `g` 5, analyze 2, fleet_core·layout·cbs·rmf_task·gz_world_gen 각 1). 고친 뒤 B023·B007·E731 0건
- 발견(B-7, 11.5): `navigator.params_file` 이 기동마다 `/tmp/frybot_nav2_*` 를 만들고 지우지 않음(이 PC 에 356개 남아 있음), 파일 읽기·쓰기 `open()` 두 곳에 with 없음. 같은 방식의 임시 폴더: `sim.launch.py` `frybot_rviz_`(R16-45), `gazebo.launch.py` `frybot_gz_`, `remote.fleet_rviz_config` `frybot_fleet_rviz_`
  - 조치(2026-12-05): 네 곳 모두 폴더를 만든 프로세스(런치)가 정상 종료할 때 `atexit` 로 지움(Nav2 노드는 런치의 자식이라 런치가 사는 동안 파일이 남음). SIGKILL 로 끝나면 남음. navigator 의 `open()` 두 곳을 with 로. `bond_timeout` 은 바꾸지 않음
  - 확인: 수정 전후 생성 파일 5개(nav2 yaml 3조합, sim_store.rviz, fleet.rviz) 바이트 단위 같음. 수정 전은 프로세스가 끝나도 폴더 5개가 남고 수정 후 0개. `ros2 launch frybot_mobile navigator.launch.py`(도메인 78)에서 실행 중 356 → 357(Nav2 가 파라미터를 읽고 기동), SIGINT 뒤 356. gazebo 의 `open(...).write` 2곳과 sim.launch 의 `open()` 2곳에는 with 를 넣지 않음(범위 밖). 실기기 확인 필요(로봇에 navigator.py 재배포 필요)

## 2026-12-05 리뷰 (12-02~12-05 변경분, 작업 지시 25~29·T-78~T-94)

2026-12-01 리뷰 뒤의 변경분(`[수정 2026-12-02]`~`[수정 2026-12-05]` 표기 364곳)을 네 묶음(팔 안전, 관제 코어, 매장 상태·AI 결과, 로봇·기동·화면)으로 읽었습니다. 리뷰는 읽기 전용이었고 이 절에는 발견만 적습니다. 조치는 수정한 뒤 각 항목 아래 `- 조치(날짜):` 줄로 적고 `docs/TROUBLESHOOTING.md`에 기록합니다. `[안전]`은 실물이 움직이는 쪽의 결함입니다. 줄 번호는 리뷰 시점 값입니다.

근거 표기: "실행 확인"은 저장소 밖 스크립트로 `FleetCore`·`MockFleet`·`Restaurant`를 직접 돌린 결과, "읽어서 확인"은 코드 경로 추적입니다. 실물(로봇·팔·카메라·브라우저) 영향은 모두 실기기 확인 필요입니다.

읽지 못한 범위: `mobile_controller.py`의 `_nav2_segment`·`_creep`·`_step_toward`·팔 전달 루프 본문, `fleet_core.py`의 `_go_home`·`_release`·`_return_home`·`on_robot_status` 본문, `team_motion.py`·`choreography.py`·`cook_cell_team_v4.yaml`, `web_service_node.py`, `ui.js`·`map.js` 본문, wo28·wo29 보고서.

### 도킹 (T-83)

- 발견(R05-01, 높음, [안전]): `DOCK_BLOCKED` 재시도가 재도킹이 아니라 일반 Nav2 주행이 됨. `on_route_result`가 `NAV2_FAILED`일 때만 `_rejoin(avoid=)`로 앞 노드에 되돌려(`fleet_core.py:2317-2331`), `DOCK_BLOCKED`는 `heading`이 도크로 남고 `_start_move`의 `start = r.heading or r.node`(`:1306`)로 한 노드짜리 경로(예: `['D1_STOP']`)가 나감. 로봇은 `tgt > 0`일 때만 도크 분기를 타므로(`mobile_controller.py:929`) 정밀 도킹 분기를 건너뛰고 일반 Nav2 목표가 들어감. 코드에서 확인되는 것은 도킹 전용 라이다 정지·`DOCK_BLOCKED` 판정·도크 방향 지정이 빠진다는 점. 실기기에서 가능한 결과(확인 필요): 장애물 앞 제자리 회전 뒤 전진 진입, 도크 반대 방향을 본 채 `OK`가 되어 LOAD(또는 충전소 대기)로 넘어감. 관제 쪽은 실행 확인(`pv 1→2, route ['D1_STOP'], idx -1`), 로봇 쪽은 읽어서 확인. `REJECTED`·`FMS_RESTART`도 같은 길("between two nodes: carry on")
  - 조치(2026-12-05): 작업 지시 30, T-95. 관제 `_start_move` 가 먼저 `_leave_dock_approach` 를 불러, 서 있고 heading 이 도크인데 아직 도크에 닿지 않은 로봇은 도크를 뺀 `_rejoin`(보통 지나온 진입 노드)으로 출발점을 되돌림(기록 `DOCK_REENTRY`, 60초 회피 `avoid_node` 는 안 씀). DOCK_BLOCKED·REJECTED·FMS_RESTART·해제 직후 E_STOP·취소 뒤 재계획이 모두 이 길을 탐. 로봇 `_navigate` 는 도크 한 노드 경로를 받았는데 도크에서 `dock_arrive_tol` 넘게 떨어져 있으면 움직이지 않고 `DOCK_NO_ENTRY` 로 돌려줌(모든 mode, 도크 위 재정렬은 그대로). 관제는 `DOCK_NO_ENTRY` 도 재시도 목록에 넣어 `route_retries` 뒤 보류. 두 방법 중 실물이 덜 움직이는 쪽(서서 돌려주기)을 고름. 단위·모의 주입(v07 D1_STOP·H1~H3)으로 확인, 실기기 확인 필요. 정상 흐름 모의(rush 20조합)에서 도크에서 시작하는 경로 5건은 수정 전과 같은 수(proto 의 `N183_50`, 수정과 무관, 원인 확인 필요)
- 발견(R05-02, 중간, [안전], 확인 필요): `dock_arrive_tol` 0.04 m 여유가 작음(`mobile_controller.py:236, 1443`). T-83 근거 값이 +25~+34 mm에서 라이다 정지이고(6 mm는 H2 기록의 가장 큰 값 34 mm와 설정값 40 mm의 차이, 실기기 허용 오차는 확인 필요) 남은 거리는 AMCL 자세로 계산(R16-23), 홈 도킹 전후 오차 −13~+14 mm. 정상 도킹이 `DOCK_BLOCKED`로 읽히면 R05-01 경로로 이어짐
  - 조치(2026-12-05): 작업 지시 30. 기본값은 바꾸지 않음. `DOCK_BLOCKED` 로그를 남은 거리·라이다 거리(또는 스캔 없음)·허용 거리 한 줄로, 라이다 정지 로그(정상 도착 포함)에 허용 거리를 더함. runs/ 의 실기기 로그(11-27~12-01)에서 모은 분포(`wo30_checks/r0502_dock_dist.txt`): 라이다 정지 순간 남은 거리는 T-64 뒤 H2 +27·+34 mm 두 건(T-61 전), T-64 전 +56·+66·+199 mm(도크 반대 목표 버그라 제외). T-61 뒤 도킹 80번(D1_STOP 6, H1 17, H2 2, H3 55)은 라이다 정지 0건, 도킹 뒤 남은 거리 −13~+14 mm, 도크 자세의 뒤 라이다 H1~H3 100~117 mm(정지 기준 100 mm 바로 위), D1_STOP 131~138 mm. 제안: 0.04 m 유지(유효 표본 두 건을 받아들이고 T-61 뒤 최대 14 mm 에 26 mm 여유). 표본이 부족해 실기기 측정 필요(12-05 v07 실기기 로그는 runs/ 에 없음). 측정 절차는 보고서 `archive/sim_runs_2026-12-05/20261205_wo30_REPORT.md`
- 발견(R05-18, 중간): 시험이 R05-01을 잡지 못함. `test_wo28_fixes.py:211-223`은 `fail_count`와 보류만 보고 재시도 경로 내용을 보지 않음. `_navigate`의 `dock_fail` 처리(`mobile_controller.py:942-948`), 전진 도킹·"1초 스캔 없음" 분기의 `DOCK_BLOCKED`는 시험 없음
  - 조치(2026-12-05): 작업 지시 30. `test_dock_retry.py`(재시도 경로의 첫 노드·마지막 노드·노드 수, 보류, 다른 실패 이유), `test_dock_route_guard.py`(`_navigate` 의 dock_fail 정지·abort·reason, 한 노드 도크 경로 거절·예외), `test_dock_backwards.py` 에 전진 도킹 앞 라이다·"1초 스캔 없음" 분기의 DOCK_BLOCKED 와 로그 내용 4건. 기존 `test_wo28_fixes.py` 는 그대로
- 발견(낮음): `DOCK_BLOCKED`는 `drive_error`를 세우지 않음(NAV2_FAILED·NO_PROGRESS는 세움). `_navigate` docstring의 reason 목록에 `DOCK_BLOCKED` 없음

### 전체 비상 정지 (T-84, T-85)

- 발견(R05-03, 중간, [안전]): `RESUME ALL`이 E_STOP과 무관한 보류까지 풂(`fleet_core.py:2777-2779`, `2861-2866`). `NO_PROGRESS`·`NAV2_FAILED`·`ARM_OFFLINE`·`PLAN_FAIL`로 보류된 로봇 임무와 전에 개별 `ESTOP`/`PAUSE`한 로봇도 재개. 조리 쪽은 `reason == 'E_STOP'`만 재개해 기준이 다름. 실행 확인
  - 조치(2026-12-05): 작업 지시 31, T-96. `ESTOP ALL` 때 새로 세운 로봇(`all_stop_robots`)과 그때 E_STOP 으로 보류한 임무(`all_stop_tasks`)만 기억하고, 이미 서 있던 로봇은 이유(개별 정지·일시 중단)와 함께 `all_stop_held` 에 둠. `RESUME ALL` 은 기억한 로봇만 풀고, 재개 직전 그 임무가 아직 그 로봇의 것이고 SUSPENDED·E_STOP 인지 확인한 뒤 재개. 개별 정지·일시 중단 로봇(일시 중단은 정지로 남김), 정지 중 개별 ESTOP 한 로봇, 다른 사유 보류 임무는 그대로 두고 응답("유지 N대(...)", "보류 유지 N건(...)")·`RESUME ALL` 기록·관리자 화면("재개 뒤 유지: ...", snapshot `fms.all_stop_kept`)에 보여 줌. 조리 재개 기준은 그대로. 단위 11건(수정 전 6 실패), 경량 시뮬 v07(실행 39, 화면 캡처), 실기기 확인 필요
- 발견(R05-04, 중간, [안전]): 전체 정지 중 개별 `RESUME`이 그대로 통과. 그 로봇은 정지 목록에서 빠져 주행하고 `all_stopped`는 참으로 남음(화면 "전체 정지 중", 조리 팔 정지). 정지 중 `RETRY_TASK`(COOK)도 `RESUMED`를 내지만 공정은 멈춰 있음. 실행 확인. 사용자 결정 A 확정(2026-12-05, 아래 "결정 대기")
  - 조치(2026-12-05): 작업 지시 31, T-96. 전체 정지 중 개별 `RESUME`·`RETRY_TASK`(COOK 포함)는 거절하고 "전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요." 를 돌려주며 `CMD_REJECT` 기록(이력 '실패' 필터에 추가). `CANCEL_TASK`·`ESTOP` 은 받음. 그 밖 명령의 전체 정지 중 동작은 조사만(보고서 `archive/sim_runs_2026-12-05/wo31_checks/cmd_probe_after.txt`): GO_HOME·MOVE_TO_VERTEX 는 비상 정지라 이동 거절, PAUSE 는 "already stopped", REASSIGN 은 임무를 대기열로(재개 뒤 배정), SET_SCHEDULER·SET_PLANNER·SET_STANDBY 는 바로 적용, SET_GUIDE_TABLE 은 보류 임무라 거절
- 발견(R05-05, 중간, [안전], 실기기 확인 필요): `RESUME ALL`(과 `RETRY_TASK`) 뒤 젓기(`STIR_ASSIST`)를 시간표 처음(`grab`)부터 다시 보냄. `STIR_ASSIST@grab`의 `grip0`이 100(열림)이라 오른팔이 주걱을 그 자리에서 놓고 중간 자세에서 시작 자세로 속도 20 직선 이동. 이 이동의 두 팔·웍 간섭 검사 없음(`master_controller.py:354-446`, `cook_arm_driver._play`). 자세 값은 실행 확인
  - 조치(2026-12-05): 작업 지시 32, T-97. `RESUME ALL` 은 조리를 자동으로 재개하지 않음. 보류된 COOK 은 `SUSPENDED(E_STOP)`·팔·웍·받는 곳 칸을 그대로 잡고, 응답에 "조리 보류 유지 N건(확인 뒤 RETRY_TASK: <임무> <멈춘 공정>)", 기록 `COOK_HOLD`, 관리자 알람에 멈춘 공정과 "팔 자세·주걱·접시 확인 뒤 재시도(RETRY_TASK) 또는 취소". 재시도는 멈춘 공정부터(젓기 `grab` 재실행 자체는 그대로, B 안 보류). 사람이 할 일은 `docs/COMMANDS.md` "전체 비상 정지와 조리 재개". 단위·PC 통합(가짜 팔 2대+Master)·경량 시뮬, 실기기 확인 필요
- 발견(R05-06, 중간, [안전], 확인 필요): 전체 정지로 보류된 사이 도착한 "성공" 결과를 버림(`fleet_core.py:2396-2397`). `pc`가 오르지 않아 재개 때 끝난 공정(`PLACE_HANDOFF`, `DROP_IN_FRYER` 등)을 다시 보냄. 실행 확인(`STIR_FRY` 두 번 전송)
  - 조치(2026-12-05): 작업 지시 32, T-97. 정지 중 도착한 성공은 공정 번호에 반영(`COOK_STOP_RESULT` 기록), 보류는 유지, RETRY_TASK 는 다음 공정부터. 마지막 팔 공정(내놓기)이 끝난 경우도 보류로 두고 READY 는 RETRY_TASK 뒤(팔은 움직이지 않음, 사람이 접시 확인). 시뮬 대역에서 `LOAD_BASKET` 전송 1회 확인
- 발견(R05-07, 중간): 취소 결과가 오기 전에 `RESUME ALL`이면 늦게 온 취소 결과로 조리가 `SUSPENDED(CANCELED)`. 해제 직후 팔 목표가 옛 정지 목록으로 거절되는 틈도 있음(T-85의 팔 쪽 대응 없음, 확인 필요). 실행 확인
  - 조치(2026-12-05): 작업 지시 32, T-97(조리 쪽). 팔 작업 결과가 오기 전(`j.busy`) COOK RETRY_TASK 는 거절 "팔 정지 결과 대기 중: …(최대 10초) 다시 시도하세요.". ESTOP ALL 때 취소 시각을 기록해 10초(`COOK_CANCEL_WAIT`) 넘게 결과가 없으면 팔을 놓음(`COOK_STOP_WAIT`). 팔 쪽 "해제 직후 옛 정지 목록으로 거절되는 틈" 은 확인하지 않음
  - 조치(2026-12-11): 작업 지시 48 B, T-112(서빙 팔 쪽). 정지로 취소한 서빙 팔 작업의 결과(또는 `ARM_STOP_WAIT` 10초)까지 재개를 미루고(응답 "팔 정지 결과 대기", 기록 `ARM_STOP_WAIT`·`ARM_STOP_RESULT`), 그 결과는 팔을 놓는 신호로만 씀. 단위 3건, v07 시뮬. 10초 뒤 온 옛 결과는 여전히 구분 못 함(목표 식별 없음, R09-07). 실기기 확인 필요
- 발견(R05-08, 중간): T-85의 E_STOP 결과 재계획에 상한·알람 없음(`fleet_core.py:2306-2314`). 로봇이 계속 `E_STOP`을 돌려주면 0.5초마다 재계획(실행 확인: 60초 116회, `fail_count` 0). 로봇은 서 있으나 관리자에게 보이지 않음
  - 조치(2026-12-11): 작업 지시 48 A, T-111. 같은 목적지로 E_STOP 결과가 20초(`ESTOP_STUCK_SEC`, 잠정) 넘게 이어지면 다시 계획하지 않고 `ESTOP_STUCK` 으로 임무 보류·관리자 알람 한 번(임무 없는 복귀는 포기). 단위 3건, 실기기 확인 필요
- 발견(낮음, 시뮬 한정): 대역 `arm_controller`는 키프레임 없는 작업의 취소를 거절해 `ESTOP ALL`에도 끝까지 가고, 재개 때 같은 공정을 한 번 더 함

### 팔 구동부 (T-80, T-81, T-82)

- 발견(R05-09, 중간): T-81로 수락 때 잡는 `busy` 잠금이 풀리지 않는 경로. (a) 목표 응답 전송이 실패하면(`send_goal_response`의 `RCLError`, 예: 보낸 쪽이 사라짐) rclpy가 execute를 부르지 않음. 보낸 쪽이 사라져도 응답 전송이 성공하면 실행 경로는 이어짐 (b) `cook_arm_driver.py:607-609`의 `params.get`이 `try/finally` 밖이라 `params_json`이 dict가 아니면 예외. 재기동 전까지 모든 목표 거절(팔은 멈추는 쪽). 읽어서 확인(rclpy `action/server.py`)
  - 조치(2026-12-11): 작업 지시 48 C, T-113. (a) 수락 뒤 5초(`EXEC_START_SEC`) 안에 실행이 시작되지 않으면 상태 타이머가 잠금을 풂(늦은 실행은 다시 잡아 보고 못 잡으면 REJECTED), (b) 새 `job_params.load`(JSON 객체가 아니면 BAD_PARAMS, 잠금 풂). Master·arm_controller 는 `load_or_empty`. 단위 3건, jetcobot2·3 재배포 필요, 실기기 확인 필요
- 발견(R05-10, 중간, [안전], 확인 필요): 젓기 시간표에서 오른팔 `grab`(8.6 s)과 다음 줄(9.0 s) 사이 여유 0.4 s. 오른팔이 늦어도 웍 팔은 제시간에 출발해 겹침 시각이 어긋나고 경고 로그뿐(`cell_motion.py:162-187`, `cook_arm_poses.yaml:56-58`). `test_timeline_late_previous_starts_right_after`가 이 동작을 기대값으로 둠
  - 조치(2026-12-11): 작업 지시 48 E, T-115. 젓기 시간표(`cell_timelines`, Master `_execute_timeline`)를 5단계 볶음밥과 함께 지워 해당 없음
- 발견(낮음): `cook_arm_driver` 실행 중 예외 때 `_halt()`가 없고 상태가 작업 이름으로 남음(`:619-633`, 12-05 이전부터). Master의 생존 신호 경로(`_stop_reason`, `_on_goal` 거절)와 `fms_watch.py`(`timeout <= 0`, 해제 복귀, 경계값)에 단위 시험 없음
- 문제 없음: 정지 목록 이름 일치(`cook_arm_a`·`cook_arm_b`·`cook_cell`·`robot_id`), `FmsWatch` 시계(`time.monotonic`)·잠금, 끊김·정지 판정 뒤 정지 명령, 한 팔 실패·취소 때 다른 팔 취소, 두 `fms_watch.py`의 코드 동일

### 매장 상태·AI 결과 (자리 점유, T-78, T-86, T-90, T-94)

- 발견(R05-11, 중간, 확인 필요): 사람 없음 관측이 `vacant_sec`(8초) 이어지면 이용 중 테이블을 종료(`restaurant.py:892-900, 926-935`). 주문 전이면 바로 `AVAILABLE`이 되어 다음 손님 배정 가능. `occupancy_guide`·`occupancy_gate`와 무관하게 관측만 오면 동작. 로봇 `ARRIVED` 뒤 13초 안에 앉지 못한 경우, 음식 전달 뒤 8초 자리 비움(회수 출발)도 같은 뿌리. `WAIT_EMPTY_*`는 0 프레임 한 장으로 풀림. 실물 카메라 미검출 빈도 확인 필요
- 발견(R05-12, 중간): T-86과 T-94가 겹침. GUIDE 거절 방문은 `GUIDE_FAILED`인 채 `table_id`를 들고 남고 `uk_visit_active_table`이 이 상태도 진행 중으로 봄(`db.py:14`). 같은 테이블의 다음 방문은 `ASSIGNED`·`GUIDING`·`SEATED` 저장이 `IntegrityError` → `DB_REJECT`로 거절돼 활성 상태 동안 `visit` 표에 없고, 정상 종료 때 `LEFT` 행으로 처음 저장됨. 메모리 상태는 정상. 실행 확인(문서관리자도 메모리 DB로 재확인)
- 발견(R05-13, 중간): `SET_GUIDE_TABLE` 거절 뒤 재시도 간격 없이 매 tick 재요청(`restaurant.py:389-406, 459-480`). 실행 확인(거절을 바로 돌려주는 대역 IO로 10초에 명령 28회, 알람 1회). 해당 조건은 `ok=false`가 돌아오는 명시적 거절(새 테이블이 `stations`에 없음, 재시작한 task_manager의 `unknown target`). 응답 자체가 오지 않으면 `retable`이 남아 재요청은 막히고 두 테이블이 잡힌 채 남음(아래 낮음 항목). 실제 task_manager 재시작에서 어느 쪽이 관찰되는지는 확인하지 않음
  - 조치(2026-12-11): 작업 지시 48 D, T-114(사용자 결정). 자동 테이블 바꾸기(`SET_GUIDE_TABLE`·`RETABLED`·`GUIDE_RETABLE`)를 지움. 배정 테이블에 사람이 있으면 알람 `GUIDE_TABLE_OCCUPIED` 만, 재요청 없음
- 발견(R05-14, 낮음~중간, 확인 필요): 바꾸기 대기 중 옛 테이블 번호의 이벤트(`ASSIGNED`·`REASSIGNED`)가 `RETABLED`보다 먼저 오면 새 테이블을 놓고 뒤따르는 `RETABLED`를 버림(`restaurant.py:436-456`). 관제는 새 테이블로 안내, 매장은 옛 테이블로 앎. 모델 수준 실행 확인, 실제 순서 빈도는 확인 필요
  - 조치(2026-12-11): 작업 지시 48 D, T-114. 테이블 바꾸기가 없어져 해당 없음
- 발견(낮음): `SET_GUIDE_TABLE` 무응답이면 옛·새 테이블 둘 다 `ASSIGNED`로 남음. SERVE·COLLECT 재요청 수락 콜백이 거절마다 한 겹씩 쌓여 약 1,000회 뒤 `RecursionError`(`restaurant.py:811-822`, 실행 확인 1,200회). GUIDE·COOK의 `TASK_REJECTED` 알람이 해결 표시되지 않음. `OCCUPANCY_LOST`는 한 번이라도 받은 뒤에만 남. `occ_since`가 관측 끊김을 넘어 이어짐. `ai_latest['occ_T{n}']`를 잠금 밖에서 씀(R16-12 연장, `central_control_node.py:386-387, 512`)
- 발견(낮음, 시험): `test_task_reject.py`의 `persist`가 빈 대역이라 R05-12를, 한 번만 거절해 R05-13을 못 봄. `RETABLED` 순서 뒤바뀜 시험 없음. `central_control_node._submitted`·`_commanded` 배선에 단위 시험 없음
- 문제 없음: `db.py` upsert, `ai_server.py` 프레임 검증(정상 프레임을 버리지 않음), `Restaurant.now` 시계 통일, SERVE·COLLECT 재요청 중복, T-78 관리자 target, `analyze.py`, `runlog.py`

### 관제 코어 (T-87, T-88)

- 발견(R05-16, 낮음~중간): `_clear_dead_end`가 `SUSPENDED(PLAN_FAIL)` 임무 로봇을 물러날 대상으로 고름(`fleet_core.py:1663-1670`, `q.task.state`를 안 봄). 보류 임무에는 허가가 나가지 않아 그 로봇은 서 있고 나가는 로봇은 계속 대기. 실행 확인(40초 변화 없음)
- 발견(낮음): `_clear_dead_end`의 `goal` 인자가 반복문에서 덮어써져 쓰이지 않음(`:1638, 1666, 1673`). 실제로는 항상 `r.home` 기준이라 대기 위치(`park` ≠ `home`)로 가는 경우 다른 길을 비움(확인 필요)
- 문제 없음: `SET_GUIDE_TABLE`/`RETABLED`(관제 쪽), T-87, `STATUS_TIMEOUT_SEC`, `robot_number`, ESTOP ALL 뒤 새로 온라인이 된 로봇·새 임무, `task_manager_node.py`

### 화면·런치·종료

- 발견(R05-17, 중간, [안전], 확인 필요): 관리자 명령 버튼이 `pointerdown`에서 바로 전송(`admin.html:204-213`). 터치 화면에서 스크롤하려고 손을 대면 `data-confirm` 없는 `재개`(비상 정지 해제)·`비상 정지`·`일시 중단`·`홈 복귀`·`재시도`·`재할당`이 나감. T-91 이전부터 있던 동작. 브라우저 실행은 하지 않음
- 발견(낮음): `esc()` 누락 3곳(`admin.html:538` `min_battery`, `:625` `slots`, `:634` `ko(i.state)`). `real.launch.py`에 `vacant_sec` 인자가 없어 주면 조용히 무시(sim의 옛 이름 `qr_vacant_sec`도). T-89: 경로 루프 안의 감싸지 않은 발행은 종료 중 `RCLError`가 남을 수 있고, `_on_exit`가 예외를 내면 `try_shutdown`·`summary`를 건너뜀(`mobile_controller.py:2033-2039, 2058-2060`)
- 문제 없음: T-83 남은 거리 기준(전진·후진 모두 접근 방향), 실패 전 도킹 취소·0 속도, frybot_mobile의 새 시뮬 전용 분기 없음, except 좁히기, atexit 임시 폴더, `gazebo.launch.py`의 `map_id` 고정, `occupancy_guide`·`occupancy_gate`·`occupancy_valid_sec` 전달

### 주석·문서

| 파일 | 주석 | 실제 |
|---|---|---|
| `ArmJob.action` reason 목록 | `E_STOP`은 "(서빙 팔)" | `cook_arm_driver`·`master_controller`도 `E_STOP`·`FMS_LOST`를 냄, `FMS_LOST` 빠짐 |
| `EndUse.srv:9` | `source # TABLET \| QR \| ADMIN` | 코드는 `OCCUPANCY` |
| `ai_server.py:27` docstring | chair-QR | 12-05에 지움 |
| `fleet_core.command()` docstring | 명령 목록 | `ESTOP ALL`·`RESUME ALL`·`SET_GUIDE_TABLE` 빠짐 |
| `FleetCommand.srv` `RESUME (ALL)` | 멈춘 로봇을 모두 풂 | 다른 사유 보류 임무도 재개(R05-03) |
| `_clear_dead_end` docstring | `goal`로 가는 최단 길을 비움 | 항상 `r.home` 기준 |

### 확인

- `python3 -m pytest src/frybot`(ROS 환경 소싱) 364 passed
- `ruff --select F,B023,B007,E731 src/frybot`: 유지 결정한 `planners/__init__.py` 5건뿐
- `fleet_bench`와 시뮬은 돌리지 않음(코드 변경 없음)

### 결정 대기 (사용자)

- R05-01·02·18: 작업 지시 30으로 조치(2026-12-05, T-95, 위 조치 줄). `dock_arrive_tol` 충분성과 실제 도킹 서버 재시도는 실기기 확인 필요
- R05-04: 결정(2026-12-05, 사용자) A — 전체 정지 중에는 개별 `RESUME`·`RETRY_TASK`를 거절하고 "전체 재개를 먼저" 안내 문구를 돌려줌. 작업 지시 31로 조치(2026-12-05, T-96)
- R05-03: 결정(2026-12-05, 사용자) A — `RESUME ALL`은 `ESTOP ALL`이 세운 로봇과 그때 `E_STOP`으로 보류시킨 임무만 되돌림. 전에 개별 `ESTOP`/`PAUSE`한 로봇과 다른 사유(`NO_PROGRESS`·`NAV2_FAILED`·`ARM_OFFLINE`·`PLAN_FAIL` 등) 보류는 그대로 두고 응답·화면에 남은 로봇과 이유를 보여 줌. 전체 정지 중 누른 개별 `ESTOP`은 개별 정지로 남기고, `PAUSE`였던 로봇은 정지로 둠(개별 `RESUME`으로 풂). 작업 지시 31로 조치(2026-12-05, T-96)
- R05-05·06: 결정(2026-12-05, 사용자) A — `RESUME ALL`은 조리를 자동 재개하지 않고 보류로 남김(알람에 팔 자세·주걱·접시 확인 안내, 사람이 확인 뒤 `RETRY_TASK` 또는 `CANCEL_TASK`). 전체 정지로 보류된 사이 도착한 성공 결과는 버리지 않고 공정 번호에 반영. 공정별 이어 하기 동작(B)은 실기기 양팔 조리가 안정된 뒤 따로 검토. 작업 지시 32로 조치(2026-12-05, T-97)
- R05-11: 보류(2026-12-05, 사용자) — 실제 자리 점유 카메라와 실기기로 확인하면서 결정
- 나머지 R05-07~10, 12~18과 낮음 항목: 미정


## 2026-12-09 전체 리뷰 (API 연결 점검 포함, 작업 지시 38)

사용자 요청(backend·frontend·DB와 frybot 패키지의 API 연결 확인, frybot 코드 전체 리뷰, 불필요한 코드·주석 정리, 이전 리뷰 미해결 항목 재검토)으로 `src/frybot` 전체와 `backend/`·`frontend/src/api`·`api/openapi.yaml`을 읽었습니다. 리뷰는 읽기 전용 네 묶음(관제 코어, 매장 상태·웹·인터페이스·음성, 로봇·기동·scripts, 조리 팔·시뮬·AI)이었고 이 절에는 발견만 적습니다. 정리(참조 0건 코드, 틀린 주석)는 작업 지시 38로 부장이 했고 결과는 `archive/sim_runs_2026-12-09/20261209_wo38_REPORT.md`에 있습니다. 결함은 고치지 않았습니다. `[안전]`은 실물이 움직이는 쪽입니다. 줄 번호는 리뷰 시점 값입니다.

근거 표기: "실행 확인"은 경량 시뮬(`archive/sim_runs_2026-12-09/20261209_91_api_check_sim`)에 HTTP로 직접 보낸 결과, "읽어서 확인"은 코드 경로 추적입니다. FastAPI(backend)는 이 PC에 docker·pymysql이 없어 띄우지 못했고 MySQL도 붙지 않았습니다(backend 쪽은 모두 읽어서 확인).

읽지 못한 범위: `planners/rmf.py`·`rmf_bridge`·`rmf_task.py` 본문, 시험 파일 대부분(이름·참조만), IK 경로(`choreography`·`cook_cell`·`kinematics`·`wok_toss`)의 수치, URDF, `frontend` 화면 코드(`src/api`만), backend `db/init` SQL 본문, scripts의 그림·녹화 도구.

### API 연결 (backend·frontend·DB ↔ frybot)

| 구간 | 상태 | 근거 |
|---|---|---|
| frontend → backend(FastAPI :8000, vite `/api` 프록시) | 연결됨: `GET /health, /menu, /tables, /visits/{id}/status, /admin/overview`, `POST /visits, /orders, /visits/{id}/end`, 관리자 조작(시뮬 모드만) | `httpApi.ts`, `adminHttp.ts`, `main.py`. `npm test` 58 passed(목업·계약) |
| frontend → backend 미구현 | `POST /staff-calls`, `GET /admin/events`, `GET /admin/replay`, WebSocket `/ws`(화면은 폴링으로 대체) | `main.py`에 경로 없음(rg 0건). openapi의 `[제안]` 경로 |
| backend → MySQL | 연결됨(pymysql, `web_request` 표로 요청 키 중복 방지) | 읽어서 확인 |
| backend → ROS(`web_service` :8080) | **주문 두 경로만**: `POST /api/orders`(관제 승인 뒤 DB 저장), `GET /api/order-state`(상태 동기화). `FRYBOT_ROS_WEB_URL`을 줄 때만 | `main.py:91-151, 369-386` |
| backend → ROS 없음 | 방문 접수(`/api/visits`)가 `CheckIn`을 부르지 않아 안내 로봇이 가지 않음. 이용 종료가 `EndUse`를 부르지 않아 회수가 나가지 않음. 관리자 조작은 시뮬 모드가 아니면 503. 관리자 현황의 `robots`·`tasks`·`alarms`는 빈 목록, `ros_connected`는 늘 false. 음성 주문(`/voice/command`)은 DB에만 주문을 넣고 조리 요청이 없음 | `main.py:233-254, 322-347, 396-416, 430-469, 475-497` |
| 방문 매핑 | 웹 방문 ↔ 관제 방문을 환경 변수 `FRYBOT_ROS_VISIT_BINDINGS`(JSON)로 사람이 넣음. 관제를 재시작하면 세션이 바뀌어 다시 넣어야 함 | `main.py:104-113`, `backend/README.md` |
| ROS → backend | `frybot_voice` `server_bridge`의 `POST /voice/command` 하나(선택 노드, `/voice_command`를 내는 노드는 작업 공간에 없음) | `server_bridge.py` |
| ROS → MySQL | 없음. 관제는 실행 폴더 SQLite(`db.py`)만 씀. MySQL의 `robot`·`task`·`incident`·`vision_result`·`event_log`(관제분)에 쓰는 코드 없음 | rg `pymysql\|mysql` src/frybot → 0건 |
| ROS 쪽 주문 API | 동작함(실행 확인): 세션 조회, 착석 확인 전 주문 거절, 같은 키 재전송은 같은 주문 번호(ORDER 1건), 내용 다른 같은 키·다른 세션·다른 방문·세션 없는 키 거절, 상태 `COOKING → SERVING → COMPLETED` | 위 실행 폴더 `events.csv` |
| CI(`.github/workflows/frybot-ci.yml`) | Python 문법 검사 대상이 `backend frybot`인데 이 작업 공간의 ROS 코드는 `src/frybot`. pytest·colcon 빌드 없음 | 읽어서 확인(팀 저장소 배치 기준으로 보임, 확인 필요) |

- 발견(R09-01, 중간): "전부 API로 연결"은 아님. 손님 화면(React)으로 접수하면 MySQL에만 방문이 생기고 로봇은 움직이지 않음. 주문만 관제로 가며 그것도 방문 매핑을 손으로 넣어야 함. 접수·종료·관리자·현황·음성 주문 연동과 방문 자동 매핑이 남은 작업
- 발견(R09-02, 중간): 주문 상태 동기화가 조회 경로 안에 있어, 관제가 꺼지거나 재시작(세션 변경)하면 미완료 연동 주문이 있는 방문 상태·관리자 현황 조회가 통째로 503(`main.py:136-142`). 없는 주문은 `status=''`로만 와서 구분 못 함. backend가 읽는 `delivery_step`·`READY`·`ARRIVED`는 관제가 내지 않음(관제 주문 상태는 `ORDERED`·`COOKING`·`SERVING`·`COMPLETED`·`ON_HOLD`·`CANCELED`)
- 발견(R09-03, 낮음): `web_service`가 주문 응답에 `replayed`와 거절 종류를 싣지 않아 backend는 세션 변경·착석 미확인·수량 초과를 모두 409 `VISIT_NOT_ALLOWED`로 돌림. 형식 오류(`qty` 문자, `table_id` 누락)는 500 → backend 503 → 화면이 같은 요청을 계속 재전송(실행 확인: `qty:'abc'` → 500). backend는 수량 2^31까지 받고 관제는 `max_qty`에서 거절
- 발견(R09-04, 낮음): 주문 중복 방지에 단위 시험 없음, `order_requests`가 방문이 끝나도 지워지지 않음, 재전송 판정이 노드와 모델 두 곳(`central_control_node.py:322`, `restaurant.py:185-189`)

### 새 결함

관제 코어
- 발견(R09-05, 중간, 실기기 미검증): 공동 계획(`_plan_joint`, `fleet_core.py:1923-1942`) 대상이 `not estop and (route or pending_goal)`뿐이라 오프라인·보류 임무·양보 대기 로봇에도 새 경로를 채택시키고 `_adopt`가 `yield_to`를 지움. 단독 재계획 경로는 거르는데 이 경로는 안 거름. T-103으로 `ccbs`가 기본이 되어 실기기 기본 동작. `set_planner`(`:481-494`)도 같은 뿌리. 읽어서 확인
  - 조치(2026-12-14): 작업 지시 53(T-121) 범위만. 막힌 길에서 기다리는 로봇(경로 없음, 기다림 시각 전)은 공동 계획 대상에서 뺌. 오프라인·보류 임무·양보 대기 로봇은 그대로(미수정)
- 발견(R09-06, 중간): `ccbs`·`cbs`의 탐색 중단이 벽시계 0.25초라 같은 입력도 PC 부하에 따라 공동 계획 성공·실패가 갈릴 수 있음(R5-9 취지와 다름). `test_determinism.py`는 `sipp`·`independent_astar`만, 플래너를 명시한 시험은 전부 `sipp`, `_plan_joint`를 겨냥한 단위 시험 없음. `test_joint_planners.py:76-86, 103-109`는 해가 `None`이면 아무것도 확인하지 않고 통과
- 발견(R09-07, 중간, [안전], 확인 필요): 팔 결과에 목표 식별이 없어(`on_arm_result`, `fleet_core.py:2480-2533`) `ARM_TIMEOUT`·`COOK_STOP_WAIT` 뒤 재시도한 임무에 옛 목표의 늦은 성공이 오면 진행 중 공정을 건너뛰고 다음 팔 작업이 나갈 수 있음. 실물 팔의 취소 뒤 결과 지연은 실기기 확인 필요
- 발견(R09-08, 중간, 확인 필요): `task_manager_node`의 `send_route`·`arm_job`에 액션 서버 준비 확인과 수락 대기 제한이 없음(조리 팔만 F7 제한). `_ai`(`:302-308`)가 `d['decision']`을 검증 없이 읽어, 키가 빠진 `DONENESS`가 오면 구독 콜백 예외(:8100은 인증 없음, R7-1)
- 발견(R09-09, 낮음): 개별 `RESUME`이 서 있지 않은 로봇에도 적용되고 보류 임무를 사유와 무관하게 재개(R05-03은 `RESUME ALL`만 고침, `:3123-3131`). `avoid_node` 우회 계획에만 `overhead`가 빠짐(`:1364-1365`). `_yield_instead`는 `not planner.joint` 조건이라 기본 `ccbs`에서 실행되지 않음(의도 확인 필요)

- 발견(R09-24, 낮음~중간, 2026-12-10 추가): 임무를 마친 로봇이 같은 자리(예: 조리대 `D1_STOP`)에서 시작하는 다음 임무를 받을 수 있는데도 노드를 한 번 빠져나갔다가 다시 들어옴(조리대는 재도킹까지). 알고리즘(비용·재배정 기준)이 아니라 처리 순서 문제. 그 임무는 로봇이 바쁠 때 다른 로봇에 먼저 배정돼 있고, 방금 빈 로봇으로 넘기는 재배정 비교는 `rebalance_period` 2초마다만 도는데(`_schedule`), 홈 복귀는 `TASK_DONE`과 같은 순간에 계획돼(`_run_phase` → `_return_home`) 다음 주기에 바로 허가가 나감(`_drive`). 허가받은 구간은 끝까지 가야 함. 근거: 경량 시뮬 `archive/sim_runs_2026-12-10/20261210_01_ccbs_v07_demo` 3건(`TASK_DONE` 0.00 → `ZONE_GRANT RETURN` 0.04~0.06초 → `TASK_ASSIGN` 1.6~2.9초, 그 임무의 대기 13~27초). 아무에게도 배정되지 않은 대기 임무는 배정이 허가보다 먼저 돌아 해당 없음(`r.node == goal and not r.heading` 분기). 사용자가 본 실행은 확인하지 못함(확인 필요)
  - 수정안(미적용, 사용자 결정 대기): 2초 주기는 그대로 두고 임무가 `DONE`이 되는 순간 재배정 비교를 한 번 더 돌림(`_last_rebalance`를 되돌려 다음 주기의 `_schedule`이 `_drive`보다 먼저 비교). 넘기는 기준(이득 5초 초과, 배정 뒤 6초, 최대 2회)은 그대로. `fleet_core.py` 한 곳, 로봇 재배포 없음. 수정해도 남는 경우: 로봇이 떠난 직후 음식 완료, 배정 뒤 6초 이내·두 번 넘긴 임무, 이득 5초 이하(이것들은 기준 자체를 바꿔야 함). 확인할 것: 재배정 시각이 바뀌어 `fleet_bench`·시뮬 결과가 이전과 달라지므로 완료 수·대기·최소 간격을 전후 비교, `ccbs`에서 비교 한 번이 관제 주기 0.1초를 넘기는지 측정. 대안(복귀 허가를 2초 늦춤)은 모든 홈 복귀가 느려져 권하지 않음. 권장 시점은 4차 실기기 시험 뒤
  - 조치(2026-12-11): 작업 지시 47 A, T-107. 위 수정안 그대로(임무 DONE 순간 `_last_rebalance` 를 되돌림, 기준 그대로). fleet_bench 전후 20개 조합 판정 같음·ccbs 수치 차 ±3 % 안, demo proto 1 → 0건, v07 1 → 1건(배정 뒤 6초 안, 남는 경우). 실기기 확인 필요

매장 상태·웹·음성
- 발견(R09-10, 중간): `POST /api/end_use`는 접근 통제 밖인데 본문의 `source`를 그대로 넘김. 같은 망의 기기가 `source:"ADMIN"`을 보내면 미전달 음식의 COOK·SERVE가 취소되고 이용이 강제 종료(`web_service_node.py:342-346`, `restaurant.py:262-275`). 읽어서 확인
- 발견(R09-12, 중간): 음성 `('SERVE','ARRIVED') → serve_arrive`는 발화하지 않음. 관제의 SERVE 이벤트는 `LOADED`·`SERVING`·`DELIVERED`뿐(`central_control_node.py:387-391`). README 정정함
  - 조치(2026-12-15): 작업 지시 59, T-124. `serve_arrive`를 관제가 내는 `DELIVERED`에 연결하고 대응표를 `voice_events.py`로 옮김
- 발견(R09-13, 중간): `frybot_voice`가 FryBot 런치와 맞지 않음. `arrival_monitor`는 전역 `/tf`의 `map→base_link`를 보는데 로봇 TF는 `/{pinky}/tf`·`base_footprint`. `voice_player`는 절대 이름 `/set_emotion`을 부름. `server_bridge`는 JSON이 아닌 입력·응답에 콜백 예외로 죽을 수 있음. 목록 밖 문장은 타이머 콜백에서 TTS를 동기 호출. 이유 없는 `except Exception` 4곳, `package.xml`에 `launch`·`launch_ros` 없음
  - 조치(2026-12-15): 작업 지시 59, T-124. `set_emotion` 상대 이름, `server_bridge` JSON 예외 처리, `except Exception` 1곳 좁힘·2곳 이유 적음, `launch`·`launch_ros` 의존성. 남음: `arrival_monitor`(예제용), 타이머 안의 TTS 동기 호출. 표정·LED 는 실기기 확인 완료(2026-12-16, 사용자 확인)
  - 조치(2026-12-17): 작업 지시 68, T-130. TTS 합성을 작업 스레드로 옮김(제한 시간 `synth_timeout` 20초). 남음: `arrival_monitor`(예제용)
- 발견(R09-14, 낮음): `/frybot/event_log`에 dict가 아닌 JSON이 오면 콜백 예외(`central_control_node.py:400-405`). `ceiling_locator_node`가 순회 중 `self.status`를 다른 스레드가 바꿈, 기준 화면 갱신이 카메라 락을 잡고 1초 잠(`:92, 97, 183-187`). 테이블 화면에 `WAIT_EMPTY_COLLECT`·`WAIT_EMPTY_RELEASE` 문구 없음(`table.html:160`). `GetOrderState` 서비스만 콜백 그룹 없음

로봇·기동
- 발견(R09-15, 낮음~중간, [안전], 확인 필요): `mobile_controller`의 관제 생존 판정이 벽시계 `time.time()`(`:519, 527-529`, 파일 전체 49곳, monotonic 0). Pi 시계가 뒤로 보정되면 `WAIT_FMS`가 그만큼 늦음. `fms_watch.py`·`pinky_driver`는 monotonic
  - 조치(2026-12-17): 작업 지시 69, T-131. `hb_t`·`_fms_alive`를 `time.monotonic()`으로, 끊김·이어짐 로그 한 번씩. 같은 파일의 다른 `time.time()`은 그대로(라이다 스캔 시각 등은 T-131 남은 한계). 실기기 확인 필요
  - 조치(2026-12-17): 작업 지시 79, T-131 추가 수정. 나머지 경과 시간 56곳도 `time.monotonic()`으로. 단위 시험만 함, 실기기 확인 필요
- 발견(R09-16, 낮음, [안전]): `_blocked_backoff`가 거리를 오도메트리로만 재서 오도메트리가 멈추면 4초 × 0.05 m/s = 20 cm까지 물러남(`:1244-1315`). 전진 도킹 지도에서 `_creep` 후진에 뒤 라이다 검사 없음(`:1566-1593`, 지금 실기기 지도는 후진 도킹이라 v04·v05·proto 해당)
- 발견(R09-17, 낮음~중간): `auto_localize._run` 스레드가 지도 로드 예외만 잡아, 다른 예외로 죽으면 `LOCALIZING`에 남고 관제가 그 로봇을 계속 제외(`:206-253`). `_arm_forward`가 예외로 끝나면 `arm_state`가 돌아오지 않아 이후 경로를 `ARM_BUSY`로 거절(`mobile_controller.py:1805-1828`)
- 발견(R09-18, 낮음): `robot_remote` traceback 두 곳(host 없는 로봇, `--mount`에 꺼진 로봇)과 `--check`가 `MISSING`이어도 `OK`. `scripts/ceiling_locate.py`의 기본 장치가 `/dev/video0`(내장 웹캠, F5에서 빠짐). `scripts/relocalize.py`는 지도가 v001 고정. `serving_arm_driver`·`aruco_dock_detector`·`pinky_battery`의 `main`이 SIGTERM을 받지 않음. `pinky_driver` 모터 읽기 실패 경고가 30 Hz

- 발견(R09-23, 낮음, 확인 필요): `scripts/stop_all.sh`가 경량 시뮬 런치를 찾지 못함. 이번 리뷰의 두 실행(`20261209_91`, `20261209_92`)에서 `ROS_DOMAIN_ID` 74·73·0 모두 "끌 FryBot 런치 없음"이 나와 런치 프로세스에 직접 SIGINT를 보내 껐음. 원인은 확인하지 않음(런치 프로세스의 도메인 환경과 비교 기준이 어긋나는 것으로 추정)

조리 팔·AI·시뮬
- 발견(R09-19, 중간, [안전], 확인 필요): Master가 작업 중 꺼지면 이미 보낸 하위 목표를 취소하지 않음(`master_controller.py:739-749`). 구동부는 task_manager 생존 신호만 보므로 받은 구간을 끝까지 재생하고 시간표의 뒤 작업은 나가지 않아 한 팔만 움직일 수 있음
  - 조치(2026-12-14): 작업 지시 54, T-122(종료 신호로 꺼질 때만). Master 가 SIGINT·SIGTERM 을 직접 받아 새 작업을 거절하고 정지 사유 `SHUTDOWN` 으로 기존 루프가 하위 작업을 취소, 바깥 작업은 `SHUTDOWN` 으로 끝낸 뒤(최대 3 s) 꺼짐(4.5 s 강제 종료). PC 에서 전: traceback 0.24 s 종료·cook_arm_a 가 받은 자세 끝까지, 후: 0.11 s 에 팔 취소·0.36 s 종료. SIGKILL·전원 차단처럼 신호 없이 죽는 경우는 그대로(미수정, 구동부는 task_manager 생존 신호만 봄)
- 발견(R09-20, 중간, [안전], 확인 필요): 한 팔 경로(`_execute`, `:287-293`)에는 "팔 노드 사라짐" 검사가 없어 구동부가 죽으면 Master가 무기한 대기(양팔 경로에는 있음). 양팔 구간에서 한 팔이 거절되면 다른 팔 취소 결과를 기다리지 않고 실패를 돌려줌(`:546-548`). Master의 생존 신호 구독이 실행 콜백과 같은 그룹(구동부는 T-99로 분리)
- 발견(R09-21, 중간, 실기기 확인 필요): `guest_tracker`가 고정한 추적 번호를 놓치면 안내가 끝날 때까지 `visible=False`(다시 고정하는 길 없음, 로봇은 서는 쪽, `:168-188, 443-452`). `--view-port 0`이면 `/guides` 수신도 꺼짐
- 발견(R09-22, 낮음): `occupancy_cam`이 관제가 꺼져 있으면 매초 최대 3초 멈춤, 구역 파일 형식 오류에 traceback 종료, 사람 수가 1↔2로 흔들리면 값이 확정되지 않음. `cook_arm_driver._wait`가 각도 `None` 연속을 `ARM_TIMEOUT`으로 보고. `params_json`이 dict가 아니면 Master·`arm_controller`도 예외(R05-09 (b)와 같은 뿌리)
  - 조치(2026-12-11): 작업 지시 48 C, T-113(`params_json` 부분). Master·`arm_controller` 가 `job_params.load_or_empty` 로 읽어 객체가 아니어도 예외 없음. `occupancy_cam` 은 작업 지시 43으로 이미 지움, `cook_arm_driver._wait` 의 각도 None 은 그대로

### 이전 발견 재검토

| ID | 상태 | 근거(지금 위치) |
|---|---|---|
| R16-05(slots·`_rank`), R16-10, R16-11, R16-14, R16-26, R16-40, R16-44, R5-2, R5-12, 12-01 busy 경쟁, ai_server KeyError | 해결됨 | `_cook_return_slots`, `on_task_rejected`, `_admin_table`, upsert(T-94), `FmsWatch`(T-80), T-91, T-93, `ESTOP ALL`, `_adopt`, T-81, T-90 |
| R16-21 | 달라짐 | 남은 거리가 `dock_arrive_tol` 초과면 `DOCK_BLOCKED`(T-83). 허용 거리 안의 "스캔 없음 → 도착"은 남음 |
| R05-11 | 달라짐(보류 유지) | "도착 뒤 못 앉음"은 착석 확인(T-102)이 막음. 식사 중 8초 비움은 그대로 |
| R5-5 | 달라짐 | 기본 `ccbs`에서 `_yield_instead` 미실행, 1.4배·0.4 m 기준은 `_make_way`·`_long_way`에만 |
| R1-5, R16-29, R16-45, R16-47, R16-41 | 일부 해결 | `_on_exit`(컨텍스트가 살아 있을 때만 0 속도), 초기화 실패 `terminate` 두 번, 임시 폴더만 해결, docstring만 정정, `STALL`만 삭제 |
| R16-02, R16-04, R16-06, R16-16, R16-17, R16-18, R5-13, R05-08, R05-16, `_clear_dead_end` goal | 여전함 | `fleet_core.py:2381-2395, 3132-3171, 1909-1919, 1236-1243, 2408-2420, 3576-3579, 1768-1771, 1744`, `sipp.py:50`, `schedulers/__init__.py:136-141`, `offline_bench.py:929-933` |
| R05-07 | 조리 해결, 서빙 팔 여전함 | 서빙 팔은 재개 직후 바로 `arm_job`, 늦은 `E_STOP` 결과 처리 없음 |
| R16-12, R16-13, R7-1(:8100), R05-12, R05-13, R05-14, R16-46 | 여전함 | `central_control_node.py:360, 422-423, 498`, `restaurant.py:687-695, 783-789, 407-410, 483-491`, `web_service_node.py:301-310` |
| R05-17 [안전] | 여전함 | `admin.html:207-216` `pointerdown` 즉시 전송, 재개·비상 정지 등에 확인 없음 |
| R1-6, R16-20, R16-22 [안전], R16-23, R16-24, R16-25, R16-27, R16-28, R05-02, R2-3 | 여전함 | `mobile_controller.py:761, 1502-1508, 1488, 1393, 415-418, 236`, `auto_localize.py:415, 423`, `pinky_battery.py:24` |
| R05-09 (a)(b), R05-10, R05-05 B안, R0-7, R16-43(동시 목표), Master 수락 대기 제한, 쉬는 중 팔 끊김 IDLE, `/guides` 127.0.0.1 | 여전함 | `cook_arm_driver.py:642-694, 507-520, 765-782`, `serving_arm_driver.py:231`, `cell_motion.py:162-187`, `arm_controller.py:69-103`, `master_controller.py:277-278`, `guest_tracker.py:713` |
| 낮음 묶음(12-05) | 여전함 | `SET_GUIDE_TABLE` 무응답, 재요청 콜백 재귀, GUIDE·COOK `TASK_REJECTED` 알람, `esc()` 3곳(`admin.html:575, 683, 694`), `real.launch` `vacant_sec`, `DOCK_BLOCKED` `drive_error`, `_rotate` 시간 제한, 종료 중 `RCLError`, bringup 바퀴 치수, `baud` |
| Q1 | 달라짐 | 실기기 기본(`cell_plan` = motion)은 IK·웍질·간섭 계산을 실행하지 않음(import만). 실행처는 `cell_plan:=ik`·`cook_cell.launch.py`·도구·시험 |
| Q7 | 정정 | `relocalize.py`는 참조 있음(`COMMANDS.md:274`, `scan_match.py:4`). `gz_compare.sh`만 0건 |
| Q2~Q6, Q9, D-03, D-04, D-16, D-19, D-20 | 여전함(결정 대기·유지 결정 그대로) | `mobile_controller` 선언 파라미터 63개 중 로봇 런치가 넘기는 것 14개, `FleetCore` 생성자 인자 11개는 어디서도 넘기지 않음. `/fms/state`의 `cooking.jobs[].state`(D-03)는 backend·frontend도 읽지 않음 |

### 1·2·3차 연동테스트 미실시·미확인·일부 수행 항목 (2026-12-09 추가)

출처: Confluence [1차 전체 연동테스트](https://oneteam1.atlassian.net/wiki/spaces/1/pages/27918499)(판 9, 조회만), [2차 시험 구성](2026-11-27_INTEGRATION_TEST_V02_PLAN.md) 4장·8.1절·11장, [3차 시험 구성](2026-12-05_INTEGRATION_TEST_3_PLAN.md) 4장과 [3차 보고 초안](2026-12-05_INTEGRATION_TEST_3_REPORT_DRAFT.md). "4차"는 [4차 시험 구성](2026-12-09_INTEGRATION_TEST_4_PLAN.md)의 항목 번호입니다. 번호는 각 차수 보고서 기준이라 차수마다 뜻이 다릅니다.

| 차수 | 항목 | 상태 | 그 뒤 | 4차 |
|---|---|---|---|---|
| 1차 | (미실시 없음, 10건 중 통과 8·실패 2) | 실패 T-07·T-08은 B-04·B-05로 2차에서 해결 | — | — |
| 1차 | B-06 두 로봇 근접(T-09 최종 실행 최소 중심 거리 14.5 cm, 기준 15.5 cm 미만) | 수정본 실기기 미확인 | 2차·3차 모두 2대 주행을 못 함 | D-01 |
| 1차 | B-02 무진행 감시(`NO_PROGRESS`) | 실기기에서 감시 발동 미확인 | 이후 시험 항목 없음 | **없음** |
| 2차 | T-09 2대 회피 6단계 | 미실시 | 3차 T-04도 미실시 | D-01 |
| 2차 | T-10 비상 정지(ESTOP) | 미실시 | 3차 T-05도 미실시 | E-01 |
| 2차 | T-15 조리 팔 관제 연동 | 미실시 | 3차 T-08 일부(4건 중 2건 완료, 끊김 판정 10초 임시 설정) | S-04 |
| 2차 | T-16 I/F v0.3 실행 확인(이름·타입·주기) | 미실시 | 3차 I-01·I-02도 미실시 | I-01·I-02 |
| 2차 | T-05 서빙 4건 중 2건 | 배터리 하한으로 미실시 | 3차 T-01에서 2건 전달 | S-05 |
| 2차 | A-06 서빙 팔 작업 중 ESTOP | 미실시 | 3차 E-02도 미실시 | E-02 |
| 2차 | A-05 접기 실패(팔 구동부 끈 채 이동 명령) | 실시 기록 없음(확인 필요) | 3차 1회차에 운영 실수로 `ARM_OFFLINE` 보류가 나온 적은 있음 | R-01이 같은 상황 |
| 2차 | A-07 서보 발열 기록 | 실시 기록 없음(확인 필요) | — | **없음** |
| 2차 | B-05 홈 밖에서 기동한 자동 위치 추정 | 미확인 | 3차 T-03 미실시 | **없음** |
| 2차 | I-05 손님 안내 추적(`guest_track`) 실기기 | 미실시 | 3차·4차 모두 손님 추적을 끄고 실행 | **없음** |
| 2차 | C-02 튀김 팀 모션 | 기록 없음(Jira OT-51, 확인 필요) | 튀김·양념치킨은 실물 자세가 없어 `NO_POSE` | **없음** |
| 3차 | T-03 기동 때 자동 위치 추정(새 지도 v07) | 미실시(초기 자세를 주고 기동) | — | **없음**(이번에도 `poses` 지정) |
| 3차 | T-04 2대 회피 6단계 | 미실시(2차부터 두 번째) | — | D-01 |
| 3차 | T-05 비상 정지 | 미실시(2차부터 두 번째) | — | E-01 |
| 3차 | T-16 전체 비상 정지·재개 | 미실시(PC·시뮬만) | — | E-03·E-04 |
| 3차 | T-14 관제를 끊는 팔 정지 시험 | 일부(`FMS_LOST` 경로는 봤으나 일부러 끊는 시험 미실시) | — | E-05 |
| 3차 | T-13 두 팀 동시 흐름 완주 | 일부(2팀은 조리에서 중단) | — | S-06 |
| 3차 | T-08·T-10 조리·매장 한 바퀴(끊김 판정 3초) | 일부(완주는 10초 임시 설정) | T-99 수정본 미배포 | S-04, P-02 |
| 3차 | T-02 세 대 홈 복귀, 도킹 정지 오차 | 일부(pinky1만, 오차 미측정) | — | D-04·D-02 |
| 3차 | D-03 도킹 실패 재시도(T-95) | 미실시 | — | D-03 |
| 3차 | N-02~N-05 두 공유기 동일 조건 대조 | 하지 않음 | B-12 조치 종결(12-06)로 닫음 | 범위 밖 |
| 3차 | B-13(T-100·T-101), B-14(T-99) 수정본 | 실기기 확인 대기 | — | R-01·R-02, S-04 |

- 4차 계획에 **들어 있지 않은** 미실시: 자동 위치 추정(v07·홈 밖 기동), 손님 추적을 켠 안내, 무진행 감시의 실기기 발동, 서보 발열 기록, 튀김·양념치킨, 팀 DB·손님 화면 연동(위 R09-01, 4차 9장 5번)
- 4차를 2시간 판(A~H)으로 하면 E-04·R-03·D-02·D-03·E-05가 다시 미실시로 남음(E-05는 3차 T-14, D-03은 T-95의 첫 실기기 확인)
- 이번 리뷰와 겹치는 것: D-01은 `ccbs` 첫 실기기 사용(R09-05·R09-06), E-04·E-05는 R09-07·R09-19·R09-20, D-02·D-03은 R05-02·R16-22, E-01·E-03은 관리자 버튼 R05-17

### 정리 (작업 지시 38)

- 조치(2026-12-09): 참조 0건 코드 삭제(`admin.html` `camOnly`, `auto_localize` `self.offset`, `team_motion.max_joint_speed`, `TimelineRun.duration`, Master의 같은 두 분기, 같은 모듈 import 두 줄), 지금 코드와 다른 주석·docstring 정정, 12-09 미커밋 변경의 수정 표기 보충. 실제 처리 목록과 확인 결과는 위 보고서
- 조치(2026-12-09): 문서 정정 — README·COMMANDS 런치 인자 표의 `planner` 기본값(`sipp` → `ccbs`), README의 `serve_arrive`·주문 재전송 확인 문장
- 조치(2026-12-09, 사용자 승인 "주석 추가 정리만", 작업 지시 39): "[수정 날짜] … 삭제" 자리 표시 주석 50 → 5곳(남긴 5곳은 지금 코드의 이유), "주석 정정" 표기 64 → 0, I/F v0.3 왕복 이력 58 → 0, v0.2 표기 51 → 13(지금도 쓰는 HTTP 경로 `/api/visits`·`/api/orders`·`/api/admin/operations`). Q8 종결. 작업 지시 38이 단 주석 배치 표기도 함께 정리(코드 변경 이유 5곳은 남김). 주석·docstring만 바꿈: 73개 파일 −368줄, Python 50개 docstring 제외 AST 동일, 그 밖 23개는 주석 줄만(yaml 파싱 동일, `node --check` 통과), pytest 466 passed, ruff 5건 그대로, colcon build 성공. "지운 자리에 이유 주석" 규칙의 예외(2026-11-27과 같은 방식). 보고서 `archive/sim_runs_2026-12-09/20261209_wo39_REPORT.md`
- 하지 않음(결정 대기): Q1~Q7·Q9, 실기기에서만 확인되는 `pinky_driver` 코드, 팀 PR 원본 `frybot_voice`

### 확인

- `python3 -m pytest src/frybot` 466 passed(정리 전 기준선), ruff `F,B023,B007,E731`은 유지 결정한 `planners/__init__.py` 5건뿐, `frontend` `npm test` 58 passed
- 경량 시뮬 `proto`에서 접수 → 안내 → 착석 확인 → 주문 → 조리 → 서빙 완료와 주문 API 9가지 호출 확인(위 실행 폴더)
- 확인하지 못한 것: FastAPI·MySQL을 띄운 종단 경로, React 화면의 실제 서버 모드, 실기기 전부

## 2026-12-10 팀 최종본 합침 점검과 배터리 (작업 지시 40)

사용자 결정: 팀 최종본(`~/roscamp-repo-1` Pjt_1_20261210 76986eb, PR #23 병합, fetch 하지 않음)을 기준으로 두고 우리 수정을 그 위에 쌓는다. 점검만 했고 코드는 바꾸지 않았습니다. 보고서 `archive/sim_runs_2026-12-10/20261210_wo40_REPORT.md`.

### 합침 상태

- 발견(2026-12-10): 작업 공간 `src/frybot`(HEAD 965629e + 커밋 안 된 팀 12-10 변경 7134fb4·23136b3·4222154)은 "팀 76986eb + 우리만 바꾼 75개 파일"을 쌓은 조립본과 같음(다른 것은 작업 공간에만 있는 `test_dock_route_guard.py`의 `c.md_on = False` 한 줄, 팀 마커 도킹 때문에 필요). 교체하지 않음
- 발견(2026-12-10): 3방향 비교(공통 조상 = 팀 2a7ce1a의 frybot/ = 우리 f67ae24): 같음 240, 둘 다 같게 바꿈 30(frybot_voice), 우리만 75(작업 지시 38 삭제, 38·39 주석, RL 플래너 `rl/`, README), 팀만 7(7134fb4 도구 동작), 둘 다 12(충돌 덩어리 있는 7개 중 6개는 팀이 가져간 우리 12-09 코드의 정리 전 사본이라 우리 판, `master_controller.py`는 작업 공간에서 합친 판. 코드가 엇갈리는 곳 없음)
- 발견(2026-12-10): 우리 수정 생존: T-58~T-103·작업 지시 20~39 표기 66종 636건이 HEAD·조립본·작업 공간에서 같음. HEAD 시험 파일 모두 있음. `master_controller.py`에서 사라진 듯 보인 줄은 팀 12-10 분기 안으로 옮겨진 것
- 발견(2026-12-10, 기획 확인): `src/frybot` 밖(api·backend·design·frontend·hardware·tools·.github·루트 sql/py/보고서)은 팀 76986eb과 같음. docs는 팀 파일 모두 같고 우리 문서 67개가 더 있음. 다른 것은 `FRYBOT_COMMANDS.md`(우리 쪽 ccbs 갱신 5곳, 팀에 쌓을 것)와 작업 공간 전용 `README.md`·`.gitignore`
- 확인: 조립본 pytest 478 passed, ruff `F,B023,B007,E731` 6건(유지 5 + 팀 `test_tool_motion.py:7` F401 `time`), `fleet_bench rush --check` 판정이 12-09와 같음(cooperative_astar 5 실패 그대로). 작업 공간 `colcon build --packages-up-to frybot_bringup frybot_arm` 8개 성공, 경량 시뮬 v07 demo(`archive/sim_runs_2026-12-10/20261210_03_wo40_v07_demo`) 임무 10 완료·중단 0·계획 실패 0·도킹 이상 0
- 조치(2026-12-10): 작업 지시 42, 팀 297a7c0·0cad71a(76986eb 다음 두 커밋, 볶음밥 = 젯코봇 도구 동작 `COOK_FRIED_RICE` 하나) 반영. 팀 diff 를 `patch -p1`로 합침(fleet_core.py 상수 `COOK_FRIED_RICE_STEPS = False`·`_cook_plan` 새 분기, test/conftest.py autouse fixture, 새 test_cook_fried_rice_tool.py, README cooking 행). 팀 주석 원문 그대로. 네 파일 모두 팀 0cad71a 판과 다른 줄이 반영 전 76986eb 판과 다르던 줄(우리 수정)과 같음(겹침 없음)
  - 확인: pytest 482 passed(478 + 새 4), ruff `F,B023,B007,E731` 6건 그대로, `colcon build --packages-select frybot_control` 성공. PC 통합(도메인 79, 관제 + Master `cook_cell` + 가짜 조리 팔 2대, `archive/sim_runs_2026-12-10/20261210_06_wo42_cook_fried_rice_fake`): COOK FRIED_RICE 가 셀 작업 `COOK_FRIED_RICE` 하나로 나가 Master 가 자세 50개(오른팔 44·웍 팔 6, 계획 87.0 s)를 하나씩 보내고 50.4 s 에 `COOK_READY`·팔·웍 반납. 도중 `CANCEL_TASK` → 진행 중인 팔 하위 작업 취소, 임무 CANCELED, 팔·웍·칸 반납. 도중 `ESTOP ALL` → 팔 취소, `SUSPENDED(E_STOP)`·`hold COOK_FRIED_RICE`, `RESUME ALL` 뒤에도 보류 유지(T-97), `CANCEL_TASK` 로 정리. 실물 팔·도메인 73 은 건드리지 않음, 실기기 확인 필요
  - 발견(낮음, 팀 신규, 미수정): conftest 의 autouse fixture 가 frybot_control 시험 전체를 예전 5단계로 돌려, 운영 기본값(도구 동작)의 전체 정지·재시도·취소 규칙(T-97 등)은 새 시험 4개 밖에서는 시험되지 않음. `RETRY_TASK` 가 셀 작업을 처음 자세부터 다시 보내는지는 이번에 확인하지 않음(확인 필요). `test_default_is_tool_motion` 은 소스 문자열을 정규식으로 읽음. 관제 계획 시간 100 s 와 Master 계획 87.0 s 가 다름(시간 제한 300 s 에만 쓰여 동작 영향 없음)
- 조치(2026-12-10): 작업 지시 43(사용자 지시: 자리 점유는 `tools/occupancy_lab` 사용, 기존 cam 삭제). `frybot_ai` `occupancy_cam`(코드·시험 16개·구역 초안·시험 사진·entry point·`ament_index_python` 의존)을 지우고 송신기 `occupancy_lab_sender`(표준 라이브러리, 1초마다 `GET :5174/api/monitor?nonce=` → 테이블별 `TABLE_OCCUPANCY`, 판정 없는 의자가 있는 테이블·2초 넘게 오래된 응답·nonce 불일치·5174 무응답이면 보내지 않음)와 단위 시험 6개를 더함. `real.launch.py`(`store:=true`)·`sim.launch.py`의 `occupancy_camera:=true`가 송신기를 띄우고(occupancy_lab 자체는 안 띄움, 안내 로그), 인자 `occupancy_device`·`occupancy_show`·`occupancy_show_geometry`를 지우고 `occupancy_lab_url` 추가. README·COMMANDS 갱신
  - 확인: pytest 472 passed(482 − occupancy_cam 16 + 새 6), ruff 6건 그대로, `colcon build --packages-select frybot_ai frybot_bringup` 성공, 런치 5조합 노드 목록(송신기는 sim·real store:=true 일 때만, real store:=false 는 안내 로그만). 가짜 `/api/monitor` + 경량 시뮬 v07(도메인 79, `archive/sim_runs_2026-12-10/20261210_07_wo43_occupancy_lab_sender`)에서 관제 테이블 점유가 가짜 값대로 바뀌고(사람 있음 → `TABLE_OCCUPIED_UNASSIGNED`), `PENDING_*`·`UNCALIBRATED` 의자의 테이블·오래된 응답·5174 무응답은 '모름', 15 s 뒤 `OCCUPANCY_LOST`. 실제 `run_lab.sh 2`를 잠깐 띄워 응답 형식이 README 와 같음을 확인(C920 `/dev/video2` 640x480, 좌석 영역 없음 `seats: []`, 확인 뒤 닫음). 좌석 영역·빈 기준 설정과 실물 판정은 실기기 확인 필요
  - 발견(낮음, 팀 판, 미수정): `tools/occupancy_lab/run_lab.sh` 에 실행 권한이 없어 README 의 `./run_lab.sh 2` 가 Permission denied(`bash run_lab.sh 2` 로 실행). README 의 "팀의 `occupancy_cam` 과 동시에 열 수 없음" 문장은 이제 지운 프로그램을 가리킴

### API 연결 (작업 지시 44, R09-01)

- 조치(2026-12-10): 작업 지시 44(사용자 승인 "backend 수정해서 frontend 로 로봇 움직이기"). `backend/api/main.py`(팀 코드)에서 `FRYBOT_ROS_WEB_URL`이 있을 때만: `POST /api/visits`가 관제 `POST /api/visits`(CheckIn)를 먼저 불러 관제가 정한 테이블로 웹 방문을 만들고, 관제 방문 번호·세션을 그 접수 요청 기록(`web_request.operation_result`)에 남김. 주문은 이 연결을 써서 `FRYBOT_ROS_VISIT_BINDINGS` 없이 관제로 감(환경 변수는 남김). `POST /api/visits/{id}/end`는 관제 `/api/end_use`(source TABLET)로 전달. 방문 상태·테이블 목록·관리자 현황·주문·종료 때 관제 `/api/state`로 웹 방문(ASSIGNED → IN_USE → END_OF_USE)·테이블 상태·안내 단계(TO_ENTRANCE·GUIDING·ARRIVED·EXCEPTION)를 맞추고, 관리자 현황 `ros_connected`를 채움. 관제 거절은 409 에 `message`(관제 문구)를 실어 돌려줌. 관제 코드는 바꾸지 않음
  - 확인: 이 PC 에 MySQL 8.0 을 sudo 없이 사용자 폴더(`~/opt/mysql80`, 127.0.0.1:3306)로 띄우고 팀 `db/init` 01·02·03 적용, 로컬 테이블을 관제 v07(6개, 좌석 2·2·4·4·2·2)에 맞춤(`archive/sim_runs_2026-12-10/wo44_checks/local_tables_v07.sql`). 경량 시뮬 v07(도메인 79, `archive/sim_runs_2026-12-10/20261210_08_wo44_frontend_flow`)에서 헤드리스 Chrome 으로 frontend 화면을 직접 눌러: 키오스크 2명 → 1번 테이블 배정·GUIDE → 안내 ARRIVED → 대역 자리 점유로 착석 확인 → 테이블 화면 볶음밥 주문 → COOK → SERVE → 주문 완료 → 이용 종료 → COLLECT → 테이블 AVAILABLE(events.csv 각 단계, 화면 캡처 9장). 맞는 테이블 없음 → 409 "지금은 맞는 빈 테이블이 없습니다.", 같은 요청 키 재전송은 관제 접수 없이 같은 결과, 착석 확인 전 주문 409, 세션이 다른 연결은 안내 EXCEPTION, 관제 관리자 END_USE → 웹 방문 END_OF_USE, `FRYBOT_ROS_WEB_URL` 없이는 예전처럼 DB 배정(관제 접수 없음). frontend `npm test` 58 passed(frontend 는 바꾸지 않음)
  - 발견(낮음, 미수정): 팀 시드(`02_seed.sql`)는 테이블 3개(T1~T3, 좌석 2·4·4)라 관제 v07 의 4~6번을 배정받으면 웹 DB 에 행이 없어 503(4차 전에 팀 DB 에 4~6번 추가 필요, 좌석 수도 다름). 관제 접수 성공 뒤 웹 DB 저장이 실패하면 관제 방문만 남음(재전송하면 관제에 두 번째 접수). 관제 재시작(세션 변경)이면 진행 중 웹 방문은 EXCEPTION 으로 남고 다시 맞추지 않음(R09-02 그대로). 안내 실패(GUIDE_FAILED)한 웹 방문은 ASSIGNED 로 남음. 안내 로봇 번호·도착 예상 시간은 채우지 않음. 화면은 관제 거절 문구(`message`)를 보여 주지 않고 코드별 고정 문구만 보여 줌. 직원 호출·관리자 조작(시뮬 모드 밖 503)은 그대로
  - 팀 PR 범위: 우리만 바꾼 파일에 `backend/api/main.py`가 더해짐(backend README 의 ROS 연동 문단 포함)

### 작업 지시 45 (B-15 조리 팔 미연결 표시, B-16 착석 전 주문 안내)

- 발견(B-15, 중간): 조리 팔 구동부 보고(`/fleet/arm_status`)를 한 번도 받지 못해도 관리자 화면이 조리 팔을 "대기"로 보여 줌(`_cook_arm_device` 가 관제 작업으로 추정)
  - 조치(2026-12-11): 작업 지시 45, T-104. 보고 없음은 OFFLINE "연결 안 됨"(조리를 받으면 ERR_001 알람), 관리자 화면 머리줄 "연결 안 됨 N". 단위 4건, 관제만(팔 없음)·경량 시뮬 화면 확인. 실기기 확인 필요
  - 발견(낮음, 미수정, 기획 결정 대기): 서빙 팔도 같은 구조. `mobile_controller._publish_arm` 이 팔 구동부 유무와 무관하게 로봇 id 로 IDLE 을 보고해 `serving_arm:=real` 인데 구동부가 없어도 "대기"로 보임. 보고 자체가 없으면 `_serving_arm` 이 추정값(`reported=False`, 상세에 "(보고 없음)")
    - 조치(2026-12-11): 작업 지시 47 D, T-110. 팔 구동부(실물·대역)가 `/<robot>/serving_arm/status` 를 2 Hz 로 내고 `mobile_controller` 가 그 값을 넘김(받은 적 없음 "연결 안 됨", 3초 끊김 "연결 두절"), 관제는 그 로봇에 SERVE·COLLECT 를 주지 않고 알람 `ARM_OFFLINE`. v07 시뮬·가짜 구동부 PC 통합 확인, 로봇 3대·jetcobot1 재배포 필요, 실기기 확인 필요
- 발견(B-16, 중간): frontend 테이블 화면이 착석 확인 전에도 주문 확인을 켜고, backend 자체 409 `VISIT_NOT_ALLOWED` 에 이유가 없어 "직원을 불러 주세요"만 보임
  - 조치(2026-12-11): 작업 지시 45, T-105. backend `order_refusal` 이유 문구, frontend `ApiError.serverMessage`·방문 IN_USE 일 때만 주문 확인·착석 전 안내 문구. frontend 62 passed(새 4), 경량 시뮬 v07 + MySQL + backend + frontend 헤드리스 Chrome 확인. 실기기 확인 필요

### 작업 지시 46 (테이블 화면 메뉴 사진)

- 발견(낮음): backend `GET /api/menu` 가 `image_url` 을 싣지 않아 테이블 화면 메뉴 카드가 "메뉴 사진" 자리 표시만 보임(사진 파일·화면 코드는 있음)
  - 조치(2026-12-11): 작업 지시 46, T-106. `web_menu` 가 메뉴 이름으로 `image_url` 을 채움(`MENU_IMAGES`, 모르는 이름 None). 팀 DB 는 그대로. frontend 64 passed(새 2), 확인용 :8001·:5181 화면 캡처. 실기기(태블릿) 확인 필요

### 팀 12-10 추가 코드 (보고만, 미수정)

- 발견(R10-08, 중간, [안전], 켰을 때만): 23136b3 조리대 마커 도킹(`MARKER_DOCK=1`, 기본 꺼짐). `D1_IN` 허가만 보고 분기해 `D1_STOP`에는 허가·락 없이 들어감, `_marker_dock` 루프가 비상 정지·취소·선점만 보고 관제 끊김(`_fms_alive`)·위치 추정 끊김(`_loc_lost`)은 안 봄, 외부 `aruco_dock_counter.py`가 `/pinkyN/cmd_vel`에 직접 냄, `/dock/cmd`·`/dock/state`가 전역 이름이라 한 대만 가능, 새 실패 사유 `MARKER_DOCK_FAILED`·`MARKER_DOCK_TIMEOUT`이 관제 재시도 목록·`NavigateRoute.action` 주석에 없어 바로 보류. 규칙: 표기 `[프로토A+ 2026-12-10]`, 환경 변수 설정, 80자 초과. 꺼져 있으면 기존 동작과 같음(조립본 시험). 4차 실기기 시험에서는 켜지 않기를 권함
  - 조치(2026-12-16, 토픽 이름만): 작업 지시 64, T-127. `/<로봇>/dock/cmd`·`/<로봇>/dock/state`로 나눔. 남은 것: `D1_STOP` 허가·락, 관제·위치 추정 끊김, 실패 사유, 도킹 프로그램이 `/<로봇>/cmd_vel`에 직접 냄. 위 "기본 꺼짐"은 발견 당시 설정이고, 지금 `MARKER_DOCK` 기본값은 켜짐(2026-12-15 팀 PR #27)
  - 조치(2026-12-17): 작업 지시 69, T-131. `_marker_dock`·`_md_turn`이 관제 끊김·위치 추정 끊김에 서서 기다리고, 돌아오면 이어 감(벽에 붙는 중이면 `MARKER_DOCK_FAILED`). 남음: `D1_STOP` 허가·락, 실패 사유의 재시도(C-02), 제어기가 죽었을 때 도킹 프로그램 정지. 실기기 확인 필요
- 발견(R10-09, 낮음): 7134fb4 도구 동작. 자세 단위 재생 중에도 취소·정지 목록·FMS_LOST로 멈춤. 두 팔 간섭 검사 없음, Master가 `cook_cell`과 상관없이 `cell_motions` 작업을 받음(관제 COOK 보류·재시도 T-97과 맞는지 실기기 확인 필요). `ArmJob.action`의 "play trajectory … 실물도 keyframes 재생" 주석은 코드와 다름(실물은 `steps`만), 52~53행 "주석 / 정정" 줄 나뉨, `test_tool_motion.py`의 안 쓰는 `import time`
  - 조치(2026-12-11): 작업 지시 47 C, T-109. Master 가 셀 작업·한 팔 작업 모두 쓰는 팔을 표시하고 바쁜 팔의 바깥 작업은 거절(C-5, PC 통합에서 자세 단위 동작의 팔을 `steps` 에서 읽도록 함께 고침), 도구 동작 재시도는 두 팔이 대기 자세(3도 미만)일 때만(C-1), `ArmJob.action` 주석을 실제(`play: steps`)에 맞추고 `test_tool_motion.py` 의 `import time` 삭제(C-3), cook_cell 파라미터 삭제(C-10). 두 팔 간섭 검사는 여전히 없음. 실기기 확인 필요

### 배터리

값의 출처: `pinkylib` `battery_percentage()` = (전압 − 6.8) / (7.6 − 6.8) × 100 을 0~100으로 자름(11-18 로봇 사본 `archive/real_test_2026-11-18/robot_drivers/pinky1/pinkylib_battery.txt`). 0~100 단위가 맞아 R2-3은 해소(로봇에 지금 설치된 판이 같은지는 실기기 확인 필요). 0.1 V가 12.5 %p.

- 발견(R10-01, 중간): 전압 기반 %가 크게 흔들림. 11-28 bag에서 pinky2 5초 사이 0.191 V(23.8 %p). 낮음 판정 폭(25 → 30 %, 5 %p)보다 큼. 수정안: 이동 평균·중앙값(예: 30초), 기준은 실측 뒤
  - 조치(2026-12-11): 작업 지시 47 B, T-108. 판단값 = 최근 60초 보고값 상위 10 %, 낮음 해제·위험 기록 재무장은 30 % 이상 10초 유지(시뮬에서 판단값이 4 ↔ 31 % 를 오가 위험 기록이 반복되던 것을 찾아 더함). 단위·v07 시뮬 확인, 실기기 확인 필요
  - 조치(2026-12-14): 작업 지시 52, T-120. 2026-12-14 실기기에서 케이블을 만질 때 0 % 가 85~135 s, 5 s 튐 79 → 33 → 79 % 가 나와 판단값 창으로 거르지 못함. 판단값 앞에 원값 뜀 거르기(15 %p 넘게 바뀐 값은 90 s 보류, 받아들인 뒤 150 s 안에 원래 수준으로 돌아오면 되돌림). 오늘 battery.csv 재생에서 위험 알람 3건 → 0건. 진짜 0 % 지속은 150 s 뒤 낮음. 실기기 확인 필요
- 발견(R10-02, 중간, [안전]): I2C 읽기가 20번 실패하면 `get_voltage()`가 None → `pinky_battery` 타이머 콜백 TypeError로 노드가 죽고, `mobile_controller`는 마지막 값을 계속 보고(오래된 값 판정 없음). 수정안: None 건너뛰고 경고, `mobile_controller`에 오래된 값 판정(예: 30초). 로봇 코드라 재배포 필요
- 발견(R10-03, 낮음~중간): 첫 배터리 메시지 전에는 파라미터 기본 100 %를 보고(최대 약 5초, 노드가 안 뜨면 계속)
- 발견(R10-04, 중간): 충전 추정(`_charging_from_battery`)이 300초 창의 최저값보다 1 %p 오르면 충전으로 봄. R10-01 흔들림으로 잘못 걸릴 수 있고, 충전 중이면 20 %·5 % 알람이 꺼짐
  - 조치(2026-12-14): 작업 지시 52, T-120(사용자 결정: 충전 판단은 관제, 충전 중 임무 제외). 관제가 홈에 선 로봇의 원값이 15 %p 넘게 뛰거나 99 % 이상(5 %p 이상 오름)인 상태가 30 s 이어지면 충전, 15 %p 넘게 내려간 상태 30 s 또는 홈을 떠나면 해제. 꽂아도 오르지 않으면 충전 아님. 충전 중·끝난 뒤 60 s 판단값 고정, 관제 판단 충전 중 임무·이동 제외. 로봇 쪽 추정(T-39, 실측 지도 늘 False)은 그대로. 오늘 기록 재생에서 pinky3 꽂음 3번 모두 30 s 뒤 충전, 10 s 꽂음·pinky1 무상승은 충전 아님. 완료(pinky2 실기기 2026-12-14, 사용자 결정 2026-12-17). 고정 시간은 그 뒤 120 s 로 바꿈
- 발견(R10-05, 낮음): 관리자 상세 칸 사유가 "배터리 부족 (25% 미만)"만 보여 25~30 %에서 낮음이 유지되는 이유를 설명하지 못함(이동 거절 문구에는 있음). 목록 막대의 40 % 경계는 실측 지도 동작과 무관(`standby_min_battery`는 가상 매장만)
  - 조치(2026-12-11): 작업 지시 47 B, T-108. 상세 칸에 판단값(원값)과 "낮음 (30% 이상에서 해제)"
- 발견(R10-06, 낮음): 로봇별 보고 배터리 시계열이 실행 기록(events.csv·로그)에 남지 않음. 11-28 bag의 전압으로만 계산 가능. 수정안: 다음 시험 bag에 `/pinkyN/battery/percent`·`/fleet/robot_status`를 함께 기록하거나 수신 간격 기록 도구에 battery·charging 열 추가
  - 조치(2026-12-11): 작업 지시 47 B, T-108. 1초마다 `BATTERY_SAMPLE` → 실행 폴더 `battery.csv`(원값·판단값·충전·낮음), `analyze_run` 로봇별 요약
- 발견(R10-07, 낮음): 관리자 화면 대상 목록 뱃지와 머리줄 집계가 홈 복귀 중인 로봇을 "대기"로 표시(상세 칸은 "복귀 중")
  - 조치(2026-12-11): 작업 지시 47 B, T-108. 목록 뱃지·머리줄이 임무 없는 홈 복귀를 "복귀 중"으로 셈
- 확인(2026-12-10): 경량 시뮬 v07(`archive/sim_runs_2026-12-10/20261210_04_wo40_battery`, pinky1·2의 `mobile_controller`를 `battery_topic`으로 다시 띄우고 시험 발행기로 값 지정, 코드 변경 없음) 9개 항목 통과: 홈 밖 24 % → `RETURN_HOME low_battery=24.0%` 20.3초 뒤 H1, 24 %에서 `MOVE_TO_VERTEX` 거절·`GO_HOME` 수락, 27·29.9 % 유지·31 % 해제 뒤 이동 접수, 15 % 경고 `LOW_BATTERY`, 4 % 오류 `CRITICAL_BATTERY`·기록 1회, 4~6 % 오르내림에 재기록 없음·31 % 뒤 4 %에서 재기록, 값이 오르지 않으면 홈에서도 충전으로 보지 않음. 관리자 화면 캡처 3장 같은 폴더 `wo40/`. 확인하지 못한 것: 값 흔들림(R10-01·04), 노드 사망·첫 값 지연(R10-02·03), 임무 중 하한 아래 → 모두 실기기 확인 필요
- 참고: 시뮬 중 다른 세션의 실기기 런치(도메인 73, `runs/20261210_01_charge_detect_pinky1`)가 떠 있었고 그 사이 colcon 빌드를 한 번 함(symlink-install). 그쪽 영향은 그 세션에서 확인 필요

### 결정 대기 (사용자)

- R10-01~07 수정 시점(권장: 4차 시험 뒤. R10-02는 로봇 재배포가 필요해 고친다면 시험 전 배포 단계에)
- R10-08·09를 팀(작성자)에게 전달할지, 우리가 고쳐 팀 저장소 PR에 넣을지
- 팀 저장소 반영 PR 범위: 우리만 바꾼 75개 파일 + `test_dock_route_guard` 한 줄 + `FRYBOT_COMMANDS.md`

## 2026-12-14 실기기 시험 중 발견 (작업 지시 51 → 54)

- 발견(2026-12-14, 중간): 두 통로가 모두 막히면 NAV2_FAILED 우회를 끝없이 되풀이(`runs/20261214_03_real_pinky123` M0027, 151 s 동안 `ROUTE_RETRY try=1/2` 6번, 알람 없음). `on_route_progress` 가 노드마다 `fail_count` 를 0 으로 되돌리고, 우회는 실패 노드 하나만 피함
  - 조치(2026-12-14): 작업 지시 53, T-121. NAV2_FAILED 만 10 s 기다림 → 같은 길 → 우회(임무·목적지 단위 최대 2번, 노드를 지나도 지우지 않음) → 서서 관리자 오류 알람 `PATH_BLOCKED`(이력 1번)·20 s 마다 처음부터. 임무는 보류하지 않음. 다른 실패 이유·T-33 은 그대로. 기다리는 로봇은 공동 계획(`_plan_joint`)에서 빼(R09-05 의 이 경우만 막음, 오프라인·보류·양보 로봇은 그대로). 단위 10건·모의 재현(알람 77 s)·실제 관제 노드 + 가짜 로봇 화면 확인, 실기기 확인 필요
- 발견(2026-12-14, 중간, [안전]): 조리 팔 구동부가 SIGINT 뒤에도 자세를 계속 보냄(볶음밥 도중 `pkill -INT -f "ros2 launch frybot_arm cook_arm.launch.py"`, 약 5 s 뒤 SIGTERM 에서 멈추고 traceback, 10 s 넘게 안 꺼져 SIGKILL). 대화형 launch 는 SIGINT 를 자식에게 넘기지 않고(`send_sigint = not due_to_sigint or noninteractive`), SIGTERM 에서는 취소 요청 없는 목표에 `canceled()` 를 불러 `RCLError`. 서빙 팔 구동부·Master(R09-19)도 같은 증상
  - 조치(2026-12-14): 작업 지시 54, T-122. 세 노드가 SIGINT·SIGTERM 을 직접 받아 멈춤 표시·정지·새 목표 거절, 결과 `SHUTDOWN`(abort), 강제 종료(구동부 4 s, Master 4.5 s). 두 팔 launch 는 OnShutdown 으로 구동부에 SIGINT 를 넘김. 관제는 그대로(조리 임무 `SUSPENDED SHUTDOWN`·알림, `ARM_RECOVER` → `RETRY_TASK` 로 완료 확인). 단위 전 실패·후 통과, PC 실제 SIGINT 8가지 경우 0.1 s 안 정지·명령 0·1 s 안 종료. 실기기의 10 s 멈춤 원인은 PC 에서 재현되지 않음(확인 필요). jetcobot1·2·3 재배포, 실기기 확인 필요
