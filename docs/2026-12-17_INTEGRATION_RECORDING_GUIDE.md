# 전체 연동 녹화·기록 안내 (다른 PC용)

- 작성: 2026-12-17. 2026-12-18부터 다른 PC를 관제 PC로 써서 전체 연동을 할 때 봅니다.
- 근거: 지금 PC의 스크립트·관제 코드와 2026-12-05~16 실행 폴더. **새 PC에서는 아직 실행해 보지 않았습니다.** 확인하지 못한 것은 "확인 필요"로 적었습니다.
- `<계정>`, `<주소>`처럼 꺾쇠로 적은 부분은 등록부(`src/frybot/frybot_bringup/config/registry/robots*.yaml`)의 실제 값으로 바꿉니다.

## 1. 요약

1. 시험 한 번에 실행 폴더 하나를 씁니다: `~/frybot_ws/runs/YYYYMMDD_NN_이름/`. 영상, 로그, 이력을 모두 여기에 모읍니다.
2. **녹화를 먼저 켜고 관제를 나중에 켭니다.** 끌 때는 관제를 먼저 끄고 녹화를 마지막에 끕니다.
3. 관제가 자동으로 남기는 것은 `events.csv`, `battery.csv`, `frybot.db`, `manifest.json` 네 개뿐입니다. 영상, 터미널 로그, 팔 로그, 팀 DB, CPU·온도, 로봇 위치는 **따로 켜거나 모아야 남습니다.**
4. 로봇 안의 로그는 다음 기동 때 지워집니다. 다시 띄우기 전에 가져옵니다.

## 2. 새 PC에서 먼저 확인할 것

| 확인할 것 | 방법 | 이유 |
|---|---|---|
| 작업 공간 위치 | `~/frybot_ws`로 둠 | 관제가 기록을 `~/frybot_ws/runs`에 쓰고, `real.launch.py`에는 이 위치를 바꾸는 인자가 없음 |
| 녹화 스크립트 | `ls ~/frybot_ws/scripts/{cam_record,screen_record,merge_videos,robot_probe}.py` | `screen_record.py`와 `merge_videos.py`는 팀 저장소에 없음. 지금 PC에서 복사 |
| 파이썬 패키지 | `python3 -c "import cv2, numpy; from PIL import ImageGrab"` | 카메라·화면 녹화에 필요 |
| 천장 카메라 | `ls /dev/v4l/by-id`에 `usb-LKZC_USB_Camera_200901010001-video-index0` | 기본 녹화 장치. 이름이 다르면 `--device`로 지정 |
| 화면 세션 | `echo $XDG_SESSION_TYPE`이 `x11` | 화면 녹화는 X11에서만 됨. `wayland`면 로그인 화면에서 Xorg 세션을 고름 |
| 모니터 이름 | `xrandr --query \| grep " connected"` | 화면 녹화 기본값 `eDP-1`은 지금 PC 기준 |
| 시계 | `timedatectl`에서 `synchronized: yes`. 로봇·팔 Pi는 `ssh <계정>@<주소> date +%s.%3N; date +%s.%3N`으로 비교 | 영상과 기록을 unix 시각으로 맞춤. 어긋나면 로봇 로그와 대조하기 어려움 |
| 남은 용량 | `df -h ~` | 천장 1대 + 모니터 2대면 1시간에 약 7 GB(12-14 실측) |
| 등록부·DB 계정 | 저장소에 들어 있음(`src/frybot/frybot_bringup/config/registry/robots*.yaml`, `backend/api/backend_local.env`, 2026-12-18 작업 지시 92) | 비밀번호가 들어 있음. 저장소를 받으면 함께 옴 |
| 팀 DB 테이블 수 | `dining_table`에 1~6번이 있는지 | 팀 시드는 1~3번뿐. 지금 PC는 `archive/sim_runs_2026-12-10/wo44_checks/local_tables_v07.sql`로 추가했음 |
| 자리 점유 설정 | `tools/occupancy_lab/lab-data/`를 옮기거나 새로 만듦 | 좌석 영역·빈 의자 기준이 여기에 있음. 카메라 위치가 바뀌었으면 다시 만듦 |

- **팔 기동 명령은 새 PC에서 다시 뽑습니다.** `robot_remote <팔> --arm-command`가 낸 명령에는 관제 PC 주소가 들어 있어, 예전 명령을 쓰면 팔이 지금 PC를 찾습니다.
- 두 PC에서 관제를 동시에 켜지 않습니다. 같은 도메인(73)이라 로봇이 양쪽 명령을 받을 수 있습니다.
- 팀 저장소를 `~/frybot_ws`가 아닌 곳에서 쓰면 `cam_record.py`의 기본 저장 위치가 그 저장소의 `runs/`가 됩니다. 아래 명령처럼 `--runs-dir ~/frybot_ws/runs`를 항상 붙입니다.

## 3. 켜는 순서

### 3.1 실행 이름 정하기

**터미널을 새로 열 때마다** 아래를 먼저 실행합니다. `RUN`은 모든 터미널에서 같아야 합니다.

```bash
export RUN=20261218_01_integ5          # 날짜_순번_이름
export ROS_DOMAIN_ID=73
export DIR=~/frybot_ws/runs/$RUN
mkdir -p $DIR && cd ~/frybot_ws && source install/setup.bash
```

관제를 다시 띄우면 순번을 올려 새 이름을 씁니다. 같은 이름을 또 쓰면 `events.csv`는 뒤에 이어지고 `manifest.json`은 덮어써지며, `frybot.db`에서 같은 번호의 방문·주문이 새 값으로 바뀝니다.

### 3.2 녹화 (관제보다 먼저)

```bash
# 터미널 1: 천장 카메라
python3 scripts/cam_record.py --runs-dir ~/frybot_ws/runs --run-id $RUN --no-preview 2>&1 | tee -i $DIR/cam_record.log

# 터미널 2: 관리자 화면이 뜬 모니터
python3 scripts/screen_record.py --runs-dir ~/frybot_ws/runs --run-id $RUN --monitor <모니터 이름> 2>&1 | tee -i $DIR/screen_1.log

# 터미널 3: 두 번째 모니터(키오스크·테이블 화면 등). 터미널 2보다 2초 이상 뒤에 켬
python3 scripts/screen_record.py --runs-dir ~/frybot_ws/runs --run-id $RUN --monitor <모니터 이름> 2>&1 | tee -i $DIR/screen_2.log
```

- 파일 이름이 초 단위(`admin_HHMMSS.mp4`)라, 화면 녹화 두 개를 같은 초에 켜면 이름이 겹칩니다.
- `--run-id latest`는 쓰지 않습니다. 가장 최근에 바뀐 폴더를 고르는 방식이라 다른 실행에 저장될 수 있습니다.
- 화면 녹화는 그 모니터에 보이는 것을 모두 찍습니다. 비밀번호나 메신저 창을 띄우지 않습니다.
- 천장 카메라를 녹화하는 동안 다른 프로그램은 그 카메라를 열 수 없습니다. 관제의 위치 판정은 녹화가 남기는 `~/.frybot/ceiling/latest.jpg`를 대신 씁니다. 자리 점유는 별도 카메라(C920)를 씁니다.
- 시작 직후 `ls -la $DIR`를 두 번 실행해 mp4 크기가 커지는지 봅니다.

### 3.3 로봇 위치·상태 기록 (선택, 권장)

전체 연동에서는 로봇 위치가 자동으로 남지 않습니다. 궤적이나 로봇 간격을 나중에 보려면 관제보다 먼저 켭니다. 이 토픽 조합은 실기기에서 써 본 적이 없어 확인 필요입니다.

```bash
# 터미널 4
export ROS_STATIC_PEERS="<pinky1 주소>;<pinky2 주소>;<pinky3 주소>"
ros2 bag record -o $DIR/bag --topics /fleet/robot_status /fleet/arm_status /fms/state /fms/task_events /fms/traffic_grant /fms/heartbeat /frybot/event_log
```

시험 중에는 `ros2 topic`, `ros2 bag` 같은 명령을 새로 켜지 않습니다. 12-14에 로봇에서 켰을 때 세 로봇의 상태 보고가 함께 0.8~3.8초 끊겼습니다.

### 3.4 프로그램 기동과 로그 저장

출력을 `tee -i`로 화면과 파일에 함께 남깁니다. `-i`를 붙여야 Ctrl-C를 눌러도 종료 과정까지 기록됩니다. 예전 실행 폴더와 이름을 맞춥니다.

```bash
# 자리 점유
(cd tools/occupancy_lab && bash run_lab.sh 2) 2>&1 | tee -i $DIR/occupancy_lab.log

# 팀 backend (MySQL을 먼저 켬)
(cd backend/api && set -a && . ~/frybot_ws/backend/api/backend_local.env && set +a && \
  FRYBOT_ROS_WEB_URL=http://127.0.0.1:8080 ~/venv/frybot_backend/bin/uvicorn main:app --host 127.0.0.1 --port 8000) 2>&1 | tee -i $DIR/backend.log

# 팀 frontend
(cd frontend && BACKEND_URL=http://127.0.0.1:8000 npx vite --port 5180 --strictPort) 2>&1 | tee -i $DIR/frontend.log

# 팔마다 터미널 하나: 접속한 뒤 --arm-command가 낸 한 줄을 붙여 넣음
ssh -tt <계정>@<jetcobot1 주소> | tee -i $DIR/arm_jetcobot1.log

# 관제 + 로봇 (마지막). 지도와 등록부는 당일 구성에 맞춤
ros2 launch frybot_bringup real.launch.py run_id:=$RUN map_id:=<지도> \
  robots_file:=$HOME/frybot_ws/src/frybot/frybot_bringup/config/registry/<등록부>.yaml store:=true rviz:=false \
  guest_track_required:=false occupancy_camera:=true occupancy_guide:=true 2>&1 | tee -i $DIR/launch.log
```

- **`run_id:=$RUN`을 빼면** 관제 기록만 `run_YYYYMMDD_HHMMSS` 폴더로 따로 갈라집니다.
- 위 관제 인자는 12-10 4차 연동(접수부터 회수까지 성공) 구성을 바탕으로 했습니다. 그때 지도는 `test_map_v07`이었습니다. PC와 로봇의 지도가 같아야 합니다.
- `launch.log`에는 원격으로 띄운 로봇의 출력도 들어옵니다. Wi-Fi가 끊긴 구간은 빠질 수 있어 4장에서 로봇의 원본도 가져옵니다.
- 마커 도킹(`camera_hub.py`, `aruco_dock_counter.py`)을 로봇에서 손으로 켜면 팔과 같은 방법으로 `dock_pinky1.log`처럼 남깁니다.

### 3.5 CPU·온도 기록 (선택)

로봇마다 터미널 하나를 씁니다. 로봇에 설치하는 것은 없고 5초마다 한 줄을 남깁니다. 같은 명령을 PC 안에서만 확인했고, SSH로는 확인 필요입니다.

```bash
ssh <계정>@<pinky1 주소> 'python3 -u - 5' < scripts/robot_probe.py | while IFS= read -r l; do
  printf '{"ts": %s, %s\n' "$(date +%s.%3N)" "${l#\{}"; done > $DIR/probe_pinky1.jsonl
```

### 3.6 시작 전 점검

- [ ] mp4 크기가 커지고 있음
- [ ] `$DIR`에 `events.csv`, `manifest.json`, `frybot.db`가 생김
- [ ] `manifest.json`의 지도와 로봇이 맞음
- [ ] 팔, backend, frontend, 관제 로그 파일이 비어 있지 않음

## 4. 끝낸 뒤

### 4.1 끄는 순서

1. 로봇과 팔이 멈춘 것을 확인하고 관제를 Ctrl-C로 끕니다. 로봇 쪽 프로그램이 정리될 때까지 기다립니다.
2. 팔 구동부, frontend, backend, 자리 점유, bag, CPU 기록을 Ctrl-C로 끕니다. MySQL은 4.2의 DB 저장이 끝날 때까지 켜 둡니다.
3. 녹화를 마지막에 Ctrl-C로 끄고 `녹화 끝` 문구를 확인합니다. 터미널 창을 닫거나 강제 종료하면 mp4가 열리지 않을 수 있습니다.

`scripts/stop_all.sh`는 관제 런치만 끄고 녹화는 끄지 않습니다.

### 4.2 따로 가져올 것

```bash
# 로봇 로그: 다음 기동 때 지워지므로 바로 가져옴(로봇마다)
scp <계정>@<pinky1 주소>:.frybot/robot_launch.log $DIR/robot_pinky1.log

# 자리 점유 판정 이력: 가장 최근 폴더
cp -r "$(ls -td tools/occupancy_lab/evidence/*/ | head -1)" $DIR/occupancy_evidence

# 팀 DB(MySQL) 전체. 비밀번호는 물어볼 때 입력
mysqldump -h 127.0.0.1 -u <계정> -p --single-transaction --no-tablespaces frybot > $DIR/mysql_frybot.sql
```

- 팀 DB는 실행마다 새로 만들어지지 않고 계속 쌓입니다. 실행이 끝날 때마다 저장해야 어느 시험의 값인지 구분됩니다. 손님 정보나 계정 정보가 있으면 밖으로 보내기 전에 확인합니다.
- 휴대폰 영상도 같은 폴더에 넣습니다. 프레임 시각 파일이 없으므로 시작할 때 관제 PC의 시계를 몇 초 찍어 둡니다.

### 4.3 영상이 온전한지 확인

```bash
python3 - $DIR <<'EOF'
import csv, pathlib, sys
import cv2
run = pathlib.Path(sys.argv[1])
for f in sorted(run.glob('*_frames.csv')):
    video = f.with_name(f.name.replace('_frames.csv', '.mp4'))
    with open(f, newline='') as s:
        t = [float(r['timestamp']) for r in csv.DictReader(s)]
    cap = cv2.VideoCapture(str(video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    sec = t[-1] - t[0] if len(t) > 1 else 0
    ok = cap.isOpened() and n == len(t)
    print('정상' if ok else '확인 필요', video.name,
          f'영상 {n} / 시각 {len(t)}프레임, {sec:.0f}초')
EOF
```

### 4.4 시험 메모와 백업

`$DIR/NOTES.md`를 당일에 씁니다. 로그에 없는 내용(사람이 한 일, 물건 위치, 눈으로 본 것)이 나중에 가장 찾기 어렵습니다.

```markdown
# <실행 이름> 시험 메모
- 일시 / 관제 PC / 공유기 / 지도:
- 로봇·팔 구성(어느 로봇에 어느 팔), 시작 위치:
- 기동 명령(바꾼 인자):
- 목적과 통과 기준:

| 시각 | 한 일·일어난 일 | 결과 |
|---|---|---|

- 실패·이상한 점(시각 포함):
- 사람이 개입한 것(손으로 옮김, 관리자 버튼):
- 확인 필요:
```

메모까지 쓴 뒤 폴더를 통째로 외장 디스크 등에 복사합니다. 원본은 복사본이 열리는지 본 뒤에 정리합니다.

```bash
rsync -a --info=progress2 $DIR <백업 위치>/
```

## 5. 쌓이는 데이터

### 5.1 관제가 자동으로 남기는 것

| 파일 | 내용 | 주기 |
|---|---|---|
| `manifest.json` | 실행 이름, 시작 시각, 코드 버전, 지도, 로봇 목록, 시뮬 여부 | 시작할 때 한 번 |
| `events.csv` | 접수, 주문, 조리, 임무, 경로, 통행 허가, 정지, 알람, 끊김 이력 | 일이 생길 때마다 |
| `battery.csv` | 로봇별 배터리 보고값(`raw`)과 관제 판단값(`judged`), 충전·낮음 여부 | 로봇별 1초 |
| `frybot.db` | 이 실행의 테이블·방문·주문·임무의 **마지막 상태**와 보류 이력(SQLite) | 상태가 바뀔 때 |

`events.csv`의 열은 `run_id, timestamp, event, visit_id, order_id, task_id, robot_id, zone_id, plan_version, result, reason`입니다. 자주 보는 이벤트는 다음과 같습니다.

| 묶음 | 이벤트 |
|---|---|
| 손님 | `CHECKIN`, `SEATED`, `SEAT_CONFIRMED`, `ORDER`, `DELIVERED`, `ORDER_COMPLETED`, `END_USE`, `TABLE_AVAILABLE` |
| 임무 | `TASK_SUBMIT`, `TASK_ASSIGN`, `TASK_DONE`, `TASK_SUSPEND`, `EVT_*` |
| 조리·팔 | `COOK_STEP`, `COOK_READY`, `COOK_HOLD`, `ARM_START`, `ARM_DONE`, `ARM_RECOVER` |
| 주행 | `PLAN`, `REPLAN`, `PLAN_WAIT`, `PLAN_FAIL`, `ZONE_REQUEST`, `ZONE_GRANT`, `ZONE_ENTER`, `ZONE_EXIT`, `ROUTE_RETRY`, `ROUTE_FAIL` |
| 정지·이상 | `ESTOP`, `RESUME`, `ALERT`, `ROBOT_OFFLINE`, `ROBOT_ONLINE`, `CMD_REJECT`, `ADMIN` |

`frybot.db`의 `event_log`에는 관제 업무 쪽 이벤트만 들어갑니다. 주행과 허가까지 모두 있는 것은 `events.csv`입니다(12-10 3회차: 21건과 188건).

### 5.2 켜거나 모아야 남는 것

| 파일 | 내용 | 절 |
|---|---|---|
| `camera_HHMMSS.mp4` | 천장 영상 1280×720, 30 fps, 왼쪽 위에 시각 표시. 1분에 약 76 MB | 3.2 |
| `admin_HHMMSS.mp4` | 모니터 화면. 1분에 약 15~24 MB | 3.2 |
| `*_frames.csv` | 영상의 프레임 번호와 unix 시각. **영상과 항상 함께 보관** | 3.2 |
| `bag/` | 로봇 위치·상태, 허가, 생존 신호 | 3.3 |
| `launch.log`, `robot_*.log` | 관제와 로봇 프로그램의 출력. 도킹 거리, Nav2 오류 | 3.4, 4.2 |
| `arm_*.log` | 팔 작업별 결과와 오류 | 3.4 |
| `backend.log`, `frontend.log` | 웹 요청과 응답 코드 | 3.4 |
| `occupancy_lab.log`, `occupancy_evidence/` | 좌석별 판정 이력(`table-status-history.jsonl`) | 3.4, 4.2 |
| `probe_*.jsonl` | CPU, 온도, 속도 제한, 메모리, Wi-Fi 신호 | 3.5 |
| `mysql_frybot.sql` | 팀 DB 저장본 | 4.2 |
| `NOTES.md` | 사람이 쓴 시험 메모 | 4.4 |

### 5.3 팀 DB(MySQL)에 들어가는 것

지금 backend 코드 기준입니다. 관제는 MySQL에 직접 쓰지 않고, 손님 화면 → backend를 거친 것만 들어갑니다.

| 표 | 지금 쌓이는지 |
|---|---|
| `visit`, `orders`, `order_item` | 쌓임. 접수·주문할 때 추가되고 상태가 갱신됨 |
| `dining_table` | 현재 상태만 갱신됨 |
| `web_request` | 쌓임. 웹 요청과 응답(중복 방지용) |
| `event_log` | 음성 주문 경로에서만 쌓임 |
| `robot`, `task`, `incident`, `vision_result` | **표만 있고 쓰는 코드가 없음** |

따라서 로봇, 임무, 장애 이력은 `events.csv`와 `frybot.db`가 유일한 기록입니다. 이 값을 팀 DB에도 쌓으려면 backend 담당 팀원과 정해야 합니다.

### 5.4 남지 않는 것

- 로봇 앞 카메라 영상은 저장되지 않습니다. 손님 추적을 켤 때 `ros2 launch frybot_ai guest_tracker.launch.py record:=$DIR/front`를 주면 원본 사진이 로봇별로 남습니다. 용량이 크니 필요할 때만 씁니다.
- 자리 점유 카메라(C920)의 영상은 저장되지 않고 판정 결과만 남습니다. 화면이 필요하면 판정 화면(`http://127.0.0.1:5174/live`)을 녹화하는 모니터에 띄웁니다.
- 소리는 녹음되지 않습니다. 음성 안내를 확인하려면 휴대폰으로 찍습니다.
- `report.md`, `timeline.csv`, `docks.csv`, `latency.csv`는 세 대 주행 도구 `fleet_run.py`로 돌릴 때만 나옵니다. 이 도구는 조리·매장을 끄고 주행만 시험하므로 전체 연동에는 쓰지 않습니다.

## 6. 기록 보는 법

```bash
# 접수→착석, 주문→전달 시간과 임무 완료·중단 수
ros2 run frybot_control analyze_run $DIR

# 이상 상황만
grep -E "ESTOP|SUSPEND|ALERT|FAIL|HOLD|OFFLINE" $DIR/events.csv

# 임무별 마지막 상태
sqlite3 -header -column $DIR/frybot.db "SELECT task_id, task_type, state, robot_id, reason FROM task;"

# unix 시각을 한국 시각으로
date -d @1796899148.7 '+%F %T'

# 천장 영상과 화면 영상을 시각에 맞춰 좌우로 붙이기
python3 scripts/merge_videos.py $DIR
```

- 이벤트가 영상의 어디인지 찾으려면 `events.csv`의 `timestamp`와 가장 가까운 줄을 `*_frames.csv`에서 찾습니다. 영상 왼쪽 위에도 같은 시각이 찍혀 있습니다.
- 화면 영상은 실제보다 빠르게 재생됩니다. 15 fps로 저장하지만 12-14 실측은 약 9 fps였습니다. 시간을 잴 때는 재생 시간이 아니라 화면에 찍힌 시각이나 `*_frames.csv`를 씁니다.
- `merge_videos.py`는 화면 영상이 여러 개면 가장 나중 것을 씁니다. 다른 영상을 쓰려면 `--screen <파일>`을 줍니다.
- 관리자 화면의 알람·이력에서도 `events.csv`를 볼 수 있습니다.
