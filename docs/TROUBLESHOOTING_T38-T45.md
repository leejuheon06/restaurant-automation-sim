# FryBot 트러블슈팅 기록: T-38~T-45

[TROUBLESHOOTING.md](TROUBLESHOOTING.md)에서 2026-11-29에 나눈 파일입니다(2026-11-18~20). 내용은 나누기 전 그대로이고, 전체 표와 최근 항목은 TROUBLESHOOTING.md에 있습니다. 새 항목은 이 파일이 아니라 TROUBLESHOOTING.md 맨 아래에 추가합니다.

## T-38 실기기 기동이 로봇 대수에 따라 크게 느려짐

- **증상:** (2026-11-18 실기기 실험, `archive/real_test_2026-11-18/`) `real.launch.py`로 로봇을 여러 대 띄우면 Nav2가 active 되기까지 시간이 대수에 따라 급격히 늘어남.

  | 실행 | 로봇 | Nav2 active까지 | 비고 |
  |---|---|---|---|
  | 16:14 `r1_launch.log` | 1대(드라이버는 T-37로 죽은 상태) | 구성 완료 약 23초 | 활성화는 odom TF가 없어 대기 |
  | 16:37 `r1b_launch.log` | 2대 | 151초에 구성 완료, active 기록 없음 | pinky2는 AMCL 구성 실패(`Failed to change state for node: amcl`) |
  | 16:42 `r1c_launch.log` | 2대 | 145~146초 | 위치 추정은 26~27초에 active. `controller_server` 구성 한 단계가 약 120초(1대 때 약 8초) |
  | 16:51 `r1d_launch.log` | 3대(pinky1·2·3) | 도달 못 함 | 기동 15초 뒤 세 대 모두 로그가 끊기고 `SSH connection lost` 33~43회, pinky3은 `ssh: connect ... Connection timed out` |

  - 관제 PC의 rosbag이 로봇 토픽을 발견하는 데도 2대일 때 최대 140초, 3대일 때 177~366초가 걸림(`r1c_bag.log`, `r1d_bag.log`).
  - SSH 접속부터 로봇 런치 시작까지는 8~10초로, 전체에서 차지하는 비중이 낮음.
- **원인:** (추정, 실기기 확인 필요) DDS 탐색(discovery) 부하.
  - 로봇 한 대가 프로세스 15개를 띄우고, 모든 로봇과 관제 PC가 같은 도메인(73)에서 `ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET`으로 서로를 전부 탐색함. 로봇끼리는 통신할 일이 없는데도(관제 PC와만 통신) 대수의 제곱으로 탐색 트래픽이 늘어 Wi-Fi와 Pi 4가 포화되는 것으로 봄.
  - 실측 지도에는 도크가 없는데(`layout.docks()`가 빈 값) `docking_server`와 `aruco_dock_detector`가 떠서 프로세스 수를 늘림.
  - 가리지 못한 것: 드라이버가 살아 있는 로봇 1대의 기동 시간 자료가 없음(16:14 실행은 드라이버가 죽은 상태). Pi의 CPU 포화가 주원인일 가능성은 로봇에서 CPU·Wi-Fi 사용량을 재야 가릴 수 있음.
- **수정:**
  - `frybot_bringup/launch/real.launch.py`: 런치 인자 `discovery` 추가(기본 `peers`, 예전 동작은 `subnet`). `peers`면 관제 PC 노드에 `ROS_STATIC_PEERS=<로봇 주소들>`을 줌.
  - `frybot_bringup/robot_remote.py`: `--discovery peers|subnet`(기본 `peers`). `peers`면 로봇에 `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`와 `ROS_STATIC_PEERS=<관제 PC 주소>`를 넘김. 관제 PC 주소는 그 로봇으로 나가는 인터페이스에서 자동으로 찾고(`pc_address`), 못 찾으면 알리고 `subnet`으로 띄움. 등록부의 `ros_automatic_discovery_range`, `ros_static_peers`가 있으면 그 값이 우선.
  - `frybot_bringup/remote.py`: `remote_bringup`이 `discovery`를 넘기고, `static_peers`가 관제 PC용 값을 만듦.
  - `frybot_mobile/navigator.py`: 실측 지도(`measured`)에서는 `docking_server`와 `aruco_dock_detector`를 띄우지 않고 lifecycle 목록에서도 뺌(로봇당 프로세스 15 → 13). 가상 매장 도면(시뮬·Gazebo)은 그대로.
  - 코드 `frybot_bringup/frybot_bringup/robot_remote.py` (`setup_lines`: 로봇에 넘기는 환경 변수)

    수정 전:

    ```python
    def setup_lines(cfg):
        ...
        for key in ('RMW_IMPLEMENTATION', 'ROS_AUTOMATIC_DISCOVERY_RANGE',
                    'ROS_LOCALHOST_ONLY'):
            value = str(cfg.get(key.lower(), os.environ.get(key, '')))
            if value:
                lines.append(f'export {key}={shlex.quote(value)}')
        for key, value in (cfg.get('env') or {}).items():
            ...
    ```

    수정 후:

    ```python
    def setup_lines(cfg, peers=''):
        ...
        for key in ('RMW_IMPLEMENTATION', 'ROS_AUTOMATIC_DISCOVERY_RANGE',
                    'ROS_LOCALHOST_ONLY'):
            value = str(cfg.get(key.lower(), os.environ.get(key, '')))
            # 등록부에 값이 없으면 LOCALHOST
            if peers and key == 'ROS_AUTOMATIC_DISCOVERY_RANGE':
                value = str(cfg.get(key.lower(), 'LOCALHOST'))
            if value:
                lines.append(f'export {key}={shlex.quote(value)}')
        # 관제 PC 만 탐색 상대로 지정
        if peers:
            value = str(cfg.get('ros_static_peers', peers))
            lines.append(f'export ROS_STATIC_PEERS={shlex.quote(value)}')
        for key, value in (cfg.get('env') or {}).items():
            ...
    ```
  - 코드 `frybot_bringup/frybot_bringup/robot_remote.py` (관제 PC 주소를 찾아 넘김, `--discovery` 인자)

    수정 전:

    ```python
    def launch_script(rid, cfg, map_id='', extra=()):
        ...

    def up(rid, cfg, a):
        ssh = Ssh(rid, cfg)
        script = launch_script(rid, cfg, a.map_id, a.arg)
    ```

    수정 후:

    ```python
    def pc_address(host: str) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect((host, 9))       # UDP: 패킷은 나가지 않고 경로만 정함
            return sock.getsockname()[0]

    def launch_script(rid, cfg, map_id='', extra=(), peers=''):
        ...                               # peers 를 setup_lines 에 넘김

    def up(rid, cfg, a):
        ssh = Ssh(rid, cfg)
        peers = ''
        if a.discovery == 'peers':
            try:
                peers = pc_address(cfg['host'])
            except OSError as err:
                print(f'[{rid}] 관제 PC 주소를 찾지 못해 discovery=subnet 으로 '
                      f'띄웁니다: {err}', flush=True)
        script = launch_script(rid, cfg, a.map_id, a.arg, peers)

    # main(): 인자 추가
    ap.add_argument('--discovery', default='peers', choices=('peers', 'subnet'))
    ```
  - 코드 `frybot_bringup/frybot_bringup/remote.py`

    수정 전:

    ```python
    def remote_bringup(robot_ids, map_id='', robots_file='', poses=None):
        ...
            if poses and rid in poses:
                cmd += ['--arg', f'initial_pose:={poses[rid]}']
            acts.append(ExecuteProcess(cmd=cmd, ...))
    ```

    수정 후:

    ```python
    def static_peers(robot_ids: list, reg: dict) -> str:
        hosts = [str(reg[rid]['host']) for rid in robot_ids if rid in reg]
        old = os.environ.get('ROS_STATIC_PEERS', '')
        return ';'.join(([old] if old else []) + hosts)

    def remote_bringup(robot_ids, map_id='', robots_file='', poses=None,
                       discovery='peers'):
        ...
            if poses and rid in poses:
                cmd += ['--arg', f'initial_pose:={poses[rid]}']
            cmd += ['--discovery', discovery]
            acts.append(ExecuteProcess(cmd=cmd, ...))
    ```
  - 코드 `frybot_bringup/launch/real.launch.py`

    수정 전:

    ```python
    def setup(context):
        ...
        if reg:
            nodes += remote_bringup(robots, map_id, robots_file=g('robots_file'),
                                    poses=start_poses(g('poses'), map_id))
    ```

    수정 후:

    ```python
    def setup(context):
        ...
        discovery = g('discovery')
        if discovery not in ('peers', 'subnet'):
            raise ValueError(
                f'discovery:={discovery} 는 peers | subnet 중 하나여야 합니다.')
        ...
        if reg:
            nodes += remote_bringup(robots, map_id, robots_file=g('robots_file'),
                                    poses=start_poses(g('poses'), map_id),
                                    discovery=discovery)
            # 관제 PC 노드가 로봇을 직접 찾도록 로봇 주소를 탐색 상대로 지정
            if discovery == 'peers':
                nodes.insert(1, SetEnvironmentVariable(
                    'ROS_STATIC_PEERS', static_peers(robots, reg)))

    # generate_launch_description(): 인자 추가
    ('discovery', 'peers'),
    ```
  - 코드 `frybot_mobile/frybot_mobile/navigator.py`

    수정 전:

    ```python
    def navigator_nodes(rid, real, map_yaml='', measured=False, initial_pose=()):
        ...
        nodes = [
            Node(package='nav2_controller', executable='controller_server', ...),
            Node(package='nav2_planner', executable='planner_server', ...),
            Node(package='nav2_bt_navigator', executable='bt_navigator', ...),
            Node(package='opennav_docking', executable='opennav_docking',
                 name='docking_server', ...),
            Node(package='frybot_mobile', executable='aruco_dock_detector', ...),
            Node(package='nav2_lifecycle_manager', ...,
                 parameters=[{..., 'node_names': NAV_NODES}]),
        ]
    ```

    수정 후:

    ```python
    def navigator_nodes(rid, real, map_yaml='', measured=False, initial_pose=()):
        docking = not measured            # 실측 지도에는 도크가 없음
        ...
        nodes = [
            Node(package='nav2_controller', executable='controller_server', ...),
            Node(package='nav2_planner', executable='planner_server', ...),
            Node(package='nav2_bt_navigator', executable='bt_navigator', ...),
        ]
        dock_nodes = [
            Node(package='opennav_docking', executable='opennav_docking',
                 name='docking_server', ...),
            Node(package='frybot_mobile', executable='aruco_dock_detector', ...),
        ]
        nav_names = [n for n in NAV_NODES if docking or n != 'docking_server']
        nodes += (dock_nodes if docking else []) + [
            Node(package='nav2_lifecycle_manager', ...,
                 parameters=[{..., 'node_names': nav_names}]),
        ]
    ```
- **주의:**
  - LOCALHOST 탐색은 한 기기 안에서 서로 보이는 프로세스 수에 한계가 있음(T-13: 이 PC에서 52개 중 33개만 보였음). 로봇은 13개라 한계 안으로 보지만 실기기 확인 필요.
  - `remote:=false`로 로봇에서 직접 띄울 때는 탐색 설정이 넘어가지 않음(예전과 같은 `SUBNET`). 같은 효과를 내려면 로봇에서 두 변수를 직접 `export`함(`docs/REAL_ROBOT_GUIDE.md` 부록).
  - 문제가 생기면 `discovery:=subnet`으로 예전 동작으로 되돌릴 수 있음.
- **검증:** (2026-11-18, 실기기 없음)
  - 빌드: `colcon build --symlink-install --packages-select frybot_bringup frybot_mobile` 통과.
  - `ros2 run frybot_bringup robot_remote pinky3 --map-id test_map_v001 --dry-run`: `export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`, `export ROS_STATIC_PEERS=<관제 PC 주소>`가 나옴. `--discovery subnet`이면 `SUBNET`만 나오고 peer 없음.
  - `real.launch.py`의 `setup()`을 가짜 등록부(3대)로 호출해 액션 목록 확인: `peers`면 `ROS_STATIC_PEERS`(로봇 3대 주소)가 노드보다 앞에 들어가고 `robot_remote`에 `--discovery peers`가 붙음. `subnet`이면 환경 변수 없음. 잘못된 값은 `ValueError`.
  - `navigator_nodes`: 실측 지도는 노드 7개(lifecycle 대상 3개: controller·planner·bt_navigator), 시뮬은 예전과 같은 6개(도킹 포함, lifecycle 대상 4개).
  - **실기기 확인 필요:** 기동 시간이 실제로 줄어드는지 확인하지 못함. 기준은 pinky1·2·3 동시 기동에서 세 대 모두 Nav2 active까지 60초 이내, `SSH connection lost` 0회. 관제 PC에서 `ros2 topic list`에 세 로봇 토픽이 보이는지, 이동 명령이 전달되는지도 함께 확인.

- **실기기 확인(2026-11-18):** (`docs/REAL_TEST_2026-11-18.md` B절)
  - Nav2 active까지 한 대 23.5~46.5초, 세 대 동시 21.0~23.7초(수정 전 두 대 145~146초). SSH 끊김 0회
  - controller→planner 구성 구간은 약 120초에서 0.8~9.5초로 줄어듦
  - 그런데 세 대 peers에서 관제와 로봇이 연결되기까지 기동 뒤 141~181초가 걸림(한 대는 약 26초). 그동안 SSH 중계 출력이 최대 107~205초 끊김. 원인은 확인하지 못함(탐색 부하인지 CPU인지 가리지 못함, B4 측정 안 함)
  - peers에서 생존 신호와 비상 정지는 로봇에 닿음(주행 중 비상 정지 뒤 0 속도 명령까지 0.04~0.06초)
  - 관제 연결 지연의 원인 확인(B6): `rviz:=false`이면 관제 연결 48.9~67.5초(2회), RViz를 켜면 141.5~181.4초(3회). RViz가 주원인으로 보임. 표본이 적고 어떤 구독 때문인지는 확인 필요

## T-39 충전대가 없는 실측 지도에서 서 있는 로봇이 CHARGING 을 보고함

- **증상:** (2026-11-18 실기기 실험 B1·B2, `docs/REAL_TEST_2026-11-18.md` B-1)
  - 실측 지도(`test_map_v001`)에서 로봇이 30초 넘게 서 있으면 상태를 `CHARGING`(charging=true)으로 보고함
  - 관제는 `IDLE`이 아닌 로봇의 이동 명령을 "로봇이 이동 가능한 대기 상태인지 확인하세요"로 거절함
  - pinky1(B1, B2)과 pinky3(B2)에서 재현. 같은 실행에서 pinky1의 배터리는 71.1 → 68.7로 내려가는 중이었음
- **원인:** `mobile_controller._charging_from_battery`(UR-21)가 어디에 서 있든 30초 넘게 서 있는 동안의 잔량 상승(`charge_rise_pct` 1.0)으로 충전 여부를 판정함. 배터리 값의 흔들림만으로 기준을 넘음(흔들림의 크기는 재지 않음)
- **수정:** 충전대(지도의 `home_nodes`)에서 `charger_radius`(기본 0.10 m) 안에 서 있을 때만 판정함. 실측 지도는 충전대가 없어 충전 판정이 항상 꺼짐. 충전대가 있는 지도에서는 예전과 같음
  - 코드 `frybot_mobile/frybot_mobile/mobile_controller.py`

    수정 전:

    ```python
    # __init__
    self.charge_rise = p('charge_rise_pct', 1.0).value
    self.charge_window = p('charge_window_sec', 300.0).value
    ...
    self.home = g.nodes[g.home_of(self.rid)]

    def _charging_from_battery(self) -> bool:
        if self.nav_state != 'IDLE' or self.arm_state != 'IDLE':
            self.idle_since, self.batt_hist = None, []
            return False
        ...
    ```

    수정 후:

    ```python
    # __init__
    self.charge_rise = p('charge_rise_pct', 1.0).value
    self.charge_window = p('charge_window_sec', 300.0).value
    self.charger_radius = p('charger_radius', 0.10).value
    ...
    self.home = g.nodes[g.home_of(self.rid)]
    # 충전 판정에 쓰는 충전대 좌표(실측 지도는 없음)
    self.charger_xy = [g.nodes[n] for n in sorted(g.home_nodes)]

    def _charging_from_battery(self) -> bool:
        # 충전대 근처가 아니면 충전 중이 아님
        on_charger = any(math.hypot(self.x - cx, self.y - cy)
                         < self.charger_radius for cx, cy in self.charger_xy)
        if (self.nav_state != 'IDLE' or self.arm_state != 'IDLE'
                or not on_charger):
            self.idle_since, self.batt_hist = None, []
            return False
        ...
    ```
- **검증:** 실기기 확인(2026-11-18, `run_20261118_174735`)
  - 세 대(pinky1·2·3)를 실측 지도에서 띄우고 약 183초 서 있는 동안 세 대 모두 `charging=False`, 상태 `STANDBY`
  - 이어서 한 대씩 이동, 두 대 동시 이동, 주행 중 비상 정지·재개가 모두 받아들여지고 완료됨(`docs/REAL_TEST_2026-11-18.md` B5절)
  - 충전대가 있는 지도(가상 매장)의 실기기 충전 판정은 확인하지 못함

## T-40 세 대를 RViz 와 함께 띄우면 관제와 로봇의 연결이 2~3분 걸림

- **증상:** (2026-11-18 실기기 실험 B2·B5·B6, `docs/REAL_TEST_2026-11-18.md` B-6)
  - 세 대를 기본 명령(RViz 켬)으로 띄우면 런치 시작부터 관제가 로봇을 보기까지(`t_online`) 141.5~181.4초(세 번). `rviz:=false`면 48.9~67.5초(두 번)
  - 한 번(B6-4)은 로봇 쪽 Nav2 기동도 111.6~142.0초로 늦어지고 세 대 모두 SSH가 한 번씩 끊김
  - `fleet_rviz.launch.py`는 로봇 인자가 없어 pinky1·pinky2만 표시함
- **원인:** 공유기에 연결된 로봇과 전자기기가 너무 많았음(2026-12-15 사용자 확인, 별도 원인 측정은 없음). 아래는 당시 원인을 확인하지 못한 채 좁힌 기록(2026-11-19 실기기 실험 C1·C2, `docs/REAL_TEST_2026-11-19.md`)
  - 기동과 동시에 `fleet_rviz` 노드만 띄우면 `t_online` 57.4~59.9초, RViz만 띄우면 75.5~77.9초(각 1회). 둘을 함께 띄울 때만 100초를 넘음
  - 어느 구독(전역·지역 코스트맵, TF, 로봇 모델)이 무거운지, 탐색 메시지가 느는 것인지 데이터량이 느는 것인지는 가리지 못함
- **해결(2026-12-15 사용자 확인):** 공유기를 바꾼 뒤 같은 지연이 발생하지 않음. 공유기만 바꿔 비교한 측정은 없음
- **수정(2026-11-19, 공유기 교체 전):** 원인을 없앤 것이 아니라, 기동과 겹치지 않게 순서를 바꾸는 선택 인자를 넣음. **실기기 시험(C4)에서 기준에 못 미쳐 기본으로는 꺼 둠**(아래 검증)
  - `frybot_bringup/wait_online.py`(새 실행 파일 `wait_online`): `/fleet/robot_status`만 구독하고, 런치에 든 로봇이 모두 보고하거나 시간 제한이 지나면 끝남
  - `real.launch.py`: `wait_online`이 끝난 뒤에 `fleet_rviz`와 RViz를 시작함. 인자 `rviz_wait`(기본 `false` = 예전처럼 곧바로 띄움), `rviz_wait_sec`(기본 120). `rviz_wait:=true`일 때만 기다림
  - 실측 지도의 로봇은 위치가 잡혀야 상태를 보고함. 그래서 `poses:=`가 없는 로봇이 하나라도 있으면(RViz에서 초기 자세를 찍어야 함) 기다리지 않고 바로 띄움
  - `fleet_rviz.launch.py`: `robots` 인자 추가(`real.launch.py`와 같은 규칙, 비우면 등록부의 로봇 전부)
  - 코드 `frybot_bringup/launch/real.launch.py`

    수정 전:

    ```python
    def setup(context):
        ...
        if g('rviz') == 'true':
            config = fleet_rviz_config(robots)
            nodes += [Node(package='frybot_bringup', executable='fleet_rviz', ...),
                      Node(package='rviz2', executable='rviz2', ...)]
    ```

    수정 후:

    ```python
    def setup(context):
        ...
        poses = start_poses(g('poses'), map_id)
        ...
        if g('rviz') == 'true':
            config = fleet_rviz_config(robots)
            views = [Node(package='frybot_bringup', executable='fleet_rviz', ...),
                     Node(package='rviz2', executable='rviz2', ...)]
            no_pose = [rid for rid in robots if rid not in poses]
            if g('rviz_wait') != 'true':        # 기본: 예전처럼 곧바로
                nodes += views
            elif no_pose:                       # RViz 에서 초기 자세를 찍어야 함
                nodes += [LogInfo(msg=...)] + views
            else:                               # 모든 로봇이 보고한 뒤에 시작
                waiter = Node(package='frybot_bringup', executable='wait_online',
                              parameters=[{'robot_ids': robots, 'timeout_sec':
                                           float(g('rviz_wait_sec'))}])

                def start_views(event, context):
                    return None if context.is_shutdown else views

                nodes += [waiter, RegisterEventHandler(OnProcessExit(
                    target_action=waiter, on_exit=start_views))]

    # generate_launch_description(): 인자 추가
    ('rviz_wait', 'false'), ('rviz_wait_sec', '120'),
    ```
  - 코드 `frybot_bringup/frybot_bringup/wait_online.py` (새 파일, `setup.py`에 실행 파일 `wait_online` 등록)

    수정 전:

    (없음. 새로 추가한 코드)

    수정 후:

    ```python
    class WaitOnline(Node):
        def __init__(self) -> None:
            super().__init__('wait_online')
            robots = self.declare_parameter('robot_ids', ['pinky1']).value
            self.timeout = float(
                self.declare_parameter('timeout_sec', 120.0).value)
            self.waiting = set(robots)
            self.create_subscription(
                RobotStatus, '/fleet/robot_status', self._status, 50)

        def _status(self, status: RobotStatus) -> None:
            self.waiting.discard(status.robot_id)   # 보고한 로봇을 지움

    def wait(node: WaitOnline) -> bool:
        start = time.monotonic()
        while rclpy.ok() and node.waiting:
            if time.monotonic() - start > node.timeout:
                return False                        # 시간 제한: 그냥 진행
            rclpy.spin_once(node, timeout_sec=0.2)
        return not node.waiting
    ```
  - 코드 `frybot_bringup/launch/fleet_rviz.launch.py`

    수정 전:

    ```python
    def generate_launch_description():
        config = (Path(get_package_share_directory('frybot_bringup'))
                  / 'rviz' / 'fleet.rviz')          # pinky1·pinky2 용 고정 설정
        return LaunchDescription([
            Node(package='frybot_bringup', executable='fleet_rviz', ...),
            Node(package='rviz2', executable='rviz2',
                 arguments=['-d', str(config)]),
        ])
    ```

    수정 후:

    ```python
    def setup(context) -> list:
        arg = LaunchConfiguration('robots').perform(context)
        robots = pick_robots(arg, registered(''))
        config = fleet_rviz_config(robots)          # 고른 로봇에 맞춘 설정
        return [
            Node(package='frybot_bringup', executable='fleet_rviz',
                 parameters=[{'robot_ids': robots}], ...),
            Node(package='rviz2', executable='rviz2',
                 arguments=['-d', str(config)]),
        ]

    def generate_launch_description():
        return LaunchDescription([
            DeclareLaunchArgument('robots', default_value=''),
            OpaqueFunction(function=setup)])
    ```
- **주의:**
  - 손으로 같은 순서를 재현한 C1에서, RViz를 붙인 뒤 60초 동안 `ROBOT_OFFLINE`이 0건에서 5건으로 늘었음(pinky1 2, pinky2 3, 각 0.2~0.7초 뒤 복귀). 그 상태에서 이동과 비상 정지·재개는 통과함. 짧은 끊김이 주행 중에 미치는 영향은 실기기 확인 필요
  - 런치를 내릴 때 `fleet_rviz`가 SIGINT로 끝나지 않는 것을 C1에서 봄(손으로 띄운 경우). 고치지 않음
- **검증:** 오프라인 확인 통과, 실기기(C4, 2026-11-19, `rviz_wait:=true`가 기본이던 상태)는 **기준 미달**
  - 빌드: `colcon build --symlink-install --packages-select frybot_bringup` 통과
  - `wait_online`(격리한 도메인 75, 가짜 상태 보고): 두 대가 모두 보고하자 6.7초에 종료 코드 0, 보고가 없으면 시간 제한(3초)에 경고를 내고 종료 코드 0
  - 런치 이벤트: `wait_online`이 끝나면 다음 프로세스가 시작됨. 기다리는 중 Ctrl-C로 내리면 시작되지 않음(시험용 런치)
  - `real.launch.py`의 액션 목록: `rviz_wait:=true`는 `wait_online` + 이벤트 핸들러, 기본과 `poses`가 빠진 로봇이 있을 때는 `fleet_rviz` + `rviz2`, `rviz:=false`는 없음
  - 실기기 C4(세 대, `docs/REAL_TEST_2026-11-19.md` C4절): 관제 연결(`t_online`)은 55.2~73.3초로 줄었음(함께 띄울 때 141.5~181.4초). `ssh_lost` 0, Ctrl-C 뒤 남은 프로세스 없음
  - 그러나 RViz가 뜬 직후 세 대의 상태 보고가 끊김: 세 번 중 두 번 3.7~7.8초의 긴 끊김이 있었음. C4-2는 11건 중 3건(세 대 각 1건, 5.4·6.3·6.9초)이고 나머지 8건은 0.5초 이하, C4-2b는 9건 중 4건(3.7·4.0·7.8·7.6초)이고 나머지는 0.2~1.7초. 한 번(C4-1b)은 0.1초 1건. 손으로 띄운 C1은 1초 미만 5건. 실행마다 차이가 큼
  - C4-2b에서는 끊긴 동안 pinky1·pinky2가 자동 홈 이동으로 주행 중이었음(허가받은 구간을 0.08 m/s로 계속 감). 관제는 끊긴 로봇에 다음 허가를 내지 않아 pinky2가 B3에서 섰음
  - `wait_online`은 로봇의 첫 상태 보고에 끝나는데, 이 보고가 Nav2 active보다 먼저 올 수 있어 RViz가 Nav2 기동과 겹칠 수 있음(C4-1b에서 Nav2 active 46.1~65.9초, RViz 41.8초)
  - 판단(2026-11-19): 연결은 빨라지지만 끊김이 로봇이 움직이는 때로 옮겨 가므로 기본값을 `false`로 되돌림. 다음은 어느 구독이 끊김을 만드는지 가리는 것(기획안 `docs/BRINGUP_RVIZ_PLAN_2026-11-19.md` 4.7절 C5)
  - 실기기 C5(2026-11-19, `run_20261119_123207`, 세 대가 서 있는 상태에서 구독을 하나씩 붙임, `docs/REAL_TEST_2026-11-19.md` C5절): 한 가지로 좁혀지지 않음
    - 붙인 뒤 30초의 끊김(건수 / 최장): TF 2 / 1.4초, 전역 코스트맵 2 / 1.8초, 지역 코스트맵 4 / 4.1초(다시 2 / 0.3초), `fleet_rviz` 0(다시 1 / 0.9초), RViz 코스트맵 끔 1 / 0.5초, RViz 전체 1 / 2.5초, `fleet_rviz` + RViz 6 / 4.4초(다시 1 / 1.6초, 무효 회차에서도 5.0초). 붙이기 전 60초는 0건
    - 2초 넘는 끊김이 반복된 것은 `fleet_rviz` + RViz뿐(3회 중 2회). 표본은 항목당 1~2회
    - 끊김은 대부분 붙인 뒤 3.5~7초에 시작. 그때 pinky3의 CPU 유휴가 1.4%(sy 55.6%, 무선 드라이버 `kworker brcmf_wq` 27.8%)였고 송신이 약 10초 동안 1.3 MB/s(평소 약 0.2)로 올랐음. 붙이기 전 유휴는 28~45%
    - 추정: 특정 구독이 아니라, 여유가 적은 로봇(Pi 4)이 여러 구독이 한꺼번에 붙는 순간의 탐색과 첫 메시지에 CPU·무선이 포화됨. 확인되지 않음
  - 추가 수정(2026-11-19, 사용자 결정): `rviz/fleet.rviz`의 전역 코스트맵 표시를 기본으로 끔(표시 항목은 남아 있어 Displays 창에서 켤 수 있음). 세 대용으로 생성한 설정에서 전역 코스트맵 표시 3개가 꺼져 있고 지도·지역 코스트맵·풋프린트·모델은 켜져 있는 것을 확인. 끊김과 연결 시간에 주는 효과는 실기기 확인 필요(C5에서 "RViz 코스트맵 끔"은 1건 / 0.5초였으나 표본 1회이고 지역 코스트맵까지 끈 조건)
  - 실기기 C6-C(2026-11-19, `run_20261119_131751`, 전역 코스트맵 표시 켬/끔을 같은 실행에서 번갈아 각 3회 붙임, `docs/REAL_TEST_2026-11-19.md` C6절): **뚜렷한 차이 없음**
    - 로봇별 값 9개씩의 합계·평균: 끊김 켬 20건 / 끔 17건, 2초 넘는 끊김 8건 / 7건, 최장 끊김의 중앙값 3.1초 / 3.0초(최댓값 6.3초 / 4.3초), 붙인 직후 CPU 유휴 평균 12.2% / 14.1%, 송신 최고 평균 1.30 / 1.44 MB/s, 정상 상태 유휴 41.8% / 42.0%
    - 2초 넘는 끊김이 나온 회차: 켬 3회 중 3회, 끔 3회 중 2회
    - 기동 시간(함께 띄울 때의 `t_online`) 비교는 배터리 때문에 하지 못함
    - 조치(2026-11-19, 사용자 결정): 효과가 보이지 않아 전역 코스트맵 표시를 다시 기본 켜짐으로 되돌림(`rviz/fleet.rviz`). 세 대용 생성 설정에서 3개가 켜져 있는 것을 확인
  - 실기기 C6-A(`run_20261119_125915`): 서 있는 로봇의 CPU는 `mobile_controller` 56~80%(코어 1개 기준), `sllidar` 21~36%, `pinky_driver` 20~29%, `joint_state_publisher` 13~21%, Nav2 노드는 각 약 7%. 유휴 21~46%. pinky1·pinky2는 70~74.5°C이고 pinky1에는 온도 제한 이력(`throttled=0x80000`)이 있음
  - 실기기 C6-B(`run_20261119_130630`, RViz 켬): pinky2·pinky3 단독 이동과 비상 정지, 세 대 동시 이동(최소 간격 0.508 m), 동시 이동 중 한 대만 비상 정지, 동선이 겹치는 두 대 이동(교착 없음, 최소 간격 0.186 m)이 통과. 비상 정지 뒤 `cmd_vel` 0까지 0.09~0.19초, 오도메트리 정지까지 0.34~0.41초. 이동 중 끊김은 최장 0.6초. 기동은 온라인 82.9초, pinky1 `ssh_lost` 1
  - 확인하지 못한 것: 주행 중 비상 정지(C6-B에서 확인함), `poses` 없는 기동에서 RViz가 곧바로 뜨는지, RViz 화면, 예전 방식(함께 띄움)에서 온라인 뒤 같은 끊김이 있는지

## T-41 서 있는 로봇의 mobile_controller 가 CPU 를 코어 절반 넘게 씀

- **증상:** (2026-11-19 실기기 실험 C6-A·C7, `docs/2026-11-19_REAL_TEST.md`)
  - 서 있는 Pinky에서 `mobile_controller`가 CPU를 62.5~78.6% 씀(코어 1개 기준, 상위 1위). 전체 유휴는 21~48%
  - 스레드별로 보면 메인 스레드 하나가 54.5~56.7%이고, 콜백을 실행하는 작업 스레드 6개는 각 2.2~2.8%. 로봇(pinky1·pinky2)과 회차 사이의 차이가 거의 없음
  - 여유가 적은 상태에서 관제 PC 쪽 구독이 한꺼번에 붙으면(RViz, `ros2 topic hz` 여러 개) 로봇 CPU 유휴가 1~10%로 내려가고 상태 보고가 수 초 끊김(T-40)
- **원인:** rclpy는 발행자·구독자를 만들 때마다 QoS 불일치와 타입 불일치를 감시하는 이벤트 처리기를 2개씩 자동으로 붙임. 이 노드에는 실행기의 대기 대상이 40개였고 그중 36개가 이 처리기였음. 실행기는 입력이나 타이머가 올 때마다(PC 재현에서 초당 약 142번) 대기 목록을 처음부터 다시 만들기 때문에, 메인 스레드 시간의 대부분이 여기에 쓰임(`cProfile`: `waitable.__add__`, `event_handler.__enter__`)
  - 확인 방법: 관제 PC의 격리한 도메인(75)에서 `mobile_controller`를 실기기 파라미터로 띄우고 가짜 입력(TF 초당 60개, 오도메트리 30 Hz, 라이다 10 Hz, 생존 신호 5 Hz)을 넣어 메인 스레드 CPU를 잼. 로봇에서 직접 프로파일한 것은 아님
- **수정:** `frybot_mobile/mobile_controller.py`. 노드의 `create_publisher`·`create_subscription`을 감싸 기본 이벤트 처리기를 끔. `/fms/heartbeat`와 `/fms/traffic_grant` 구독에는 남김(`EVENT_TOPICS`, 사용자 결정). TF 수신과 `sim_backend`가 이 노드에 만드는 구독에도 같이 적용됨
  - 코드 `frybot_mobile/frybot_mobile/mobile_controller.py`

    수정 전:

    ```python
    class MobileController(Node):
        def __init__(self):
            super().__init__('mobile_controller')
            ...
            # Node 의 메서드를 그대로 씀: 발행·구독마다 기본 이벤트 처리기 2개
            self.pub_status = self.create_publisher(
                RobotStatus, '/fleet/robot_status', 50)
            self.create_subscription(TrafficGrant, '/fms/traffic_grant', ...)
    ```

    수정 후:

    ```python
    from rclpy.event_handler import PublisherEventCallbacks
    from rclpy.event_handler import SubscriptionEventCallbacks

    # 경고(기본 이벤트 처리기)를 남겨 둘 토픽. 나머지는 끔
    EVENT_TOPICS = ('/fms/heartbeat', '/fms/traffic_grant')

    class MobileController(Node):
        def create_publisher(self, msg_type, topic: str, qos_profile, **kwargs):
            if topic not in EVENT_TOPICS:
                kwargs.setdefault('event_callbacks', PublisherEventCallbacks(
                    use_default_callbacks=False))
            return super().create_publisher(msg_type, topic, qos_profile,
                                            **kwargs)

        def create_subscription(self, msg_type, topic: str, callback,
                                qos_profile, **kwargs):
            if topic not in EVENT_TOPICS:
                kwargs.setdefault('event_callbacks', SubscriptionEventCallbacks(
                    use_default_callbacks=False))
            return super().create_subscription(msg_type, topic, callback,
                                               qos_profile, **kwargs)

        def __init__(self):
            super().__init__('mobile_controller')
            ...
            # 호출은 그대로. 위의 두 메서드가 대신 불림
            self.pub_status = self.create_publisher(
                RobotStatus, '/fleet/robot_status', 50)
            self.create_subscription(TrafficGrant, '/fms/traffic_grant', ...)
    ```

  - 바뀌는 것: 위 두 토픽 말고는 QoS·타입이 맞지 않을 때의 경고 로그가 `mobile_controller`에 나오지 않음(메시지가 안 오는 것은 전과 같음). 상대 노드의 로그와 `ros2 topic info -v`로는 여전히 확인할 수 있음
  - 바뀌지 않는 것: 메시지 송수신, QoS 설정, 통행 허가·생존 신호·비상 정지 처리, 주행 로직
  - 시뮬과 실기기가 같은 코드라 시뮬에도 적용됨
- **검증:** PC·시뮬 확인(2026-11-19). 실기기 확인 필요
  - 빌드: `colcon build --symlink-install --packages-select frybot_mobile` 통과
  - PC 재현(같은 가짜 입력, 10초씩, 수정 전·후를 번갈아 3회): 메인 스레드 20.5 / 20.9 / 26.0% → 10.1 / 10.6 / 13.1%, 프로세스 합 25.7 / 27.7 / 33.3% → 14.5 / 15.8 / 19.2%. 대기 대상 40개 → 8개. 같은 PC에서 다른 시뮬이 돌고 있어 실행 간 흔들림이 있음
  - 경고 유지 확인: QoS가 맞지 않는 발행자를 붙였을 때 `/fms/heartbeat`는 경고가 나오고(1건), `/pinky1/battery/percent`는 나오지 않음(0건)
  - 시뮬: `sim.launch.py rviz:=false` + `scenario --scenario demo` 완주(263.6초, 종료 코드 0). `analyze_run`: 임무 완료 10 / 중단 0 / 계획 실패 0, 런치 로그에 Traceback 0건
  - 실기기 C8(2026-11-19, pinky1·pinky2에만 배포, `docs/2026-11-19_REAL_TEST.md` C8절)
    - CPU(`run_20261119_150631`, C7과 같은 조건): 메인 스레드 54.5~56.7% → 34.1~39.3%(16~22%p 감소), 스레드 합 70.3~73.5% → 50.7~57.7%, 전체 유휴(vmstat) 52~55%
    - 동작(`run_20261119_152320`, RViz 켬): 한 대씩 왕복, 두 대 동시 이동, 주행 중 비상 정지·재개(`cmd_vel` 0까지 0.062~0.076초, 오도메트리 정지 0.269~0.351초)가 모두 통과. `NAV2_FAILED`·`PLAN_FAIL` 0, Traceback 0, 이동 중 끊김 최장 0.4초
    - 붙는 순간의 끊김(T-40)에 주는 효과는 판단하지 못함: 두 대에서는 수정 전에도 긴 끊김이 없었음(수정 전 2건 최장 0.9초, 수정 뒤 4건 최장 0.5초). 세 대에서 다시 봐야 함
    - pinky3에는 아직 배포하지 않음. pinky1의 온도 제한 이력(`throttled=0x80000`, 71.5~76.9°C)은 그대로
  - 같은 종류의 노드인 `pinky_driver`(19~29%)와 `joint_state_publisher`(13~21%)는 고치지 않음

## T-42 막다른 노드(D1_STOP)에서 뒤쪽 노드로 나가지 못함(제자리 회전 중 실패)

- **증상:** (2026-11-20 실기기, test_map_v04, pinky1 + jetcobot1, `runs/20261120_02_serve_v04_real_s2` (폴더 이름은 2026-11-20에 바꿈. 폴더 안 events.csv 의 run_id 열은 옛 이름 그대로))
  - SERVE S0003 의 LOAD(7.4초) 뒤 D1_STOP(방향 90°, 벽까지 약 7.5 cm) -> D1_IN(5 cm 뒤) 구간에서 후진하지 않고 Nav2 목표 'navigate from (0.09, 0.20) to (0.09, 0.14)' 를 보냄
  - 벽 앞에서 제자리 회전 -> 'collision ahead', 'Failed to make progress' 반복 -> NAV2_FAILED 3회 -> 임무 SUSPENDED
  - 회전하는 동안 map->odom 방향이 111 -> 168°로 57° 움직임
- **원인:** `mobile_controller._navigate`
  - 구간을 후진할지(`rev[tgt]`)는 맞게 정했음(로봇이 3 mm 덜 들어가 있어 D1_IN 까지 5 cm 미만 -> '가까운 노드로 들어가기' 분기에서 오차 > 90° 라 후진)
  - 그러나 실측 지도 + Nav2 에서 cmd_vel 로 후진하는 분기는 양보(`yielding`)와 비켜 선 자리(`pockets`)뿐. 그 밖의 후진 구간은 `_nav2_segment` 로 가고, 실측 지도의 FollowPath 는 전진 전용(`use_rotate_to_heading`)이라 제자리 회전 뒤 전진함
  - 2026-11-20 보고 1의 '처음 1~2구간·오차 > 2.1 rad 이면 cmd_vel 후진'은 가상 매장(Nav2 후진 허용)에만 맞고 실측 지도에서는 틀린 설명이었음
  - 차체 footprint 반대각선 8.4 cm > 벽까지 7.5 cm 라 제자리 회전은 벽에 닿음(회전 중 오도메트리 -424° 대 AMCL -367°, 제자리인데 AMCL 위치가 9 cm 밀림 -> 미끄러짐으로 추정, 실기기 확인 필요)
- **수정:** `frybot_mobile/frybot_mobile/mobile_controller.py`
  - 지도에서 이웃이 하나뿐인 노드를 막다른 노드(`dead_ends`)로 둠. test_map_v04: W1, W2, W3, D1_STOP, D2_STOP
  - 경로의 첫 구간이 막다른 노드에서 출발하고 다음 노드가 뒤쪽(오차 > 2.1 rad)이면 `dead_exit` 로 표시하고, 양보 후진과 같은 분기(cmd_vel 직접, 뒤 라이다 `rear_stop_dist` 검사, 6초 막히면 돌아서 감)를 탐. 보고 상태는 MOVING. 안내(GUIDE)·양보(YIELD)·도킹 코드는 그대로

    수정 전:

    ```python
                if math.hypot(route[tgt].x - self.x, route[tgt].y - self.y) < 0.05:
                    rev[tgt] = err > math.pi / 2
                ...
            elif self.drive == 'nav2' and self.measured_map and rev[tgt] and self.yield_reverse \
                    and (yielding or tgt in pockets):
    ```

    수정 후:

    ```python
                if (tgt == 1 and not guide and not yielding
                        and route[0].node_id in self.dead_ends
                        and err > 2.1):
                    dead_exit.add(tgt)
                    rev[tgt] = True
                elif math.hypot(route[tgt].x - self.x,
                                route[tgt].y - self.y) < 0.05:
                    rev[tgt] = err > math.pi / 2
                ...
            elif self.drive == 'nav2' and self.measured_map and rev[tgt] and self.yield_reverse \
                    and (yielding or tgt in pockets or tgt in dead_exit):
    ```

  - W1 같은 대기 위치: 들어올 때처럼 -y(통로 반대쪽)를 보고 서 있다가 나가면 출구 B1 이 뒤쪽이라 같은 후진이 적용됨. 2단계 첫 시도처럼 180°(출구가 옆, 90° 차이)로 놓인 경우는 회전이 필요해 이번 수정 범위 밖(출발 자세를 W1:90 처럼 출구 쪽으로 주는 편이 안전)
- **검증:** PC 확인(2026-11-20). 실기기 확인 필요
  - 빌드 `colcon build --symlink-install --packages-select frybot_mobile` 통과, pytest 16 통과, `fleet_bench --scenario rush` 기준 결과와 같음(plan_ms 열 제외)
  - 단위 확인(저장소 밖 임시 스크립트, 실측 지도·drive=nav2 조건에서 실제 `_navigate` 를 돌리고 Nav2·cmd_vel 호출만 가짜로 바꿈):
    - D1_STOP(90°) -> D1_IN -> A1: 수정 전 Nav2 전진(회전) 2구간 -> 수정 후 D1_IN 까지 cmd_vel 후진, A1 은 Nav2
    - W1(-90°) -> B1 -> C1: 수정 전 Nav2 -> 수정 후 B1 까지 cmd_vel 후진
    - W1(180°) -> B1, D1_IN(막다른 곳 아님) -> A1(뒤쪽): 수정 전후 같음(Nav2)
  - 경량 시뮬 test_map_v04 서빙 1건(`archive/sim_runs_2026-11-20/20261120_dead_exit_sim`) TASK_DONE 41.4초. D1_STOP -> D1_IN 에서 방향 90° 유지한 채 y 0.195 -> 0.141(후진). 경량 시뮬(kinematic)은 수정 전에도 이 구간을 후진했으므로 새 분기 확인은 위 단위 확인으로 대신함

- **재현(2차, 2026-11-20 실기기 `runs/20261120_03_serve_v04_real_s3` (폴더 이름은 2026-11-20에 바꿈. 폴더 안 events.csv 의 run_id 열은 옛 이름 그대로)):** 위 수정을 배포한 뒤에도 같은 자리에서 실패
  - 도킹 뒤 자세 (0.081, 0.210, 90.2°), D1_STOP 노드에서 1.8 cm(-15 mm 덜 들어감, 옆 -10 mm). LOAD 뒤 B4 경로의 첫 Nav2 목표가 'Begin navigating from (0.08, 0.21) to (0.09, 0.20)' = 0번 노드 D1_STOP 자신
  - 목표가 뒤·옆쪽이라 Nav2(전진 전용)가 벽 앞에서 제자리 회전(방향 90 -> 354°), 'Controller patience exceeded' -> 'Nav2 failed the segment to D1_STOP' 재시도 2/2 두 번 -> NAV2_FAILED -> SUSPENDED
- **원인(2차):** 출발할 때 0번 노드에서 1.2 cm 안이어야 0번을 도착으로 봄. 1.8 cm 라 0번 구간(자기 노드로 자리 잡기)이 생겼고, 이 구간은 '가까운 노드' 분기에서 후진으로 정해져도 cmd_vel 분기 조건(양보·비켜 선 자리·`dead_exit`(tgt == 1))에 들지 않아 Nav2 로 감. 1차 실험(s2)은 오차가 3 mm 라 0번이 바로 도착 처리돼 1번 구간에서 실패했던 것
  - 관제의 REJOIN(off_node=0.02m)은 첫 실패 뒤에 나와 원인이 아님. 실패 뒤 다시 짠 경로도 D1_STOP 에서 시작하게 할 뿐
- **수정(2차):** `mobile_controller.py`
  - 막다른 노드에서 나가는 경로(2개 이상 노드)는 그 노드에서 `dead_end_settle_dist`(기본 0.05 m) 안이면 0번 노드를 도착으로 봄. 다음 구간이 실제 자세에서 바로 출발
  - 막다른 노드의 첫 구간은 출구 방향과 관계없이 cmd_vel 분기로(뒤쪽 오차 > 90° 이면 후진, 아니면 전진). 막다른 곳에서는 Nav2 로 제자리 회전 목표가 가지 않음. 뒤 라이다 검사는 후진일 때만(전진할 때 등 뒤 벽에 막히지 않게)
  - 1차의 'err > 2.1 rad 일 때만' 조건은 없앰(90~120° 사이도 cmd_vel)

    수정 후(2차) 발췌:

    ```python
            reached = 0 if route and math.hypot(...) < 0.012 else -1
            if (reached < 0 and len(route) > 1
                    and route[0].node_id in self.dead_ends
                    and math.hypot(route[0].x - self.x, route[0].y - self.y)
                    < self.dead_end_settle):
                reached = 0
            ...
                    if (tgt == 1 and not guide and not yielding
                            and route[0].node_id in self.dead_ends):
                        dead_exit.add(tgt)
                        rev[tgt] = err > math.pi / 2
            ...
                elif (self.drive == 'nav2' and self.measured_map
                      and self.yield_reverse
                      and (tgt in dead_exit
                           or rev[tgt] and (yielding or tgt in pockets))):
                    if rev[tgt] and self._rear_blocked():
                    ...
                        done = self._step_toward(route[tgt].x, route[tgt].y,
                                                 rev[tgt], dt, ...)
    ```

  - 남는 경우: 막다른 노드에서 5 cm 넘게 벗어나 있으면(진짜 노드 밖) 예전처럼 Nav2 로 먼저 그 노드로 돌아감. 출구가 옆(W1 을 180°로 놓음)이면 cmd_vel 로 제자리 회전한 뒤 전진(Nav2 는 아니지만 회전은 함)
- **검증(2차):** PC 확인(2026-11-20). 실기기 확인 필요
  - 빌드 통과, pytest 16 통과, `fleet_bench --scenario rush` 기준과 같음(plan_ms 제외)
  - 실제 자세 기준 err: (0.081, 0.210, 90.2°) -> D1_IN 171.5°, (0.089, 0.198, 90.1°) -> 177.9°. 후진할 때 맞출 방향은 8.5°·2.1°로 `_step_toward` 의 제자리 회전 기준(0.2 rad = 11.5°)보다 작아 회전 없이 조향하며 후진
  - 단위 확인(실제 `_navigate`, Nav2·cmd_vel 호출만 가짜, T-42 이전 코드와 비교):
    - 도킹 뒤 (0.081, 0.210, 90.2°): 전 [nav2 D1_STOP, nav2 D1_IN, nav2 A1](= 실기기 실패와 같음) / 후 [cmd_vel D1_IN 후진, nav2 A1]
    - 도킹 뒤 (0.089, 0.198, 90.1°): 전 [nav2 D1_IN, nav2 A1] / 후 [cmd_vel D1_IN 후진, nav2 A1]
    - W1 에서 2 cm 벗어남 (0.106, -0.565, -90°): 전 [nav2 W1, nav2 B1, ...] / 후 [cmd_vel B1 후진, nav2 C1]
    - W1(180°): 전 [nav2 B1, ...] / 후 [cmd_vel B1 전진, nav2 C1]
    - D1_IN(막다른 곳 아님) -> A1(뒤쪽): 전후 같음 [nav2]
  - 경량 시뮬 서빙 1건(`archive/sim_runs_2026-11-20/20261120_dead_exit_sim2`) TASK_DONE 41.3초, LOAD 뒤 D1_STOP -> D1_IN 에서 방향 90° 유지한 채 y 0.191 -> 0.141(후진)


## T-43 Nav2 구간 시작 직후 'compute_path_to_pose 응답 시간 초과'로 구간이 실패함

- **증상:** (2026-11-20 실기기, test_map_v04, pinky1, `runs/20261120_02_serve_v04_real_s2` (폴더 이름은 2026-11-20에 바꿈. 폴더 안 events.csv 의 run_id 열은 옛 이름 그대로), 로봇 로그 up_pinky1.log)
  - bt_navigator 가 'Begin navigating ...' 직후 22~63 ms 만에 'Timed out while waiting for action server to acknowledge goal request for compute_path_to_pose' -> 'Goal failed' 를 냄. 한 실행에서 9회
  - mobile_controller 가 'Nav2 failed the segment ..., retry' 로 다시 보내 대부분 이어갔지만, 재시도 횟수(nav2_retries)를 쓰고 구간이 늦어짐
- **원인:** `frybot_mobile/config/nav2_store.yaml` 의 `bt_navigator.default_server_timeout: 20`(ms). 행동 트리의 ComputePathToPose 가 planner_server 의 목표 수락 응답을 20 ms 만 기다림. CPU 여유가 적은 Pinky(T-41)에서는 그 안에 응답이 오지 못함. 경로 계산이 느린 것이 아니라 수락 응답 대기 시간이 짧은 것. segment_bt.xml 에 재시도가 없어 한 번 놓치면 그 Nav2 목표가 바로 실패함
- **수정:** `default_server_timeout` 20 -> 200 (ms). 다른 파라미터는 그대로

    수정 전:

    ```yaml
    bt_navigator:
      ros__parameters:
        default_server_timeout: 20
    ```

    수정 후:

    ```yaml
    bt_navigator:
      ros__parameters:
        # [수정 2026-11-20] T-43: 20 -> 200 (ms). Pinky 에서 planner_server 의 목표
        # 수락 응답이 20 ms 를 넘겨 2026-11-20 실기기 시험에서 구간 실패 9회
        default_server_timeout: 200
    ```

  - 영향: planner_server 가 정말 응답하지 않을 때 실패 판정이 180 ms 늦어짐. 정상 동작에는 영향 없음. 시뮬(Gazebo)도 같은 파일을 씀
- **검증:** PC 확인(2026-11-20). 실기기 확인 필요
  - `colcon build --symlink-install --packages-select frybot_mobile` 통과
  - `navigator.params_file('pinky1', real, ...)` 로 만든 파일의 `pinky1.bt_navigator.ros__parameters.default_server_timeout` 이 실기기(real=True)·시뮬(real=False) 모두 200
  - 실기기에서 같은 경고가 사라지는지는 배포 뒤 확인 필요

## T-44 도크 진입 구간에서 Nav2 가 실패하면 로봇이 결과 없이 멈춤, 대기 위치 안 회전, 도크 앞 방향 오차

- **증상:** (2026-11-20 실기기, test_map_v04, pinky1 + jetcobot1, `runs/20261120_04_serve_v04_real_s4`(폴더 안 events.csv 의 run_id 열은 옛 이름 serve_v04_real_s4), 로봇 로그 up_pinky1_s4.log, 방향 기록 yaw_s4.csv)
  - (1) 출발 자세 (0.054, -0.493, 86°) = W1 에서 7 cm(REJOIN off_node=0.07m). 5 cm(T-42 2차 기준)를 넘어 Nav2 로 W1 에 먼저 복귀하면서 대기 위치 안(벽 7.8 cm)에서 제자리 회전(86 -> 348 -> 254 -> 316 -> 260°)
  - (2) D1_IN 도착 방향 62°, AMCL x 가 0.053~0.097 로 흔들림. 도킹 시작 조건(|옆 오차| <= 0.03)을 못 맞춰 drive 단계로 감: 'Begin navigating from (0.06, 0.12) to (0.09, 0.20)' -> 'Controller patience exceeded' 2회 -> 'Goal failed'
  - (3) 그 뒤 174초 동안 로그 없이 정지. 상태 MOVING, error 없음, cmd_vel 0. 관제도 정체·실패를 판정하지 않음(TASK_SUSPEND·ALERT 없음). 사용자가 보고 ESTOP
- **원인:** `frybot_mobile/frybot_mobile/mobile_controller.py`
  - (3) 실측 지도의 Nav2 실패(`n2['state'] == 'FAILED'`) 처리(재시도 뒤 NAV2_FAILED)가 일반 구간 분기 안에만 있었음. 도크로 끝나는 구간은 `_dock_segment` 로 가고, 그 drive 단계의 `_nav2_segment` 는 FAILED 이면 False 만 돌려줌 -> 결과·로그 없이 무한 대기. 진행이 없는지 보는 감시도 로봇·관제 어디에도 없었음
  - (1) T-42 2차는 막다른 노드에서 5 cm 안일 때만 그 노드를 건너뜀. 7 cm 는 '노드 밖'으로 보고 Nav2 로 그 노드에 돌아감
  - (2) 직전 구간(A1 -> D1_IN)은 Nav2 위치 허용 오차로 끝나 방향을 맞추지 않음(62°). 시작 조건 미달이면 곧바로 drive 단계(Nav2)로 가서, 벽 앞 짧은 목표에 방향 차이까지 겹침
- **수정:** `mobile_controller.py`(로봇 재배포 필요), `fleet_core.py`(로그 1줄), `NavigateRoute.action`(주석)
  - A: Nav2 실패 처리를 분기 사슬 뒤로 옮겨 도크 구간에도 적용. 재시도 `nav2_retries`(2) 뒤 'Nav2 failed the segment ... giving the route back (NAV2_FAILED)' 오류 로그와 함께 NAV2_FAILED
  - B: 무진행 감시 `no_progress_sec`(기본 20초, 0 이면 끔). 주행 중 오도메트리 위치 `no_progress_dist`(0.03 m)·방향 `no_progress_yaw`(0.2 rad) 넘게 바뀌지 않으면 정지, 오류 로그, 사유 NO_PROGRESS 로 경로를 돌려줌. 허가 대기·관제 끊김·위치 추정 끊김·손님 대기 뒤에는 시간을 처음부터 다시 잼(1초 넘게 감시가 비면 초기화). 실기기는 AMCL 흔들림(4 cm)을 피하려고 오도메트리 기준. 관제는 NO_PROGRESS 를 다시 시도하지 않고 임무를 보류(SUSPENDED) -> 관리자 알람(기존 경로). 다시 시도하지 않는 경로 실패는 `ROUTE_FAIL` 로그로도 남김(임무 없는 이동 포함)
  - C: 막다른 노드에서 나가는 경로는 로봇이 '막다른 노드 - 출구 노드' 선분 옆 `dead_end_lane_dist`(0.05 m) 안(선분 위, 막다른 노드 뒤로 5 cm 까지)이면 그 노드를 건너뛰고 출구로 바로 cmd_vel(T-42 의 첫 구간 분기). s4 출발 자세는 선분 옆 3.7 cm. 관제는 REJOIN 으로 이미 W1 을 잡고 있어 판단이 어긋나지 않음(로봇은 0번 도착 -> 1번 진행을 보고)
  - D: 도킹 시작 조건 미달이면 한 번만 앞 노드에서 도크 방향으로 제자리 정렬(cmd_vel, 허용 0.08 rad) -> 0.5초 멈춤 -> 다시 판정. 그래도 미달이면 전처럼 drive 단계. D1_IN 은 벽에서 12.5 cm 라 회전 여유(footprint 반대각선 8.4 cm). 정렬은 위치를 바꾸지 않으므로 옆 오차가 실제로 크면 그대로 drive 로 가지만, 방향은 맞춰진 채 들어가고 실패하면 A 로 유한 시간에 끝남

    수정 전(요지):

    ```python
            if dock is not None:
                done = self._dock_segment(...)
            elif ...:
                ...
            elif self.drive == 'nav2':
                done = self._nav2_segment(...)
                if self.measured_map and self.n2['state'] == 'FAILED':
                    ...  # 재시도 / NAV2_FAILED
    ```

    수정 후(요지):

    ```python
            watch, stuck = self._progress_watch(watch, tgt)
            if stuck:
                ...  # NO_PROGRESS
            ...
            if dock is not None:
                done = self._dock_segment(...)
            ...
            if self.drive == 'nav2' and self.measured_map \
                    and self.n2['state'] == 'FAILED':
                ...  # 재시도 / NAV2_FAILED (도크 구간 포함)
    ```

  - 점검(같은 '실패했는데 결과 없음' 경로): `_navigate` 안에서 끝나지 않을 수 있던 곳은 (a) 도크 drive 단계 Nav2 실패(이번), (b) 도킹 서버가 목표 수락·결과를 주지 않음(docking 단계 ACTIVE 유지), (c) 'turn'·'align' 회전이 안 끝남(바퀴 걸림), (d) Nav2 서버 없음(WAIT_NAV2), (e) 비켜 설 후진이 뒤 장애물로 막힘(6초 뒤 회전으로 넘어가 유한). (a)는 A 로, (b)(c)(d)는 B 로 유한 시간에 NO_PROGRESS. 손님 대기는 guest_timeout(20초) GUEST_LOST, trim 은 T-42 의 6초 제한, creep 은 4초 제한이 이미 있음
- **검증:** PC 확인(2026-11-20). 실기기 확인 필요
  - 빌드 `colcon build --symlink-install --packages-select frybot_interfaces frybot_mobile frybot_control` 통과, pytest 16 통과, `fleet_bench --scenario rush` 기준 결과와 같음(plan_ms 제외)
  - 단위 확인(저장소 밖 임시 스크립트, 실제 `_navigate`, Nav2·cmd_vel·도킹 호출만 가짜, T-42 이전 코드와 비교, 15초에 끊음):
    - s4 출발 (0.054, -0.493, 86°) W1 -> B1 -> C1: 전 [nav2 W1, nav2 B1, ...] / 후 [cmd_vel B1 전진, nav2 C1]
    - s4 재현: A1 -> D1_IN 도착 (0.055, 0.143, 62°, 옆 3.6 cm), D1_STOP Nav2 실패: 전 결과 없음(15초) / 후 [도크 방향 정렬 +28°, nav2 D1_STOP] -> 2.6초에 NAV2_FAILED
    - D1_IN (0.081, 0.143, 62°), 도크 서버 없음 + Nav2 실패: 전 결과 없음 / 후 2.6초에 NAV2_FAILED
    - 도킹 서버가 목표 수락에 답하지 않음(무진행 3초로 시험): 전 결과 없음 / 후 3.0초에 NO_PROGRESS
    - W1(-90°) -> B1 에서 cmd_vel 이 움직이지 않음(무진행 3초): 후 3.0초에 NO_PROGRESS
    - s3 도킹 뒤 (0.081, 0.210, 90.2°), 막다른 곳 아닌 D1_IN -> A1: T-42 2차 결과 그대로
  - 경량 시뮬 test_map_v04 서빙 1건(`archive/sim_runs_2026-11-20/20261120_t44_sim`) TASK_DONE 41.6초, 런치 로그에 NO_PROGRESS·NAV2_FAILED·Traceback 0건

## T-45 실측 지도에서 임무를 마친 로봇이 그 자리(B4)에 남음(홈으로 돌아가지 않음)

- **증상:** (2026-11-20 실기기, test_map_v04, pinky1, `runs/20261120_05_serve_v04_real_s5`) 서빙 2건이 성공한 뒤 pinky1 이 B4 에 IDLE 로 남음. 관리자 GO_HOME 을 보내야 B4 -> W1(24초)로 돌아감
- **원인:** `frybot_control/frybot_control/fleet_core.py`
  - 임무가 끝나면 `_run_phase` 가 `_go_home(r)` 을 부르는데, `_go_home` 은 실측 지도(`graph.map_id` 있음)이면 바로 return 함. 실측 지도에는 충전대(home_nodes)가 없고 대기 위치 규칙(`_park_goal`)이 가상 매장용이라 막아 둔 것
  - `tick` 의 '유휴 로봇은 자리로' 처리도 가상 매장에서만 돎(실측 지도에서는 비켜 준 로봇이 원래 노드로 돌아가는 T-26 규칙과 관리자 이동 명령을 지키려고)
- **수정:** `fleet_core.py` (관제 PC 쪽만. 로봇 패키지는 그대로)
  - 실측 지도에서 임무(이동 명령 MOVE 제외)가 끝나면 `_return_home`: 자기 홈 노드(roadmap.json homes, pinky1 = W1)로 임무 없이 복귀(`returning`). 가상 매장의 복귀와 같은 방식이라 복귀 중에도 새 임무가 오면 그 임무로 바뀜(`_assign`). 로그 `RETURN_HOME`, 도착하면 기존 `HOME`
  - 실측 지도에서 임무 없는 이동은 길이 막히면 다시 시도하지 않고 그 자리에 남으므로(T-26), 복귀 중(`returning`)일 때만 `tick` 이 3초마다 다시 계획(`Robot.return_retry`)
  - 관리자 이동 명령(MOVE_TO_VERTEX, GO_HOME, 기동 후 자동 홈 이동)은 MOVE 임무라 끝난 자리에 그대로 남음(사용자 의도 '임무 완료 후 복귀'와 맞음). `_go_home` 과 가상 매장 동작은 그대로

    수정 전:

    ```python
                    r.task = None
                    self._go_home(r)        # 실측 지도에서는 아무것도 안 함
                    return
    ```

    수정 후:

    ```python
                    r.task = None
                    if self.graph.map_id and t.type != 'MOVE':
                        self._return_home(r, t.id)
                    else:
                        self._go_home(r)
                    return
    ```

- **검증:** PC·시뮬 확인(2026-11-20). 실기기 확인 필요
  - `colcon build --symlink-install --packages-select frybot_control` 통과, pytest 16 통과, `fleet_bench --scenario rush`(가상 매장) 기준 결과와 같음(plan_ms 제외)
  - 경량 시뮬 test_map_v04 robots:=1(`archive/sim_runs_2026-11-20/20261120_t45_return_home_sim`): S0001 TASK_DONE(41.4초) -> RETURN_HOME(W1) -> B4 에서 B3 로 복귀하던 중(6초 뒤) S0002 접수 -> 0.02초 뒤 TASK_ASSIGN(복귀 경로가 S0002 경로로 바뀜) -> S0002 TASK_DONE(47.6초) -> RETURN_HOME -> 18.3초 뒤 HOME(W1)
  - 같은 시뮬에서 web_service 는 포트 8080 이 기획 패널의 실기기 런치에 쓰이고 있어 뜨지 못함(서빙 흐름과 무관)
