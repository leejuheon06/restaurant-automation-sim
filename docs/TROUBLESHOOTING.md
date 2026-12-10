# FryBot 트러블슈팅 기록

> 2026-11-19: 11월 16~18일 실행 폴더(`runs/run_2026111[6-8]_*` 등)는 `archive/runs_2026-11-16_18/`로 옮겼습니다. 이 문서의 실행 이름은 그 폴더 아래에 있습니다.

발생한 문제마다 **증상 → 원인 → 수정 → 검증**을 기록합니다. 새 문제가 생기면 맨 아래에 같은 형식으로 추가합니다.

2026-11-29: 파일이 257 KB로 커져 항목 본문을 번호 순서대로 네 파일로 나눴습니다. 내용은 그대로이고 자리만 옮겼습니다. 아래 표는 전체 목록입니다.

| 번호 | 본문이 있는 파일 |
|---|---|
| T-01~T-37 | [TROUBLESHOOTING_T01-T37.md](TROUBLESHOOTING_T01-T37.md) |
| T-38~T-45 | [TROUBLESHOOTING_T38-T45.md](TROUBLESHOOTING_T38-T45.md) |
| T-46~T-57 | [TROUBLESHOOTING_T46-T57.md](TROUBLESHOOTING_T46-T57.md) |
| T-58 이후 | 이 파일 |

새 항목은 이 파일 맨 아래에 추가합니다. 이 파일이 다시 커지면 오래된 번호부터 새 파일로 옮기고 위 표에 한 줄을 더합니다.

- 환경: Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic(gz sim 8), Nav2 Jazzy
- 마지막 갱신: 2026-12-09(T-103 CCBS 공동 계획 반복 실패 수정·ccbs/cbs 분리·기본 플래너 ccbs. 2026-12-06: T-102 경량 시뮬 확인 추가. 2026-12-05: T-78~T-98 추가: 작업 지시 28 관리자 명령 target 검증, 10.2 결함 7건, 10.5 임무 거절·양보 상태, 10.7 막다른 곳 맞물림, 작업 지시 29 제어기 종료·대역 AI 프레임·관리자 화면·Gazebo 지도·DB 저장, 작업 지시 30 도킹 실패 재시도 경로, 작업 지시 31 전체 재개 범위, 작업 지시 32 전체 정지 뒤 조리 재개, 작업 지시 34 관리자 화면 테이블 이용 수, 작업 지시 35 조리 팔 생존 신호 오판(T-99)과 관리자 화면 조리 재시도·취소·팔 대기 자세 복귀 기능 기록, 작업 지시 36 출발 전 실패 뒤 홈 이탈(T-100), 작업 지시 37 정지·재시도 뒤 heading 잔여로 허가 없는 노드에서 경로 시작(T-101), 편집장 요청 안내 도착만으로 주문·조리가 열림(T-102))

| # | 문제 | 상태 |
|---|---|---|
| T-01 | Humble용 코드가 Jazzy에서 그대로는 동작하지 않음 | 해결 |
| T-02 | Nav2가 `map → base_footprint` TF를 찾지 못함 | 해결 |
| T-03 | Gazebo 화면에 Pinky가 1대만 보임 | 해결 |
| T-04 | Nav2 기동이 일부 로봇에서 끝나지 않음 | 해결(자동 재기동) |
| T-05 | 경로가 엇갈리면 로봇이 멈춰 서고 대기 위치로 가지 않음 | 해결 |
| T-06 | 양보한 로봇이 앞뒤로 왕복해 상대가 못 빠져나감 | 해결 |
| T-07 | 양보 후진이 통로 전체를 길게 후진하거나, 제자리에서 반 바퀴 돎 | 해결 |
| T-08 | SciPy가 사용자 NumPy 2.x와 맞지 않음 | 우회(기능 영향 없음) |
| T-09 | `gz-sim-lamp-control-system` 플러그인 로드 실패 | 무시 가능 |
| T-10 | 목적지 노드 위에서 임무를 받은 로봇이 영원히 대기 | 해결 |
| T-11 | 재배정이 같은 임무를 두 로봇 사이에서 무한히 주고받음 | 해결 |
| T-12 | 스케줄러 이름 `hungarian`이 실제 풀이 방식과 다름 | 해결(이름 변경) |
| T-13 | 유선 랜이 끊기자 시뮬레이션 전체가 멈춤 | 원인 확인(코드 문제 아님) |
| T-14 | 노멀 시나리오에서 안내 임무가 끝나지 않고 멈춤 | 해결 |
| T-15 | 테이블 앞 정차 위치에서 Nav2가 주행을 거부함 | 부분 해결 |
| T-16 | 정지 자세가 벽과 나란하지 않음 → 아루코 마커 정밀 도킹 추가 | 해결 |
| T-17 | 마커 추가 후 Gazebo 화면과 RViz가 뜨지 않음 | 해결(화면 확인 대기) |
| T-18 | `frybot_sim`의 의존성 누락, README의 옛 Nav2 설정 경로 | 해결 |
| T-19 | 실기기에서 노드를 벗어난 로봇이 그대로 멈춤 | 해결(실기기 확인 대기) |
| T-20 | 동선이 겹치면 양보 없이 크게 우회 | 해결(실기기 확인 대기) |
| T-21 | 로봇마다 접속해 따로 실행해야 함, 코드 리뷰 0순위 R0-1~7 | 해결(실기기 확인 대기) |
| T-22 | 양보 후진 중 경로가 취소되면 정지 명령이 나가지 않음 (R1-1) | 해결(실기기 확인 대기) |
| T-23 | 실기기에서 양보처럼 움직였는데 로그에 양보가 없음, 시뮬 시간 모델이 실기기와 다름 | 원인 확인, 기록 추가. 계획 시간 모델에 구간 지연 추가(2026-11-18, 모의 확인, 실기기 확인 대기) |
| T-24 | 로봇 3대가 서로 길을 막거나 계획을 무효화해 임무가 끝나지 않음 (R5-6~8) | 해결(모의 확인, 실기기 확인 대기) |
| T-25 | 실측 지도를 경량 시뮬로 띄우면 로봇이 계속 오프라인 | 해결(경량 시뮬 확인) |
| T-26 | 실측 지도에서 길을 비켜 준 로봇이 원래 노드로 돌아가지 않음 | 해결(모의 확인, 실기기 확인 대기) |
| T-27 | 로봇이 연결됐는데 관리자 화면 지도에 나오지 않음(페이지를 새로 고치면 나옴) | 수정(원인 추정, 실기기 확인 대기) |
| T-28 | UR 대조에서 나온 누락: 실기기 동행 확인·후진 안내 없음, 사용 재개한 테이블이 DB에 남지 않음, 관리자 화면 기능 부족 | 해결(시뮬 확인, 실기기 확인 대기) |
| T-29 | 사람 안전·정지 묶음: 속도 명령이 끊겨도 모터가 돎, 시뮬이 실기기와 같은 도메인, 끊긴 로봇에 계속 허가, 굳은 위치 보고, 오류 로봇에 임무 배정, 관리자 API 무방비 (A1~A3, B3, B4, D4, D6, G2, G4) | 해결(시뮬·모의 확인, 실기기 확인 대기) |
| T-30 | SSH 비밀번호가 든 로봇 등록부가 패키지 안에 있음, 등록부가 없으면 아무 안내 없이 로봇을 띄우지 않음 (R7-2) | 해결(접속 확인: pinky1·pinky3, pinky2는 꺼져 있어 미확인) |
| T-31 | 같은 입력에도 관제 판단이 실행마다 다름(집합 순서, 전역 난수) (R5-9) | 해결(모의 확인, 실기기 확인 대기) |
| T-32 | 이동 명령을 끝낸 로봇이 막다른 자리에 서 있는데 뒤 로봇이 그리로 들어와 둘 다 멈춤 (R5-10) | 해결(모의·경량 시뮬 확인, 실기기 확인 대기) |
| T-33 | 계획 실패가 끝없이 반복돼도 임무 보류·알림이 없음 (R5-11) | 해결(모의·경량 시뮬 확인, 실기기 확인 대기) |
| T-34 | 런치 없이 띄운 노드가 시뮬 기본값으로 뜸(관리자 API 개방, 3대·대기 위치, 지도 없으면 가상 매장) (실기기 정리 P1) | 해결(단독 실행·시뮬 확인, 실기기 확인 대기) |
| T-35 | 로봇에서 단독 실행한 제어기·도킹 검출기의 TF 프레임 기본값이 시뮬 이름(`pinky1/base_footprint`) (P1) | 해결(시뮬 확인, 실기기 확인 대기) |
| T-36 | 실기기 제어기가 가짜 바퀴 관절값을 내고 시뮬 토픽(`/sim/world_state`)을 구독 (R1-4, P3) | 해결(시뮬 확인, 실기기 확인 대기) |
| T-37 | 11-17 드라이버 사본의 모터·라이다 포트가 우리 로봇과 달라 실기기에서 드라이버가 뜨지 않음 | 해결(실기기 확인 중) |
| T-38 | 실기기 기동이 로봇 대수에 따라 크게 느려짐(2대 약 145초, 3대는 SSH까지 끊김) | 수정(오프라인 확인, 실기기 확인 필요) |
| T-39 | 충전대가 없는 실측 지도에서 서 있는 로봇이 `CHARGING`을 보고해 이동 명령이 거절됨 | 해결(실기기 확인 중) |
| T-40 | 세 대를 RViz와 함께 띄우면 관제와 로봇의 연결이 2~3분 걸림 | 미해결(늦게 띄우기는 실기기 기준 미달, 기본 꺼짐) |
| T-41 | 서 있는 로봇의 `mobile_controller`가 CPU를 코어 절반 넘게 씀(Pinky의 여유 부족) | 해결(pinky1·pinky2 실기기 확인, pinky3 배포 전) |
| T-42 | 막다른 노드(D1_STOP)에서 뒤쪽 노드로 나갈 때 후진하지 않고 벽 앞에서 제자리 회전하다 NAV2_FAILED | 해결(2차 수정, 실기기 s5 에서 D1_STOP 탈출 1초 확인) |
| T-43 | Nav2 구간 시작 직후 `compute_path_to_pose` 수락 응답 시간 초과(20 ms)로 구간 실패 | 해결(실기기 s3 이후 시간 초과 0건) |
| T-44 | 도크 진입 구간 Nav2 실패 뒤 결과 없이 멈춤(무진행 감시 없음), 대기 위치 안 회전, 도크 앞 방향 오차 | 수정(실기기 s5: 막다른 곳 출발 확인. Nav2 실패·무진행 처리는 실기기에서 아직 일어나지 않아 미확인) |
| T-45 | 실측 지도에서 임무를 마친 로봇이 그 자리에 남음(홈 복귀 없음) | 해결(실기기 06_full 에서 RETURN_HOME -> HOME 25초) |
| T-46 | 도킹 중 벽에 닿음(v04 D1_STOP 앞 여유 1.3 cm, 위치 추정 오차) | 수정(앞 라이다 정지, 단위 확인, 실기기 확인 필요) |
| T-47 | 팔 없는 로봇에도 서빙이 배정됨 | 수정(PC·시뮬 확인, 실기기 확인 필요) |
| T-48 | 노드에서 벗어나 서 있는 로봇 옆 노드를 허가해 두 로봇이 11 cm 까지 가까워짐 | 수정(PC·시뮬 확인, 실기기 확인 필요) |
| T-49 | 잘못 준 초기 자세를 AMCL 이 고치지 못함 -> 기동 때 스캔으로 자동 위치 추정 | 수정(실기기 08: 맞는 자세를 3.5초에 찾았으나 모호 판정 -> T-50) |
| T-50 | 주행 중 AMCL 이 25도 틀어진 뒤 회복 못 하고 갇힘, 첫 기동 자동 위치 추정 모호 | 수정(홈 근처 우선·서 있을 때 감시·보정, PC·가짜 스캔 확인, 실기기 확인 필요) |
| T-51 | 사람이 로봇을 홈으로 옮기면 저장 자세가 어긋나 홈 근처 우선이 걸리지 않음 | 수정(PC 확인, 실기기 확인 필요) |
| T-52 | 6 cm 미만 벗어난 로봇 옆 노드가 열림, 이동 명령 거절 이유 불명, 감시 동작을 로그로 알 수 없음 | 수정(PC·시뮬 확인, Nav2 실패 원인은 로그 보강 뒤 판단, 실기기 확인 필요) |
| T-53 | 관리자 화면 '남은 거리'가 누적 주행 거리를 보여 줌 | 수정(PC·시뮬 확인) |
| T-54 | analyze_run 의 '알고리즘 변경' 줄에 변경이 없을 때 '-' 가 나오지 않음 | 수정(PC 확인) |
| T-55 | 대칭 자리에 놓고 켜면 저장 자세·홈 우선이 틀린 자세를 넣고 다시 저장함 | 수정(천장 카메라 후보 판정, PC·녹화 프레임·가짜 통합 확인, 카메라가 없으면 한계 그대로, 실기기 확인 필요) |
| T-56 | Nav2 구간 실패 뒤 위치 점검 예외로 경로 결과가 사라져 임무가 IN_PROGRESS 로 남음(R16-50) | 수정(PC 단위·가짜 통합 확인, 실기기 확인 필요) |
| T-57 | 세 대를 함께 띄우면 로봇이 천장 카메라 서비스를 3초 안에 찾지 못해 카메라 판정이 한 번도 안 됨 | 수정(대기 상한을 노드 생성 뒤 35 s 로, 응답 없으면 재요청. PC 확인, 실기기 홈·임의 자리에서 카메라 문의 모두 응답, 가장 늦은 응답 노드 생성 뒤 32.1 s). 탐색 지연(20~28 s) 자체는 미수정 |
| T-58 | 세 대가 같은 바퀴 명목값(0.027·0.0961 m)을 써 오도메트리가 로봇마다 어긋남(pinky3 직진 2.4% 짧음, 회전 ±1%) | 수정(로봇별 wheel_radius·wheel_separation, 등록부 → robot_remote → robot.launch.py → pinky_driver. PC 단위·전달 확인, 로봇 배포·런치 구성 확인, 실제 등록부에 세 대 값 입력(2026-11-24). 실기기 기동 로그·주행 확인 필요) |
| T-59 | 로봇 스택을 끄면 바퀴 모터 토크가 켜진 채 남음(두 번째 SIGINT 가 terminate 를 끊음, 통신 도중 KeyboardInterrupt 로 포트가 '사용 중'으로 남아 쓰기가 조용히 실패) | 수정(pinky_driver 종료 신호 처리, terminate 결과 검사·재시도. 실기기 --stop 10회·Ctrl-C 3회·단독 11회 토크 0, 2026-11-25. SIGKILL 은 남음) |
| T-60 | T-58 바퀴 값(스캔 맞춤 기준)이 줄자와 어긋남(확정값÷T-58 값: pinky1 +1.4 %, pinky2 +1.9 %, pinky3 −0.9 %) | 수정(등록부 바퀴 값을 줄자 기준으로: 0.02743·0.0966, 0.02735·0.0977, 0.02737·0.0983. 실기기 1 m × 3회 줄자÷odom 0.9990·1.0015·1.0011, 360도 회전 1±0.003 통과, 2026-11-26. 코드 변경 없음) |
| T-61 | 30분 왕복(T3)에서 pinky3 위치 추정이 B 통로 방향으로 0.2~0.4 m 밀려 벽 앞에서 NAV2_FAILED → SUSPENDED 1건, 같은 현상 1건 더(자동 회복) | 해결(범위: 원인은 Nav2 AMCL 반 칸 규약 + sigma_hit 기본 0.2. 1 cm 지도 test_map_v06b + sigma_hit 0.05 로 실기기 두 대 30분 왕복과 세 대 동시 7분에서 0.2 m 밀림·보류 0, 2026-11-28. 남은 치우침 약 +2 cm 는 라이다 제품 허용 오차 ±30 mm 범위 안의 크기로 보고 마무리(사용자 결정), 11-26 의 40 cm 밀림은 이 수정으로 해결한 것으로 처리(사용자 결정, 수정 뒤 재발 없음. 그날 스캔이 없어 크기 자체는 재현하지 않음). 로봇별 라이다 차이 약 2 cm 는 제품 허용 오차 ±30 mm 안이라 추가 검증하지 않음. 세 대 15분 이상 주행은 확인 필요) |
| T-62 | 스택 종료 때 pinky_driver 가 종료 코드 1('process has died', RCLError publisher's context is invalid)로 끝남(T-59 남은 것) | 수정(종료 중 RCLError 만 정상 종료로 받음. 단위 2건, 실기기 바퀴 안 도는 기동·--stop 세 대 × 5 = 15회 모두 'finished cleanly'·토크 0, 2026-11-26) |
| T-63 | 2차 연동 R2.5: H3 바닥의 서빙 팔 앞(A5)에서 Nav2 가 막혀 NAV2_FAILED 를 돌려준 뒤, 관제의 다음 경로가 장애물 3 cm 앞 그 자리에서 제자리 회전(모서리 반경 약 8.1 cm) | 수정(NAV2_FAILED 직전 진행 방향 띠가 20 cm 안이면 반대쪽으로 5 cm 물러남, 단위 7건. 같은 날 A5·C3·B5 를 5 cm 왼쪽으로. 경량 시뮬은 Nav2 를 거치지 않아 재현 못 함, 실기기 재실험 확인 필요) |
| T-64 | 후진 도킹(v06)에서 도킹 서버가 D1_STOP 은 180° 돌아 도크 반대로 후진(20 cm 앞 테이블에서 뒤 라이다 정지), H2 는 제자리 회전 20 s 뒤 시간 초과(3/3) | 수정(후진 도킹이면 도킹 서버에 넘기는 도크 자세 방향을 +180°. opennav_docking 1.3.13 소스 대조로 원인 확정, PC 에서 실제 docking_server + 가짜 로봇으로 D1·H2 각 2회 성공 확인. 실기기 확인 필요) |
| T-65 | 배터리 하한(25 %) 아래 로봇이 홈 밖에 서 있으면 임무가 없어도 그 자리에 계속 섬(실측 지도), 하한 아래에서는 GO_HOME 도 '배터리' 로 거절 | 수정(임무 없이 홈 밖에 선 로봇은 하한 미만이면 스스로 홈 RETURN_HOME low_battery=.., 진행 중 임무는 끝낸 뒤 홈, GO_HOME 은 받고 다른 노드 MOVE_TO_VERTEX 는 거절. 단위 6건, 경량 시뮬 v06 2건·proto demo. 실기기 확인 필요) |
| T-66 | 배터리가 5 % 아래로 내려가도 알릴 기준이 없음(진행 중 임무도 계속) | 수정(같은 날 넣은 임무 보류·홈 복귀는 철회(사용자 결정), 코드 삭제. 5 % 미만 관리자 알람 CRITICAL_BATTERY 만 남김: 이력은 내려갈 때 1회, 30 % 충전 뒤 다시 내려가면 또 1회. 단위 5건, 경량 시뮬 1건. 실기기 확인 필요) |
| T-67 | 보고 배터리가 25 % 경계에서 오르내리면 하한(새 임무 금지·홈 복귀)이 켜졌다 꺼졌다 함(충전소에서 25 % 위로 읽히면 바로 임무를 받아 나가는 반복 가능) | 수정(배터리 낮음 상태: 25 % 미만에서 켜고 30 % 이상(battery_resume)에서 끔, 거절 문구에 해제 기준. 단위 4건, 경량 시뮬 24→27 미배정·31 배정. 실기기 확인 필요) |
| T-68 | 공유기가 잠깐 끊긴 뒤 pinky1·pinky3 가 Wi-Fi 를 하나도 찾지 못해 공유기에 다시 붙지 못함(무선 드라이버 brcmfmac 검색 오류 -52 반복) | 종결(2026-12-05, 사용자 판정: Pinky 내장 Wi-Fi 의 성능 한계). 검색 실패는 기록으로 확인, 재부팅으로 회복. 코드 수정 없음. 시험 중 공유기가 끊기면 로봇 전원을 껐다 켬 |
| T-69 | 실측 지도에서 재배정·취소·REASSIGN 으로 임무를 놓은 로봇과, 임무 없이 길을 비켜 준 로봇이 홈으로 돌아가지 않고 통로에 남음(구간 중간에 선 채 heading 이 남기도 함) | 수정(실기기 확인 필요). 임무를 놓은 로봇은 홈으로(구간 중간이면 앞 노드를 거쳐), 홈이 쉬는 자리인 로봇은 비켜 준 뒤 홈으로. 관리자 이동 명령으로 세운 로봇·RESUME 은 그대로. 단위 6건(수정 전 4 실패), 경량 시뮬 v06b demo 2회 모두 세 대 홈·중단 0, proto demo 회귀 통과. 보완: 끊긴 로봇·팔 작업 중 로봇은 복귀를 미뤘다가 풀리면 보냄(단위 2건 추가, demo 1회) |
| T-70 | analyze_run 의 '통행 허가 대기'가 버려진 요청을 나중의 무관한 허가와 짝지어 길게 나옴(demo3 79.4 s, 실제 최장 16.0 s) | 수정(로봇마다 열린 요청 하나, 새 임무·새 계획·비켜 서기·경로 실패·정지에서 버려진 요청으로 따로 셈. 단위 2건, 지난 실행 5개 다시 집계) |
| T-71 | 조리(COOK) 임무를 CANCEL_TASK 해도 진행 중인 조리 팔 작업(cook_arm_a·b, cook_cell)을 취소하지 않고 자원만 풀어, 다음 COOK 이 움직이는 팔에 새 목표를 보낼 수 있음 | 수정(실기기 확인 필요). 취소를 보내고 결과(최대 10 s)까지 팔을 놓지 않음. 단위 2건, fake 구동부 두 팔 CANCELED |
| T-72 | cook_arm_driver 를 끄면(SIGINT) 실행 중인 작업 스레드가 멈추지 않아 정지 뒤 다음 자세 명령이 나갈 수 있음 | 수정(실기기 확인 필요). 종료 플래그로 작업을 멈추고 2 s 기다린 뒤 한 번 더 세움. 단위 1건, fake 구동부 SIGINT 6 s 안에 정상 종료. 22·23 실행의 SIGINT 무시는 부장의 기동 방식 때문 |
| T-73 | 실측 지도에서 이동(MOVE) 임무를 취소해도 남은 대기 목적지(pending_goal)로 다시 출발할 수 있음(R16-01 의 MOVE 잔여분) | 수정. 취소 때 대기 목적지·양보 표시를 지움. 단위 1건(수정 전 로봇이 B1 로 감) |
| T-74 | cook_arm_driver 가 speed 파라미터를 두 번 선언해 speed 를 0 이 아닌 값으로 주면 기동 실패 | 수정. 한 번만 선언. 단위 1건, fake 구동부 speed:=50 기동 확인 |
| T-75 | 천장 카메라 기본 장치 /dev/video0 이 이 PC 에서는 노트북 내장 웹캠이라 판정 노드가 엉뚱한 화면으로 답할 수 있음 | 수정(실기기 확인 필요). 기본값을 천장 USB 카메라 by-id 경로로, 장치 이름이 HD Webcam 이면 열지 않음. 단위 2건. v06b 기준 화면이 없어 NO_REFERENCE 인 것은 그대로 |
| T-76 | scripts/stop_all.sh 가 명령줄 문자열만으로 꺼서 다른 세션의 벤치·배포·RViz·다른 프로젝트 Nav2 까지 끄고, INT 3 s 뒤 -9 로 로봇 쪽 정지보다 먼저 죽일 수 있음 | 수정. 같은 ROS_DOMAIN_ID 의 frybot_bringup 런치(선택: run_id)와 그 자손만, SIGINT 20 s 대기 뒤 단계적으로. 시뮬 2회·PC 시험 2회 남은 프로세스 0 |
| T-77 | 조리 팔 작업에 관제 쪽 시간 제한이 없어 Master 가 없거나 결과가 오지 않으면 COOK 이 조용히 멈춤 | 수정. 계획 시간 × 3(최소 120 s)을 넘으면 취소하고 보류(SUSPENDED ARM_TIMEOUT)·알람. 단위 1건(수정 전 실패) |
| T-78 | 관리자 매장 명령 SET_TABLE·END_USE 에 숫자가 아닌 target 이 오면 int() 의 ValueError 가 central_control 서비스 콜백 밖으로 나감(A-5, R16-11) | 수정. 없는 테이블·숫자 아님·SET_TABLE 값 오류는 (False, 안내 문구), 콜백은 입력 오류를 실패 응답으로. 단위 18건(수정 전 12건 실패) |
| T-79 | 취소된 COOK 이 받는 곳 칸(slots)을 돌려주지 않아 다음 COOK 이 칸을 기다림(R16-05) | 수정. 조리 작업이 잡은 칸을 기억해 취소 때 반환. 내놓기(PLACE_HANDOFF)를 보낸 뒤 취소면 접시가 있을 수 있어 칸 유지·COOK_SLOT_KEPT 기록. 단위 2건(수정 전 실패) |
| T-80 | [안전] 조리 팔 구동부·Master 가 /fms/heartbeat 를 보지 않아 관제가 죽거나 끊겨도 팔 작업이 계속됨 | 수정. 생존 신호 감시(fms_timeout 3 s, 정지 목록의 팔 이름). FMS_LOST·E_STOP 으로 끝냄, 정지 중 새 목표 거절, 받은 적 없으면 경고 한 번. 단위 4건·가짜 구동부 통합. 실기기 확인 필요 |
| T-81 | [안전] 조리 팔·서빙 팔 구동부가 거의 동시에 온 두 번째 목표를 받아 앞 작업 뒤에 실행 | 수정. 목표 수락 때 작업 잠금을 기다리지 않고 잡음(검사·획득 한 번에). 단위 3건·통합 1건 |
| T-82 | [안전] 서빙 팔 구동부가 /fms/heartbeat 를 보지 않아 mobile_controller 가 죽으면 비상 정지가 팔에 닿지 않음(B-1, R16-26) | 수정. T-80 과 같은 감시(정지 목록의 자기 robot_id). 단위 3건·가짜 팔 통합(보내던 쪽을 죽인 뒤 E_STOP·FMS_LOST). 실기기 확인 필요 |
| T-83 | 도킹 중 라이다 정지·스캔 끊김을 남은 거리와 관계없이 도착으로 침(B-2, R16-21) | 수정. 남은 거리 > dock_arrive_tol(0.04 m)이면 DOCK_BLOCKED 로 경로 실패, 관제는 재시도 뒤 보류. 2 mm·31 mm 는 도착 유지. 단위 5건. 실기기 확인 필요 |
| T-84 | 전체 비상 정지가 없음(A-4, R5-2) | 추가. ESTOP ALL·RESUME ALL(로봇 전원 정지 + 조리 팔 작업 취소·조리 보류, 정지 목록에 조리 팔 이름), 관리자 화면 버튼. 단위 3건·경량 시뮬 1회 |
| T-85 | RESUME 직후 로봇이 옛 정지 목록으로 새 경로를 E_STOP 으로 끝내 재시도 1회를 씀(A-12) | 수정. 풀린 로봇의 E_STOP 결과는 재시도 횟수 없이 0.5 s 뒤 재계획, 정지·해제 명령 직후 생존 신호 즉시 발행. 단위 2건, 경량 시뮬에서 실제 발생·처리 확인 |
| T-86 | 관제가 임무 요청을 거절하면 오류 로그만 남고 음식 READY·테이블 COLLECTING/ASSIGNED 에 머묾(A-6, R16-10) | 수정. 거절을 Restaurant 로 전달: GUIDE 는 안내 실패·테이블 반환, COOK 은 그 음식 취소, SERVE·COLLECT 는 그대로 두고 30 s 마다 다시 요청. 관리자 알람 TASK_REJECTED(재요청 접수·취소 때 해결), 기록 TASK_REJECT. GUIDE_RETABLE 거절도 같은 길. 단위 6건, 경량 시뮬 1회 |
| T-87 | 양보를 마친 로봇이 "양보 중"(yield_to)으로 남아 상대가 기다림, 보류·끊긴 로봇을 4 s 뒤 빈다고 계획(A-11, R5-12·D3) | 수정. 새 경로 채택 때 양보 상태 정리, T-24 대기는 실제로 물러나는 상대에만, 끊긴·보류 로봇은 비킬 때까지 점유. (나) R5-13 은 벤치가 나빠져 되돌림. 단위 4건, 30씨앗 벤치 6조건, 경량 시뮬 A·B |
| T-88 | 퇴식구(막다른 D1_STOP)에서 나온 로봇이 D1_IN 에 서고 두 출구 A1·B1 을 D1_STOP 을 기다리는 임무 로봇이 막아 셋 다 멈춤(작업 지시 28 10.7, 실행 13) | 수정. 나갈 길 없는 임무 없는 로봇이 있으면 같은 진입 구역에서 그 막다른 곳을 기다리는 임무 로봇을 그 로봇의 홈 길 밖으로 물러나게 함(임무 유지, 음식 실은 로봇도). 예방안(구역 밖 대기)은 벤치가 나빠져 넣지 않음. 단위 3건, 30씨앗 6조건·--check 같음, 경량 시뮬 A·B |
| T-89 | `mobile_controller` 를 경로 주행 중 끄면(stop_all, SIGINT) 경로 스레드가 닫힌 컨텍스트에 0 속도를 내다 `RCLError` traceback, 종료 때 0 속도·자세 저장이 신호 길에서 빠질 수 있음(작업 지시 29 B-3) | 수정. 종료 중 RCLError 만 받고, 종료로 끝난 경로는 성공 보고 안 함, 종료 정리(0 속도·자세 저장·요약)를 `_on_exit` 로 모음. 단위 7건, 경량 시뮬 정지 시험 전후 traceback 1 → 0. 실기기 확인 필요 |
| T-90 | 대역 `ai_server` 가 필수 키가 빠진 UDP 프레임 하나에 KeyError 로 수신 루프 전체가 끝남(작업 지시 29 C-1, R16-43) | 수정. 프레임 단위로 받아 그 프레임만 버리고 오류 종류마다 10초에 한 번 경고. 단위 8건(수정 전 6 실패) |
| T-91 | 관리자 화면 명령 버튼을 길게 누르거나 확인 대화상자를 0.8초 넘게 띄우면 같은 명령이 두 번 감(작업 지시 29 C-5a, R16-40) | 수정. 포인터는 pointerdown 에서만 보내고 그 누름의 click(detail ≥ 1)은 버림, 키보드 click(detail 0)은 보냄. 헤드리스 Chrome: 확인 1초 뒤 수락 2회 → 1회 |
| T-92 | 관리자·테이블·손님 화면이 서버 값 일부를 `esc()` 없이 innerHTML 에 넣음(작업 지시 29 C-5b, R16-41) | 수정. 서버 문자열에 esc, 좌석 합계는 숫자로. 헤드리스 Chrome 주입 시험에서 실행 0회·글자로 표시 |
| T-93 | 셸의 `FRYBOT_MAP_ID` 가 실측 지도면 `gazebo.launch.py` 의 로봇 출발 위치·관제가 그 지도로 뜸(작업 지시 29 C-5c, R16-44) | 수정. Gazebo 런치는 가상 매장 전용이라 `map_id` 를 proto 로 고정해 넘김. 런치 함수 평가로 전후 확인 |
| T-94 | DB 저장이 `INSERT OR REPLACE` 라 다른 유니크 인덱스 위반 때 기존 행을 지우고 넣음(작업 지시 29 C-7, R16-14) | 수정. 기본 키 충돌만 갱신(ON CONFLICT DO UPDATE), 그 밖 위반은 IntegrityError → central_control 이 오류 로그와 `DB_REJECT` 기록. 단위 5건(수정 전 3 실패), proto demo DB 행 같음 |
| T-95 | 도킹 구간 실패(DOCK_BLOCKED·REJECTED·FMS_RESTART·E_STOP) 뒤 재시도 경로가 도크 한 노드(['D1_STOP'])가 되어 로봇이 도킹이 아닌 일반 구간으로 도크에 들어감(작업 지시 30, R05-01·R05-18) | 수정. 관제는 도크로 들어가다 선 로봇을 도크 앞 노드에서 다시 출발(DOCK_REENTRY), 로봇은 도크 한 노드 경로를 서서 돌려줌(DOCK_NO_ENTRY). DOCK_BLOCKED 로그에 라이다 거리·허용 거리. 단위 19건(새 13건 수정 전 실패), 모의 주입 v07(D1_STOP·H1~H3), 실기기 확인 필요 |
| T-96 | 전체 재개(RESUME ALL)가 ESTOP ALL 전의 개별 정지·일시 중단 로봇과 다른 사유(NO_PROGRESS 등) 보류 임무까지 풀고, 전체 정지 중 개별 RESUME·RETRY_TASK 가 통과함(작업 지시 31, R05-03·R05-04) | 수정. ESTOP ALL 이 새로 세운 로봇·E_STOP 으로 보류한 임무만 기억해 되돌리고, 남은 것은 응답·기록·관리자 화면에 표시. 전체 정지 중 개별 RESUME·RETRY_TASK 는 거절(CMD_REJECT). 단위 11건(수정 전 6 실패), 경량 시뮬 v07, 실기기 확인 필요 |
| T-97 | 전체 재개(RESUME ALL)가 보류된 조리를 자동으로 다시 시작해 멈춘 공정을 처음부터 다시 보냄(젓기면 주걱을 놓는 grab 부터), 정지 중 도착한 성공 결과를 버려 끝난 공정을 다시 보냄, 늦은 취소 결과가 재개한 조리를 덮음(작업 지시 32, R05-05·R05-06·R05-07) | 수정. RESUME ALL 은 조리를 보류(E_STOP)·자원 유지로 두고 사람이 확인 뒤 RETRY_TASK·CANCEL_TASK. 정지 중 성공은 공정 번호에 반영, 정지 결과 전 RETRY_TASK 거절(최대 10초). 단위 9건(수정 전 6 실패), PC 통합(가짜 팔 2대+Master), 경량 시뮬 proto, 실기기 확인 필요 |
| T-98 | 관리자 화면 통합 관제 머리줄 "테이블 N/6 이용" 이 관제 상태(AVAILABLE 아님)만 세어, 자리 점유 카메라가 사람을 보는 테이블(2·4번 인형)이 빠짐(작업 지시 34, 실기기 시험 중 사용자 요청) | 수정(admin.html 만). 이용 수 = 상태가 AVAILABLE 아님 또는 유효한 자리 점유 관측에 사람 있음, 테이블 현황에 "사람 있음(카메라) N". 떠 있는 관제에서 /api/state 와 대조(4/6, 카메라 3), 화면 캡처 |
| T-99 | 조리 팔 구동부가 관제 생존 신호가 살아 있는데도 FMS_LOST 로 작업을 멈춤(실기기 통합 시험 3의 2회차 볶음밥 젓기, 작업 지시 35 A) | 수정(cook_arm_driver). 타이머·생존 신호 구독을 각자 상호 배타 콜백 그룹으로, 관절값 발행은 잠금을 기다리지 않음, 수신 간격 1 s 초과 경고·작업 끝 최대 간격 로그. 단위 2건(수정 전 실패), PC 통합(느린 가짜 팔 2대+Master) 볶음밥 FMS_LOST 0, 관제 정지 10 s 에서 3.7 s 뒤 멈춤. fms_timeout 은 그대로 3 s. 실기기 확인 필요(팔 Pi 재배포 전) |
| T-100 | 출발 전에 실패한 경로(팔 접기 ARM_OFFLINE)로 보류된 임무를 취소하자 로봇이 홈(H1)에서 B5 쪽으로 약 15 cm 나갔다가 다시 도킹(3차 연동테스트 1회차 B-13, 작업 지시 36) | 수정(fleet_core `on_route_result`). 재시도하지 않는 실패에서 보고 위치가 출발 노드에서 off_node_dist 안이면 heading 을 지우고 허가한 노드 락을 풂. 단위 5건(수정 전 4 실패), 경량 시뮬 v07 취소 뒤 이동 0.0 cm·복귀 경로 없음(수정을 끈 실행은 B5 에서 시작하는 복귀 경로). 실기기 확인 필요 |
| T-101 | 허가 직후·출발 전에 비상 정지(또는 일시 중단)된 로봇이 취소·재개 뒤 새 임무를 받으면 경로가 허가만 받은 노드(B5)에서 시작해 락도 허가도 없이 그 노드로 감. 재시도 이유(REJECTED 등)·해제 직후 E_STOP·ESTOP→RESUME 도 재시도 경로가 그 노드에서 시작(작업 지시 36 4절, 작업 지시 37) | 수정(fleet_core). T-100 판정을 `_settle_on_node` 로 모아 `_start_move` 에서도 부름(위치 보고가 오래됐거나 위치 추정 중이면 판정 안 함, 몸이 걸친 노드 락은 남김). 단위 10건(수정 전 7 실패), 경량 시뮬 v07 정지→취소→재개→새 임무 경로 H1 시작·허가 뒤 이동(수정을 끈 실행은 `['B5']` 경로로 허가 없이 이동), demo 완료 10/중단 0. rush 판정 같음(ccbs 5개 조합 수치만 바뀜). 실기기 확인 필요 |
| T-102 | 안내 로봇이 테이블 정지 노드(B2)에 도착(GUIDE ARRIVED)하자마자 테이블이 이용 중(IN_USE)이 되어, 자리 점유 0 인데도 테이블 메뉴가 열리고 주문이 받아져 COOK(웍질)이 시작됨. 3차 촬영 SEATED 16:38:24.719 → ORDER 16:38:25.268 → COOK_STEP 16:38:25.377 KST(편집장 요청) | 수정(restaurant). 도착 뒤 테이블은 ASSIGNED(착석 확인 대기)로 두고, 도착 뒤 받은 자리 점유 '사람 있음'이 `occupancy_hold_sec`(3초) 넘게 끊김 없이 이어지거나 관리자 `SEAT_CONFIRM` 이 와야 IN_USE. 확인 전 주문은 거절(`ORDER_REJECT` seat_unconfirmed). 테이블 화면은 "자리에 앉아 주세요", 관리자 화면에 착석 확인·이용 종료 버튼. 새 단위 7건(수정 전 7 실패), 전체 459 passed, rush 판정·수치 같음. 경량 시뮬 demo(proto·v07)·관측 없음+관리자 확인 통과(12-06). 화면 표시·실기기 확인 필요 |
| T-103 | 기본 플래너를 ccbs 로 바꾸자 rush·normal 판정 실패(의도된 대기 21초). CCBS 공동 계획의 16%가 같은 충돌을 되풀이하다 탐색 상한에 걸려 혼자 계획한 SIPP 로 넘어감(출발 노드 제약을 하위 SIPP 가 grace 로 무시, 충돌 판정과 제약 범위 불일치) | 수정(planners/ccbs.py 신규, sipp `start_limit`, cbs.py 는 순수 CBS 로 다시 씀, ccbs 대기 상한 벌점 + 20초 넘는 대기 해 거절). 공동 계획 성공 789/937 → 932/932, 가상 매장 6조건·v07 30회 ccbs 모두 통과. 기본 플래너 ccbs. 경량 시뮬 demo(proto·v07) 완료 10/중단 0. 실기기 확인 필요 |

## 구성 변경 이력

| 날짜 | 변경 |
|---|---|
| 2026-11-12 | 손님 안내 후진 주행, 양보 시 후진으로 비켜 서기 |
| 2026-11-18 | State Diagram v4(V0.04)에 맞춤: 음식 상태 `LOADED` 추가, 서빙 임무 이벤트 `SERVING`(적재 뒤 테이블행 첫 구간 통과 시) 추가, 조리 작업 스냅샷에 v4 상태 `state`(`WAIT_ARM`·`PROCESS`·`HANDOFF`·`DONE`·`CANCELED`) 추가. 방문·테이블은 v4에 정의가 없어 그대로(작업 지시서 W2) |
| 2026-11-18 | 로봇 등록부를 `~/.config/frybot/robots.yaml`로 옮기고 패키지에는 `robots.example.yaml`만 둠 (T-30) |
| 2026-11-18 | 모의 로봇을 `frybot_control/mock_fleet.py`로 합침(`fleet_bench`, `replay_run` 공용). `fleet_bench`에 실행 시간 모델·흔들림·계획 속도·기준선 비교·통과 판정·실측 지도 이동 명령(`moves`) 추가. 기존 모델에서 수치는 그대로(작업 지시서 W3) |
| 2026-11-17 | 손님 추적 토픽 `/frybot/guest_track`, 팔 상태 토픽 `/fleet/arm_status`, 관리자 명령 `PAUSE` 추가 (T-28) |
| 2026-11-12 | 가운데 4인석(3·4번) 시계 방향 90° 회전 |
| 2026-11-12 | 기본 조합 `min_cost_eta_rh` + `sipp`로 변경 |
| 2026-11-12 | AMR 대수 `robots:=N`(1~7)로 확장 가능, 조리 팔은 고정 |
| 2026-11-12 | Open-RMF 비교용 플래너 `rmf`, `rmf_nego`와 스케줄러 `rmf_task` 추가(도우미 빌드 시에만 등록, 기본값 영향 없음) |
| 2026-11-12 | 노드 2개 추가((50,37), (52,62)), 테이블별 안내 지점과 서빙·회수 지점 분리. 3번: 안내 (86,24)·(86,76), 서빙 (70,24)·(70,76). 4번: 안내 (134,24)·(134,76), 서빙 (118,24)·(118,76) |
| 2026-11-13 | 배정 스케줄러 이름 변경: `hungarian` → `min_cost`, `hungarian_eta` → `min_cost_eta`, `hungarian_eta_rh` → `min_cost_eta_rh`(옛 이름은 별칭으로 계속 사용 가능). 풀이 방식은 로봇 규모로 결정(T-12) |
| 2026-11-17 | 웹 화면을 GUI 화면 구성도 초안 v0.1에 맞춤: 관리자 다크 테마와 탭(통합 관제, 테이블·주문, 알람·이력, 설정), 키오스크 K1~K4, 테이블 주문 T1~T5. `/api/events` 추가. 기존 관제 기능(지도 선택, 노드 이동, 알고리즘 교체, 비상 정지)은 유지. 설계에 있으나 데이터가 없어 빠진 것: 로그인, Replay, 3D 지도, 카메라 영상, 일시 중단, 도착 예정 시각, 직원 호출, 가격 |
| 2026-11-17 | 외부 저장소 의존 제거: 로봇 모델을 `frybot_description`으로, Pinky 드라이버를 `frybot_mobile`(`pinky_driver`, `pinky_battery`)로 복사. `pinky_pro`, `mycobot_ros2` 없이 빌드·실행. 로봇 쪽은 실기기 확인 대기(`drivers:=pinky_pro`로 되돌림) |
| 2026-11-14 | Confluence 최신 설계 반영(System Architecture v17 맵 구성도·경로 그림, 기기별 상태 흐름 V0.07). 아래 "Confluence 반영 (2026-11-14)" 참고 |
| 2026-11-14 | 로봇 탑재용 패키지 `frybot_mobile` 신설. AMR 제어기(`frybot_sim/amr_node.py` → `frybot_mobile/mobile_controller.py`)와 Nav2 설정(`frybot_bringup/config/nav2_amr.yaml` → `frybot_mobile/config/nav2_store.yaml`)을 옮김. 실기기용 `robot.launch.py`, `real.launch.py`, `export_map` 추가([REAL_ROBOT_GUIDE.md](REAL_ROBOT_GUIDE.md)). `pinky_pro`는 외부 저장소라 수정하지 않음 |
| 2026-11-14 | 정밀 도킹 추가: Nav2 도킹 서버(`opennav_docking`)와 아루코 마커 인식 노드(`frybot_mobile/aruco_dock_detector.py`). 충전소·음식 수령·퇴식구는 벽면 마커 기준, 테이블 정차 위치는 지도 좌표 기준으로 도킹. Gazebo 월드에 마커 6개 표시. T-16 참고 |

### Confluence 반영 (2026-11-14)

출처: Confluence "프로젝트 설계"의 System Architecture(v17, 2026-11-13), State Diagram V0.02, 기기별 상태 흐름 V0.07.

| 항목 | 이전 | 반영 후 |
|---|---|---|
| 테이블 번호 | 왼쪽 위부터 1~6 | 조리 구역에서 가까운 순: 1 오른쪽 위, 2 오른쪽 아래, 3 가운데 오른쪽, 4 가운데 왼쪽, 5 왼쪽 위, 6 왼쪽 아래 |
| 테이블 크기 | 2인석 14×12, 4인석 14×26(90° 회전) | 모두 12×12, 4인석은 의자가 좌우에 2개씩 |
| 통로 | 위·아래 통로 폭 24 cm(중심선 y=24, 76), 연결 통로 26×28 | 폭 32 cm(중심선 y=28, 72), 연결 통로 26×12 |
| 정차 위치 | 통로 중심선 위. 3·4번은 안내 지점과 서빙·회수 지점이 다름 | 테이블 앞 전용 지점(좌석 구역에서 11 cm, 통로 중심선에서 5 cm 들어간 곳). 안내·서빙·회수가 같은 지점. 4인석은 위·아래 양쪽 |
| 손님 응대 위치 | 입구 바로 안쪽 (22,8), 손님은 문 밖 | 충전대 1 앞 (22,20), 손님은 입구 안쪽 (22,6) |
| 비켜 서는 곳 노드 | (86,6)·(101,6), 15 cm 간격이라 동시에 못 씀 | (88,6)·(114,6), 동시에 사용 가능 |
| 팀이 추가했던 노드 | (50,37), (52,62)와 연결선 | 삭제(회전한 4인석 옆을 지나던 지름길이라 새 배치에서는 불필요) |
| RViz | 매장·로봇 모델만 표시 | Nav2 주행(`drive:=nav2`)일 때 로봇마다 `Nav2 pinkyN` 그룹 추가: 지역 코스트맵, 전역 코스트맵(1번 로봇만 켜짐), 풋프린트, 라이다, Nav2 경로 |
| 기기 상태 | Task Manager 고유 이름만(TO_PICKUP, LOADING 등) | 공통 STATE 14종·ERROR 11종(`device_state.py`)을 함께 보고. 관제 화면 AMR 표와 조리 팔에 표시 |

- 맵 구성도에는 테이블의 가로 위치와 정차 위치 치수가 없어 그림에서 읽은 값입니다(테이블 중심 x = 54, 74, 128, 134). 가운데 오른쪽 테이블(3번)과 벽 쪽 테이블(1·2번)의 정차 위치는 같은 세로줄 x=131에 두었습니다.
- 정차 위치는 그림(테이블에서 약 6 cm)보다 통로 쪽인 11 cm입니다. 이유는 T-15 참고.
- 3번 테이블 오른쪽 세로줄은 x=150에서 153으로 옮겼습니다(T-15).
- 퇴식구는 맵 구성도에 여전히 없어 조리 구역 가운데 (183,50) 가정을 유지했습니다.
- 기기 상태 중 `INITIALIZING`, `RECOVERY_CHECK`, `OUT_OF_SERVICE`와 오류 코드 `ERR_002`~`ERR_007`, `ERR_009`는 코드표에만 있고 아직 발생시키는 로직이 없습니다.
- 반영하지 않은 것: 매장 상태(S0 준비·영업·마감), 이동 로봇 이름 `FrybotMobile`(코드는 `pinkyN` 유지), 문서에서 "미정"으로 남긴 항목(주문 취소, AMR 부족 시 우선순위, 익힘 최종 판단, 기준값 N).
- 검증(오프라인): `normal`·`rush`·`bottleneck` 각 3회 모두 완료(`min_cost_eta_rh` + `sipp`). 주문→전달 평균 103.9 / 128.9 / 151.0초, 최소 간격 0.16 m.
- 검증(Gazebo): `rush` 1회(화면 켠 상태, RViz 포함) 20개 임무 완료, 모든 테이블 이용 가능·모든 AMR 복귀. 직접 주행 전환 8회(비켜 서는 곳 (114,6)·(114,28) 6회, 대기 위치 2회, 3번 테이블 정차 위치 1회). 소요 1,277초, 주문→전달 평균 407.6초로 여전히 느림(화면을 켠 실행이라 헤드리스 563초와 직접 비교 불가).
- `docs/ALGORITHM_*.md`의 수치는 이전 배치 기준이며 새 배치로 다시 측정하지 않았습니다.

---

## T-58 세 대가 같은 바퀴 치수를 써 오도메트리가 로봇마다 어긋남

- **증상:** MT-3 바닥 검사(runs/20261124_03_motor_floor_3robots, 2026-11-24)에서 정지 스캔 맞춤(ICP)으로 잰 실제 이동과 엔코더(명목값 환산)가 로봇마다 달랐다. 같은 로봇 안의 반복 편차는 ±0.2%(직진)·±0.1%(회전)로 작아 보정할 수 있는 크기다.

  | 로봇 | 직진 라이다÷엔코더 | 360도 회전 실제÷엔코더 |
  |---|---|---|
  | pinky1 | 1.0022 | 1.0104 |
  | pinky2 | 0.9945 | 0.9951 |
  | pinky3 | 1.0235 | 0.9916 |

- **원인:** `robot.launch.py`가 세 대 모두에 `wheel_radius 0.027`, `wheel_separation 0.0961`을 고정으로 넘겼다. 로봇마다 바퀴(타이어) 지름과 접지 간격이 다르다. `pinky_driver`의 속도 명령 → RPM과 오도메트리는 같은 두 파라미터를 쓰므로(pinky_driver.py `twist_callback`, `update_and_publish`), 한 곳만 바꾸면 둘이 함께 맞는다.
- **수정(2026-11-24, MT-4):** 로봇별 값을 등록부에서 받아 끝까지 넘긴다. 값이 없으면 예전과 같다.
  - 등록부 로봇 항목의 선택 키 `wheel_radius`, `wheel_separation`(m) → `robot_remote.launch_script`가 `robot.launch.py wheel_radius:=… wheel_separation:=…`로 넘김(숫자가 아니면 기동 전 오류). `real.launch.py` 원격 기동도 같은 `robot_remote`를 거친다.
  - `robot.launch.py`의 새 인자 `wheel_radius`, `wheel_separation`(기본 빈 값 = 명목값). 명목값에서 10% 넘게 벗어나거나 숫자가 아니면 `ValueError`로 런치가 멈춘다(경고 뒤 기본값으로 뜨면 틀린 오도메트리로 주행하므로 멈추는 쪽을 택함). 기동 로그에 `[pinkyN] wheel_radius … m, wheel_separation … m (robot value|nominal)` 한 줄.
  - 넣을 값(반지름 = 0.027 × 직진 비, 간격 = 0.0961 × 직진 비 ÷ 회전 비): pinky1 0.02706·0.0953, pinky2 0.02685·0.0960, pinky3 0.02763·0.0992.

  수정 전(`robot.launch.py` `driver_actions`):

  ```python
          Node(package='frybot_mobile', executable='pinky_driver',
               parameters=[{'wheel_radius': 0.027,
                            'wheel_separation': 0.0961,
                            'serial_port': motor_port}]),
  ```

  수정 후:

  ```python
          # [수정 2026-11-24] MT-4: 바퀴 치수를 인자로(예전 0.027, 0.0961 고정)
          Node(package='frybot_mobile', executable='pinky_driver',
               parameters=[{**(wheel or wheel_params('', '')),
                            'serial_port': motor_port}]),
  ```

  수정 후(`robot_remote.launch_script`):

  ```python
      # [수정 2026-11-24] MT-4: 등록부의 로봇별 바퀴 치수. 키가 없으면 넘기지
      # 않아 robot.launch.py 의 명목값(예전과 같음). 범위 검사는 robot.launch.py
      args.update(wheel_args(rid, cfg))
  ```

- **검증:** PC·런치 구성 확인(2026-11-24). 실기기 주행 확인 필요
  - 빌드: `colcon build --symlink-install --packages-select frybot_mobile frybot_bringup` 성공.
  - 단위(`frybot_mobile/test/test_wheel_geometry.py`, 6건 통과): 같은 엔코더 증분에서 보정값의 직진 거리 비가 MT-3 직진 비(±0.05%), 회전각 비가 회전 비(±0.1%)와 같음. 명목값이면 예전 식 그대로. 세 대 값 모두 속도 명령 → RPM → 1 s 엔코더 → 오도메트리가 명령(0.08 m/s, 0.5 rad/s)과 0.2% 안에서 같음(두 계산이 같은 파라미터를 씀).
  - 전달: 시험 등록부(비밀번호 없음)로 `robot_remote --dry-run` → pinky1~3 은 `wheel_radius:=… wheel_separation:=…`가 붙고, 키 없는 로봇은 붙지 않음, `abc`는 기동 전 오류(종료 코드 1). 실제 등록부(키 없음)로 만든 세 대의 기동 명령은 수정 전과 바이트 단위로 같음.
  - 런치 구성(`setup()`을 가짜 컨텍스트로 호출, PC와 세 로봇에 배포한 파일): 인자 없음 → `pinky_driver` 0.027·0.0961(nominal). 로봇 값 → 그 값(robot value). `27`·`abc` → 런치 멈춤. `drivers:=pinky_pro` → 값을 쓰지 않는다는 로그.
  - 기존 pytest: frybot_mobile 43 passed, frybot_control 31 passed. `fleet_bench --scenario rush --check`: 기본 조합(min_cost_eta_rh + sipp) 통과(관제 코드는 바꾸지 않음. cooperative_astar 3조합의 '의도된 대기 20초 1' 실패는 이번 변경과 무관).
  - 로봇 배포(`robot_remote --all --deploy`) 세 대 성공. 충전 중이라 로봇 스택·드라이버는 띄우지 않음(드라이버 기동은 모터 재부팅·토크 on).
  - 실제 등록부(`~/.config/frybot/robots.yaml`) 값 입력(2026-11-24, 사용자 지시로 기획 패널이 입력): 백업 `robots.yaml.bak_20261124_mt4`(권한 600), pinky1·2·3 에 두 키 6줄만 추가, yaml 비교로 다른 키 불변 확인. `robot_remote pinkyN --map-id test_map_v05 --discovery subnet --dry-run`의 기동 명령에 `wheel_radius:=… wheel_separation:=…`가 붙는 것 확인(`--all`은 기동에 쓸 수 없어 종료 코드 2, 로봇 이름을 하나씩 줌).
  - 로봇 기동 로그에서 적용 확인(`(robot value)` 줄, `pinky_driver`의 `Wheel radius:`): 미실시, 실기기 확인 필요.
  - 남은 확인: 보정 뒤 0.3 m 직진·360도 회전에서 라이다 대 odom 비율 1.000±0.003(실기기 확인 필요).

## T-59 로봇 스택을 끄면 바퀴 모터 토크가 켜진 채 남음 (MT-7 D)

- **증상:** 2026-11-25 MT-6 정리 때 pinky2 만 `torque_enable` 1(나머지 0). MT-7 B 재현(pinky2, 바퀴 안 돎)에서 전체 스택을 `robot_remote --stop` 으로 끄면 3/3 남음. robot_launch.log 의 pinky_driver 는 `terminate()` 안의 `time.sleep(0.1)`(dynamixel_driver.py 75·79줄)에서 `KeyboardInterrupt` 로 죽음(launch: `process has died, exit code -2`). 드라이버만 셸에서 `&` 로 띄워 INT·TERM·INT 두 번을 보내면 24회 모두 0 이라 재현 조건을 따로 찾아야 했음. 토크가 남으면 바퀴가 잠겨 손으로 밀기 어렵고 모터가 계속 전류를 써 발열·배터리 소모(다음 기동 때 모터 재부팅으로 풀림).
- **원인(확인, runs/20261125_05_mt7_d_torque/logs/D1_sigtest_pinky2.log):**
  - rclpy(Jazzy)의 신호 처리기는 SIGINT 를 받으면 컨텍스트를 내리고 그 전에 있던 Python 처리기도 부른다. `ros2 launch` 가 띄운 드라이버는 SIGINT 가 기본 처리(`default_int_handler`)라 신호마다 `KeyboardInterrupt` 가 주 스레드의 아무 줄에서 난다. 셸의 `&` 로 띄운 드라이버는 SIGINT 가 무시(SIG_IGN) 상태로 시작해 이 일이 없어서, 단독 시험에서 재현되지 않았다(같은 드라이버를 `SIG_DFL` 로 띄우면 재현).
  - (1) 두 번째 SIGINT: `stop_script()` 가 `pkill -INT robot.launch.py` 와 `pkill -INT lib/frybot_mobile`(드라이버 직접)을 보내고 launch 도 자식에게 SIGINT 를 다시 보내 드라이버는 두 번 받는다. 두 번째가 `terminate()` 도중이면 거기서 끊긴다. 단독(SIG_DFL)에서 두 번째를 0.01·0.04·0.07 s 뒤 보내면 6/6 토크 남음(0 RPM 뒤 sleep 에서 끊김), 0.10 s 면 한 모터만 꺼짐(루프 중간), 0.13 s 면 1/2 남음.
  - (2) 첫 SIGINT: 30 Hz 타이머의 다이나믹셀 읽기(BulkRead) 도중에 `KeyboardInterrupt` 가 나면 dynamixel_sdk 의 `port.is_using` 이 True 로 남는다. 그 뒤 `terminate()` 의 쓰기(0 RPM, 토크 끄기, LED)는 모두 `COMM_PORT_BUSY` 로 패킷을 보내지 않고 돌아오는데 결과를 검사하지 않아 몰랐다. strace 로 첫 SIGINT 뒤 직렬 쓰기가 0건인 것을 확인. 단독 SIGINT 한 번에도 10회 중 1회 남음. B 의 '토크 쓰기 뒤 sleep 에서 끊겼는데도 1' 1회가 이 경우.
  - SIGKILL(stop_script 의 4 s 뒤 `kill -9`, 수동 kill -9)은 정리 코드가 돌 수 없어 토크가 남는다(고칠 수 없음, 재기동 때 풀림).
- **수정(2026-11-25):** `frybot_mobile/pinky_driver.py` `main()`, `frybot_mobile/dynamixel_driver.py` `terminate()`. stop_script 는 바꾸지 않음(드라이버가 신호 횟수·시점과 무관하게 끝까지 정리하면 됨).

  수정 전(`pinky_driver.main`):

  ```python
      rclpy.init(args=args)
      node = None
      try:
          node = Pinky()
          rclpy.spin(node)
      except KeyboardInterrupt:
          pass
      # Pinky() 생성 중 예외가 나면 node 가 None 이라 아래에서 AttributeError
      finally:
          node.driver.terminate()
          node.destroy_node()
          rclpy.shutdown()
  ```

  수정 후:

  ```python
      signal.signal(signal.SIGINT, _ignore_signal)   # rclpy 가 넘겨 불러도 KeyboardInterrupt 없음
      rclpy.init(args=args)
      node = None
      try:
          node = Pinky()
          rclpy.spin(node)
      except (KeyboardInterrupt, ExternalShutdownException):
          pass
      finally:
          signal.signal(signal.SIGINT, signal.SIG_IGN)   # 정리하는 동안 신호 무시
          signal.signal(signal.SIGTERM, signal.SIG_IGN)
          if node is not None:                           # R16-29 도 막음
              if not node.driver.terminate():
                  node.get_logger().error(
                      'torque off failed on some motor (check torque_enable)')
              node.destroy_node()
          rclpy.try_shutdown()
  ```

  수정 전(`DynamixelDriver.terminate`):

  ```python
      def terminate(self):
          self.set_double_rpm(0, 0)
          time.sleep(0.1)
          for dxl_id in self.DXL_IDS:
              self.packetHandler.write1ByteTxRx(self.portHandler, dxl_id, self.ADDR_TORQUE_ENABLE, 0)
              self.packetHandler.write1ByteTxRx(self.portHandler, dxl_id, self.ADDR_LED_RED, 0) # LED OFF
          time.sleep(0.1)
          self.portHandler.closePort()
  ```

  수정 후:

  ```python
      def terminate(self, retries: int = 3) -> bool:
          self.portHandler.is_using = False     # 끊긴 거래가 남긴 '사용 중' 표시
          self.set_double_rpm(0, 0)
          time.sleep(0.1)
          ok = True
          for dxl_id in self.DXL_IDS:
              ok = self._torque_off(dxl_id, retries) and ok   # 결과 검사, 3번까지
              self.packetHandler.write1ByteTxRx(
                  self.portHandler, dxl_id, self.ADDR_LED_RED, 0)  # LED OFF
          time.sleep(0.1)
          self.portHandler.closePort()
          return ok
  ```

- **검증(2026-11-25, runs/20261125_05_mt7_d_torque):**
  - 빌드 `colcon build --symlink-install --packages-select frybot_mobile` 성공, frybot_mobile pytest 53 passed. 새 시험 `test/test_driver_shutdown.py` 5건(사용 중 표시가 남아도 토크 끄기, 실패 재시도, 계속 실패면 False, terminate 도중 자기 자신에게 SIGINT 를 보내도 끝까지 돎, Pinky() 실패 때 terminate 안 부름). 수정 전 코드로 돌리면 3건 실패 뒤 4번째에서 KeyboardInterrupt 로 시험이 중단됨.
  - 세 대 배포(`robot_remote --all --deploy`), 설치된 코드에 수정 반영 확인.
  - 실기기(관제 없음, cmd_vel 없음, 바퀴 안 돎), 끈 뒤 `mt1_regs.py` 로 torque_enable 읽음:

    | 종료 방법 | 로봇 | 횟수 | 토크 남음(수정 전) | 토크 남음(수정 후) | 종료 시간 |
    |---|---|---|---|---|---|
    | 전체 스택 → `robot_remote --stop` | pinky2 | 5 | 3/3 | 0/5 | 11.9~13.0 s(수정 전 12.4 s) |
    | 전체 스택 → `robot_remote --stop` | pinky3 | 5 | — | 0/5 | 12.6~15.6 s |
    | 전체 스택 → robot_remote 에 SIGINT(real.launch·Ctrl-C 와 같은 길) | pinky1 | 3 | — | 0/3 | 33.8~34.4 s(PC 의 robot_remote 가 끝날 때까지) |
    | 드라이버 단독(SIG_DFL) SIGINT 한 번 | pinky2 | 5 | 1/10 | 0/5 | |
    | 단독 SIGINT 두 번(0.04 s 간격) | pinky2 | 3 | 6/6(0.01~0.07 s) | 0/3 | |
    | 단독 SIGTERM | pinky2 | 2 | | 0/2 | |
    | 단독(셸 &, SIG_IGN) SIGINT | pinky2 | 1 | 0 | 0/1 | |

    수정 후 로그에 pinky_driver 의 KeyboardInterrupt·'torque off failed' 0건(launch 로그의 KeyboardInterrupt 12줄은 모두 pinky_battery).
  - 남은 것: 일부 종료에서 드라이버가 `RCLError: Failed to publish: publisher's context is invalid` 로 종료 코드 1(신호로 컨텍스트가 내려간 뒤 30 Hz 타이머가 한 번 더 발행). `finally` 의 정리는 그대로 돌아 토크는 0(위 표). 로그만 남는 문제라 이번에는 고치지 않음(2026-11-26 T-62 에서 수정). SIGKILL 은 여전히 토크가 남음. 실주행 뒤 종료는 MT-7 C 에서 확인.

## T-60 T-58 바퀴 값(스캔 맞춤 기준)이 줄자와 어긋남

- **증상:** HW 마무리 T1(2026-11-25, `runs/20261125_08_hwfinal_t1t2_b1`)에서 1 m 직진을 바닥 줄자로 재니 T-58 값의
  오도메트리가 로봇마다 달랐다. 같은 이동을 라이다로 재면 로봇마다 다른 쪽으로 치우쳤다(앞벽÷줄자 pinky1 +0.46 %,
  pinky3 −1.13 %). 줄자 기준으로 확정한 값과 비교한 T-58 값의 실제 어긋남(확정값÷T-58 값)은 pinky1 1.0137(+1.4 %),
  pinky2 1.0186(+1.9 %), pinky3 0.9906(−0.9 %)이다. 두 단계로 찾았다.
  - 11-25: 1 m 줄자를 로봇당 한 번 대략 읽은 줄자÷odom 1.0096·1.0108·0.9956(−0.4~+1.1 %)으로 1차 보정안을 냄.
  - 11-26: 1차 값으로 1 m × 3회를 mm 까지 읽으니 1.0042·1.0076·0.9948 로 아직 기준(1±0.003) 밖 → 2차 보정.
  - 근거 문서: docs/2026-11-24_MOTOR_PID_CHECK.md 12.2 "A3 추가"·"A3 확정".
- **원인:** T-58 은 정지 스캔 맞춤(ICP, B 통로, 0.3 m 직진)을 기준으로 바퀴 값을 정했다. 라이다로 잰 이동 거리에는 로봇마다
  다른 치우침이 있어 그것이 바퀴 값에 그대로 들어갔다. 2026-11-26 줄자 시험에서 잰 라이다÷줄자(1 m, 3회 평균):

  | 로봇 | 앞벽 직선 맞춤÷줄자 | ICP÷줄자 |
  |---|---|---|
  | pinky1 | 0.9989 | 0.9942 |
  | pinky2 | 0.9939 | 0.9873 |
  | pinky3 | 0.9914 | 0.9911 |

  치우침의 원인(라이다 거리 눈금, 장착 각, 통로에서의 ICP 맞춤)은 가르지 않았다(확인 필요).
- **수정(2026-11-26, 등록부만, 코드 변경 없음):** 줄자를 기준으로 반지름과 간격을 같은 비율로 바꿈(회전 보정 = T-58 의
  간격÷반지름 유지). 두 단계: 1차는 11-25 줄자 한 번 값, 2차는 1차 값으로 잰 1 m × 3회 평균.

  수정 전(`~/.config/frybot/robots.yaml`, 바퀴 줄만):

  ```yaml
    pinky1:
      wheel_radius: 0.02706
      wheel_separation: 0.0953
    pinky2:
      wheel_radius: 0.02685
      wheel_separation: 0.096
    pinky3:
      wheel_radius: 0.02763
      wheel_separation: 0.0992
  ```

  수정 후:

  ```yaml
    pinky1:
      wheel_radius: 0.02743     # ×1.0096 뒤 ×1.0042
      wheel_separation: 0.0966
    pinky2:
      wheel_radius: 0.02735     # ×1.0108 뒤 ×1.0076
      wheel_separation: 0.0977
    pinky3:
      wheel_radius: 0.02737     # ×0.9956 뒤 ×0.9948
      wheel_separation: 0.0983
  ```

  백업은 `robots.yaml.bak_20261126_wheel`(1차 전)·`_wheel2`·`_wheel3`·`_wheel4`(로봇별 2차 전), 권한 600.
- **검증(2026-11-26, `runs/20261126_01_hwfinal_wheel_verify/report.md`):**
  - 방법: 로봇을 B1 에 +x 로 놓고 1.0 m 를 0.08 m/s 로 3번 전진(매번 출발 전 15 s·도착 뒤 15~30 s 정지, 사용자가 줄자 눈금을 mm
    로 읽음), 0.05 m/s 후진 복귀. 측정 스크립트에 바퀴 값을 직접 넘기고 `pinky_driver` 기동 로그의 `Wheel radius` 로 확인.

    | 로봇 | 줄자 mm | odom mm | 줄자÷odom(평균) | 360도 회전 ICP÷odom 좌/우 |
    |---|---|---|---|---|
    | pinky1 | 1008·1008·1013 | 1009.1·1009.7·1013.3 | 0.9990 | 1.00029 / 0.99987 |
    | pinky2 | 1010·1013·1009 | 1008.0·1011.5·1007.9 | 1.0015 | 1.00079 / 1.00168 |
    | pinky3 | 1013·1012·1012.5 | 1012.0·1010.6·1011.6 | 1.0011 | 1.00015 / 1.00003 |

  - 모두 1±0.003 안. 반지름을 키우면 같은 odom 1 m 에 실제 이동이 줄어든다(pinky1 2차: 기대 약 −3 mm, 줄자 평균
    1014.0 → 1009.7 mm).
  - 원격 기동(`real.launch.py` → `robot_remote`) 적용: T3(`runs/20261126_02_hwfinal_t3_30min/launch.log`) 기동 로그에
    `[pinkyN] wheel_radius … m, wheel_separation … m (robot value)` 세 줄이 새 값으로 찍힘(T-58 에서 남았던 확인).
  - 남은 것: 줄자 읽기는 사람 눈(±1 mm 수준), 1 m 한 길이·한 바닥에서만 잼. Nav2 주행 정확도에 미치는 영향은 따로 보지 않음.

## T-61 30분 왕복에서 pinky3 위치 추정이 B 통로 방향으로 밀림 (HW 마무리 T3)

- **증상(2026-11-26, `runs/20261126_02_hwfinal_t3_30min/report.md`):** 세 대가 30분 왕복(pinky3 W3↔B4)하는 동안
  - 12:13:47~12:14:01 pinky3 이 B4→B5(+x) 구간에서 Nav2 `RegulatedPurePursuitController detected collision ahead`,
    `Controller patience exceeded` 를 반복하다 `NAV2_FAILED` 로 경로를 돌려줌 → 관제 `TASK_SUSPEND`·관리자 알림.
    관제 `REJOIN off_node=0.40m`. 녹화로 보면 로봇은 실제로 B5 의 끝 벽 앞(정면 11 cm)에 있었는데 AMCL 은
    (1.141, −0.380) = B4 근처로 봄. pose check 점수 3.6~3.8 cm(평소 1 cm 안), "no clearly better pose nearby".
    옮기기 직전 AMCL 공분산 xx 0.104 m²(x 표준편차 약 0.32 m).
  - 12:23:36~12:23:53 같은 구간에서 같은 현상(어긋남 약 0.2 m). 이번에는 Nav2 실패 뒤 위치 점검이 21 cm 보정해
    (`pose corrected`, initialpose 재설정) 보류 없이 회복.
  - 서 있을 때의 위치 보정(`pose corrected`)이 pinky3 21번·pinky2 24번, 거의 모두 +x 방향(평균 +8.5·+7.8 cm). 11-25
    같은 경로 40왕복(V2·V3)은 8번·7번(평균 +7.6·+5.6 cm), ROUTE_FAIL 0.
- **원인(2026-11-28 확정 범위, `archive/diag_T61_2026-11-28/report.md`):** 처음 추정한 "배치 변경 뒤 지도 미갱신"은
  주원인이 아니었다(정정). 배치를 바꾸기 전(11-25, v05)과 새 지도(v06)에서도 보정이 같은 방향·크기(+x 4~9 cm)였다.
  - **AMCL 반 칸 어긋남(코드 확인):** Nav2 AMCL 1.3.13 은 지도 칸 번호를 반올림(`MAP_GXWX = floor((x − ox)/s + 0.5)`)해,
    map_server·costmap·scan_match 보다 지도를 x·y 로 반 칸(5 cm 칸이면 2.5 cm) 밀어 본다.
  - **측정 모델이 무딤:** `sigma_hit` 가 nav2_store.yaml 에 없어 Nav2 기본 0.2 m. 자세를 5 cm 옮겨도 가중치가 3~7 % 만 바뀌어,
    지도와 라이다가 조금 어긋난 곳(v06 은 pinky1 라이다보다 x 6.8 cm 짧음, 칸 맞춤 범위)에서 입자 평균이 −x 로 2~3 cm 더 끌림.
  - 근거: 기록된 odom·스캔으로 AMCL 입자 필터를 재현하면 주행 중 치우침 +3.7~+5.5 cm 로 실제(+3.6~+5.2)와 맞고,
    반 칸·sigma_hit 를 고치면 +0.8~+1.0 cm 로 줄어듦. 천장 녹화(v06 4곳)에서 실제 위치는 스캔 맞춤 쪽, AMCL 은 −x 로 5~9 cm.
    시간 지연·운동 모델 alpha·지도에 없는 물체는 기각.
  - 11-26 의 0.2~0.4 m 밀림은 같은 방향이며, 이 수정으로 해결한 것으로 처리(사용자 결정, 2026-11-28. 수정 뒤 재발 없음).
    그날 bag 에 스캔이 없어 크기 자체를 재현한 것은 아님.
  - 함께 찾은 것: 줄자 안쪽 2.010 × 1.020 m 를 라이다는 pinky1·2 가 x 1.958~1.977, y 0.979~0.988 m(벽 하나당 약 2 cm 짧게),
    pinky3 은 1.991~1.999 × 1.015~1.019 m 로 잼. 로봇별 라이다 거리 차이로 보이며 원인은 확인 필요.
- **수정(2026-11-28, 지도 추가·설정 1줄, 코드 변경 없음):**
  - 새 지도 `frybot_control/frybot_control/maps/test_map_v06b/`: v06 을 모양·좌표 그대로 1 cm 칸으로 쪼갬(반 칸 → 0.5 cm,
    `navigator.py` 를 고치지 않아도 됨). roadmap.json·`frybot_web/static/stations-test_map_v06b.json` 은 v06 과 같음(label 만 다름).
    ```yaml
    # test_map_v06/test_map_v06.yaml (전, 41×22 칸)      # test_map_v06b/test_map_v06b.yaml (후, 205×110 칸)
    resolution: 0.050                                    resolution: 0.01
    origin: [-0.201, -0.361, 0]                          origin: [-0.2010, -0.3610, 0]
    ```
  - `frybot_mobile/config/nav2_store.yaml` amcl:
    ```yaml
    # 전: sigma_hit 항목 없음(Nav2 기본 0.2)
    # 후:
        # [수정 2026-11-28] T-61: 라이다 끝점 거리 오차의 표준편차(m). 이전: 항목 없음
        # (Nav2 기본 0.2). 0.2 는 32 cm 통로에서 몇 cm 차이를 가리지 못해 AMCL 이
        # 주행 중 -x 로 4~9 cm 처졌음(오프라인 재현, archive/diag_T61_2026-11-28)
        sigma_hit: 0.05
    ```
  - 되돌리기: `map_id:=test_map_v06` 로 띄우고 sigma_hit 줄을 지운 뒤 재배포.
- **검증(2026-11-28):**
  - PC: `colcon build`(frybot_control·frybot_web·frybot_mobile) 성공, `python3 -m pytest src/frybot` 154 통과(전과 같음),
    `fleet_bench --scenario moves --map-id test_map_v06b --robots 2 --check` 출력이 v06 과 전체 동일. 지도 칸·로드맵 v06 과 같음(비교 스크립트).
    경량 시뮬 v06b 이동 2건·관리자 화면 표시 확인. 세 대 배포 md5 29개 같음.
  - 실기기 1(`runs/20261128_02_t61_v06b_pinky2`, pinky2 한 대, 12분, RViz 켬): 주행 중 dx(스캔 맞춤 − AMCL) 중앙값 +2.0 cm
    (11-27 같은 분석 +3.6~+5.2, 기준 1.5 cm 미달), |dx| p95 3.5 cm, pose corrected 1건(C3→A5 Nav2 구간 실패 때 8.2 cm, 재시도 통과),
    AMCL 15 cm 튐 0. H2 후진 도킹 −1 mm short(11-27 은 뒤 라이다로 서서 +25~34 mm short).
  - 실기기 2(`runs/20261128_03_t61_v06b_p1p3`, pinky1 B5↔B2·5바퀴마다 H1, pinky3 H3↔A3, 30분 = 중단 전 24.5분 + 재개 뒤 5.5분.
    15:34:21 측정 스크립트의 튐 감시 오탐으로 115 s 정지): **0.2 m 넘는 밀림 0(최대 6.0·7.6 cm), NAV2_FAILED 로 인한 보류 0, 접촉 0**(로그·상태 기준).
    주행 중 dx 중앙값 +1.75·+2.25 cm, p95 3.75·4.50 cm. pose corrected 1·0건(11-26 T3 21·24건). Nav2 구간 실패 pinky3 1건
    (통신 끊김이 몰린 때 Nav2 액션 응답 시간 초과, 위치 점수 5.8 mm, 재시도 통과). 도킹 −8~+14 mm short.
  - 실기기 3(`runs/20261128_04_t61_v06b_3robots`, 세 대 동시, RViz 끔. **관제 배터리 하한을 임시로 5 % 로 풀고 pinky2 를 24.5 % 에서 시작**,
    pinky2 보고 7.6 % 로 세 대 구간 7.0분에서 끝냄, 하한은 시험 뒤 되돌림): 0.2 m 넘는 밀림 0(최대 5.5~6.1 cm), 보류 0, 접촉 0, 구간 실패 0.
    주행 중 dx 중앙값 pinky1 +2.0·pinky2 +1.0·pinky3 +2.0 cm, p95 3.0~4.0 cm. pose corrected 0·5(A2 에서 +y 2~4 cm)·0건. AMCL 기동 실패 0.
  - 11-26 의 40 cm 밀림: 이 수정으로 해결한 것으로 처리(사용자 결정, 2026-11-28). 근거는 같은 방향의 치우침을 만든 원인을 고쳤고
    수정 뒤 세 번의 주행에서 재발하지 않은 것(최대 7.6 cm). 그날 스캔이 없어 40 cm 크기 자체를 재현한 것은 아님.
  - 남은 치우침 약 +2 cm: 라이다 제품 허용 오차(거리 정확도 ±30 mm) 범위 안의 크기로 보고 추가 조치 없이 마무리(사용자 결정, 2026-11-28).
    치우침의 원인이 라이다 거리 차이라고 측정으로 확인한 것은 아님. 로봇별 라이다 차이 약 2 cm(pinky3 은 줄자에 가까움)도
    허용 오차 안이라 추가 검증하지 않음(사용자 결정).
  - 남은 것(실기기 확인 필요): 세 대 15분 이상 주행. RViz·두 대에서 상태 보고 끊김이 많음(주행 중 pinky1 30·pinky3 8건, 최장 5.7 s).
    pinky1 첫 기동에서 AMCL lifecycle 실패 1회(1 cm 지도에서 AMCL 지도 수신이 2.3~2.9 s 로 늘어남과의 관계는 추정, 재기동에서 재현 안 됨).

## T-62 스택 종료 때 pinky_driver 가 종료 코드 1 로 끝남 (T-59 남은 것)

- **증상:** 로봇 스택을 `robot_remote --stop`·`real.launch.py` Ctrl-C 로 끄면 런치가 `[ERROR] [pinky_driver-4]: process has died
  [pid …, exit code 1, …]` 를 남김. MT-7 D(2026-11-25) 13회 중 10회, HW 마무리 T3(2026-11-26) 주행 중 종료에서 pinky2·pinky3.
  토크는 꺼짐(T-59 의 `finally` 정리는 돎). 종료가 실패처럼 보여 진짜 오류와 구별하기 어렵다.
- **원인(robot_launch.log traceback 으로 확인):** 신호를 받은 rclpy 가 컨텍스트를 내린 뒤에도 30 Hz 타이머 콜백
  `update_and_publish` → `_publish_joint_states` 가 한 번 더 돌아 `publish` 가 `RCLError: Failed to publish: publisher's
  context is invalid` 를 냄. 실행기는 콜백 예외를 `rclpy.spin` 밖으로 다시 올리는데, `main()` 의 `except` 는
  `KeyboardInterrupt`·`ExternalShutdownException` 만 받아 예외가 프로세스 밖으로 나가 종료 코드 1.
- **수정(2026-11-26, `frybot_mobile/pinky_driver.py` `main()`):** 종료 중(`rclpy.ok()` 거짓)에 난 `RCLError` 만 정상 종료로
  받음. 컨텍스트가 살아 있을 때 난 `RCLError` 는 주행 중 통신 오류를 숨기지 않도록 다시 올림. `RCLError` 는 rclpy 내부
  모듈들과 같은 경로(`rclpy.impl.implementation_singleton.rclpy_implementation`)에서 가져옴. `finally` 의 terminate·
  `try_shutdown` 은 그대로.

  수정 전:

  ```python
      try:
          node = Pinky()
          rclpy.spin(node)
      except (KeyboardInterrupt, ExternalShutdownException):
          pass
      finally:
          ...
  ```

  수정 후:

  ```python
  from rclpy.impl.implementation_singleton import rclpy_implementation as _rclpy
  ...
      try:
          node = Pinky()
          rclpy.spin(node)
      except (KeyboardInterrupt, ExternalShutdownException):
          pass
      # [수정 2026-11-26] T-62: 신호로 컨텍스트가 내려간 뒤 30 Hz 타이머의
      # publish 가 "publisher's context is invalid" RCLError 를 내 종료 코드 1
      # 이 됐음. 종료 중(rclpy.ok() 거짓)의 것만 정상 종료로 받고, 컨텍스트가
      # 살아 있을 때 난 RCLError 는 통신 오류를 숨기지 않도록 다시 올림
      except _rclpy.RCLError:
          if rclpy.ok():
              raise
      finally:
          ...
  ```

- **검증(2026-11-26, `runs/20261126_03_t59_exitcode`):**
  - 단위(`frybot_mobile/test/test_driver_shutdown.py` 2건 추가): 컨텍스트가 내려간 뒤 spin 이 RCLError 를 내면 `main()` 이
    정상 반환하고 terminate·destroy·try_shutdown 이 불림 / 컨텍스트가 살아 있을 때의 RCLError 는 다시 올라오고 terminate 는
    불림. 수정 전 코드로는 첫 시험이 RCLError 로 실패, 수정 뒤 통과. `colcon build --symlink-install --packages-select
    frybot_mobile` 성공, frybot_mobile pytest 55 passed.
  - 배포: `robot_remote --all --deploy` 세 대 성공, 로봇의 `build/frybot_mobile/frybot_mobile/pinky_driver.py` 에 수정 반영 확인.
  - 실기기(바퀴 안 돎, 관제 없음, 로봇은 충전기에 꽂힌 채): 세 대 각 5회 `robot_remote <로봇> --map-id test_map_v05 --arg
    localize_camera:=false` 로 띄우고(1회차는 기동 약 16~24 s 뒤, 2~3회차는 약 150 s 뒤, 4~5회차는 자동 위치 추정 결과 줄
    뒤 10 s) `robot_remote <로봇> --stop`. 끈 뒤 `hw_regs.py` 로 레지스터를 읽음.

    | 회차 | --stop 시간 s | pinky_driver 종료 | 드라이버 RCLError·Traceback | torque_enable | Hardware Error | torque off failed |
    |---|---|---|---|---|---|---|
    | pinky1 0 | 12.6 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky2 0 | 12.4 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky3 0 | 12.7 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky1 1 | 14.0 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky2 1 | 12.8 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky3 1 | 12.6 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky1 2 | 12.8 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky2 2 | 14.3 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky3 2 | 12.8 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky1 3 | 14.2 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky2 3 | 12.2 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky3 3 | 12.7 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky1 4 | 14.0 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky2 4 | 14.0 | finished cleanly | 0 | 0/0 | 0/0 | 0 |
    | pinky3 4 | 14.0 | finished cleanly | 0 | 0/0 | 0/0 | 0 |

  - 15회 모두 `[INFO] [pinky_driver-4]: process has finished cleanly`, 드라이버의 'process has died'·RCLError traceback 0건,
    양쪽 모터 토크 0, 'torque off failed' 0건. `--stop` 시간 12.2~14.3 s(수정 전 11.9~15.6 s).
  - 같은 로그의 다른 노드(이번 범위 밖, 고치지 않음): `pinky_battery` 15/15 'process has died'(exit −2, KeyboardInterrupt,
    1회는 `RCLError: rcl_shutdown already called`), `mobile_controller` 15/15 'process has died'(exit −2), `planner_server`
    10/15 'process has died'(exit −6, `terminate called without an active exception`, Nav2 기동이 끝나기 전에 끈 경우 포함).
    자동 위치 추정은 충전 자리에서 AMBIGUOUS 였고 이 시험의 판정과 무관.
  - 남은 것: 종료 중 RCLError 를 받아도 로그를 남기지 않음(조용히 정상 종료). 주행 중 종료(D7·D8)에서의 확인은 다음 실주행 때.

## T-63 장애물 앞에서 Nav2 가 구간을 포기한 자리에서 바로 제자리 회전 (2차 연동 R2.5)

- **증상(2026-11-27, `runs/20261127_04_integ2_r3_dock`):** pinky2 H2 → A4, A4 → H2 에서 A5 구간을 Nav2 가 세 번씩 실패해
  `NAV2_FAILED` 를 돌려줌. 관제는 `ROUTE_RETRY`·`REJOIN` 뒤 A5 를 피해 아래 통로로 다시 계획했고, 로봇은 막힌 그 자리에서 제자리
  회전해 출발함. 막힌 순간 정면 띠(±6.5 cm) 최소 거리는 몸 중심에서 0.090·0.097 m(앞끝에서 약 3 cm). 제자리 회전 때 모서리
  반경은 약 8.1 cm 라 장애물(H3 바닥의 서빙 팔 받침)에 닿을 수 있음.
- **원인:** H3 의 팔은 정적 지도에 없어 전역 계획은 A5 를 쓰고, 지역 costmap 에서는 팔과 inflation 이 A5 를 덮어(비용 99, C3→A5 는
  A5 앞 8 cm 부터) 제어기(RPP)가 막힘. `mobile_controller` 는 Nav2 실패 뒤 그 자리 그대로 경로를 돌려주므로 다음 경로의 회전이
  장애물 바로 앞에서 일어남. 사용자 결정으로 팔은 의도적 장애물로 그대로 둠.
- **수정(2026-11-27, `frybot_mobile/mobile_controller.py`):** 일반 Nav2 구간이 `nav2_retries` 까지 실패해 `NAV2_FAILED` 를 돌려주기
  직전에 `_blocked_backoff` 를 부름. 진행 방향 띠(`front_half_width` 폭, 후진 구간이면 뒤쪽)의 최소 거리(몸 중심 기준)가
  `blocked_backoff_trigger`(0.20 m) 미만일 때만 반대쪽으로 `blocked_backoff_dist`(0.05 m, 오도메트리) 만큼 `cmd_vel` 로 물러남
  (속도 `min(speed, guide_speed)`). 물러나는 쪽이 정지 거리(`rear_stop_dist`·`front_stop_dist`, 라이다 기준) 안이 되면 거기서,
  `blocked_backoff_timeout`(4 s)·비상 정지·경로 취소·선점·관제 끊김·위치 추정 끊김에서는 바로 0 속도. 끝나면 0 속도를 내고 그대로
  `NAV2_FAILED` 를 돌려줌(사유·관제 처리 불변). 물러나는 동안 상태는 `BACKOFF`(RobotStatus.msg 주석에 추가). 도크 구간과 직접 주행
  구간은 대상이 아님. `blocked_backoff_dist` 가 0 이하면 끔. 같은 날 지도에서 A5·C3·B5 를 5 cm 왼쪽으로 옮김(H 앞 노드–H 15.7 → 20.7 cm).

  수정 전:

  ```python
                  done = self._nav2_segment(
                      (pv, tgt), route[tgt].x, route[tgt].y,
                      rev[tgt] and (not self.measured_map or (
                          guide and tgt > 0 and self.guide_reverse)))
  ...
                  self.get_logger().error(
                      f'{self.rid}: Nav2 failed the segment to '
                      f'{route[tgt].node_id} {tries[tgt]} times, giving the '
                      'route back (NAV2_FAILED)')
  ```

  수정 후:

  ```python
                  # [수정 2026-11-27] T-63: 진행 방향을 남김(막힘 뒤 물러나기)
                  nav2_rev = rev[tgt] and (not self.measured_map or (
                      guide and tgt > 0 and self.guide_reverse))
                  done = self._nav2_segment(
                      (pv, tgt), route[tgt].x, route[tgt].y, nav2_rev)
  ...
                  # [수정 2026-11-27] T-63: 장애물에 막혀 실패했으면 돌려주기
                  # 전에 조금 물러남(사유·관제 처리는 그대로 NAV2_FAILED)
                  if nav2_rev is not None:
                      self._blocked_backoff(nav2_rev, gh)
                  self.get_logger().error(...)

      def _blocked_backoff(self, reverse: bool, gh) -> str:
          ...
          ahead = self._band_min(back=reverse)
          before = ahead + (-lidar_x if reverse else lidar_x)   # 몸 중심 기준
          if before >= self.backoff_trigger:
              return 'clear'
          ...
          while True:   # estop·취소·관제·위치·거리·시간·물러나는 쪽 정지 거리 확인
              ...
              cmd.linear.x = -v if go_back else v
          self.pub_cmd.publish(Twist())
          self.get_logger().warn(f'{self.rid}: blocked backoff ({why}): moved ...')
  ```

- **검증:**
  - 단위 `frybot_mobile/test/test_blocked_backoff.py` 7건(앞 9 cm 막힘 → 뒤로 5 cm, 20 cm 밖이면 안 움직임, 뒤가 막혀 덜 감, 0 이하면 끔,
    도중 비상 정지, 후진 구간은 앞으로, 새 스캔 없으면 안 함): 수정 전 코드(배포본 md5 967cbd95…)에서 7 실패, 수정 후 7 통과.
    `python3 -m pytest src/frybot` 136 통과. `colcon build --packages-select frybot_interfaces frybot_control frybot_web frybot_mobile` 성공.
  - `fleet_bench --scenario moves --map-id test_map_v06 --robots 2 --check`(노드 이동 전후): 기본 조합 min_cost_eta_rh + sipp 139.2 s·최소 간격
    0.157 m → 138.1 s·0.207 m, 통과 그대로. 조합별 통과·실패 같음(independent_astar 실패는 이전부터).
  - 경량 시뮬은 Nav2 를 거치지 않아 이 분기를 재현하지 못함. 실기기 재실험(R2.5) 확인 필요.

## T-64 후진 도킹에서 도킹 서버가 로봇을 180° 돌려 도크 반대로 가거나 제자리에서 돎 (2차 연동, v06)

- **증상(2026-11-27, 실기기 `runs/20261127_04_integ2_r3_dock`·`_06_integ2_r25_retry`·`_09_integ2_pinky2_guide_serve`):**
  - H2(도킹한 로봇 방향 180°): C3 에서 -x 를 보고 시작하면 도킹 서버가 20 s 동안 제자리 회전(회전 합계 983°·1030°, cmd_vel
    wz ±1.0, 전후진 거의 0)하다 `Timed out approaching dock`. 3번 모두(R2.5·재실험·안내/서빙 복귀) 같음. 대체 Nav2 로 마무리.
  - D1_STOP(도킹한 로봇 방향 0°): D1_IN 에서 0°(+x)로 돌아 선 뒤 도킹 서버가 3.5 s 동안 0° → -180° 로 180° 돌리고, 그 방향에서 후진
    = +x(도크 반대쪽)로 감 → 테이블 앞에서 뒤 라이다 정지(97 mm) → `docked at D1_STOP (0.220, 0.183, -179.4 deg): +206 mm short,
    heading error 179.4 deg`. LOAD 가 도크가 아닌 자리에서 실행됨.
- **원인(opennav_docking 1.3.13 소스 대조로 확정, `docking_server.cpp` `approachDock`):** 서버는 접근 목표를 도크 자세의 방향으로
  0.25 m 밀고(`backward_projection`: `x += cos(yaw)*0.25`), `dock_backwards` 이면 base 좌표로 바꾼 목표의 방향을 다시 +π 돌려
  후진 제어 법칙(`computeVelocityCommand(..., backward=true)`)에 넘김. 즉 후진 모드에서 서버는 **도크 자세 방향 = 진행 방향(도킹한 로봇이
  보는 방향의 반대)** 으로 보고, 목표가 도크 너머로 밀리기를 기대함. `mobile_controller` 는 roadmap 의 `yaw_deg`(도킹한 로봇이 보는 방향)를
  그대로 넘겨, 목표가 도크 **앞**(로봇 쪽) 0.25 m 에 생김:
  - D1_STOP: 도크 (0.014, 0.2015), yaw 0 → 목표 x 0.264(로봇 앞 14 cm), 방향 180°. 후진으로 거기 가려고 180° 돌고 +x 로 후진.
  - H2: 도크 (1.681, 0.2015), yaw 180 → 목표 x 1.431(C3 1.474 바로 옆), 방향 0°. 목표가 로봇 위치와 거의 같아 제어 법칙이 방향만 맞추려
    돌다(atan2 가 불안정한 구간) 시간 초과.
  - `navigate_to_staging_pose=False` 라 staging 자세는 쓰이지 않음(로그의 "already within pre-staging pose tolerance" 는 이 때문).
    `isDocked` 는 위치만 봄(`docking_threshold` 6 mm).
- **수정(2026-11-27, `frybot_mobile/mobile_controller.py` `_dock_segment` 의 DockRobot 목표):** `dock_backwards` 이면 도킹 서버에 넘기는
  도크 자세 방향만 +π. roadmap `yaw_deg`(도킹한 로봇 방향)·제어기 안의 판정(along·trim)·전진 도킹(가상 매장 마커 도크, v04·v05)은 그대로.

  수정 전:

  ```python
              g.dock_pose.pose.orientation.z, g.dock_pose.pose.orientation.w = math.sin(d['yaw'] / 2), math.cos(d['yaw'] / 2)
  ```

  수정 후:

  ```python
              # [수정 2026-11-27] T-64: 후진 도킹이면 도킹 서버에 넘기는 도크
              # 자세 방향을 180도 돌림. ...
              g_yaw = d['yaw'] + (math.pi if self.dock_backwards else 0.0)
              g.dock_pose.pose.orientation.z = math.sin(g_yaw / 2)
              g.dock_pose.pose.orientation.w = math.cos(g_yaw / 2)
  ```

- **검증:**
  - 단위 `test_dock_backwards.py`: 후진 D1(목표 방향 180°, 서버가 미는 목표가 도크 너머 -x), 후진 H2(목표 방향 0°, 너머 +x), 전진(그대로)
    3건 추가, 11-26 의 기존 시험 1건(목표 방향 0° 를 기대하던 것)을 서버 규약으로 고침. 수정 전 코드에서 3 실패, 수정 후 14 통과.
    `python3 -m pytest src/frybot` 139 통과, `colcon build --packages-select frybot_mobile` 성공.
  - PC 에서 실제 `docking_server`(opennav_docking 1.3.13, nav2_store.yaml 설정 + `dock_backwards: true`, 지역 costmap 이 없어 충돌 검사만 끔)를
    가짜 로봇(cmd_vel 적분 → tf 100 Hz)으로 돌림(`archive/sim_runs_2026-11-27/20261127_backoff_node_shift/dock_server_test/`):
    | 경우 | 도크 자세 방향 | 결과 |
    |---|---|---|
    | D1_STOP, D1_IN(0.124) 0° 출발 | 0°(수정 전) | 2/2 실패, 20.1 s 시간 초과, 회전 775°·683°, 끝 x 0.264(도크 반대 25 cm) — 실기기와 같음 |
    | 〃 | 180°(수정 후) | 2/2 성공(3번째 시도는 가짜 로봇 tf 준비 전이라 제외), 2.3·2.5 s, 회전 0°, 후진만, 도크에서 4 mm |
    | H2, C3(1.474) 180° 출발 | 180°(수정 전) | 2/2 실패, 20.1 s, 회전 1043°·956°, 끝 x 1.431 — 실기기와 같음 |
    | 〃 | 0°(수정 후) | 2/2 성공, 4.5·4.6 s, 회전 0°, 후진만, 도크에서 4·5 mm |
  - Gazebo 는 가상 매장(proto, 전진 마커 도크) 전용이라 v06 후진 도킹을 돌리지 못함. 경량 시뮬은 도킹 서버를 거치지 않음.
  - 실기기 확인 필요(재배포 뒤 D1_STOP·H2). 지역 costmap 충돌 검사(`dock_collision_threshold` 0.33)는 PC 시험에서 껐으므로, 실기기에서 도크 앞
    벽이 충돌로 잡히는지도 봐야 함.

## T-65 배터리 하한(25 %) 아래 로봇이 홈 밖에서 그대로 섬 (실측 지도)

- **증상(2026-11-27, 실기기 `runs/20261127_11_integ2_guide_serve_2` 뒤 분석):** 관제는 배터리가 `min_battery`(25 %) 미만인 로봇에
  새 임무를 주지 않지만(`_available`), 실측 지도에서는 임무를 마친 로봇의 홈 복귀(T-45)만 있고, 임무 없이 홈 밖(예: 관리자
  `MOVE_TO_VERTEX` 로 보낸 B3)에 선 로봇은 배터리가 하한 아래여도 그 자리에 섬. 이때 `GO_HOME`·`MOVE_TO_VERTEX` 모두 이동 가능
  검사(`_movable`)의 배터리 조건으로 거절돼, 사람이 들어 옮기지 않으면 충전소로 보낼 길이 없었음.
- **원인:** 배터리 하한이 "새 임무 금지"에만 쓰이고, 홈 복귀와 묶여 있지 않았음. 이동 가능 검사는 목적지를 보지 않아 홈으로 가는
  명령도 배터리로 막았음.
- **수정(2026-11-27, `frybot_control/fleet_core.py`):**
  - `tick`: 실측 지도에서 온라인·임무 없음·경로 없음·대기 이동 없음·비상 정지 아님·팔 작업 아님·복귀 중 아님·보고 상태 `IDLE`·
    홈 밖인 로봇이 `min_battery` 미만이면 `_return_home(r, reason='low_battery=20.0%')`(이벤트 `RETURN_HOME`). 진행 중 임무는 그대로
    끝내고, 끝나면 기존 T-45 복귀로 홈. 가상 매장은 대기 기준을 `max(standby_min_battery, min_battery)`로(하한이 더 높게 설정돼도 홈).
  - `_movable(r, dest)`·`_unmovable_reason(r, dest)`: 목적지가 그 로봇의 홈이면 배터리 조건을 보지 않음. 거절 메시지에
    "(홈 H1 복귀 GO_HOME 은 가능)"을 붙임.
  - `_send_home`: 이미 홈으로 복귀 중인 로봇에 `GO_HOME`이 오면 '경로 실행 중' 대신 "이미 홈(H1)으로 복귀 중"으로 받음.
  - `min_battery`(25)와 `LOW_BATTERY` 알람(20 %) 값, 인터페이스는 바꾸지 않음.

  수정 전(`_movable`):

  ```python
                and r.battery >= self.min_battery
  ```

  수정 후:

  ```python
                and (r.battery >= self.min_battery or dest == r.home)
  ```

  추가(`tick`, T-45 복귀 재시도 앞):

  ```python
            if (self.graph.map_id and r.online and r.task is None
                    and not r.route and not r.pending_goal and not r.estop
                    and not r.heading and not r.arm_busy
                    and not r.returning and r.reported_state == 'IDLE'
                    and r.node != r.home
                    and r.battery < self.min_battery):
                self._return_home(
                    r, reason=f'low_battery={r.battery:.1f}%')
  ```

- **검증:**
  - 단위 `test_low_battery_home.py` 6건(홈 밖 20 % → 홈, 임무 중 20 % → 임무 끝낸 뒤 홈·새 이동 거절, GO_HOME 받음/MOVE 거절 메시지,
    자동 복귀 중 GO_HOME, 30 % 는 그대로, 비상 정지·오프라인 제외). 수정 전 코드에서 4 실패, 수정 후 6 통과.
  - `fleet_bench --scenario rush --check`, `--scenario moves --map-id test_map_v06 --robots 2 --check`: 수정 전과 `plan_ms` 열을 뺀 모든 값이 같음
    (`archive/sim_runs_2026-11-27/20261127_low_battery_home/bench_*`). 모의 로봇은 배터리를 100 으로 보고해 이 규칙이 발동하지 않음.
  - 경량 시뮬 v06(`archive/sim_runs_2026-11-27/20261127_low_battery_home/`, 배터리는 pinky1 `mobile_controller` 를 `battery` 파라미터로 다시 띄워 낮춤):
    - A: B3 에 선 pinky1 이 53 s 뒤 25 % 아래 → `RETURN_HOME low_battery=..` → 14 s 뒤 H1 도착.
    - B: 서빙(S0001) 중 25 % 아래 → 임무 DONE(24.99 %) → 홈 복귀. 그 뒤 넣은 S0002 는 5분 동안 배정되지 않고 대기(v06 시뮬은 홈에서 충전하지 않음).
  - 가상 매장 `scenario --scenario demo`: 완료 임무 10건(11-26 과 같음).
  - 실기기 확인 필요. 보고 배터리는 전압 기반이라 부하에 따라 22~25 % 사이를 오르내릴 수 있음(같은 날 T-67 에서 해제 기준 30 % 를 둠).

## T-66 배터리 5 % 미만 알람 (임무 보류·홈 복귀는 같은 날 철회)

- **경과(2026-11-27):** 처음에는 사용자 결정으로 5 % 미만이면 진행 중 임무를 보류(`SUSPENDED`, 사유 `LOW_BATTERY`)하고 홈으로 가게 했음(`critical_battery`,
  `crit_home`, 팔 작업 뒤 처리, `RETRY_TASK` 5 % 거절, 뒤에 3초 유지 시간까지). 같은 날 **철회(사용자 결정)**: 25 % 하한에 여유가 있어 5 % 아래로
  내려갈 일이 없다는 판단. 그 코드와 `test_critical_battery.py`는 지웠고, `fleet_core.py` 의 지운 자리에 철회 주석을 한 번 남김. 대신 **알람만** 둠.
- **수정(2026-11-27, `frybot_control/fleet_core.py` `_note_faults`, `frybot_web/static/admin.html`):**
  - 20 % `LOW_BATTERY` 와 같은 방식: 온라인·충전 중 아님·배터리 < `critical_battery`(생성자 인자, 기본 5.0, 0 이하면 끔)이면 `fault_since['CRITICAL_BATTERY']`
    (화면의 알람 발생 시각)를 적고, 관리자 화면 알람 목록에 한 줄 추가(오류 등급, "배터리 N% — 위험, 충전 필요").
  - 이력: 20 % 알람에는 이력 이벤트가 없어, 임무 보류 알람과 같은 형식 `ALERT ... ADMIN_NOTIFIED`(사유 `CRITICAL_BATTERY battery=4.0% < 5%`)를 관제가 직접 남김.
    내려갈 때 한 번만(`crit_alarmed`), 다시 울릴 조건은 해제 기준(`battery_resume`, 30 %) 이상으로 충전된 뒤 다시 내려갈 때(제안대로. 5 % 바로 위에서
    풀면 전압 출렁임으로 반복되므로 25 % 하한의 해제 기준과 맞춤).
  - 임무·주행 동작은 바꾸지 않음.

  추가(`_note_faults`):

  ```python
            'CRITICAL_BATTERY': (self.critical_battery > 0 and r.online
                                 and not r.charging
                                 and r.battery < self.critical_battery),
        ...
        if active['CRITICAL_BATTERY'] and not r.crit_alarmed:
            r.crit_alarmed = True
            self.io.log('ALERT', robot_id=r.id, ..., result='ADMIN_NOTIFIED',
                        reason=f'CRITICAL_BATTERY battery={r.battery:.1f}% '
                               f'< {self.critical_battery:.0f}%')
        elif r.battery >= max(self.battery_resume, self.min_battery):
            r.crit_alarmed = False
  ```

- **검증:**
  - 단위 `test_battery_hysteresis.py` 중 5건(6 → 4 에서 1회, 4 ↔ 6 다섯 번에도 1회, 29 까지는 그대로·31 충전 뒤 4 면 2회, 임무 중 4 % 여도 임무 DONE·보류 없음, 0 이면 꺼짐).
    수정 전(T-66 보류 판) 4 실패·1 통과(꺼짐 시험), 수정 후 통과.
  - 경량 시뮬(`archive/sim_runs_2026-11-27/20261127_low_battery_home/20261127_battery_resume_v06_sim/`): 서빙을 마치고 H1 에 선 pinky1 을 4.0 % 로 →
    `ALERT ADMIN_NOTIFIED CRITICAL_BATTERY battery=4.0% < 5%` 1회, 관리자 화면 '최근 알람'에 `CRITICAL_BATTERY`(오류)가 `LOW_BATTERY`(경고)와 같은 모양으로
    표시됨(headless Chrome 화면 `admin_alarm.png`).
  - `rg`: `crit_home`·`critical_battery_hold`·`crit_since`·`_critical_battery(` 는 철회 주석 한 곳만 남음. `critical_battery`·`CRITICAL_BATTERY` 는 알람 코드뿐.
- **확인 필요:** 5 % 에서 홈까지 갈 여유(배터리 시계열 기록 없음), 실기기 알람 표시.

## T-67 배터리 25 % 경계 출렁임: 해제 기준 30 %

- **증상(분석, 2026-11-27):** 보고 배터리는 전압 기반이라 주행 중 22~25 % 를 오르내리고, 충전소에 서면 곧 25 % 위로 읽힘. T-65 의 하한이 값 하나라
  하한 미만 → 홈 → 25 % 위 → 대기 임무 배정·출발 → 다시 25 % 미만이 되풀이될 수 있음.
- **수정(2026-11-27, `frybot_control/fleet_core.py`):**
  - 로봇별 `batt_low`: 보고값 < `min_battery`(25)면 켜고, ≥ `battery_resume`(새 생성자 인자, 기본 30.0)이면 끔. 그 사이는 이전 상태 유지(`_battery_low`).
    `battery_resume` < `min_battery` 면 `min_battery` 로 봄(예전 동작).
  - 하한을 보던 곳(`_available`, `_movable`, `_unmovable_reason`, `_unavailable_reason`, T-65 자동 홈, 가상 매장 충전대 복귀)을 모두 `_battery_low` 로.
  - 거절 문구·`MOVE_REJECT` 사유: "배터리 24% < 25% (30% 이상에서 해제)(홈 H1 복귀 GO_HOME 은 가능)", 25~30 % 로 올라온 낮음 상태는
    "배터리 27%(낮음 상태, 25% 미만이었음) (30% 이상에서 해제)".
  - `/fms/state`(snapshot): 로봇별 `battery_low`, 전체 `battery_resume` 값을 넣었다가 같은 날 뺌(읽는 곳 없음, I/F v0.3 에 없음). 내부 상태 `batt_low`·`battery_resume`·거절 문구는 그대로.
- **검증:**
  - 단위 `test_battery_hysteresis.py` 중 4건(24 → 27 미배정·이동 거절 유지·문구, 31 에서 배정, 24 % 거절 문구, 처음부터 27 % 는 정상 배정, `battery_resume` 10 은
    예전처럼 26 % 에서 배정). 수정 전 3 실패(27 % 시험은 `batt_low` 속성이 없어 실패), 예전 동작 시험 1 통과. T-65 `test_low_battery_home.py` 6건 통과.
    `python3 -m pytest src/frybot` 154 통과, `colcon build --packages-select frybot_control frybot_web` 성공.
  - `fleet_bench --scenario rush --check`, `--scenario moves --map-id test_map_v06 --robots 2 --check`: T-65 전과 `plan_ms` 를 뺀 20행 모두 같고 `--check` 결과도
    같음(통과 15, 기존부터 실패하던 cooperative_astar·independent_astar 조합 5. `bench_*_after_t67.txt`).
  - 경량 시뮬 v06(`serving_robots:=pinky1`, pinky1 `mobile_controller` 를 `battery` 파라미터로 다시 띄움. 값은 실수로 줘야 함, `24` 처럼 정수면 노드가
    `InvalidParameterTypeException` 으로 뜨지 않음): 24.0 % 에서 서빙 S0001 제출 → 10 s 미배정, 27.0 %(보고 26.85) → 20 s 미배정, 31.0 % → 8 s 안에
    `TASK_ASSIGN S0001 pinky1`(대기 50.3 s) → DONE → `RETURN_HOME`. 다시 띄울 때마다 보고가 잠깐 끊김(`ROBOT_OFFLINE`, 시험 방법 탓).
  - 실기기 확인 필요(충전소에서 30 % 까지 오르는 시간, 실제 출렁임 폭).

## T-68 공유기가 끊긴 뒤 Pinky 가 Wi-Fi 를 하나도 찾지 못함 (brcmfmac 검색 오류 -52)

- **증상(2026-12-01, 실기기):** 새 공유기(ax6000m_003, 192.168.1.x)로 옮겨 시험하던 중 공유기가 잠깐 끊김. 그 뒤 pinky1·pinky3 가
  공유기에 다시 붙지 못하고, 주변 Wi-Fi 가 하나도 검색되지 않음. pinky2 는 같은 상황에서 재검색(`sudo nmcli dev wifi rescan`) 뒤
  새 공유기가 신호 100 으로 보여 정상 전환됨.
- **원인(이전 부팅 저널 `journalctl -b -1` 로 확인한 것):**
  - 커널: `ieee80211 phy0: brcmf_run_escan: error (-52)`, `brcmf_cfg80211_scan: scan error (-52)` 가 반복.
    pinky3 는 11:54:48 부터 290회, pinky1 은 12:02:58 부터 251회, 전원을 끌 때(12:08경)까지 이어짐.
  - wpa_supplicant: `CTRL-EVENT-SCAN-FAILED ret=-52` 가 약 1초마다 반복.
  - NetworkManager: 저장된 접속 정보를 시도하다 `association took too long, failing activation` →
    `state change: config -> failed (reason 'ssid-not-found')`. pinky3 는 ax6000m_003_5G, pinky1 은 AIE_509_2.4G 를 시도.
  - 즉 공유기 신호·비밀번호 문제가 아니라 로봇의 Wi-Fi 칩이 검색 자체를 못 하는 상태였음.
- **계기(추정, 확인 필요):** Pinky 는 Wi-Fi 칩 하나로 공유기 접속(`wlan0`)과 자체 AP(`ap0`, `pinky_xxxx`)를 같은 채널에서 함께 씀.
  공유기가 끊긴 뒤 자체 AP 가 예전 채널을 잡고 있어 검색이 막힌 것으로 추정. pinky3 는 그동안 자체 AP 가 채널 116(예전 공유기
  AIE_509_5G 의 채널)에서 보였음. 첫 오류 직전 기록은 읽지 못했고, pinky2 에 같은 오류가 있었는지도 확인하지 않음.
- **조치:** 두 대의 전원을 껐다 켬. 재부팅 뒤 같은 오류 0회, 두 대 모두 `ap0`·`wlan0` 가 채널 36(80 MHz)에서 새 공유기에 붙음
  (pinky1 192.168.1.104, pinky3 192.168.1.106, MAC 대조). 코드 수정 없음.
- **검증:** 재부팅 뒤 ping 과 SSH(저널 조회) 확인. 로봇 프로그램 기동은 해 보지 않음.
- **시험에 주는 영향:** 시험 중 공유기가 잠깐이라도 끊기면 로봇이 스스로 돌아오지 못하고 재부팅이 필요할 수 있음.
- **확인 필요:**
  - 재부팅 없이 푸는 방법(자체 AP `pinky_xxxx` 로 접속해 Wi-Fi 만 다시 켜기, 무선 드라이버 재적재 등). 시험하지 않음.
  - 같은 구조인 JetCobot 팔(자체 AP `jetcobot_xxxx`)에서도 생기는지. 이번에는 팔 세 대에서 관찰되지 않음.
  - 자체 AP(`ap0`)를 끄면 줄어드는지. 끄면 공유기가 없을 때 로봇에 들어갈 통로가 없어지므로 결정하지 않음.
- **판정(2026-12-05, 사용자):** Pinky 내장 Wi-Fi 의 성능 한계로 보고 종결. 공유기가 갑자기 끊긴 뒤 새 Wi-Fi 를 빠르게 찾는 과정에서 부하가 걸려 아무 Wi-Fi 도 검색하지 못한 것으로 판단하며, 재부팅 뒤 다시 정상으로 잡힌 것을 근거로 봄. 이 판단을 가르는 추가 측정(부하 기록, 자체 AP 를 끈 대조)은 하지 않았고 앞으로도 하지 않음. 위 "확인 필요" 세 항목은 더 진행하지 않음.
- **운영 규칙:** 시험 중 공유기가 끊기거나 공유기를 바꾼 뒤 로봇이 붙지 않으면 원인을 찾지 않고 그 로봇의 전원을 껐다 켠다. 2026-12-01 이후 ax6000m_003 공유기는 인터넷까지 연결되어 있음(사용자, 2026-12-05).

## T-69 실측 지도에서 임무를 놓았거나 길을 비켜 준 로봇이 홈으로 돌아가지 않음

- **증상(2026-12-01, 경량 시뮬 v06b 매장 demo):** 두 번 모두 끝난 뒤 한 대가 통로에 `IDLE` 로 남음
  (`archive/sim_runs_2026-12-01/20261201_03_v06b_store_demo` pinky1 B3, `20261201_05_v06b_store_view` pinky2 B2).
  재배정(`TASK_REBALANCE`)으로 임무를 넘겨준 로봇이 옛 임무의 첫 지점 쪽으로 계속 가서 서고, 길을 비켜 준 뒤
  (`RETREAT … idle_makes_way`)에도 그 자리나 비운 노드에 남음. 2회차는 통로에 남은 로봇 때문에 통행 대기 33.9 s,
  정체 11건, 최장 허가 대기 111 s. 백로그(`docs/2026-11-28_CODE_REVIEW_AND_BACKLOG.md` 2.1절) A-1(주행 중 `CANCEL_TASK`
  뒤 구간 중간에 남음)·A-2(같은 상황에서 `heading` 이 옛 다음 노드로 남음)와 같은 원인.
- **원인(`frybot_control/fleet_core.py`):**
  - `_go_home` 이 실측 지도에서 바로 return 함. 이 함수를 부르는 곳이 재배정으로 임무를 놓은 로봇(`_schedule`),
    `CANCEL_TASK`, `REASSIGN`, `RESUME` 이고, 실측 지도의 복귀(`_return_home`, T-45)는 임무 완료와 저배터리(T-65)에서만 불림.
    재배정에서는 경로도 취소하지 않아 놓은 임무의 첫 지점까지 감(R16-01 ③).
  - 임무 없이 비켜 준 로봇은 T-26 규칙대로 비운 노드로 돌아가거나(상대 목적지 근처면) 비킨 자리에 남음. "홈이 쉬는 자리인
    로봇"과 "관리자가 세워 둔 로봇"을 구분하지 않았음.
  - 취소 뒤 `heading` 이 남은 로봇은 저배터리 자동 복귀 조건(`not r.heading`)에서 빠짐(A-2).
- **수정(2026-12-01, `frybot_control/fleet_core.py`만, 로봇 재배포 없음):**
  - `Robot.rest_home`(신규): 임무 없을 때 쉬는 자리가 홈인지. `_return_home`(임무 완료·임무 놓음·저배터리)에서 True,
    `MOVE` 임무를 받을 때(`_assign`, `_move_to_vertex` 의 비켜 서는 중 분기) False. 기동 직후는 False(지금 자리 유지, T-48 과 같음).
  - `_release(r, task_id, why)`(신규): 임무를 놓은 로봇 처리. 비상 정지·일시 중단 중이면 아무것도 하지 않음. 가상 매장은
    예전처럼 `_go_home`. 실측 지도는 놓은 임무의 `pending_goal` 을 지우고(비켜 서는 중이 아니면) `_return_home(reason='released=..')`.
    구간 중간이면 `_start_move` 가 `heading` 노드부터 계획하는 기존 길을 씀(새 주행 로직 없음).
  - 호출: 재배정(`released=rebalanced`, 실측 지도는 놓은 로봇만), `REASSIGN`(`reassigned`), `CANCEL_TASK`(`canceled`, 단 실측 지도의
    `MOVE` 취소는 예전처럼 그 자리). `RESUME` 은 바꾸지 않음(정지를 푼 직후 스스로 출발하지 않게).
  - `_return_home`: 비켜 서는 중(`pending_goal` + `yield_to`)이면 바로 계획하지 않고 대기 목적지만 홈으로 바꿈(상대 앞으로 되돌아가지 않게).
  - `_retreat`: 실측 지도에서 `rest_home` 인 유휴 로봇이 비켜 서면, 상대가 지나간 뒤(`_yield_done`) 비운 노드 대신 홈으로
    (`returning`, 이벤트 `RETREAT … idle_makes_way back_to=H1`). 기다리다 시간이 지나 `YIELD_STAY` 가 되면 T-45 재시도(3초)가 홈으로 보냄.
  - `tick` T-65 저배터리 복귀: `not r.heading` 조건을 뺌(경로 없이 구간 중간에 선 로봇도 보냄, A-2).

  수정 전(`CANCEL_TASK`, `REASSIGN` 도 같은 `_go_home`):

  ```python
                if r and r.task is t:
                    r.task = None
                    if not r.estop:
                        if r.route:
                            self._stop_route(r)
                        self._go_home(r)          # 실측 지도에서는 아무것도 안 함
  ```

  수정 후:

  ```python
                if r and r.task is t:
                    r.task = None
                    if not r.estop:
                        if r.route:
                            self._stop_route(r)
                        if not (self.graph.map_id and t.type == 'MOVE'):
                            self._release(r, t.id, 'canceled')
  ```

  수정 전(`_retreat`, 임무 없이 비켜 준 로봇):

  ```python
        if stay and back and o is not None:
            r.pending_goal = (path[0], 'NORMAL', t + self.rng.uniform(0.0, 3.0))
            r.returning, r.mode = False, 'YIELD'
  ```

  수정 후:

  ```python
        home_after = bool(stay and o is not None and self.graph.map_id
                          and r.rest_home and r.task is None)
        back_to = r.home if home_after else path[0]
        if stay and (back or home_after) and o is not None:
            r.pending_goal = (back_to, 'NORMAL',
                              t + self.rng.uniform(0.0, 3.0))
            r.returning, r.mode = home_after, 'YIELD'
            if home_after:
                r.park = r.home
  ```

- **검증:**
  - 단위 `test_home_return.py` 6건(test_map_v06b, 모의 함대): 주행 중 `CANCEL_TASK` → 60초 뒤 H1·heading 없음, 재배정으로 놓은
    로봇 → H1, `REASSIGN` 으로 놓은 로봇 → H1, 홈이 쉬는 자리인 유휴 로봇이 D1_IN 에서 비켜 준 뒤 → H1, 관리자 이동 명령으로
    D1_IN 에 세운 로봇은 비켜 준 뒤에도 홈으로 가지 않음, `RESUME` 뒤 그 자리. 수정 전 코드에서 4 실패(앞의 넷), 수정 후 6 통과.
  - `python3 -m pytest src/frybot/frybot_control src/frybot/frybot_sim src/frybot/frybot_web src/frybot/frybot_mobile src/frybot/frybot_bringup`: 153 passed(147 + 6).
  - `fleet_bench --scenario rush --check`, `--scenario moves --map-id test_map_v06 --robots 2 --check`: 수정 전과 `plan_ms` 열을 뺀 모든 값이 같음.
    종료 코드는 둘 다 수정 전과 같이 1(기본 조합 min_cost_eta_rh + sipp 는 통과, cooperative_astar·independent_astar 조합의 기존 실패).
  - 경량 시뮬 v06b 매장 demo 1회차(`20261201_09_v06b_home_return_demo1`): 세 대 모두 H1~H3, 임무 완료 10 / 중단 0 / 보류 0,
    `RETURN_HOME … released=rebalanced` 2건. 통행 대기 19.6 s, 정체 5건, 최장 허가 대기 21.9 s(수정 전 12.7 s·3건·34.6 s / 33.9 s·11건·111 s).
  - demo 2회차(`20261201_10_v06b_home_return_demo2`): 세 대 모두 H1~H3, 완료 10 / 중단 0 / 보류 0. 비켜 준 뒤 홈(`idle_makes_way back_to=H3`, `back_to=H1`) 2건.
    통행 대기 7.1 s, 정체 2건, 최장 허가 대기 0.5 s.
  - proto demo 회귀(`20261201_11_proto_home_return_regress`): 완료 10 / 중단 0, 재계획·계획 실패 0.
  - 실기기 확인 필요(주행 중 취소 뒤 앞 노드를 거쳐 홈으로 가는 실제 주행, 비켜 준 뒤 홈 복귀).
- **보완(2026-12-01, 기획 검토 반영):** 지시서 2절의 "오프라인·팔 작업 중인 로봇은 보내지 않는다"가 빠져 있었음.
  - 원인: `_release` 는 `estop`·`task` 만, `_return_home` 은 `online`·`arm_busy` 를 보지 않음. 끊겨 보류된 임무를 `REASSIGN` 하면 끊긴 로봇에
    홈 경로가 나갔고(관제의 예약에 들어가 다른 로봇 계획을 막을 수 있음, 허가는 `_drive` 가 끊긴 로봇에 내지 않음), `LOAD`·`UNLOAD` 중 `CANCEL_TASK` 는
    팔이 움직이는 동안 경로를 냄(`CANCEL_TASK` 는 서빙 팔 작업을 취소하지 않음). T-45 재시도 조건에도 `arm_busy` 가 없었음.
  - 수정: `Robot.return_wait`(신규, `'offline'`·`'arm'`). `_return_home` 이 끊긴 로봇·팔 작업 중 로봇에는 경로를 내지 않고
    `rest_home`·`returning`·`park`·`return_wait` 만 표시(`RETURN_HOME … wait=offline`), 놓은 임무의 옛 경로는 끊음(락은 그대로, 다시 연결돼도 옛
    경로로 허가가 나가지 않게). `tick` 이 다시 연결되고 팔 작업이 끝나면 한 번 홈으로 보냄(구간 중간의 `heading` 이 있어도 보냄. T-45 재시도는
    `not r.heading` 이라 이 경우를 놓침). T-45 재시도에 `not r.arm_busy and not r.return_wait` 추가. 새 임무(`_assign`)·`PAUSE`·`ESTOP` 은
    `return_wait` 을 지움(`RESUME` 뒤 스스로 출발하지 않게).
  - 기획 제안(표시만 하고 T-45 재시도에 맡김) 대신 한 번 보내는 분기를 따로 둔 이유: T-45 재시도는 `not r.heading` 조건이라 구간 중간에서 끊긴 로봇은
    다시 연결돼도 보내지 못함. 조건을 빼면 `ROUTE_FAIL` 로 끝난 복귀를 3초마다 끝없이 다시 보내게 되어(아래 (3)) 분기를 나눔.
  - 검증: 단위 2건 추가(끊긴 로봇 `REASSIGN` → 끊긴 동안 경로·대기 목적지 없음 → 다시 연결 뒤 H1, `LOAD` 중 `CANCEL_TASK` → 팔 작업 동안 경로 없음 →
    끝난 뒤 H1). 수정 전 코드에서 2 실패, 수정 후 `test_home_return.py` 8 통과. pytest 155 passed(147 + 8). `fleet_bench` rush·moves(v06)
    수정 전과 plan_ms 외 같음(종료 코드 1 은 기존 조합). v06b demo 3회차(`20261201_12_v06b_home_return_demo3`): 세 대 H1~H3, 완료 10 / 중단 0 / 보류 0,
    통행 대기 13.0 s, 정체 3건, 최장 허가 대기 79.4 s(D1_IN 앞 계획 대기가 겹친 구간, 원인은 따로 추적하지 않음).
  - 확인만 한 것((3) 오류를 보고 중인 로봇, 고치지 않음, 사용자 결정): `NAV2_FAILED`·`NO_PROGRESS`(로봇 오류 `DRIVE_ERROR` 보고 중)로 보류된 임무를
    `REASSIGN` 하면 오류와 상관없이 바로 홈 경로가 나감(구간 중간이면 `heading` 노드부터). 그 경로가 다시 실패하면 `route_retries`(2)번까지 1.5초 뒤
    재계획하고, 그 뒤 `ROUTE_FAIL` 로 끝나 `returning` 은 남지만 `heading` 이 남아 T-45 3초 재시도는 돌지 않음(그 자리에 섬, 화면 상태 '복귀 중').
    `ARM_OFFLINE` 보류는 로봇 오류 보고가 없어 바로 홈으로 감. 실물 팔(`serving_arm:=real`)이면 주행 전 접기가 다시 `ARM_OFFLINE` 으로 실패해 같은
    `ROUTE_FAIL` 로 끝날 것으로 보임(모의에서는 팔 접기를 흉내 내지 않아 확인 못 함).
- **보완 2(2026-12-01, 사용자 지시: 홈 복귀가 실패하면 '복귀 중'으로 남음):**
  - 증상: 미룬 복귀(`return_wait`)는 `tick` 이 `_start_move` 를 한 번만 부르고, 구간 중간(`heading` 남음)에서 그 계획이 막히면 T-45 재시도
    (`not r.heading`)도 돌지 않아 그 자리에 섬. 복귀 경로가 `ROUTE_FAIL` 로 끝나도 `returning` 이 남아 화면이 '복귀 중'인 채 재시도 없이 섬.
  - 수정(`fleet_core.py`):
    - T-45 재시도에서 `not r.heading` 을 빼고(`r.node != r.park or r.heading`), 막혀서 출발하지 못한 횟수(`return_tries`)를 셈.
      경로를 채택하면 0. `HOME_RETRY_MAX`(40)번을 넘으면 `_home_give_up`. 간격은 기존 3 s(`HOME_RETRY_SEC`).
    - `on_route_result`: 임무 없는 홈 복귀(`returning`, `park == home`)가 재시도 없는 실패(`ROUTE_FAIL`)로 끝나면 `_home_give_up`.
    - `_home_give_up`(신규): `returning`·`return_wait`·`pending_goal` 을 풀고(화면 상태 '복귀 중' 아님), 한 번만
      `ALERT … ADMIN_NOTIFIED reason=HOME_RETURN_FAIL <사유> at=.. home=..` 를 남기고 `home_failed` 를 표시. 표시가 있는 동안 저배터리 자동
      복귀(T-65)는 다시 보내지 않음(같은 실패를 되풀이하지 않게). 새 임무(`GO_HOME`·`MOVE_TO_VERTEX` 포함, `_assign`)와 새 `_return_home` 이 표시를 지움.
    - 값의 이유: 3 s 는 T-45 의 기존 간격. 40번(약 120 s)은 v06b 매장 demo 의 실제 허가 대기 최장(16 s, T-70 집계)과 계획 대기 최장(약 18 s)보다
      넉넉하고, 수정 전 실행에서 본 가장 긴 정체(T-70 이전 집계 111 s, 실제로는 짝짓기 오류)보다도 김. 포기해도 로봇은 서 있을 뿐이고 알람이 남음.
    - 알람: 이력(ALERT) 한 번과 함께, 포기한 동안 `fault_since['HOME_RETURN_FAIL']` 를 남겨 관리자 화면 알람 목록에 경고로 띄움(`admin.html`
      "홈 복귀 실패 (B3에 멈춤) — 길을 확인하고 홈 복귀 명령", 사용자 요청). 새 임무·`GO_HOME` 이 오거나 홈에 서면 사라짐. `/fms/state` 필드는 그대로(`fault_since` 의 키만 추가).
  - 수정 전(T-45 재시도):

    ```python
            if (self.graph.map_id and r.returning and r.online
                    and r.task is None and not r.route
                    and not r.pending_goal and not r.estop and not r.heading
                    and not r.arm_busy and not r.return_wait
                    and r.node != r.park and now >= r.return_retry):
                r.return_retry = now + 3.0
                self._start_move(r, r.park, 'NORMAL')
    ```

    수정 후:

    ```python
            if (self.graph.map_id and r.returning and r.online
                    and r.task is None and not r.route
                    and not r.pending_goal and not r.estop
                    and not r.arm_busy and not r.return_wait
                    and (r.node != r.park or r.heading)
                    and now >= r.return_retry):
                r.return_retry = now + HOME_RETRY_SEC
                r.return_tries += 1
                if r.return_tries > HOME_RETRY_MAX:
                    self._home_give_up(
                        r, f'blocked tries={HOME_RETRY_MAX}')
                elif self._start_move(r, r.park, 'NORMAL') and r.route:
                    r.return_tries = 0
    ```

    추가(`on_route_result` 끝):

    ```python
        elif (self.graph.map_id and r.task is None and r.returning
              and r.park == r.home):
            self._home_give_up(r, f'route={reason}')
    ```

  - 검증: 단위 3건 추가(구간 중간에서 끊겼다 다시 연결된 로봇의 홈 계획이 막혔다 열리면 H1·알람 없음, 복귀 경로 `NO_PROGRESS` → 복귀 중 풀림·알람 1건·
    30 s 동안 다시 계획하지 않음·`GO_HOME` 받아 H1, 길이 계속 막힘 → 재시도 상한 뒤 알람 1건·더 시도하지 않음). 수정 전 코드에서 3 실패, 수정 후
    `test_home_return.py` 11 통과. `python3 -m pytest src/frybot` 194 passed(수정 전 189 + 새 5, T-70 2건 포함). `fleet_bench` rush·moves(v06) 수정 전과
    plan_ms 외 같음. v06b demo 4회차(`20261201_13_v06b_home_return_demo4`): 세 대 H1~H3, 완료 10 / 중단 0 / 보류 0, `HOME_RETURN_FAIL` 0건. 실기기 확인 필요.
- **남은 것:** 실측 지도의 `MOVE` 취소는 예전처럼 구간 중간에 `heading` 을 남긴 채 섬(다음 `MOVE_TO_VERTEX`·저배터리 복귀는 받음).
  이런 로봇은 `_make_way` 의 비켜 주기 대상(`heading` 없음 조건)에서 빠짐. `MOVE` 취소 뒤 `pending_goal` 잔류(A-3)도 그대로.

## T-70 analyze_run 의 통행 허가 대기가 버려진 요청을 나중의 허가와 짝지음

- **증상(2026-12-01):** `archive/sim_runs_2026-12-01/20261201_12_v06b_home_return_demo3` 의 `analyze_run` '통행 허가 대기' 최장이 79.4 s.
  pinky3 이 실행 시작 +195.8 s 에 A2 를 요청(held_by=pinky2), +214.8 s 에 회수 임무(C0014)를 받아 B2 쪽으로 갔고, +275.2 s 홈 복귀 길의 A2 허가와
  짝지어짐. 실제로 그 실행의 가장 긴 대기는 D1_IN 16.0 s(+218.9 → +234.9).
- **원인(`frybot_control/analyze.py`):** `ZONE_REQUEST` 를 같은 (로봇, 노드)의 다음 `ZONE_GRANT` 와 짝지었음. 관제(`_drive`)는 요청(`wait_since`)을
  허가나 새 경로 채택에서 지우는데, 집계는 요청이 버려진 것을 보지 않았음. 같은 오류로 `20261201_05_v06b_store_view` 의 111.1 s 도 B1 요청(+186.5,
  +189.6 비켜 서기로 버려짐)이 뒤의 B1 허가와 짝지어진 값이었음.
- **수정(2026-12-01, `analyze.py` 만. 관제 이벤트는 그대로):**
  - `_grant_waits`(신규): 로봇마다 열린 요청 하나. 같은 노드의 허가가 오면 대기로 셈. 같은 노드를 다시 요청하면 처음 요청 시각을 유지(REPLAN 사이에도
    같은 노드를 계속 기다린 것). 다른 노드를 요청하거나 허가받거나, 그 로봇에 `TASK_ASSIGN`·`PLAN`·`RETREAT`·`ROUTE_FAIL`·`ESTOP`·`PAUSE` 가 오거나,
    파일이 끝나면 버려진 요청(요청 → 그 시각).
  - `REPLAN` 은 닫지 않음: 같은 목적지 재계획 뒤에도 같은 노드를 기다리는 경우가 있음(demo3 의 D1_IN: +218.9 요청, +221.9 REPLAN, +234.9 허가 = 16.0 s).
    `PLAN` 은 새 목적지(새 임무, 임무 뒤 복귀)라 닫음.
  - 버려진 요청은 집계에서 빼고 줄 끝에 `/ 버려진 요청 n건(최장 x)` 로 덧붙임(없으면 예전 줄 그대로). 뺀 이유: 이 줄은 '허가를 받기까지의 시간'이고,
    버려진 요청은 허가 없이 끝나 같은 분포에 섞으면 뜻이 달라짐. 건수와 최장은 보이게 남김.

  수정 전:

  ```python
    for r in rows:                                  # ZONE_REQUEST -> next ZONE_GRANT of the same robot/zone
        k = (r['robot_id'], r['zone_id'])
        if r['event'] == 'ZONE_REQUEST':
            req[k] = float(r['timestamp'])
        elif r['event'] == 'ZONE_GRANT' and k in req:
            waits.setdefault(r['robot_id'], []).append(float(r['timestamp']) - req.pop(k))
  ```

  수정 후(요지):

  ```python
        if ev == 'ZONE_REQUEST':
            if cur and cur[0] != zone:
                dropped.append(t - open_.pop(rid)[1])
            open_.setdefault(rid, (zone, t))
        elif ev == 'ZONE_GRANT' and cur:
            del open_[rid]
            (waits if cur[0] == zone else dropped).append(t - cur[1])
        elif ev in _DROP_EVENTS and cur:
            dropped.append(t - open_.pop(rid)[1])
  ```

- **검증:** 단위 `test_analyze_waits.py` 2건(demo3 의 pinky3 순서를 줄인 행: 수정 전 `max=79.4` 로 실패, 수정 후 `n=1 … max=16.0 / 버려진 요청 1건(최장 19.0)`,
  버려진 요청이 없으면 예전 줄 그대로). 지난 실행 다시 집계:

  | 실행 | 수정 전 | 수정 후 |
  |---|---|---|
  | 03 v06b_store_demo | n=5 median=7.6 max=34.6 | n=4 median=6.5 max=8.2 / 버려진 요청 2건(최장 4.2) |
  | 05 v06b_store_view | n=8 median=6.9 max=111.1 | n=6 median=10.0 max=17.5 / 버려진 요청 3건(최장 9.9) |
  | 09 home_return_demo1 | n=4 median=8.9 max=21.9 | n=3 median=6.7 max=11.1 / 버려진 요청 3건(최장 3.0) |
  | 10 home_return_demo2 | n=2 median=0.4 max=0.5 | n=2 median=4.3 max=8.3 / 버려진 요청 1건(최장 3.0) |
  | 12 home_return_demo3 | n=5 median=16.0 max=79.4 | n=3 median=0.1 max=16.0 / 버려진 요청 4건(최장 19.0) |
  | 13 home_return_demo4 | n=4 median=8.9 max=21.9 | n=3 median=6.8 max=11.1 / 버려진 요청 3건(최장 3.0) |

  10 의 max 가 0.5 → 8.3 으로 늘어난 것은 같은 노드를 다시 요청한 경우를 처음 요청부터 세기 때문(예전에는 마지막 요청부터 셈).
- **남은 것:** `T-69`·이전 보고서와 백로그에 적은 '최장 허가 대기' 값(34.6·111·21.9·0.5·79.4 s)은 예전 집계 값. 시나리오 출력의 `blocked_wait`(관제 지표)는
  이 수정과 무관.


## T-71 조리 임무를 취소해도 조리 팔 작업이 계속 돎(작업 지시 24 F1)

- **증상(코드 리뷰 2026-12-01, control D 1번):** COOK 임무에 `CANCEL_TASK` 를 보내면 관제는 임무를 CANCELED 로 바꾸고 다음 `_cook_tick` 에서 잡은 팔·조리기 자원을 풀었음.
  진행 중인 팔 작업(`/frybot_arm/arm_job` 의 cook_arm_b·cook_cell 목표)에는 취소를 보내지 않아 팔은 계속 움직이고, 다음 COOK 이 같은 팔에 새 목표를 보낼 수 있었음.
- **원인(`fleet_core.py` `_cook_tick`):** 취소된 COOK 은 `t.state != 'IN_PROGRESS'` 분기에서 `_cook_release` 만 불렀음. `cancel_arm` 은 서빙 팔(PAUSE·ESTOP)에만 쓰였음.
- **수정(2026-12-01):** `CookJob` 에 지금 팔 작업의 `arm`, `cancel_at` 을 둠. 취소된 COOK 의 팔 작업이 돌고 있으면 `io.cancel_arm(j.arm)` 을 한 번 보내고(`COOK_CANCEL` 기록),
  결과가 오거나 `COOK_CANCEL_WAIT`(10 s)가 지날 때까지 자원을 놓지 않음. `on_arm_result` 는 취소된 COOK 의 결과를 보류(SUSPENDED)로 덮어쓰지 않고 busy 만 내림.

  수정 전:

  ```python
            if t.state != 'IN_PROGRESS':
                if t.state in ('CANCELED', 'DONE'):
                    self._cook_release(j, set(self.res_owner))
                    self.cook_jobs.remove(j)
                continue
  ```

  수정 후(요지):

  ```python
            if t.state == 'CANCELED' and j.busy:
                if j.cancel_at is None:
                    j.cancel_at = self.now
                    self.io.cancel_arm(j.arm)
                    self.io.log('COOK_CANCEL', task_id=t.id, ..., robot_id=j.arm)
                elif self.now - j.cancel_at > COOK_CANCEL_WAIT:
                    j.busy = False   # 결과가 끝내 오지 않음(FAIL 기록)
                if j.busy:
                    continue
            if t.state != 'IN_PROGRESS':   # (이하 예전과 같음)
  ```

- **검증:** 단위 `test_review_fixes.py` 의 취소 2건(취소를 보내고 결과 전까지 팔을 잡고 있음 / 결과가 없으면 10 s 뒤 놓음). 수정 후 둘 다 통과. 이 파일
  4건(F1 2건, F7, F3)은 수정 전에 3건이 실패했음.
  PC 통합(`archive/sim_runs_2026-12-01/20261201_22_wo24_cook_fake/run2`, 관제 + Master cook_cell + cook_arm_driver backend:=fake 두 개): STIR_ASSIST 구간에서 취소하면
  `COOK_CANCEL` → Master `cancel cook_arm_b sub-job` → cook_arm_a `STIR_ASSIST@stir: CANCELED`, cook_arm_b `WOK_HOLD@stir: CANCELED`.
- **남은 것:** 실물 팔(pymycobot)에서 취소 반응 시간은 실기기 확인 필요. 취소된 COOK 이 받는 곳 칸(SLOT:)을 돌려주지 않는 R16-05 는 그대로(run1 에서 칸이 차 다음 COOK 이 대기한 것을 봄).

## T-72 cook_arm_driver 종료 때 작업 스레드가 멈추지 않음(작업 지시 24 F2)

- **증상(코드 리뷰, arm D 2번):** 구동부를 SIGINT 로 끄면 `main` 의 `finally` 가 `backend.stop()` 을 한 번 부르지만, 실행 중인 작업 스레드는 다음 자세의 `send_angles` 를 계속 보낼 수 있었음.
  2026-12-01 실행 22·23 에서 구동부가 SIGINT 를 무시해 SIGTERM 으로 끈 일이 있었음.
- **원인:** 작업 실행기가 멈춤 조건으로 `gh.is_cancel_requested` 만 봤음. 22·23 의 SIGINT 무시는 코드가 아니라 부장이 `setsid nohup … &` 로 띄운 것이 원인(비대화형 셸의 백그라운드 프로세스는 SIGINT 를 무시하도록 시작됨).
- **수정(2026-12-01, `cook_arm_driver.py`):** `self.stopping = threading.Event()`, 멈춤 조건 `_stop_requested(gh)` = 취소 요청 또는 종료 플래그 또는 `not rclpy.ok()`.
  `finally` 는 플래그를 세우고 `backend.stop()` → 작업이 끝나기를 최대 2 s 기다림 → `backend.stop()` 한 번 더.

  수정 전: `canceled=lambda: gh.is_cancel_requested` / `finally: with node.lock: node.backend.stop()`
  수정 후: `canceled=lambda: self._stop_requested(gh)` / `finally: node.stopping.set(); stop(); (busy 해제까지 ≤2 s); stop()`

- **검증:** 단위 `test_cook_arm_driver.py::test_stopping_flag_stops_running_job`(fake 백엔드, 실행 중 플래그를 세우면 다음 자세를 보내지 않고 끝남). PC 통합에서 `ros2 launch frybot_arm cook_arm.launch.py backend:=fake` 를
  SIGINT 로 끄면 6 s 안에 `process has finished cleanly`(run1·run2).
- **serving_arm_driver:** 같은 문제 없음(해당 없음). 이동 대기 루프가 0.1 s 마다 `rclpy.ok()` 를 보고 멈춤.
- **남은 것:** 실물 팔에서 종료 때 정지는 실기기 확인 필요. 팔 Pi 에서 구동부를 띄울 때는 터미널에서 직접(포그라운드) 띄움.

## T-73 실측 지도에서 이동 임무를 취소해도 취소된 목적지로 다시 출발(작업 지시 24 F3)

- **증상(코드 리뷰, control D 2번, R16-01 의 MOVE 잔여분):** `MOVE_TO_VERTEX` 로 보낸 로봇이 계획 실패 재시도나 비켜 선 뒤 대기 중일 때 `CANCEL_TASK` 를 받으면, 경로는 끊기지만 `pending_goal` 이 남아
  길이 열리면 취소된 목적지로 다시 출발할 수 있었음.
- **원인:** `command('CANCEL_TASK')` 의 실측 지도 MOVE 분기가 경로만 취소하고 `pending_goal`·`yield_to` 를 지우지 않았음.
- **수정(2026-12-01):** 그 분기에서 `r.pending_goal = None; r.yield_to = r.yield_from = ''`.
- **검증:** 단위 `test_review_fixes.py` MOVE 취소 1건(모의 로봇): 수정 전 로봇이 B1 로 감(실패), 수정 후 제자리.

## T-74 cook_arm_driver 의 speed 를 주면 기동 실패(작업 지시 24 F4)

- **증상(코드 리뷰, arm D 1번):** `cook_arm.launch.py speed:=50` 처럼 0 이 아닌 값을 주면 노드가 `ParameterAlreadyDeclaredException` 으로 뜨지 않음.
- **원인:** `__init__` 에서 `declare_parameter('speed', 0)` 을 두 번 불렀음(조건 검사와 값 읽기).
- **수정:** `speed = int(p('speed', 0).value)` 한 번만 선언하고 0 이 아니면 yaml 값을 덮어씀.
- **검증:** 단위 `test_node_starts_with_nonzero_speed`. PC 통합 run1 에서 cook_arm_a 를 speed:=50 으로 띄워 COOK 1건 완료.

## T-75 천장 카메라 기본 장치가 내장 웹캠(작업 지시 24 F5)

- **증상(코드 리뷰, control D 4번):** `ceiling_device` 기본값 `/dev/video0` 이 이 PC 에서는 노트북 내장 웹캠(이름 `HD Webcam`)이고, 천장 USB 카메라는 꽂는 순서에 따라 `/dev/video2` 등으로 잡힘.
  기준 화면과 다른 장면이라 판정 노드가 엉뚱한 차이 비율로 답할 수 있었음.
- **수정(2026-12-01):** 기본 장치를 `/dev/v4l/by-id/usb-LKZC_USB_Camera_200901010001-video-index0`(`ceiling_view.CEILING_DEVICE`)으로. `ceiling_locator_node`·`ceiling_tool --device`·`real.launch.py ceiling_device`·
  `scripts/cam_record.py --device` 가 같은 값을 씀. `grab()` 은 sysfs 장치 이름이 `NOT_CEILING_NAMES`(`HD Webcam`)이면 `CameraFailError` 로 열지 않음(판정 노드는 답하지 않고 로봇은 예전 규칙으로 감).
  README·COMMANDS 의 `/dev/video0` 문장도 고침.
- **검증:** 단위 `test_ceiling_view.py` 2건(내장 웹캠 이름이면 거부, 기본값이 by-id 경로).
- **남은 것:** test_map_v06b 용 빈 바닥 기준 화면이 없어 판정은 지금 `NO_REFERENCE`(고치지 않음, real.launch.py 머리말에 적음). 천장 카메라를 꽂은 상태의 판정은 실기기 확인 필요.

## T-76 stop_all.sh 가 다른 작업까지 끄고 로봇 쪽 정지보다 먼저 죽임(작업 지시 24 F6)

- **증상(코드 리뷰, web D 1번):** `pkill -f` 로 명령줄 문자열(lib/frybot, robot_state_publisher, controller_server 등)을 찾아 INT 뒤 3 s 에 -9. 다른 세션의 벤치·배포·RViz·다른 프로젝트 Nav2 까지 꺼지고,
  `guest_tracker`·녹화는 못 껐음. 실기기 런치는 `robot_remote` 의 로봇 쪽 정지(INT → 4 s → KILL)가 끝나기 전에 -9 를 맞을 수 있었음.
- **수정(2026-12-01, 다시 씀):** 이 사용자의 `ros2 launch frybot_bringup …` 런치 중 런치 프로세스의 `ROS_DOMAIN_ID` 가 지금 셸과 같은 것(인자로 run_id 를 주면 명령줄에 `run_id:=<값>` 이 든 것)과 그 자손만.
  자손 목록을 먼저 뜬 뒤 런치에 SIGINT → 최대 20 s → 남은 자손 SIGINT → 5 s → SIGTERM → 3 s → SIGKILL. `--dry-run` 은 대상만 보여 줌.
- **검증:** proto demo·v06b demo(실행 20·21)와 fake 조리 시험 두 번을 이것으로 끔: 1.6~5.3 s, 남은 프로세스 0. 다른 도메인·다른 런치는 대상에 들지 않음(--dry-run).
- **남은 것:** 실기기 런치를 이것으로 끈 경우의 로봇 쪽 정지는 실기기 확인 필요(실기기는 여전히 Ctrl-C 를 먼저 씀). 런치 밖에서 띄운 guest_tracker·녹화는 끄지 않음(의도).

## T-77 조리 팔 작업에 관제 쪽 시간 제한이 없음(작업 지시 24 F7)

- **증상(코드 리뷰, control D 3번):** Master 가 없거나 팔 결과가 오지 않으면 COOK 이 IN_PROGRESS 로 조용히 멈춤(알람 없음).
- **수정(2026-12-01):** 팔 작업을 보낼 때 `j.deadline = now + max(COOK_ARM_TIMEOUT_MIN 120 s, COOK_ARM_TIMEOUT_FACTOR 3 × 계획 시간)`. 지나면 `cancel_arm`, 보류(SUSPENDED `ARM_TIMEOUT`)·`COOK_TIMEOUT` 기록·알람.
  셀 작업은 관제의 계획 시간(op 의 초)으로 계산(목표의 duration 0.0 은 쓰지 않음). 120 s 는 구동부 자세 하나 제한 15 s × 셀 작업 자세 최대 6개 = 90 s 보다 길어 구동부의 ARM_TIMEOUT 이 먼저 나오게 한 값.
- **검증:** 단위 `test_review_fixes.py` 시간 제한 1건(결과 없는 팔 작업 → 제한 뒤 SUSPENDED ARM_TIMEOUT, cancel_arm 1번). 수정 전 실패, 수정 후 통과.
- **남은 것:** PC 통합에서 Master 를 끈 시간 초과는 시험하지 않음(단위만). 실기기 확인 필요.

## T-78 관리자 매장 명령의 target 이 숫자가 아니면 예외(작업 지시 28 A-5)

- **증상(11-28 백로그 A-5, R16-11):** `/frybot/admin` 의 `SET_TABLE`·`END_USE` 에 숫자가 아닌 target(예: `''`, `x1`, `T1`)이 오면 `Restaurant.admin` 의 `int(target)` 에서 `ValueError` 가 남. `central_control._admin` 서비스 콜백은 예외를 받지 않아 호출자에게 응답 대신 오류가 감(관리자 화면은 숫자만 보내 실제로 난 적은 없음). `SET_TABLE` 값이 `AVAILABLE`·`CLOSED` 가 아니면 "이 상태에서는 바꿀 수 없습니다"로 원인이 다르게 보임.
- **원인:** target 을 검증 없이 `int()` 로 바꿈. 콜백에 예외 처리 없음.
- **수정(2026-12-05):** `restaurant.py`

  전:
  ```python
  if cmd == 'SET_TABLE':
      t = self.tables.get(int(target))
      if not t:
          return False, 'unknown table'
  ...
  if cmd == 'END_USE':
      return self.end_use(int(target), 'ADMIN')
  ```
  후:
  ```python
  if cmd in ('SET_TABLE', 'END_USE'):
      tid = self._admin_table(target)       # 정수 아님·없는 테이블이면 None
      if tid is None:
          return False, f'없는 테이블입니다: {target!r}'
  if cmd == 'SET_TABLE':
      if arg not in ('AVAILABLE', 'CLOSED'):
          return False, ('SET_TABLE 값은 AVAILABLE 또는 CLOSED 입니다: '
                         f'{arg!r}')
      t = self.tables[tid]
  ...
  if cmd == 'END_USE':
      return self.end_use(tid, 'ADMIN')
  ```
  `central_control_node.py` `_admin`: 매장 명령 처리를 `try` 로 감싸 `ValueError`·`KeyError`·`TypeError` 는 `ADMIN` 기록(`error ...`)과 `ok=False`, `명령 처리 오류: ...` 응답.
  관제 `FleetCore.command`: 12개 명령 × 없는 로봇·임무·노드·알고리즘 이름 조합을 돌려 예외가 나는 경로 0(기존 `KeyError` 처리로 거절). 고치지 않음(`None` 값은 ROS 서비스로 올 수 없음).
- **검증:** 단위 `test_admin_target.py` 18건(테이블 target 7종 × 2 명령, SET_TABLE 값 오류, 정상 target, 콜백 예외 → 실패 응답, 관제 명령 조합). 수정 전 12건 실패, 수정 후 통과. `pytest src/frybot` 276 passed.
- **남은 것:** 관리자 화면에서 실제로 보내 본 것은 아님(단위만).
- **보완(2026-12-05, 사용자 지시 "확인은 세 대"):** 관제 명령 조합 시험을 pinky1~3 세 대로 바꿔 다시 통과(18건).

## T-79 취소된 COOK 이 받는 곳 칸을 돌려주지 않음(작업 지시 28 10.2 1번, R16-05)

- **증상:** COOK 이 받는 곳 칸(`SLOT:FRY_PICKUP`·`SLOT:WOK_PICKUP`)을 잡은 뒤 `CANCEL_TASK` 되면 `slots` 수가 줄지 않음. 칸이 다 차면(기본 3) 다음 COOK 이 칸을 기다리며 멈춤(12-01 PC 통합에서 실제로 나타남).
- **원인:** 칸 수는 SERVE 의 `LOADED` 때만 줄어듦. `_cook_tick` 의 취소 정리(`_cook_release`)는 `SLOT:` 자원을 건너뜀.
- **수정(2026-12-05):** `fleet_core.py`

  전:
  ```python
  if t.state in ('CANCELED', 'DONE'):
      # 잡은 팔·조리기를 풂. 받는 곳 접시 수(slots)는 줄이지 않음 ... R16-05
      self._cook_release(j, set(self.res_owner))
  ```
  후:
  ```python
  if t.state in ('CANCELED', 'DONE'):
      self._cook_release(j, set(self.res_owner))
      if t.state == 'CANCELED':
          self._cook_return_slots(j)     # 잡은 칸 반환(내놓기 뒤면 유지)
  ...
  for s in slots:                        # acq 단계
      self.slots[s] += 1
  j.slots.extend(slots)                  # CookJob 이 잡은 칸 기억
  ...
  if op[2] == 'PLACE_HANDOFF':           # 팔 작업 보낼 때
      j.placed = True
  ```
  `_cook_return_slots`: 내놓기(`PLACE_HANDOFF`)를 보내기 전이면 칸 수를 줄이고 `COOK_SLOT_RETURN`, 보낸 뒤면 접시가 놓였을 수 있어 칸을 두고 `COOK_SLOT_KEPT`(관리자가 치움).
- **결정(보고):** 조리 완료(`ready`) 뒤에는 임무가 DONE 이라 취소 대상이 아님. 접시는 SERVE 의 `LOADED` 때 칸이 비는 지금 방식 그대로. 내놓기 작업 중 취소는 접시 위치를 알 수 없어 칸을 비우지 않음.
- **검증:** 단위 `test_wo28_fixes.py` 2건(칸 1개에서 취소 → 다음 COOK 이 바로 STIR_FRY, 내놓기 뒤 취소 → 칸 유지·기록). 수정 전 2건 실패. `pytest src/frybot` 300 passed.

## T-80 조리 팔 구동부·Master 가 관제 생존 신호를 보지 않음(작업 지시 28 10.2 2번)

- **증상:** `cook_arm_driver`·`master_controller` 는 `/fms/heartbeat` 를 구독하지 않아, 관제(Task Manager)가 죽거나 네트워크가 끊기면 진행 중 조리 팔 작업이 끝까지 감. 취소는 관제 → Master → 구동부 액션 취소 한 길뿐.
- **수정(2026-12-05):** 새 모듈 `frybot_arm/fms_watch.py`(`FmsWatch`, ROS 없이 시험 가능). 규칙: 한 번이라도 받은 뒤 `fms_timeout`(파라미터, 기본 3.0 s, 0 이하면 끊김은 안 봄) 넘게 끊기면 `FMS_LOST`, 마지막 정지 목록에 자기 이름이 있으면 `E_STOP`(시간과 무관). 한 번도 못 받았으면 막지 않고 작업 때 경고 한 번(팔 단독 시험).

  `cook_arm_driver.py` 전:
  ```python
  def _stop_requested(self, gh) -> bool:
      return (gh.is_cancel_requested or self.stopping.is_set()
              or not rclpy.ok())
  ```
  후:
  ```python
  def _stop_requested(self, gh, why: list | None = None) -> bool:
      if gh.is_cancel_requested or self.stopping.is_set() \
              or not rclpy.ok():
          return True
      r = self.fms.reason()                 # '' | 'E_STOP' | 'FMS_LOST'
      if r and why is not None and not why:
          why.append(r)
      return bool(r)
  ...
  if reason == 'CANCELED' and why and not gh.is_cancel_requested:
      reason = why[0]                       # 결과 사유 E_STOP / FMS_LOST
  ```
  `_goal`: 정지 사유가 있으면 거절. `master_controller.py`: 같은 감시(이름은 팔 목록 + `cook_cell`), `_stop_reason(gh)` 를 단순 전달·구간(`_run_phase`)·시간표(`TimelineRun`) 세 곳의 취소 확인에 씀 → 하위 작업 취소 뒤 그 사유로 중단(`abort`).
  `FleetHeartbeat.msg` 주석: 받는 쪽과 정지 목록의 조리 팔 이름(T-84) 추가(필드 그대로).
- **검증:** 단위 `test_cook_arm_driver.py` 4건(끊김 → FMS_LOST·stop, 정지 목록 → E_STOP, 정지 중 거절, 받은 적 없음 → OK·경고). 수정 전 실패(`archive/sim_runs_2026-12-05/wo28_checks/arm_before.txt`). 가짜 구동부 통합(도메인 78, `wo28_checks/integ/`): 신호 없음 → OK·경고(C1), 작업 중 관제 끊김 → 3.2 s 뒤 Master 가 하위 작업 취소·`FMS_LOST`(C2r), 정지 목록 → `E_STOP`·정지 중 새 목표 거절(C3), Master·보내던 쪽을 죽이고 관제 끊김 → 구동부 혼자 2.9 s 뒤 `FMS_LOST`(C4r).
- **남은 것:** 실물 팔(pymycobot)의 정지는 실기기 확인 필요. 대역 `arm_controller`(시뮬)는 감시하지 않음(Master 가 대신 취소). 팔 Pi 재배포 필요.

## T-81 구동부가 거의 동시에 온 두 번째 목표를 대기 뒤 실행(작업 지시 28 10.2 3번)

- **증상:** `cook_arm_driver`·`serving_arm_driver` 의 `_goal` 은 `busy.locked()` 만 보고, 잠금은 `_job` 에서 `with self.busy` 로 잡음. 두 목표가 거의 동시에 오면 둘 다 수락되고 두 번째가 첫 작업 뒤 이어서 실행됨.
- **수정(2026-12-05):** 전:
  ```python
  def _goal(self, goal):
      if self.busy.locked():
          return GoalResponse.REJECT
      return GoalResponse.ACCEPT
  def _job(self, gh):
      with self.busy:
          ...
  ```
  후:
  ```python
  def _goal(self, goal):
      if self.fms.reason():                         # T-80·T-82
          return GoalResponse.REJECT
      if not self.busy.acquire(blocking=False):     # 검사와 획득을 한 번에
          return GoalResponse.REJECT
      return GoalResponse.ACCEPT
  def _job(self, gh):
      try:
          ...
      finally:
          if self.busy.locked():
              self.busy.release()
  ```
- **검증:** 단위: 조리 팔 2건(연속 두 번 → 두 번째 거절, 스레드 8개 동시 → 수락 1), 서빙 팔 1건. 수정 전 실패. 통합(C5): 두 프로세스가 같은 팔에 동시에 보냄 → 하나만 수락·거절 로그.

## T-82 서빙 팔 구동부가 관제 생존 신호를 보지 않음(작업 지시 28 10.2 4번, B-1, R16-26)

- **증상:** `serving_arm_driver` 는 비상 정지를 `mobile_controller` 의 목표 취소로만 받음. `mobile_controller` 가 죽거나 로봇 Pi 와 팔 Pi 사이가 끊기면 팔은 경유 자세에 닿거나 `move_timeout` 이 지날 때까지 움직임.
- **수정(2026-12-05):** `frybot_mobile/fms_watch.py`(T-80 과 같은 내용, 서빙 팔 Pi 에는 frybot_mobile 만 배포되어 따로 둠). 정지 목록에서 자기 `robot_id` 를 봄.

  `_move` 전:
  ```python
  while rclpy.ok():
      if gh.is_cancel_requested:
          self._halt()
          return 'CANCELED'
  ```
  후:
  ```python
  while rclpy.ok():
      if gh.is_cancel_requested:
          self._halt()
          return 'CANCELED'
      why = self.fms.reason()               # 'E_STOP' / 'FMS_LOST'
      if why:
          self._halt()
          return why
  ```
  수락 단계 잠금은 T-81, 생존 신호 없이 작업하면 경고 한 번.
- **검증:** 단위 3건(끊김 → FMS_LOST·stop, 정지 목록 → E_STOP, 다른 로봇만 목록에 있으면 계속). 수정 전 2건 실패(나머지 1건은 수정 전에도 같은 결과). 가짜 팔 통합(`fake_arm_driver.py`): 신호 없음 → OK·경고(S1), 보내던 쪽(`mobile_controller` 대역)을 SIGKILL 한 뒤 정지 목록에 pinky1 → `E_STOP`(S2), 같은 상황에서 관제 끊김 → `FMS_LOST`(S3), 정지 목록에 pinky2 만 → 끝까지 OK(S4).
- **남은 것:** 실제 `mobile_controller` 프로세스를 죽인 통합은 하지 않음(목표를 보내는 대역 프로세스로 대신). 실물 팔 정지는 실기기 확인 필요, 팔 Pi 재배포 필요.

## T-83 도킹 중 라이다 정지를 거리와 관계없이 도착으로 침(작업 지시 28 10.2 5번, B-2, R16-21)

- **증상:** 도킹 서버 접근 중 앞(후진이면 뒤) 라이다가 정지 거리 안이거나 1 s 넘게 새 스캔이 없으면 도킹을 취소하고 그 자리를 도착으로 침(T-46). 장애물이 도크 20 cm 앞에 있어도 관제는 OK 를 받고 다음 팔 작업(LOAD)을 시작함.
- **수정(2026-12-05):** `mobile_controller.py` 파라미터 `dock_arrive_tol`(기본 0.04 m).

  전:
  ```python
  k.update(stage='trim', state='', handle=None, front_stop=True)
  ```
  후:
  ```python
  if along > self.dock_arrive_tol:          # 도크 자세까지 남은 거리
      ...error 로그...
      k.update(key=None, stage='', ...)
      self.dock_fail = 'DOCK_BLOCKED'
      return False
  k.update(stage='trim', state='', handle=None, front_stop=True)
  ```
  경로 실행 루프가 `dock_fail` 을 보면 그 사유로 경로를 돌려줌. 관제 `on_route_result` 는 `DOCK_BLOCKED` 를 `NAV2_FAILED` 와 같이 `route_retries` 번 재시도한 뒤 보류. `NavigateRoute.action` reason 주석 갱신.
- **값 근거:** v06b·v07 D1_STOP 은 설계상 약 2 mm 앞에서 뒤 라이다로 섬 → 도착. 11-27 H2 후진 도킹 2회는 로그상 +25·+31 mm(같은 날 +34 mm 기록도 있음)에서 뒤 라이다로 섰고 실제 위치는 추정보다 약 5 cm 벽 쪽(5 cm 지도) → 도착이어야 함. 11-28(v06b) 홈 도킹 68회 전후 오차 −13~+14 mm. 0.04 m 는 +34 mm 에 6 mm 여유. 실기기 확인 필요.
- **검증:** 단위 `test_dock_backwards.py` 4건(20 cm → DOCK_BLOCKED, 2 mm → 도착, 31 mm → 도착, 45 mm → 실패, 기존 3.6 cm 시험도 도착 유지), 관제 `test_wo28_fixes.py` 1건(재시도 뒤 보류). 수정 전 동작(허용 무한)으로 돌리면 2건 실패(`wo28_checks/dock_before.txt`). 경량 시뮬 v07 demo 구성 B·A 완료 10·중단 0(경량 시뮬은 도킹 서버·라이다가 없어 이 경로는 지나지 않음).

## T-84 전체 비상 정지 추가(작업 지시 28 10.2 6번, A-4, R5-2)

- **증상:** `ESTOP` 은 로봇 한 대씩만 받음. 조리 팔 작업을 한 번에 세우는 명령이 없음.
- **수정(2026-12-05):** `FleetCore.command` 에 `ESTOP ALL`·`RESUME ALL`(필드 그대로, target 값만 추가, `GO_HOME ALL` 과 같은 방식).
  ```python
  if cmd in ('ESTOP', 'RESUME') and target == 'ALL':
      return self._all_stop(cmd == 'ESTOP', arg)
  ```
  `_all_stop`: 정지 — 모든 로봇에 한 대 `ESTOP` 과 같은 처리, 진행 중 COOK 은 팔 작업 `cancel_arm` + `SUSPENDED(E_STOP)`, `all_stopped` 동안 새 조리 공정 시작 안 함, `estopped()`(생존 신호 정지 목록)에 `cook_arm_a`·`cook_arm_b`·`cook_cell` 추가(T-80). 해제 — 멈춘 로봇 `RESUME`, 전체 정지로 보류한 COOK 재개(취소된 공정부터 다시 보냄). 취소된 팔 결과는 팔을 놓는 신호로만 씀. snapshot `all_stopped`. `task_manager` 는 정지·해제 성공 직후 생존 신호를 한 번 더 냄(T-85).
  관리자 화면: 머리줄에 `전체 비상 정지`(확인 대화상자), 정지 중이면 `전체 재개`.
- **I/F v0.3 대조:** 서비스·필드 변경 없음(`AdminCommand`·`FleetCommand` 의 target 값 `ALL` 추가, 주석 갱신). `/fms/state` JSON 에 `all_stopped` 키 추가(`/frybot/state` 아님). `FleetHeartbeat.estop` 에 로봇이 아닌 이름(조리 팔)이 들어감 — I/F 정의 문구("robots that must stand still")와 다르므로 Confluence 반영 여부는 사용자 결정 필요.
- **검증:** 단위 3건(세 대 + 조리 중 ESTOP ALL → 정지 목록 6개·팔 취소·새 공정 없음·RESUME ALL 뒤 같은 공정부터, 주행 중 → 전원 정지·보류 → 끝까지, 한 대 ESTOP 그대로). 경량 시뮬 `20261205_06_wo28_v07_A_estop_all`(v07, 세 대 모두 임무): 주행·조리 중 ESTOP ALL → 응답 "로봇 3대, 조리 팔 작업 취소 2건", 생존 신호 정지 목록 pinky1~3·cook_arm_a·b·cook_cell, 임무 4건 SUSPENDED(E_STOP), 24 s 뒤 RESUME ALL → 조리 3건 재개, 시나리오 완료(임무 완료 10).
- **남은 것:** 관리자 화면 버튼은 headless 로 눌러 보지 않음(서비스로만 확인). 실기기 확인 필요.

## T-85 RESUME 직후 E_STOP 결과가 재시도 1회로 계산됨(작업 지시 28 10.2 7번, A-12)

- **증상:** 11-28 백로그 A-12. 일시 중단·비상 정지 해제 직후 새 경로가 `E_STOP` 으로 끝나 `ROUTE_RETRY try=1/..` 이 남음.
- **원인(확인):** 관제는 `RESUME` 처리에서 바로 새 경로를 보내지만, 정지 목록이 담긴 생존 신호는 0.2 s 주기라 로봇은 아직 옛 목록(자기 이름 있음)을 들고 있음. `mobile_controller._navigate` 는 `self.estop` 이면 그 경로를 바로 `E_STOP` 으로 돌려줌. 관제는 정지가 풀린 로봇의 `E_STOP` 을 `NAV2_FAILED` 와 같은 재시도로 셈. 경량 시뮬 `20261205_06` 에서 RESUME ALL 직후 pinky2 에 실제로 일어남(수정 뒤라 `ROUTE_RETRY ... E_STOP stale (released), not counted`).
- **수정(2026-12-05):** `fleet_core.on_route_result`

  전:
  ```python
  if r.estop:
      return
  if reason in ('NAV2_FAILED', 'REJECTED', 'FMS_RESTART', 'E_STOP') and r.fail_count < self.route_retries:
      r.fail_count += 1
  ```
  후:
  ```python
  if r.estop:
      return
  if reason == 'E_STOP':                    # 풀린 뒤 온 E_STOP: 횟수 없이 재계획
      r.pending_goal = (goal, mode, self.now + ESTOP_STALE_RETRY_SEC)  # 0.5 s
      self.io.log('ROUTE_RETRY', ..., reason='E_STOP stale (released), not counted')
      return
  if reason in ('NAV2_FAILED', 'REJECTED', 'FMS_RESTART', 'DOCK_BLOCKED') and ...
  ```
  `task_manager_node._command`: `ESTOP`·`PAUSE`·`RESUME` 성공 직후 `_heartbeat()` 를 한 번 더 불러 틈을 줄임(없애지는 못함: 생존 신호와 경로 목표는 다른 채널).
- **검증:** 단위 2건(세 대, PAUSE → RESUME → E_STOP 결과 → fail_count 0·재계획·임무 완료 / 정지 중 E_STOP 은 예전처럼 무시). 수정 전 1건 실패. 경량 시뮬 20261205_06 에서 실제 발생·처리.

## T-86 관제가 거절한 임무 요청이 업무 상태에 반영되지 않음(작업 지시 28 10.5, A-6, R16-10)

- **증상:** 관제(`/fms/submit_task`)가 요청을 거절하면(서빙 로봇 제한 T-47, 지도 지점 없음 등) `central_control` 은 오류 로그만 남김. 음식은 READY, 테이블은 COLLECTING·ASSIGNED 에 머물고 관리자 화면에는 아무것도 뜨지 않음. 안내 테이블 바꾸기(`SET_GUIDE_TABLE`) 거절도 같음.
- **원인(확인):** `central_control_node._submitted` 가 `r.accepted` 가 거짓이면 로그만 찍고 끝남. `Restaurant` 에는 거절을 받는 함수가 없었음. `fleet_command` 는 응답을 보지 않음.
- **수정(2026-12-05):** 거절을 `Restaurant` 로 넘기고 임무 종류마다 처리.

  전(`central_control_node._submitted`):
  ```python
  if r.accepted:
      with self.lock:
          cb(r.task_id)
  else:
      self.get_logger().error(f'task rejected: {r.message}')
  ```
  후:
  ```python
  else:
      self.get_logger().error(
          f"task rejected: {kw.get('task_type')} {r.message}")
      with self.lock:
          self.rest.now = time.time()
          self.rest.on_task_rejected(kw, r.message, cb)
  ```
  `restaurant.Restaurant.on_task_rejected`(새 함수) 요지:
  ```python
  if ty == 'GUIDE':      # ASSIGNED, 아직 임무 없음 -> GUIDE_FAILED, 테이블 반환
      v['state'] = 'GUIDE_FAILED'; self._free_table(t)
  elif ty == 'COOK':     # QUEUED, 조리 임무 없음 -> 그 음식만 CANCELED
      it['state'] = 'CANCELED'; self._recompute_order(...)
  elif ty in ('SERVE', 'COLLECT'):   # 상태 유지, 30 s 뒤 다시 요청
      self.task_retry.append([self.now + TASK_RETRY_SEC, dict(kw), cb])
  if first:              # 같은 대상은 알람 한 번
      self.incidents.append(dict(..., reason='TASK_REJECTED', note=message))
  ```
  - `_retry_tick`(`tick` 끝): 때가 된 재요청을 보내기 전에 아직 유효한지(SERVE: 음식 READY·서빙 임무 없음, COLLECT: 테이블 COLLECTING·같은 방문) 봄. 유효하지 않으면 알람을 `CANCELED` 로 해결, 접수되면 `ACCEPTED`(임무 번호)로 해결하고 `TASK_REJECT ACCEPTED` 기록.
  - `fleet_command` 에 응답 콜백을 달아 거절이면 `on_command_refused` → `SET_GUIDE_TABLE` 은 새로 잡았던 테이블을 놓고 `GUIDE_RETABLE` 실패 처리(`_retable_failed`, 기존 RETABLED 실패와 같은 길).
  - 응답이 오지 않는 경우(서비스 시간 초과)는 거절로 보지 않음: 늦게 수락되면 같은 임무가 두 번 생기므로 그대로 둠.
  - 오프라인 도구(`offline_bench.OfflineWorld`)도 `ValueError` 거절을 같은 함수로 넘김. 관리자 화면 알람 문구: "접수 거절 / 30초마다 다시 요청 / 다시 요청해 접수됨 / 취소·해제됨".
- **검증:** 단위 `test_task_reject.py` 6건(안내·조리·서빙 재요청 접수·회수 + 관리자 해제로 알람 CANCELED·테이블 바꾸기 거절·OfflineWorld `serving_robots={'pinky9'}`). 수정 전 코드에는 거절을 받는 함수가 없어 이 시험을 돌릴 수 없음. 전체 `pytest src/frybot` 334 passed. 경량 시뮬 `20261205_22_wo28_105_a6_v07_reject`(v07 세 대, `serving_robots:=pinky9`): SERVE 거절 4건 → 알람 4건·조용한 재요청, 관리자 END_USE 로 테이블 1~3 해제, traceback 0, 남은 프로세스 0. 실기기 확인 필요.

## T-87 양보 상태가 남아 두 로봇이 서로 기다림 등 양보·예약표 어긋남(작업 지시 28 10.5, A-11 (가)(다), R5-12·D3)

- **증상:** (가) 양보로 물러나던 로봇이 새 경로(새 임무·재계획)를 받아도 `yield_to` 가 남아, 상대가 T-24 규칙("나에게 양보 중인 로봇은 기다림")으로 이 로봇을 기다리고 이 로봇은 상대를 기다림(백로그: 모의 rush 41 s). (다) 끊긴 로봇·경로 없는 보류 임무 로봇도 4 s 뒤 비킨다고 계산해 그 노드를 지나는 계획을 세움.
- **원인(확인):** `_adopt` 는 `pending_goal` 만 지우고 `yield_to`/`yield_from` 을 남김. `_resolve_stall` 의 T-24 규칙은 `o.yield_to == r.id and o.route` 만 봐서 낡은 양보 상태도 "물러나는 중"으로 봄. `_hold_estimate` 는 끊김·보류를 보지 않고 4.0 s.
- **수정(2026-12-05, `fleet_core.py`):**

  `_adopt`(추가):
  ```python
  if mode != 'YIELD':
      r.yield_to = r.yield_from = ''
  ```
  `_resolve_stall`, 전 → 후:
  ```python
  if o.yield_to == r.id and o.route and not o.estop and o.online:
  ```
  ```python
  if o.yield_to == r.id and o.route and o.pending_goal is not None \
          and not o.estop and o.online:
  ```
  `_hold_estimate`(`return 4.0` 앞에 추가):
  ```python
  if not o.online or (not o.route and o.task is not None
                      and o.task.state == 'SUSPENDED'):
      return INF
  ```
  - **(나) R5-13 은 넣었다가 되돌림:** 우선순위 뒤집기의 낙관 예약표에서 경로 없이 다시 시작을 기다리는 로봇(`pending_goal` 만)을 5 s 대신 비킬 때까지 점유로 보게 했더니, 실측 모델 30씨앗에서 bottleneck 소요 평균 604.2 → 612.7 s, normal 473.3 → 478.0 s, 의도된 대기 20초 60 → 65·13 → 15 로 나빠지고 다른 지표 이득이 없었음. 원래 조건 `optimistic and (o.route or o.pending_goal)` 로 되돌리고 자리에 이유 주석을 남김.
- **검증:**
  - 단위 `test_yield_state.py` 4건(양보 상태 정리, T-24 대기 조건, 낙관 예약표의 움직이는 로봇 5 s, 끊김·보류 INF). 수정 전 코드에서 (가)·(다) 3건 실패.
  - `test_home_return.py` 의 자연 양보 중 취소 시험은 씨앗 (0, 1, 2) → (0, 1, 3): 씨앗 2 는 이 수정 뒤 260 s 안에 임무를 든 로봇의 RETREAT 가 나지 않음(양보 장면 자체가 없음). 시험 내용은 그대로.
  - `fleet_bench --scenario rush --check`·`moves --map-id test_map_v07 --robots 3 --check`: 20개 조합 판정이 수정 전과 모두 같음, 기본 조합 수치도 같음(`plan_ms` 제외).
  - 실측 모델(2.27 s + 거리 ÷ 0.135 m/s) 30씨앗 `min_cost_eta_rh + sipp`, 수정 전 → 후: 낡은 양보 상태 20 s 넘게 남은 실행 rush 5→0·normal 5→0·bottleneck 19→0·moves 4→0, 서로 가리킴 rush 1→0(moves 2 는 그대로), 계획 없는 정지 30초 rush 1→0, 점유 대기 최대 rush 84.1→30.2 s, 평균 소요 rush 566.4→568.3·bottleneck 605.6→604.2·normal 473.3→473.3·moves 242.4→242.4 s.
  - 경량 시뮬 v07 세 대 `20261205_23`(구성 A)·`24`(구성 B): 둘 다 완료 10·중단 0, traceback 0, 남은 프로세스 0.
  - 남은 것: moves 의 서로 가리킴 2~3건(두 로봇이 함께 물러나는 경우로 보이며 분석 안 함). 7.7 절의 계획 실패(음식을 실은 로봇의 `YIELD_SKIP carrying`)와 실행 13 의 퇴식구 맞물림은 이 수정과 원인이 달라 고치지 않음(작업 지시 28 보고서 10.5).

## T-88 막다른 곳(퇴식구) 진입 구역의 세 대 맞물림(작업 지시 28 10.7, 실행 13)

- **증상:** 경량 시뮬 실행 13(v07 세 대)에서 반납을 끝낸 로봇이 `D1_STOP` 에서 `D1_IN` 으로 나왔는데, `D1_IN` 의 두 출구 `A1`·`B1` 에 `D1_STOP` 을 기다리는 회수 로봇이 한 대씩 서 있어 셋 다 1300 s 동안 움직이지 못함(계획 실패 반복).
- **원인(확인):** 나온 로봇은 임무가 없어(`quiet`) 다른 로봇을 비키게 하지 않고 `YIELD_STAY no_way_back` 으로 머묾. 출구를 비키게 하는 `_clear_exit` 는 임무 없는 로봇만 움직이고, 기다리는 임무 로봇 둘은 재계획이 가끔 성공해 20 s 보류 규칙에도 걸리지 않음. 모의 재현(`wo28_checks/d13_jam_mock.py`)에서 수정 전 300 s 도착 0.
- **결정(기획):** 처음 정한 예방안(막다른 목적지에는 한 대만 다가가고 뒤 로봇은 A1·B1 밖에서 대기)은 실측 30씨앗 bottleneck 평균 소요 +1.1 %(기준 1 % 초과), `rush --check` 판정 3개 조합 변경, 이미 A1·B1 에 선 상태는 못 풂이라 넣지 않고, 대안(출구 막은 임무 로봇 물러나기)으로 감.
- **수정(2026-12-05, `fleet_core.py`):** `_start_move` 의 임무 없는 로봇 `no_way_back` 분기 앞에서 `_clear_dead_end` 를 부르고, 물린 로봇이 있으면 1초 뒤 다시 시도.

  전:
  ```python
  # 돌아갈 길이 막혀 있음: 다시 시도하지 않고 지금 노드에 남음
  r.pending_goal = None
  ```
  후:
  ```python
  if self._clear_dead_end(r, goal):
      r.pending_goal = (goal, mode, self.now + 1.0)
      return False
  # 돌아갈 길이 막혀 있음: 다시 시도하지 않고 지금 노드에 남음
  r.pending_goal = None
  ```
  새 함수:
  ```python
  # [수정 2026-12-05] 작업 지시 28 10.7(T-88): 막다른 곳 세 대 맞물림 풀기
  def _clear_dead_end(self, r: Robot, goal: str) -> bool:
      """막다른 곳 진입 구역의 출구를 막은 임무 로봇을 물러나게 함.

      r 이 막다른 노드 D(이웃 하나)나 그 진입 구역(D, 진입 노드 E, E 의
      이웃)에 서서 나갈 길이 없을 때, 같은 구역에 서서 D 로 가려고
      기다리는 임무 로봇을 구역 밖으로 물러나게 한다. 물러날 자리는 r 이
      goal 로 가는 최단 길을 비우는 곳을 먼저 고른다(한 칸만 물러나 그
      길 위에 서면 둘이 번갈아 비키기를 되풀이함, 경량 시뮬 실행 25).
      r 은 임무 없는 로봇이라 길은 r 의 홈까지로 본다.

      Args:
          r: 나가지 못한 로봇.
          goal: r 이 가려는 노드.

      Returns:
          물러나기 시작한 로봇이 있으면 True.
      """
      for d, adj in self.graph.adj.items():
          if len(adj) != 1:
              continue
          entry = adj[0][0]
          zone = {d, entry} | {n for n, _ in self.graph.adj[entry]}
          if r.node not in zone:
              continue
          for q in sorted(self.robots.values(), key=lambda b: b.id):
              if q.id == r.id or not q.task or q.estop or not q.online \
                      or q.node not in zone or q.heading or q.arm_busy:
                  continue
              goal = q.route[-1].node if q.route else (
                  self.graph.resolve(q.pending_goal[0]) if q.pending_goal
                  else '')
              if goal != d:
                  continue
              # 임무 없는 로봇이라 결국 홈으로 감(goal 은 양보 뒤 돌아갈
              # 노드일 수 있어 진입 구역 안에서 끝남)
              way = set(self._shortest_path(r.node, r.home or goal))
              for n in list(way):
                  way |= self.graph.conflict[n]
              if self._retreat(q, r, goal=d, strict=True,
                               clear=zone | way) \
                      or self._retreat(q, r, clear=zone):
                  q.last_yield = self.now
                  self.m['yields'] += 1
                  self.io.log('YIELD_DEAD_END', robot_id=q.id, zone_id=d,
                              reason=f'exit_for={r.id}')
                  return True
      return False
  ```
  - 막다른 곳은 노드 이름이 아니라 이웃 수(1)로 판단. 물러나는 로봇은 `_retreat` 의 임무 양보와 같아 임무(`task`)를 그대로 들고 `pending_goal` 로 다시 들어감. 음식을 실은 로봇(`carrying`)도 이 경우에는 물러남(`YIELD_SKIP carrying` 은 계획 단계의 "우회 대신 양보" 판단이라 여기와 무관).
  - 첫 판은 한 칸만 물러나(`clear=zone`) 나가는 로봇의 홈 길(B2) 위에 서서, 경량 시뮬 실행 25(구성 A)에서 두 로봇이 약 50 s 마다 번갈아 비키다 시나리오 시간 초과. 나가는 로봇의 홈까지 최단 길을 비우는 자리를 먼저 고르게 고침(`strict=True`, 없으면 예전처럼 아무 자리).
- **검증:**
  - 단위 `test_dead_end_exit.py` 3건: 실행 13 상태에서 세 대 모두 도착·임무 유지·보류 없음, 음식 실은 로봇도 물러남(두 건 모두 수정 전 코드에서 실패), 실행 25 번갈아 비키기 재현(첫 판에서 실패, 수정 전 코드에는 이 장면이 없어 통과).
  - `python3 -m pytest -q src/frybot` 337 passed.
  - 실측 모델 30씨앗(rush·normal·bottleneck·moves v07 세 대, ideal rush·moves 포함 6조건): 평균 소요·의도된 대기·보류·계획 실패가 10.5 최종과 모두 같음. `fleet_bench --scenario rush --check`·`moves --map-id test_map_v07 --robots 3 --check` 20개 조합 판정·수치 같음.
  - 경량 시뮬 v07 세 대 `20261205_27`(구성 A): 완료 10·중단 0, 266.2 s, 주문→전달 중앙 87.0 s(실행 23: 95.7 s), 계획 실패 8 은 모두 7.7 절과 같은 `YIELD_SKIP carrying`. `20261205_28`(구성 B): 완료 10·중단 0, 283.4 s, 주문→전달 중앙 77.3 s(실행 24: 76.8 s). 두 실행 모두 `YIELD_DEAD_END` 0건(이 장면이 나오지 않음), traceback 0, 남은 프로세스 0.
  - 실기기 주행은 실기기 확인 필요.


## T-89 mobile_controller 종료 처리(작업 지시 29 11.1 B-3)

- **증상:** 경량 시뮬(`drive:=cmd_vel`, 세 대)에서 로봇이 경로를 주행하는 중에 `stop_all.sh` 로 끄면 `mobile_controller` 로그에 traceback 1건(`_navigate` → `_stop` → `pub_cmd.publish` 의 `RCLError: publisher's context is invalid`)과 "Error raised in execute callback" 이 남음(실행 `20261205_30_wo29_b3_stop_before`). 2026-11-18 리뷰의 "종료 때 RCLError" 와 R1-5(종료 때 0 속도 없음)와 같은 자리.
- **원인:** SIGINT 로 rclpy 컨텍스트가 먼저 내려가면 경로 스레드의 `while rclpy.ok()` 가 끝나고, 이어서 `_stop()` 이 닫힌 컨텍스트에 0 속도를 내다 RCLError. `main()` 은 `KeyboardInterrupt` 만 받아 `ExternalShutdownException` 길에서는 자세 저장(`locz.save`)을 건너뛸 수 있었음.
- **수정(2026-12-05, `mobile_controller.py`, pinky_driver T-59·T-62 방식):**

  전:
  ```python
  if self.drive != 'kinematic':
      self.pub_cmd.publish(Twist())
  self._dock_cancel()
  ...
  try:
      ex.spin()
  except KeyboardInterrupt:
      pass
  if n.locz is not None:
      n.locz.save(force=True)
  ```
  후:
  ```python
  try:
      if self.drive != 'kinematic':
          self.pub_cmd.publish(Twist())
      self._dock_cancel()
      ...
  except _rclpy.RCLError:
      if rclpy.ok():
          raise
  ...
  # _navigate: 종료로 루프를 나왔으면 성공으로 보고하지 않음
  if not rclpy.ok():
      self._stop()
      return res
  ...
  try:
      ex.spin()
  except (KeyboardInterrupt, ExternalShutdownException):
      pass
  except _rclpy.RCLError:
      if rclpy.ok():
          raise
  finally:
      _on_exit(n)   # 컨텍스트가 살아 있으면 0 속도 1회, 자세 저장·요약
      rclpy.try_shutdown()
  ```
- **검증:** 단위 `test_controller_shutdown.py` 7건(KeyboardInterrupt·ExternalShutdownException·종료 중/실행 중 RCLError·kinematic). 같은 정지 시험 수정 후(`20261205_31_wo29_b3_stop_after`) traceback 0, 세 제어기 모두 정상 종료, 남은 프로세스 0. rclpy 내부의 "Goal state not set"·"exception was never retrieved" 경고 1줄씩은 수정 전후 같음.
- **한계:** stop_all(SIGINT)은 rclpy 가 먼저 컨텍스트를 내리므로 그 길에서는 0 속도를 낼 수 없고, 정지는 `pinky_driver` 의 `cmd_vel_timeout`(0.3 s)이 맡음. 실기기 확인 필요(로봇에 재배포 필요).

## T-90 대역 ai_server 의 잘못된 프레임(작업 지시 29 11.2 C-1)

- **증상:** `kind`·필수 키가 빠지거나 값 형식이 틀린 UDP 프레임 하나에 `KeyError` 등이 `run()` 밖으로 나가 수신 루프 전체가 끝남(R16-43). 이후 DONENESS·TABLE_OCCUPANCY 가 나가지 않음.
- **원인:** `json.loads` 의 `ValueError` 만 받고, 프레임 처리 본문은 예외를 받지 않았음.
- **수정(2026-12-05, `frybot_sim/ai_server.py`):**

  전:
  ```python
  try:
      f = json.loads(data)
  except ValueError:
      continue
  self.frames += 1
  if f['kind'] == 'fryer':
      ...
  ```
  후:
  ```python
  try:
      self._handle(json.loads(data))
  except (KeyError, ValueError, TypeError) as e:
      self._warn_dropped(e)   # 오류 종류마다 10초에 한 번 경고
  ```
  같은 파일의 `post` 는 이유 없는 `except Exception` 을 `(OSError, http.client.HTTPException)` 으로 좁힘(Q-1).
- **검증:** 단위 `frybot_sim/test/test_ai_server_frames.py` 8건(잘못된 프레임 7가지 뒤 정상 프레임 처리, 경고 간격). 수정 전 코드 6 실패·2 통과, 수정 후 8 통과. proto demo(`20261205_34_wo29_proto`) 완료 10·중단 0.

## T-91 관리자 명령 두 번 전송(작업 지시 29 11.2 C-5a)

- **증상:** 관리자 화면 명령 버튼은 pointerdown 과 click 둘 다 보내고 800 ms 안의 click 만 버림. 확인 대화상자(data-confirm)를 0.8초 넘게 띄우거나 길게 누르면 같은 명령이 두 번 감(R16-40, GO_HOME ALL·CANCEL_TASK 등).
- **원인:** 같은 누름에서 나온 click 을 시간 창으로만 거름.
- **수정(2026-12-05, `frybot_web/static/admin.html` `onCommand`):**

  전:
  ```js
  if (e.type === 'click' && Date.now() - lastPress < 800) return;
  if (e.type === 'pointerdown') lastPress = Date.now();
  ```
  후:
  ```js
  if (e.type === 'pointerdown' && e.button !== 0) return;
  if (e.type === 'click' && e.detail > 0) return;  // 포인터 누름의 click
  ```
  화면이 0.5초마다 다시 그려져 click 이 사라질 수 있어 pointerdown 에서 보내는 이유는 그대로. 키보드 Enter·Space 의 click(detail 0)은 보냄.
- **검증:** 헤드리스 Chrome(CDP, `wo29_checks/cdp_admin_test.py`, 관리자 요청은 페이지 안에서 가로채 실제로 보내지 않음), proto 시뮬 실행 34: "전체 홈 복귀"(확인 대화상자) 누르고 1초 뒤 수락 → 수정 전 판(`onCommand` 만 예전으로 바꾼 사본) 요청 2회·대화상자 2회, 수정 후 1회·1회. 길게 누름 1.2 s, 키보드 Enter 는 전후 모두 1회.

## T-92 관리자·테이블·손님 화면의 서버 값 innerHTML(작업 지시 29 11.2 C-5b)

- **증상:** 서버 값 일부(임무 유형·상태, 로봇 상태, 테이블 번호·좌석·상태, 주문 번호·테이블, 지표 이름, 조리 팔 이름 등)를 `esc()` 없이 innerHTML 에 넣음(R16-41).
- **수정(2026-12-05, `admin.html`·`table.html`·`frybot_sim/static/customer.html`):** 서버 문자열에 `esc()`, 손님 화면 onclick 인자는 숫자(`Number()`)와 `esc(JSON.stringify())`. 예:

  전:
  ```js
  '<td>' + t.id + '</td><td>' + (TASK_KO[t.type] || t.type) + '</td>'
  tables.reduce((s, t) => s + t.seats, 0)
  ```
  후:
  ```js
  '<td>' + esc(t.id) + '</td><td>' + esc(TASK_KO[t.type] || t.type) + '</td>'
  const seatSum = tables.reduce((s, t) => s + (Number(t.seats) || 0), 0);
  ```
- **검증:** 헤드리스 Chrome 에서 `/api/state` 응답의 임무·로봇·테이블·주문·알람 문자열에 `<img src=x onerror=...>` 를 넣어 다섯 탭을 그림. 첫 시험(실행 34)에서 좌석 합계 한 곳(문자열이면 이어 붙여 HTML 이 됨)이 남아 실행 96회 → 숫자로 더하게 고친 뒤 디버그 실행 35에서 실행 0회, img 0개, 글자로 표시됨. 테이블 화면(`/table?id=1`)도 0. `node --check` 로 인라인 스크립트 6개 문법 확인. 손님 화면(:8090)은 브라우저 주입 시험을 하지 않음(문법 확인만).

## T-93 Gazebo 런치가 셸의 FRYBOT_MAP_ID 를 따름(작업 지시 29 11.2 C-5c)

- **증상:** 셸에 `FRYBOT_MAP_ID=test_map_v07` 이 남아 있으면 `gazebo.launch.py`(가상 매장 전용 월드)의 로봇 출발 위치(`Graph`)와, `map_id` 를 넘기지 않은 sim.launch(관제)가 실측 지도로 뜸(R16-44).
- **수정(2026-12-05, `frybot_bringup/launch/gazebo.launch.py`):**

  전:
  ```python
  tmp = tempfile.mkdtemp(prefix='frybot_gz_')
  ...
  launch_arguments={'drive': drive, 'rviz': LC('rviz'), ...
  ```
  후:
  ```python
  os.environ['FRYBOT_MAP_ID'] = PROTO_MAP_ID
  tmp = tempfile.mkdtemp(prefix='frybot_gz_')
  ...
  launch_arguments={'map_id': PROTO_MAP_ID,
                    'drive': drive, 'rviz': LC('rviz'), ...
  ```
- **검증:** Gazebo 를 띄우지 않고 런치 함수만 평가(`wo29_checks/check_gz_map.py`, `FRYBOT_MAP_ID=test_map_v07`): 수정 전 출발 위치 지도 `test_map_v07`·sim.launch 에 map_id 안 넘김, 수정 후 `proto`·`map_id: proto`. Gazebo 실제 주행은 하지 않음.

## T-94 DB 저장이 다른 유니크 위반 때 기존 행을 지움(작업 지시 29 11.2 C-7)

- **증상:** 모든 저장이 `INSERT OR REPLACE` 라, 한 테이블에 진행 중 방문이 둘 생기면(부분 유니크 인덱스 `uk_visit_active_table` 위반) 실패 대신 기존 방문 행이 조용히 지워짐(R16-14).
- **원인:** SQLite 의 REPLACE 는 어떤 유니크 제약이든 충돌한 기존 행을 지우고 넣음.
- **수정(2026-12-05, `db.py`, `central_control_node.py`):**

  전:
  ```python
  self.c.execute(f'INSERT OR REPLACE INTO {table}({cols}) VALUES(...)', ...)
  ```
  후:
  ```python
  sql = f'INSERT INTO {table}({cols}) VALUES(...)'
  if pk in row:   # 표의 기본 키(PRAGMA table_info)
      sql += f' ON CONFLICT({pk}) DO UPDATE SET c=excluded.c, ...'
  try:
      self.c.execute(sql, values)
  except sqlite3.IntegrityError:
      self.c.rollback()
      raise
  ```
  호출부 `CentralControl.persist` 는 `IntegrityError` 를 받아 오류 로그와 실행 기록 `DB_REJECT`(visit_id, result=표 이름, reason)를 남기고 콜백을 계속함(업무 상태의 기준은 메모리의 Restaurant).
- **검증:** 단위 `test_db_store.py` 5건(같은 키 갱신, 일부 열 갱신 때 다른 열 유지, 유니크 위반 → 오류·기존 행 유지, AUTOINCREMENT 표, 호출부 DB_REJECT). 수정 전 코드 3 실패. proto demo DB 를 수정 전 실행(`20261205_19_wo28_106_proto`)과 비교(`wo29_checks/db_compare.py`): 표 7개의 행 수·상태 분포 같음, task 키만 C0008·S0009 와 C0009·S0008 로 번호가 바뀜(조리·서빙 임무 접수 순서가 실행마다 다름). 경량 시뮬 32~35 `DB_REJECT` 0건.

## T-95 도킹 구간 실패 뒤 재시도가 도크 한 노드 경로가 되어 일반 구간으로 도크에 들어감(작업 지시 30, R05-01)

- **증상:** 도킹 중 라이다로 서서 `DOCK_BLOCKED`(T-83)를 돌려주면 관제가 재시도하는데, 재시도 경로가 `['D1_STOP']` 처럼 도크 한 노드였음. 로봇의 도킹 분기는 `tgt > 0` 인 마지막 구간에서만 타므로, 한 노드 경로(`reached = -1`, `tgt = 0`)는 일반 Nav2 구간(실측 지도는 전진)으로 도크에 들어감. 라이다 정지(T-46)·`DOCK_BLOCKED` 판정·도크 방향 맞춤이 모두 빠지고, 도착하면 도크 반대 방향을 본 채 `OK` 로 끝나 LOAD 나 충전소 대기로 넘어감. `REJECTED`·`FMS_RESTART`·해제 직후 `E_STOP` 결과도 같았음. 비켜 서기(YIELD) 경로면 일반 구간 대신 cmd_vel 후진 직접 주행으로 들어갔음(역시 도킹 분기 아님).
- **원인:** `on_route_result` 는 `NAV2_FAILED` 일 때만 `_rejoin(avoid=...)` 로 지나온 노드에 되돌렸음. 다른 이유는 `heading` 이 도크로 남고, `_start_move` 의 `start = r.heading or r.node` 가 도크에서 시작하는 경로를 만듦. 로봇 쪽에도 도크 한 노드 경로를 막는 곳이 없었음.
- **재현(수정 전):** `test_dock_retry.py`(모의 관제 v07, 도킹 구간에서 도크 6 cm 앞 실패 주입) → 재시도 경로 `['D1_STOP']`, 계속 막혀도 모의 로봇이 일반 구간으로 들어가 임무가 `DONE`(보류 안 됨). 로봇 `_navigate` 대역(`wo30_checks/robot_branch_probe.py`): 도크 6 cm·22 cm 앞의 `['D1_STOP']` → NORMAL·GUIDE 는 `_nav2_segment(tgt 0)`, YIELD 는 `_step_toward`(후진), 모두 `OK`.
- **수정(2026-12-05, `fleet_core.py`, `mobile_controller.py`, `NavigateRoute.action`):** 실물이 덜 움직이는 쪽을 골랐음. 관제는 서 있는 로봇의 출발점만 바꾸고, 로봇은 의심스러운 경로를 받으면 서서 돌려줌(도크까지 그 자리에서 다시 도킹하는 방법은 로봇이 진입 노드를 모르고 도킹 서버가 앞 노드 기준 3~30 cm 조건을 보므로 고르지 않음).

  관제 전(`_start_move`):
  ```python
  goal = self.graph.resolve(goal)
  self._rejoin(r)
  start = r.heading or r.node        # heading 이 도크면 도크에서 시작
  ```
  관제 후:
  ```python
  goal = self.graph.resolve(goal)
  self._leave_dock_approach(r)       # 새 함수
  self._rejoin(r)
  start = r.heading or r.node

  def _leave_dock_approach(self, r) -> bool:
      dock = r.heading
      if r.route or not dock or dock == r.node \
              or dock not in self.dock_nodes:   # layout.docks() 의 노드
          return False
      if not self._rejoin(r, avoid={dock}):     # 지나온 진입 노드(없으면 가까운 빈 노드)
          return False
      self.io.log('DOCK_REENTRY', robot_id=r.id, zone_id=r.node, ...,
                  reason=f'dock={dock}')
      return True
  ```
  NAV2_FAILED 의 60초 회피(`avoid_node`)는 쓰지 않음(목적지가 그 도크). 재시도 이유 목록에 `DOCK_NO_ENTRY` 를 더해 `route_retries` 를 넘으면 지금처럼 보류(SUSPENDED)·알람, 임무 없는 홈 복귀는 복귀 포기 알람(`HOME_RETURN_FAIL`).

  로봇 후(`_navigate`, 수락 피드백 바로 뒤):
  ```python
  if len(route) == 1 and reached < 0:
      off = math.hypot(route[0].x - self.x, route[0].y - self.y)
      if (self.docks.get((round(route[0].x, 3), round(route[0].y, 3)))
              is not None and off > self.dock_arrive_tol):
          self._stop()
          ...error('... route is only the dock D1_STOP, 60 mm away (> 40 mm): '
                   'not driving into it as an ordinary segment ... (DOCK_NO_ENTRY)')
          res.reached_index, res.reason = reached, 'DOCK_NO_ENTRY'
          gh.abort()
          return res
  ```
  이미 도크에 선 경우(1.2 cm 안이면 바로 성공, `dock_arrive_tol` 안이면 같은 노드 재정렬)는 예전 그대로. 모든 mode(NORMAL·GUIDE·YIELD)에 적용, 시뮬 전용 분기 없음.

  R05-02 로그(`_dock_segment`): 라이다 정지 줄 끝에 `(tol 40 mm)` 를 붙이고, `DOCK_BLOCKED` 줄을 `blocked +200 mm short (> tol 40 mm, rear lidar 80 mm)`(스캔 끊김이면 `rear lidar no fresh scan for 1 s`) 한 줄로 바꿈. 정상 도착도 남은 거리 분포를 모을 수 있음.
- **검증:**
  - 새 단위 19건: 관제 `test_dock_retry.py` 6(재시도 경로가 D1_IN→D1_STOP·B5/C3/A5→H1~H3, 계속 막히면 `route_retries + 1` 번 뒤 `SUSPENDED(DOCK_BLOCKED)`, REJECTED·FMS_RESTART·E_STOP), 로봇 `test_dock_route_guard.py` 9(한 노드 도크 경로 거절 3 mode, 도크 위 즉시 성공, 허용 거리 안 재정렬, 2노드 경로의 도킹 분기, dock_fail 처리, 도크 아닌 한 노드), `test_dock_backwards.py` 4(전진 도킹 앞 라이다 DOCK_BLOCKED·도착, 스캔 없음 DOCK_BLOCKED·도착). 수정 전 코드에서 13 실패(`wo30_checks/new_tests_before.txt`), 수정 후 통과. 전체 `pytest src/frybot` 383 통과.
  - 모의 주입(`wo30_checks/dock_inject.py`, 실행 `20261205_36_wo30_dock_inject_mock`, v07): D1_STOP 1회 막힘 → 다음 경로 `D1_IN D1_STOP`, 임무 완료. 계속 막힘 → 3회 주입 뒤 `SUSPENDED DOCK_BLOCKED`. 홈 H1·H2·H3 1회 막힘 → `B5 H1`·`C3 H2`·`A5 H3`. 홈 계속 막힘 → 각 3회 뒤 `HOME_RETURN_FAIL route=DOCK_BLOCKED` 알람. REJECTED·FMS_RESTART·E_STOP → `D1_IN D1_STOP`. 도크에서 시작한 경로(로봇이 도크 밖) 0건. 수정 전 같은 주입: 다음 경로 `D1_STOP`·`H1`·`H2`·`H3` 한 노드, 계속 막혀도 완료.
  - `fleet_bench --scenario rush --check`·`moves --map-id test_map_v07 --robots 3 --check`: 20개 조합 판정·수치가 수정 전과 같음(다른 열은 계산 시간 `plan_ms` 뿐). 경량 시뮬 v07 demo(`20261205_37_wo30_v07_demo`): 완료 10·중단 0, DOCK 관련 기록 0, traceback 0.
  - 실기기 확인 필요(로봇에 `mobile_controller.py`·인터페이스 재배포 필요): 실제 도킹 서버에서 재시도가 진입 노드로 돌아가 다시 도킹하는지, `DOCK_NO_ENTRY` 가 정상 운행에서 나오지 않는지.

## T-96 전체 재개가 이번 전체 정지와 무관한 정지·보류까지 풂 (2026-12-05, 작업 지시 31, R05-03·R05-04)

### 증상

- R05-03: `RESUME ALL` 뒤에 `ESTOP ALL` 전부터 개별 `ESTOP`·`PAUSE` 로 세워 둔 로봇도 풀림. `NO_PROGRESS`·`NAV2_FAILED`·`ARM_OFFLINE`·`PLAN_FAIL` 로 보류돼 있던 임무도 다시 시작됨(모의: SUSPENDED NO_PROGRESS → ESTOP ALL → RESUME ALL → IN_PROGRESS, 경로 있음).
- R05-04: 전체 정지 중 개별 `RESUME <로봇>` 이 통과해 그 로봇만 주행하고, `all_stopped` 는 참으로 남아 화면은 "전체 비상 정지 중", 조리 팔은 정지. 정지 중 `RETRY_TASK`(COOK)는 `RESUMED` 이벤트를 내지만 공정은 멈춰 있음.

### 원인

- `_all_stop` 의 해제가 `r.estop` 인 로봇 전부에 개별 `RESUME` 을 불렀고, 개별 `RESUME` 은 보류 임무를 사유와 관계없이 `RETRY_TASK` 함. 전체 정지가 무엇을 세웠는지 기억하지 않았음.
- `command()` 의 개별 `RESUME`·`RETRY_TASK` 가 `all_stopped` 를 보지 않았음.

### 수정 (`fleet_core.py`, 관리자 화면, 인터페이스 주석)

전(`_all_stop` 해제):
```python
self.all_stopped = False
robots = [r for r in self.robots.values() if r.estop]
for r in robots:
    self.command('RESUME', r.id)
```
후:
```python
# ESTOP ALL 때: 이미 서 있던 로봇은 all_stop_held(이유: 개별 정지·일시 중단),
# 새로 세운 로봇은 all_stop_robots, 그때 E_STOP 으로 보류한 임무는
# all_stop_tasks(임무 id -> 로봇 id). 정지 중 개별 ESTOP 은 held 로 옮김
self.all_stopped = False
robots, kept_tasks = [], []
for rid in sorted(self.all_stop_robots):
    r = self.robots[rid]
    if not r.estop:
        continue
    r.estop, r.paused, r.fail_count = False, False, 0
    self.io.log('RESUME', robot_id=r.id, zone_id=r.node, reason='ALL')
    robots.append(r)
    t = r.task
    if t is None:
        self._go_home(r)
    elif (self.all_stop_tasks.get(t.id) == r.id
          and t.state == 'SUSPENDED' and t.reason == 'E_STOP'):
        self.command('RETRY_TASK', t.id)
    elif t.state == 'SUSPENDED':
        kept_tasks.append(f'{t.id} {t.reason}')
kept = [f'{r.id}: {self.all_stop_held.get(r.id, "개별 정지")}'
        for r in self.robots.values() if r.estop]
```
응답은 `전체 재개: 로봇 2대, 조리 0건. 유지 1대(pinky2: 개별 정지). 보류 유지 1건(S0001 NO_PROGRESS)` 처럼 남은 것을 붙이고, 같은 내용을 `RESUME ALL` 기록의 reason 에 남김.

전체 정지 중 거절(`command()`, 개별 RESUME 앞):
```python
if self.all_stopped and cmd in ('RESUME', 'RETRY_TASK'):
    msg = '전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요.'
    self.io.log('CMD_REJECT', ..., result=cmd, reason=msg)
    return False, msg
```
- 조리(COOK) 재개 기준(사유 E_STOP)은 그대로(R05-05·06 은 범위 밖).
- 전체 정지 중 `CANCEL_TASK`·`ESTOP` 은 받음. 정지 중 취소·재할당된 임무는 재개 직전 확인(그 로봇의 임무이고 SUSPENDED·E_STOP 인지)으로 건너뜀.
- `snapshot()` 의 `fms.all_stop_kept`: 전체 정지 중 재개 뒤에도 남을 로봇·보류 임무. `admin.html` 머리줄의 '전체 재개' 옆에 "재개 뒤 유지: …" 표시, 이력 '실패' 필터에 `CMD_REJECT`, 확인 문구 정정.
- `FleetCommand.srv`·`AdminCommand.srv` 주석, `command()` docstring 명령 목록(ESTOP ALL·RESUME ALL·SET_GUIDE_TABLE) 정정. 필드는 그대로.

### 검증

- 단위 `frybot_control/test/test_resume_all_scope.py` 11건: 수정 전 6 실패(개별 정지 유지, PAUSE 유지, NO_PROGRESS 보류 유지, 정지 중 개별 ESTOP 유지, 정지 중 RESUME·RETRY_TASK 거절, COOK RETRY_TASK 거절), 수정 후 11 통과(`archive/sim_runs_2026-12-05/wo31_checks/new_tests_before.txt`·`_after.txt`). 정지 중 CANCEL_TASK·REASSIGN, ESTOP ALL 두 번, 정상 주행 정지·재개는 수정 전후 모두 통과(기존 동작 유지).
- `python3 -m pytest src/frybot` 394 통과. `fleet_bench --scenario rush --check` 20개 조합 표가 계산 시간(`plan_ms`) 열 말고 같음.
- 경량 시뮬 `test_map_v07` 로봇 3대(`archive/sim_runs_2026-12-05/20261205_39_wo31_v07_resume_all_rerun`): 안내 중 pinky2 개별 ESTOP → ESTOP ALL → 개별 RESUME pinky1·RETRY_TASK G0001 거절(CMD_REJECT 2건) → RESUME ALL 응답 "전체 재개: 로봇 2대, 조리 0건. 유지 1대(pinky2: 개별 정지)" → pinky1 은 G0001 을 이어 끝내고 pinky3 은 새 안내, pinky2 는 E_STOP 유지 → pinky2 개별 RESUME 으로 G0002 재개. 시나리오 완료 10, traceback 0, 남은 프로세스 0. 화면 캡처 `20261205_39_wo31_v07_resume_all_rerun_shots/`(정지 중 "재개 뒤 유지: pinky2: 개별 정지", 재개 뒤 표시 사라짐). 첫 실행(`20261205_38_…`)에서 재개 뒤 빈 "재개 뒤 유지:" 표시가 남아(`.pill` 의 display 가 hidden 속성을 덮어씀) style 로 숨기게 고친 뒤 다시 돌림.
- T-85: 풀린 로봇의 옛 E_STOP 결과는 시뮬에서 `ROUTE_RETRY "E_STOP stale (released), not counted"` 로 그대로 처리됨. 생존 신호는 명령 처리 직후 바로 발행(`task_manager_node`)되어 새 정지 목록이 곧 나감.
- 실기기 확인 필요(관제 PC 만 바뀜, 로봇 재배포 불필요).

## T-97 전체 재개가 조리를 자동으로 다시 시작함 (2026-12-05, 작업 지시 32, R05-05·R05-06·R05-07)

### 증상

- R05-05 [안전]: 볶음밥 셀 젓기(`STIR_ASSIST`) 중 `ESTOP ALL` → `RESUME ALL` 이면 관제가 그 조리를 바로 `IN_PROGRESS` 로 돌리고 젓기를 다시 보냄. Master 는 시간표를 `grab`(0.0 s)부터 다시 실행하고 `grab` 의 그리퍼 값이 100(열림)이라 오른팔이 웍 안에서 주걱을 놓은 뒤 시작 자세로 직선 이동(두 팔·웍 간섭 검사 없음).
- R05-06: 전체 정지로 보류된 사이 도착한 "성공" 결과를 `on_arm_result` 가 버려 공정 번호(`pc`)가 오르지 않음. 재개 때 이미 끝난 공정(`PLACE_HANDOFF`·`DROP_IN_FRYER` 등)을 다시 보냄. 시뮬 대역(`arm_controller`)은 키프레임 없는 작업의 취소를 거절하고 끝까지 가서 성공을 돌려주므로 시뮬에서 늘 일어남.
- R05-07: 취소 결과가 오기 전에 재개하면 늦게 온 취소 결과가 재개한 조리를 `SUSPENDED(CANCELED)` 로 덮음.

### 원인

- `_all_stop` 해제가 `SUSPENDED(E_STOP)` 조리를 모두 `IN_PROGRESS` 로 돌림(작업 지시 28 6번, 사용자 결정 전 동작).
- `on_arm_result` 의 E_STOP 보류 분기가 성공·실패 모두 "팔을 놓는 신호" 로만 씀.
- COOK 의 `RETRY_TASK` 가 팔 작업 결과 대기(`j.busy`)를 보지 않음.

### 수정 (`fleet_core.py`, 관리자 화면, 인터페이스 주석, COMMANDS 절차)

전(`_all_stop` 해제):
```python
cooks = 0
for j in self.cook_jobs:
    t = j.task
    if t.state == 'SUSPENDED' and t.reason == 'E_STOP':
        t.state, t.reason = 'IN_PROGRESS', ''
        self._event(t, 'RESUMED')
        cooks += 1
```
후:
```python
held = []
for j in self.cook_jobs:
    t = j.task
    if t.state == 'SUSPENDED' and t.reason == 'E_STOP':
        step = self._cook_hold_step(j)
        held.append(f'{t.id} {step}')
        self.io.log('COOK_HOLD', task_id=t.id, order_id=t.order_id,
                    robot_id=j.arm, result=step,
                    reason='팔 자세·주걱·접시 확인 뒤 RETRY_TASK')
msg = f'전체 재개: 로봇 {len(robots)}대'
if held:
    msg += (f'. 조리 보류 유지 {len(held)}건(확인 뒤 RETRY_TASK: '
            f'{", ".join(held)})')
```
전(`on_arm_result`, 전체 정지로 보류된 조리):
```python
if j.task.state == 'SUSPENDED' and j.task.reason == 'E_STOP':
    continue
```
후:
```python
if j.task.state == 'SUSPENDED' and j.task.reason == 'E_STOP':
    self.io.log('COOK_STOP_RESULT', ..., result='OK' if success else 'FAIL')
    if success:
        j.pc += 1
    continue
```
COOK `RETRY_TASK`(새 거절):
```python
j = next((x for x in self.cook_jobs if x.task is t), None)
if j and j.busy:
    msg = ('팔 정지 결과 대기 중: 조리 팔 작업의 정지'
           ' 결과가 오면(최대 '
           f'{COOK_CANCEL_WAIT:g}초) 다시 시도하세요.')
    self.io.log('CMD_REJECT', task_id=t.id, result=cmd, reason=msg)
    return False, msg
t.state = 'IN_PROGRESS'
t.reason = ''
```
`_cook_tick`: 전체 정지로 취소한 팔 작업(`ESTOP ALL` 때 `j.cancel_at` 기록)의 결과가 `COOK_CANCEL_WAIT`(10초) 넘게 없으면 `j.busy` 를 풀고 `COOK_STOP_WAIT` 기록(정지 목록에 든 구동부·Master 는 스스로 섬, T-80·T-82). 그 뒤 RETRY_TASK 를 받음.

- 마지막 팔 공정(`PLACE_HANDOFF`)이 정지 중 성공한 경우: 보류로 두고 READY 는 RETRY_TASK 뒤에 냄. 재시도 때 남은 것은 자원 놓기·READY 뿐이라 팔은 움직이지 않음. 바로 READY 를 내면 사람 확인 없이 서빙 로봇이 접시를 가지러 출발하므로, 사람이 접시가 제대로 놓였는지 본 뒤 내게 함.
- 보류된 조리가 잡은 팔·웍·받는 곳 칸은 그대로(상태가 IN_PROGRESS·CANCELED·DONE 이 아니면 `_cook_tick` 이 자원을 놓지 않음, T-71 과 같은 원칙). 다른 COOK 의 `acq` 가 막혀 그 팔에 목표를 보내지 않음(시험으로 고정).
- 시간 제한(T-77) 맞물림: 제한 시각 검사는 `IN_PROGRESS` 일 때만이라 보류 중에는 돌지 않음. RETRY_TASK 뒤 다음 팔 작업을 보낼 때 새 제한 시각이 잡힘. 결과가 끝내 오지 않으면 10초 규칙(T-71 의 `COOK_CANCEL_WAIT` 값)으로 팔을 놓음. 그 뒤 늦게 온 결과는 `j.busy` 가 거짓이라 무시(공정 번호 그대로, 재시도는 같은 공정부터).
- `snapshot()` 조리 작업에 `hold`(예: `LOAD_BASKET 끝남, 다음 DROP_IN_FRYER`). 관리자 화면 알람: "조리 임무 C0004 중단 (멈춘 공정 LOAD_BASKET 끝남, 다음 DROP_IN_FRYER) — 팔 자세·주걱·접시 확인 뒤 재시도(RETRY_TASK) 또는 취소 — 복구 대기". 새 알람 이름은 만들지 않음(기존 SUSPENDED 알람, 사유 E_STOP). '전체 재개' 확인 문구 정정.
- COOK 재시도 때 보류 사유(`t.reason`)를 지움(전에는 남아 있었음).
- 공정을 처음부터 다시 보내는 것(젓기 `grab` 재실행)은 그대로(B 안 보류). 재시도 전 사람이 할 일은 `docs/COMMANDS.md` "전체 비상 정지와 조리 재개".
- 기존 시험 `test_wo28_fixes.py::test_estop_all_stops_robots_and_cancels_cook_arm` 의 "RESUME ALL 뒤 IN_PROGRESS" 기대를 "SUSPENDED → RETRY_TASK" 로 바꿈(사용자 결정에 따른 동작 변경).

### 검증

- 단위 `frybot_control/test/test_cook_resume.py` 9건: 수정 전 6 실패(재개 후 재전송·보류 유지, 재시도로 끝까지, 정지 중 성공 반영, 마지막 공정, 결과 전 재시도 거절, 10초 뒤 받음), 수정 후 9 통과(`archive/sim_runs_2026-12-05/wo32_checks/new_tests_before.txt`·`_after.txt`). 취소 뒤 자원·칸 반환, 보류된 조리의 팔을 다른 조리가 쓰지 않음, ARM_OFFLINE 보류 재시도는 수정 전후 모두 통과.
- `python3 -m pytest src/frybot` 403 통과. `fleet_bench --scenario rush --check` 20개 조합 표가 `plan_ms` 열 빼고 같음.
- PC 통합(도메인 78, `task_manager cooking·cook_cell` + `master_controller cook_cell` + `cook_arm_driver backend:=fake` 2대, `archive/sim_runs_2026-12-05/20261205_41_wo32_cook_resume_integ`): 볶음밥 `STIR_ASSIST` 중 ESTOP ALL → 정지 중 RETRY_TASK 거절 → 취소 결과(`COOK_STOP_RESULT FAIL STIR_ASSIST CANCELED`) → RESUME ALL 응답 "전체 재개: 로봇 1대. 조리 보류 유지 1건(확인 뒤 RETRY_TASK: C0001 STIR_ASSIST)" → 15초 동안 COOK_STEP 0건·SUSPENDED E_STOP → RETRY_TASK → STIR_ASSIST·STIR_FRY·PLATE·PLACE_HANDOFF → COOK_READY. 실행 40 은 재개 직후 바로 재시도를 보낸 드라이버 순서 실수라 `_bad_order` 로 남김(그 경우도 정지 결과가 와 있어 재시도는 받음).
- 경량 시뮬 proto(`20261205_43_wo32_proto_cook_estop_rerun`, 대역 `arm_controller`): 튀김 `LOAD_BASKET` 중 ESTOP ALL → 대역이 취소를 거절하고 끝까지 가서 성공(`COOK_STOP_RESULT OK`) → RESUME ALL 응답 "전체 재개: 로봇 3대. 조리 보류 유지 1건(확인 뒤 RETRY_TASK: C0004 LOAD_BASKET 끝남, 다음 DROP_IN_FRYER)" → 알람 화면 캡처 `20261205_43_..._alarm.png` → RETRY_TASK → `DROP_IN_FRYER` 부터(LOAD_BASKET 전송 1회) → READY. 시나리오 완료 10. 종료 때 task_manager 에 rclpy 종료 경쟁 traceback 1건(`RCLError: failed to initialize wait set`, Ctrl+C 처리 중 context 무효, 이번 변경과 무관, 미수정). 첫 실행 42 에서는 알람이 "멈춘 공정 LOAD_BASKET" 으로만 보여 `hold` 를 더하고 43 으로 다시 확인.
- 실기기 확인 필요: 실물 팔이 멈춘 자세에서 RETRY_TASK 했을 때의 동작(특히 젓기 `grab` 재실행 시 주걱·두 팔 간섭), 실물 구동부의 취소 결과 시간. 관제 PC 만 바뀜(로봇·팔 재배포 불필요).

## T-98 관리자 화면 테이블 이용 수가 자리 점유 카메라를 보지 않음 (2026-12-05, 작업 지시 34)

### 증상

- 실기기 통합 시험 3(runs/20261205_01_integ3_store1, `occupancy_guide:=true occupancy_camera:=true`) 중, 자리 점유 카메라가 2번(1명)·4번(2명)에 인형을 보고 관제도 그 값을 받는데(`occ_state` occupied), 통합 관제 머리줄은 "테이블 1/6 이용" 으로 나옴(1번만, 접수로 ASSIGNED).

### 원인

- `admin.html` 의 머리줄 집계가 `t.state !== 'AVAILABLE'` 만 셈. 자리 점유 관측(`t.occupancy`, `t.occ_state`)은 테이블 카드의 셋째 줄에만 쓰고 집계에는 넣지 않았음.

### 수정 (`src/frybot/frybot_web/static/admin.html`, 정적 파일만)

전(머리줄):
```js
'<div class="grp"><b>테이블 ' + tables.filter(t => t.state !== 'AVAILABLE').length + '/' + tables.length + ' 이용</b>' +
```
후:
```js
function occSeen(t) {
  return !!t.occupancy && t.occ_state !== 'unknown' && Number(t.occupancy.occupied) > 0;
}
function tableUse(tables) {
  const used = tables.filter(t => t.state !== 'AVAILABLE' || occSeen(t)).length;
  const camOnly = tables.filter(t => t.state === 'AVAILABLE' && occSeen(t)).length;
  return {used, camOnly, camSeen: tables.filter(occSeen).length};
}
...
'<div class="grp"><b>테이블 ' + tableUse(tables).used + '/' + tables.length + ' 이용' +
(tableUse(tables).camOnly ? ' (카메라 ' + tableUse(tables).camOnly + ')' : '') + '</b>' +
```
- 테이블·주문 탭의 테이블 현황 요약에 `사람 있음(카메라) N` 칸 추가(자리 점유 설정 `guide`·`gate` 가 켜져 있거나 관측이 하나라도 있을 때만). 숫자만 넣어 `esc()` 대상 없음.

### 검증

- 떠 있는 관제(관제 재기동 없음, `--symlink-install` 이라 새로 고침으로 반영)에서 /api/state: T1 ASSIGNED·empty, T2 AVAILABLE·occupied 1, T4 AVAILABLE·occupied 2, T6 AVAILABLE·occupied 1(인형 없음, 오검출), 나머지 empty → 기대 4/6(카메라 3).
- headless Chrome 으로 /admin 을 열어 DOM 에서 "테이블 4/6 이용 (카메라 3)", "사람 있음(카메라) 3" 확인, 캡처 `archive/sim_runs_2026-12-05/20261205_t98_admin_header.png`.
- 관측이 없는(자리 점유 끔) 경우의 표시는 화면으로 보지 않음(코드상 칸이 나오지 않고 머리줄은 예전과 같음).
- 머리줄의 "(카메라 N)" 꼬리 문구는 사용자 요청으로 뺌(같은 날, 이용 수 계산과 테이블 현황의 "사람 있음(카메라) N" 은 유지).

## T-99 조리 팔 구동부가 관제 생존 신호가 살아 있는데도 FMS_LOST 로 멈춤 (2026-12-05, 작업 지시 35 A)

### 증상

- 실기기 통합 시험 3의 2회차(`runs/20261205_02_integ3_store2`) 볶음밥 젓기(`STIR_ASSIST`) 중 조리 팔 구동부가 `FMS_LOST`(관제 생존 신호 3 s 넘게 끊김)로 작업을 멈추고 조리가 보류됨. 같은 때 관제 PC 쪽 `/fms/heartbeat` 수신 간격은 최대 0.23 s 로 끊기지 않았음(3회차 측정 `003_integ3_store3`, 상세는 두 실행 폴더의 REPORT.md).
- 3회차는 조리 팔 구동부를 `fms_timeout:=10.0`(촬영용 임시)으로 띄워 끝까지 갔음. 팔 쪽 수신 간격 기록은 없었음.

### 원인

- `cook_arm_driver` 는 `MultiThreadedExecutor(4)` 에서 액션 실행, 관절값 발행 타이머(0.2 s), 상태 타이머(0.5 s), 생존 신호 구독을 모두 한 `ReentrantCallbackGroup`(`cb`)에 두었음.
- 작업 스레드는 키프레임 재생 동안 `self.lock` 을 잡고 직렬 통신(`get_angles`·`send_angles`)을 함. 실물에서 `get_angles` 한 번이 느리면(0.3 s 대) 잠금이 오래 잡힘.
- `_publish` 는 `with self.lock:` 으로 잠금을 기다림. Reentrant 그룹의 타이머는 앞 회차가 끝나기 전에 다음 회차가 다시 실행기에 올라가므로(rclpy 가 꺼내는 즉시 다시 대기 가능), 잠금을 기다리는 `_publish` 가 0.2 s 마다 쌓여 실행기 스레드 4개를 다 채움. 그 동안 생존 신호 콜백이 돌지 못해 `FmsWatch` 의 마지막 수신 시각이 3 s 넘게 갱신되지 않음.
- PC 재현: 가짜 구동부의 `get_angles` 에 0.3 s 지연을 넣으면 젓기 `grab` 이 15.0 s(실기기 15.05 s 와 같음), 잠금을 4.5 s 잡으면 생존 신호 간격 3.98 s 로 `FMS_LOST`.
- `serving_arm_driver` 는 `_publish` 가 작업 중이 아닐 때만 읽어 같은 쌓임이 없고, `master_controller` 는 잠금을 잡는 타이머가 없어(스레드 8) 고치지 않음.

### 수정 (`src/frybot/frybot_arm/frybot_arm/cook_arm_driver.py`)

전(수정 전 사본을 남기지 않아, 바뀐 줄의 수정 표기 주석과 바뀐 내용을 바탕으로 다시 적은 것. 콜백 그룹과 잠금 처리 부분은 그대로):
```python
cb = ReentrantCallbackGroup()
...
self.create_timer(0.2, self._publish, callback_group=cb)
self.create_timer(0.5, self._status, callback_group=cb)
self.create_subscription(
    FleetHeartbeat, '/fms/heartbeat',
    lambda m: self.fms.beat(m.estop, time.monotonic()), 10,
    callback_group=cb)
...
def _publish(self) -> None:
    with self.lock:
        a = self.backend.get_angles()
```
후:
```python
cb = ReentrantCallbackGroup()            # 액션 서버만
cb_timer = MutuallyExclusiveCallbackGroup()
cb_fms = MutuallyExclusiveCallbackGroup()
...
self.create_timer(0.2, self._publish, callback_group=cb_timer)
self.create_timer(0.5, self._status, callback_group=cb_timer)
self.create_subscription(
    FleetHeartbeat, '/fms/heartbeat', self._on_heartbeat, 10,
    callback_group=cb_fms)
...
def _on_heartbeat(self, m: FleetHeartbeat) -> None:
    now = time.monotonic()
    self.fms.beat(m.estop, now)
    if self._hb_last is not None:
        gap = now - self._hb_last
        self._hb_gap_max = max(self._hb_gap_max, gap)
        if gap > 1.0:
            self.get_logger().warning(
                f'생존 신호 수신 간격 {gap:.2f} s (작업 {self.job})')
    self._hb_last = now

def _publish(self) -> None:
    if not self.lock.acquire(blocking=False):
        return                           # 작업이 백엔드를 쓰는 중이면 건너뜀
    try:
        a = self.backend.get_angles()
    finally:
        self.lock.release()
```
- 작업 끝 로그에 `(생존 신호 최대 간격 X s)` 를 붙임(`_job` 이 시작 때 0 으로 초기화).
- `fms_timeout`(기본 3 s)은 바꾸지 않음.

### 검증

- 단위 `frybot_arm/test/test_fms_starvation.py` 2건(실제 노드 + 5 Hz 생존 신호 발행 노드): 잠금을 4.5 s 잡아도 `FMS_LOST` 없음(수정 전 간격 3.98 s 로 실패, 수정 후 통과), 생존 신호를 실제로 끊으면 2.7~4.0 s 안에 `FMS_LOST`(수정 후 통과).
- PC 통합(도메인 78, `task_manager cooking·cook_cell` + `master_controller cook_cell` + 관절값 읽기 1.0 s 지연 가짜 구동부 2대, `archive/sim_runs_2026-12-05/wo35_checks/run_cook35.sh`):
  - `20261205_50_wo35_cook_slow_arms`: 볶음밥 COOK_READY 108.6 s, 팔 작업 11건 모두 OK, FMS_LOST 0, 팔 쪽 생존 신호 최대 간격 0.30 s.
  - `20261205_51_wo35_cook_slow_arms_cut`: 젓기 중 관제(task_manager)를 10 s SIGSTOP → Master FMS_LOST 3.7 s 뒤, cook_arm_a CANCELED.
- `python3 -m pytest src/frybot` 437 통과, `fleet_bench --scenario rush --check` 기본 조합 통과(수치는 작업 지시 32 와 같고 `plan_ms` 만 다름), 경량 시뮬 v07 demo 완료 10·중단 0(`20261205_55_wo35_v07_demo`).
- 실기기 확인 필요: 팔 Pi(jetcobot2·3)에 `frybot_arm` 재배포(`robot_remote jetcobot2 jetcobot3 --deploy`, 사용자 실행) 뒤 `fms_timeout` 기본 3 s 로 볶음밥, 구동부 로그의 수신 간격 경고·최대 간격, 실제 생존 신호 끊김 시 정지 시간.

## 기능 기록: 관리자 화면 조리 재시도·취소, 조리 팔 대기 자세 복귀 (2026-12-05, 작업 지시 35 B·C)

결함 수정이 아니라 기능 추가라 T-번호 없이 적습니다.

### B. 보류된 조리의 재시도·취소 버튼 (`admin.html`)

- 통합 관제에서 조리 팔(튀김 로봇팔·웍 로봇팔)을 고르면, 그 팔을 잡은 COOK 이 `SUSPENDED` 일 때 상세에 "보류" 줄(사유 배지, 임무, 멈춘 공정 — 정지 중 성공이 반영됐으면 "X 끝남, 다음 Y")과 **재시도**(RETRY_TASK)·**취소**(CANCEL_TASK) 버튼이 나옴. 기존 `cmdBtn`·`data-confirm`·`esc()` 그대로.
- 확인 문구: 재시도 "팔 자세·주걱·접시를 확인했습니까? 멈춘 공정부터 다시 합니다.", 취소 "이 조리를 취소할까요? 그 음식 주문이 취소됩니다.".
- 거절 문구(T-96 전체 정지 중, T-97 팔 정지 결과 대기 중, C 의 복귀 중)는 명령 결과 알림(toast)에 그대로 보임.

### C. ARM_RECOVER 명령과 RECOVER 작업

- 명령: `ARM_RECOVER <cook_arm_a|cook_arm_b|ALL>`(관리자 → central_control `FLEET_CMDS` → task_manager). `fleet_core._arm_recover`:
  - 거절: 실측 지도에서 `cooking` 꺼짐, 전체 정지 중("전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요.", `CMD_REJECT`), 모르는 팔, 이미 복귀 중·대기열, 그 팔(또는 셀)에 진행 중인 팔 작업, 그 팔 자원을 잡은 COOK 이 `IN_PROGRESS`, 팔 보고가 IDLE 아님.
  - 받음: 보류된 COOK 이 팔을 잡고 있어도 받음(보류는 복귀 뒤에도 그대로, 자동 재개 없음). 복귀 중 그 COOK 의 RETRY_TASK 는 "조리 팔 복귀 중(...): 끝난 뒤 다시 시도하세요." 로 거절.
  - ALL: 오른팔(cook_arm_a) 먼저, 성공 결과가 온 뒤 웍 팔(cook_arm_b). 실패면 나머지 `SKIPPED`. 결과가 45 s(`RECOVER_WAIT`) 넘게 없으면 취소하고 `FAIL`(`NO_RESULT`). 복귀 중 ESTOP ALL 이면 그 팔 취소, 나머지 `SKIPPED`. 복귀 중인 팔은 새 COOK 이 잡지 않음.
  - 기록 `ARM_RECOVER`(START·OK·FAIL·SKIPPED), `/fms/state` `cooking.recover`(팔별 state·reason·age).
- 작업: `ArmJob` `RECOVER`(Master 가 그 팔로 넘김, 웍 팔이면 Master 의 웍 상태 초기화). `cook_arm_driver`: 지금 관절값을 읽고(없으면 ARM_OFFLINE) 전원을 켠 뒤, 그리퍼가 있으면 `gripper_open` 으로 열고 `base` 로 속도 20 직선 이동(제한 30 s). 취소·정지 목록·FMS_LOST 로 그 자리에 섬. 시뮬 대역 `arm_controller` 는 REST 로 최대 5 s 보간.
- 화면: 조리 팔 상세에 **대기 자세로**(이 팔)·**두 팔 대기 자세로**(ALL), 확인 문구 "팔이 움직입니다. 주걱·접시와 팔 주변을 확인했습니까?", "대기 자세 복귀" 줄(복귀 중·완료·실패·건너뜀, 사유, 몇 초 전), 안내 문구(곧게 감, 두 팔·웍 간섭 검증 전, 쥔 주걱은 떨어짐).
- 주의(실기기 확인 필요): 복귀 경로의 두 팔·웍 간섭 검사는 없음. 2026-12-05 실기기에서 사람이 손으로 두 번 기본 자세로 되돌렸을 때는 문제가 없었으나 RECOVER 작업 자체는 실물에서 돌려 보지 않았음. 젓기 중 멈춘 오른팔은 그리퍼를 먼저 열므로 쥔 주걱이 그 자리에 떨어짐(먼저 손으로 빼 둠).

### 검증

- 단위 `frybot_control/test/test_arm_recover.py` 10건(ALL 순서, 실패 시 건너뜀, 진행 중 COOK 거절, 보류 COOK 유지·복귀 중 재시도 거절, 전체 정지·모르는 팔 거절, 중복 거절, 복귀 중 ESTOP ALL, 결과 없음 시간 초과, 복귀 중 COOK 대기, proto 에서 cooking 값 없이 받음), `frybot_arm/test/test_cook_arm_driver.py` RECOVER 3건(그리퍼 먼저 열고 base 로 속도 20, 웍 팔 그리퍼 명령 없음, 취소·팔 응답 없음).
- PC 통합(`20261205_52_wo35_arm_recover`, 가짜 구동부 2대 + Master): 젓기 중 ARM_RECOVER ALL 은 "팔 복귀 거절: cook_arm_a 작업 중(C0001 STIR_ASSIST); cook_arm_b ..." → ESTOP ALL → RESUME ALL(조리 보류 유지) → ARM_RECOVER ALL "팔 복귀 시작: cook_arm_a, 다음 cook_arm_b" → 순서 a START·OK → b START·OK, 두 팔 관절값이 base 와 0.0° 차(복귀 전 42.4°·69.6°), C0001 은 SUSPENDED(E_STOP) 그대로, 구동부 로그 `RECOVER: OK (생존 신호 최대 간격 0.22 s / 0.23 s)`. 그리퍼 열기는 통합 로그에 남지 않아 단위 시험(가짜 백엔드 명령 순서)으로만 확인.
- 경량 시뮬 proto(`20261205_54_wo35_admin_buttons`, headless Chrome 으로 버튼을 실제 마우스 누름 + 확인 수락, `archive/sim_runs_2026-12-05/20261205_54_wo35_admin_buttons_shots/` 화면 5장·`cdp35.json`): 보류 COOK 에 재시도·취소·대기 자세로 버튼 표시, 전체 정지 중 재시도 → "✖ 전체 정지 중: 전체 재개(RESUME ALL)를 먼저 하세요.", 두 팔 대기 자세로 → "✔ 팔 복귀 시작: cook_arm_a, 다음 cook_arm_b" 뒤 두 팔 완료·조리 보류 유지, 재시도 → IN_PROGRESS, 다시 보류 뒤 취소 → CANCELED.
  - 첫 시도(`20261205_53_...`)에서 proto 지도는 `cooking` 파라미터 없이 조리하는데 ARM_RECOVER 가 "조리(cooking)가 꺼져 있음" 으로 거절됨을 찾아, COOK 접수와 같은 기준(실측 지도에서만 `cooking` 확인)으로 고친 뒤 다시 찍음.

## T-100 출발 전 실패한 경로 뒤 취소하면 로봇이 홈을 나갔다 돌아옴 (2026-12-05, 작업 지시 36, B-13)

### 증상

- 3차 연동테스트 1회차(`runs/20261205_01_integ3_store1`). 15:35:47 안내 임무 G0001 을 pinky1(H1)에 배정, 첫 구간 H1→B5 허가(`ZONE_GRANT B5`). 팔 구동부를 띄우지 않아(운영 실수) 로봇이 주행 전 팔 접기(ARM_FOLD)에 실패, 2 s 뒤 `ROUTE_FAIL ARM_OFFLINE` → 임무 보류.
- 15:42:11 `CANCEL_TASK` → `RETURN_HOME` → `PLAN RETURN H1 len=2`(B5→H1). pinky1 이 H1 에서 B5 로 약 15 cm 나가(`ZONE_ENTER B5` 15:42:21) 다시 H1 으로 도킹(`HOME` 15:42:27). 상세 docs/2026-12-05_INTEGRATION_TEST_3_PLAN.md 8.1절.

### 원인

- `_drive` 가 다음 노드를 허가할 때 `r.heading = nxt`(B5). 지우는 곳은 도착 보고(`on_route_progress`)뿐인데, 로봇이 출발하지 않고 실패해 도착 보고가 없었음. `on_route_result` 실패 분기는 heading 을 지우지 않음(코드 리뷰 R16-03).
- 취소 뒤 `_return_home` 은 `r.node == r.home and not r.heading` 이 거짓이라 복귀를 계획하고, `_start_move` 의 `start = r.heading or r.node` 로 경로가 B5 에서 시작. 로봇은 경로 첫 노드까지 허가 없이 감(R1-6) → 홈을 나갔다 돌아옴.
- 같은 문제를 `_move_to_vertex` 는 시작할 때 heading 을 지워 막고 있었음(관리자 이동 명령은 홈에서 출발).
- 재현: 단위 시험(모의, test_map_v07)에서 ARM_OFFLINE·ARM_TIMEOUT·ARM_BUSY·NO_PROGRESS 모두 취소 뒤 `['B5', 'H1']` 경로. 경량 시뮬(수정을 끈 실행 `archive/sim_runs_2026-12-05/20261205_57_wo36_cancel_before_fix_check`)에서도 취소 뒤 `PLAN RETURN H1 len=2`, `HOME_RETURN_FAIL ... at=B5`(시뮬 로봇은 다시 팔 접기에서 실패해 실제로는 움직이지 않음).

### 수정 (`src/frybot/frybot_control/frybot_control/fleet_core.py` `on_route_result`)

전:
```python
        r.pending_goal = None
        # [수정 2026-11-20] T-44: 다시 시도하지 않는 경로 실패를 기록(임무가
        ...
        self.io.log('ROUTE_FAIL', ...)
```

후:
```python
        r.pending_goal = None
        # [수정 2026-12-05] T-100: 허가만 받고 출발 노드를 떠나지 않은
        # 실패(보고 위치가 출발 노드에서 off_node_dist 안)면 heading 을 지우고
        # 허가한 노드의 락을 풂. ...
        if r.heading and r.heading != r.node and math.dist(
                (r.x, r.y), self.graph.nodes[r.node]) <= self.off_node_dist:
            self.io.log('ZONE_EXIT', robot_id=r.id, zone_id=r.heading,
                        plan_version=plan_version,
                        reason=f'not_departed {reason}')
            r.heading = ''
            self._claim_vertex(r, r.node)
        # [수정 2026-11-20] T-44: 다시 시도하지 않는 경로 실패를 기록(임무가
```

- 판정 기준: 보고 위치가 출발 노드(`r.node`)에서 `off_node_dist`(6 cm) 안. 결과의 `reached` 는 구간 중간에 선 로봇도 출발 번호 그대로라(노드 도착 번호) 출발 전 실패와 구간 중간 실패를 가르지 못함. 6 cm 는 `_rejoin` 이 "노드 위에 있다"고 보는 같은 기준.
- 허가한 노드(B5)의 락도 풂: 보류된 로봇이 들어가지 않을 노드를 잡고 있으면 다른 로봇이 막힘. 로봇 몸은 출발 노드 6 cm 안이라 출발 노드 하나만 잡음.
- 재시도 분기(NAV2_FAILED·REJECTED·FMS_RESTART·DOCK_BLOCKED·DOCK_NO_ENTRY)와 E_STOP 분기는 바꾸지 않음(같은 뿌리가 남는 경우는 보고서 4절).

### 검증

- 단위 `frybot_control/test/test_heading_failed_start.py` 5건: 출발 전 ARM_OFFLINE·ARM_TIMEOUT·ARM_BUSY → 취소 뒤 홈을 나가는 경로 없음·위치 그대로(3건), RETRY_TASK 뒤 경로가 홈에서 시작하고 임무 완료, 구간 중간(8 cm) 실패는 heading 유지·취소 뒤 경로가 앞 노드에서 시작. 수정 전 4건 실패(구간 중간 1건은 통과), 수정 후 5건 통과.
- `python3 -m pytest src/frybot` 442 passed(수정 전 437 + 5). T-95 도킹 재시도·T-69 홈 복귀·T-73 취소 시험 포함.
- `fleet_bench --scenario rush --check` 20개 조합의 판정과 수치가 수정 전과 같음(`plan_ms` 제외).
- 경량 시뮬 v07(`robots:=1 serving_arm:=real`, 팔 구동부 없음) `archive/sim_runs_2026-12-05/20261205_56_wo36_cancel_after_failed_start`: 접수 → 안내 G0001 → ARM_OFFLINE 보류(heading 비움, `ZONE_EXIT B5 not_departed ARM_OFFLINE`) → 취소 → 복귀 경로 없음, 25 s 동안 이동 0.0 cm.
- 실기기 확인 필요. 관제 PC 코드만 바뀌어 로봇·팔 Pi 재배포는 필요 없음.

## T-101 허가만 받고 떠나지 못한 로봇의 다음 경로가 그 노드에서 시작 (2026-12-05, 작업 지시 37)

### 증상

- T-100(작업 지시 36) 조사에서 남은 같은 뿌리. 모의(test_map_v07)와 경량 시뮬에서 확인.
- 허가 직후·출발 전 `ESTOP`(또는 `PAUSE`) → `CANCEL_TASK` → `RESUME` → 새 임무: 새 경로가 `['B5', …]` 로 시작. 이때 로봇은 H1 락만 잡고 있어 **락 없는 B5 로 허가 없이** 감. 경량 시뮬(수정을 끈 실행 `archive/sim_runs_2026-12-05/20261205_59_wo37_estop_cancel_resume_before_fix_check`): `PLAN G0002 len=1` 뒤 `ZONE_GRANT` 없이 `ZONE_EXIT H1`·`ZONE_ENTER B5`.
- 출발 전 재시도 이유(REJECTED·FMS_RESTART·DOCK_BLOCKED·DOCK_NO_ENTRY)와 해제 직후 `E_STOP` 결과, `ESTOP` → `RESUME`(임무 그대로): 재시도 경로가 B5 에서 시작해 새 허가 없이 첫 구간을 감(이 경우는 B5 락이 남아 있음).

### 원인

- T-100 과 같음: `_drive` 가 허가 때 heading 을 두고, 도착 보고로만 지움. 정지(`on_route_result` 의 `r.estop` 조기 반환)·재시도 분기에서는 T-100 의 정리를 거치지 않아 heading 이 남고, `_start_move` 의 `start = r.heading or r.node` 로 경로가 그 노드에서 시작. 로봇은 경로 첫 노드까지 허가 없이 감(R1-6).

### 수정 (`src/frybot/frybot_control/frybot_control/fleet_core.py`)

전(`_start_move`, T-100 의 `on_route_result`):
```python
        self._leave_dock_approach(r)
        self._rejoin(r)
        ...
        start = r.heading or r.node

        # on_route_result, 재시도하지 않는 실패
        if r.heading and r.heading != r.node and math.dist(
                (r.x, r.y), self.graph.nodes[r.node]) <= self.off_node_dist:
            self.io.log('ZONE_EXIT', ...)
            r.heading = ''
            self._claim_vertex(r, r.node)
```

후:
```python
        self._leave_dock_approach(r)
        # [수정 2026-12-05] T-101: 경로 없이 노드 위에 서 있는 로봇은 남은
        # heading(허가만 받고 떠나지 않은 노드)이 아니라 서 있는 노드에서
        # 출발. ...
        self._settle_on_node(r)
        self._rejoin(r)

        # on_route_result
        self._settle_on_node(r, reason)

    def _settle_on_node(self, r: Robot, why: str = '') -> bool:
        if r.route or not r.heading or r.heading == r.node:
            return False
        if not r.online or r.localizing \
                or self.now - r.last_status > STATUS_TIMEOUT_SEC:
            return False
        pos = (r.x, r.y)
        if math.dist(pos, self.graph.nodes[r.node]) > self.off_node_dist:
            return False
        head = r.heading
        r.heading = ''
        keep = {k for k in r.held if k != r.node and math.dist(
            pos, self.graph.nodes[k]) < SAFE_DIST}
        for k in r.held - keep - {r.node}:
            if self.locks.get(k) == r.id:
                del self.locks[k]
        r.held = keep | {r.node}
        self.locks[r.node] = r.id
        note = ' lock_kept' if head in keep else ''
        self.io.log('ZONE_EXIT', robot_id=r.id, zone_id=head,
                    plan_version=r.plan_version,
                    reason=f'not_departed {why}'.strip() + note)
        return True
```

- 자리: `_start_move` 는 정지 해제·재시도·새 임무·홈 복귀가 모두 거치는 경로 시작점이라 한 곳으로 막힘. `_leave_dock_approach`(T-95) 뒤, `_rejoin` 앞에 둠: 도크 쪽 처리가 먼저 heading 을 진입 노드로 바꾸면(heading == node) 건너뛰어 T-95 동작이 그대로.
- T-100 과의 차이(함께 바뀜): 위치 보고가 오래됐거나(1 s 넘음) 끊겼거나 위치 추정 중이면 판정하지 않음, 몸이 SAFE_DIST(15.5 cm) 안으로 걸친 노드의 락은 남김(`_rejoin` 과 같은 기준). 정상적으로 노드 위에 선 로봇은 T-100 과 같은 결과.

### 검증

- 단위 `frybot_control/test/test_heading_at_start_move.py` 10건: 정지(ESTOP·PAUSE)→취소→재개→새 임무 H1 시작(2), 재시도 이유 4종 재시도 경로 H1 시작(4), ESTOP→RESUME 같은 임무 H1 시작·완료(1), 구간 중간 8 cm ESTOP→RESUME 앞 노드 시작(1), LOCALIZING·오래된 보고는 판정 안 함(2). `_start_move` 호출을 끈 상태에서 7건 실패, 수정 후 10건 통과. T-100 시험 5건도 통과.
- `python3 -m pytest src/frybot` 452 passed(442 + 10).
- `fleet_bench --scenario rush --check`: 20개 조합 판정 같음. sipp·independent·cooperative 15개 조합 수치 같음. ccbs 5개 조합 수치가 바뀜(모두 통과). 원인은 한 곳: 공동 계획 실패(PLAN_FAIL) 분기가 허가 직후 출발 전인 로봇(pinky1, N38_50 → N38_28)의 경로를 끊었고, 다음 시도가 예전에는 N38_28, 이제는 서 있는 N38_50 에서 시작(`archive/sim_runs_2026-12-05/wo37_checks/trace_ccbs*.py`).
- 경량 시뮬 v07(`robots:=1`) `archive/sim_runs_2026-12-05/20261205_58_wo37_estop_cancel_resume`: 허가 직후 ESTOP(출발 노드에서 0.4 cm) → 취소 → RESUME → 새 손님: `ZONE_EXIT B5 not_departed` → `PLAN G0002 len=2`(`['H1', 'B5']`) → `ZONE_GRANT B5` 뒤 출발, 허가 전 이동 0.0 cm.
- 경량 시뮬 v07 demo `20261205_60_wo37_v07_demo`: 임무 완료 10 / 중단 0(작업 지시 35 의 `20261205_55` 와 같음).
- 실기기 확인 필요. 관제 PC 코드만 바뀌어 로봇 재배포는 필요 없음.

## T-102 안내 도착만으로 주문·조리가 열림 (2026-12-05, 편집장 요청)

### 증상

- 3차 촬영 로그: 소프트웨어 `SEATED` 16:38:24.719 → `ORDER` 16:38:25.268 → `COOK_STEP` 16:38:25.377 KST. 안내 로봇이 B2 에 도착한 지 0.55 초 만에 주문이 접수되고 0.66 초 만에 웍질이 시작됨.
- 대역 실험에서 자리 점유 0(사람 없음)을 기록한 상태에서도 도착 직후 메뉴 주문이 받아져 COOK 이 나감.

### 원인

- `restaurant.on_task_event` 가 GUIDE `ARRIVED` 를 받으면 방문을 `SEATED`, 테이블을 `IN_USE` 로 바로 바꿈. 테이블 화면(`table.html`)은 테이블이 `IN_USE` 이면 메뉴를 열고, `place_order` 는 `IN_USE`·`VACANT_CHECK` 이면 주문을 받아 음식마다 COOK 을 요청함. 손님이 실제로 앉았는지는 어디에서도 보지 않았음.

### 수정

- 안내 도착 때 방문은 예전처럼 `SEATED`(안내 도착, 시뮬 손님이 자리로 감·`SEATED` 기록·`checkin_to_seat` 그대로), 테이블은 `ASSIGNED` 로 둠(착석 확인 대기, snapshot `seat_wait: true`). 상태 이름을 새로 만들지 않아 DB·I/F 의 테이블 상태 목록은 그대로.
- 착석 확인(`SEAT_CONFIRMED` 기록, `result` 가 확인 출처):
  - `OCCUPANCY`: **도착 뒤에 받은** `TABLE_OCCUPANCY` '사람 있음'이 `occupancy_hold_sec`(기본 3초) 이상 이어짐. 도착 때 셈을 비워 도착 전(이전 방문·안내 중) 관측은 쓰지 않음. '사람 없음'이 오거나 관측 사이가 `occupancy_valid_sec`(5초)를 넘으면 처음부터 다시 셈. 관측이 없으면 확인하지 않음.
  - `ADMIN`: 관리자 `SEAT_CONFIRM <테이블>`(관리자 화면 테이블 카드의 "착석 확인"). 자리 점유 카메라가 없는 실기기(`occupancy_camera` 기본 꺼짐)는 이 방법뿐.
- 확인 전 주문은 거절("착석이 확인된 뒤에 주문할 수 있습니다.", `ORDER_REJECT` reason `seat_unconfirmed` + 마지막 관측). 화면을 거치지 않은 `/api/orders` 요청도 같음. COOK 은 확인 뒤 주문(테이블 화면 "주문하기" = 명시적 확정)에서만 나감.
- 앉지 않고 떠난 손님: 태블릿 이용 종료는 거절, 관리자 `END_USE` 로 끝냄.
- 화면: 테이블 화면은 확인 전 "자리에 앉아 주세요 / 착석이 확인되면 여기에서 메뉴를 고를 수 있어요."(상단 "착석 확인 중"), 관리자 화면 카드 "착석 확인 대기(주문 전)" + 버튼. 손님 시뮬레이터·`scenario_runner`·`fleet_bench` 손님은 확인 뒤에 주문(벤치는 도착한 방문 테이블에 1초마다 '사람 있음' 대역 관측).

```python
# 수정 전 (restaurant.on_task_event, GUIDE)
elif st == 'ARRIVED':
    v.update(state='SEATED', seated=self.now)
    t['state'] = 'IN_USE'
# 수정 후
elif st == 'ARRIVED':
    v.update(state='SEATED', seated=self.now)
    t['seat_obs'] = None          # 테이블은 ASSIGNED, 착석 확인 뒤 IN_USE

# 수정 후 (on_table_occupancy 앞부분)
if self._seat_waiting(t):         # ASSIGNED + 방문 SEATED
    return 'IN_USE' if self._seat_observed(t, occupied_seats, prev) else None

# 수정 후 (_seat_observed 핵심)
if occupied <= 0:
    t['seat_obs'] = None; return False
if since is None or prev is None or prev[0] <= 0 \
        or self.now - prev[1] > self.occupancy_valid_sec:
    since = t['seat_obs'] = self.now
if self.now - since < self.occupancy_hold_sec: return False
self._confirm_seat(t, 'OCCUPANCY')
```

### 검증

- 새 `test_seat_confirm.py` 7건: 도착 0.55 초 뒤 주문(자리 점유 0) 거절·COOK 0, 사람 없음이 이어지면 확인 안 됨, 도착 뒤 3초 이어진 '사람 있음' → IN_USE → 주문에서만 COOK, 도착 전 관측 불사용, 끊김·오래된 관측은 다시 셈, 관측 없음은 관리자 확인만, 다른 상태의 SEAT_CONFIRM 거절, 앉지 않은 손님 관리자 종료. 수정 전 코드에 붙이면 7건 모두 실패.
- 기존 시험 5개 파일의 착석 도우미에 관리자 착석 확인 한 줄을 넣음(시험 의도 그대로). `python3 -m pytest src/frybot` 459 passed(452 + 7).
- `fleet_bench --scenario rush --check`: 20개 조합 판정·수치가 작업 지시 37 결과와 같음(대본의 도착→주문 5초가 확인 3~4초보다 김). `archive/sim_runs_2026-12-05/seat_confirm_checks/bench_after.txt`.
- 2026-12-06 경량 시뮬(사용자 요청, `archive/sim_runs_2026-12-06/`, 집계 `seat_confirm_flow.txt`):
  - `20261206_01_seat_confirm_proto_demo`(가상 매장 demo): 손님 3팀 모두 SEATED → `SEAT_CONFIRMED OCCUPANCY`(도착 뒤 5.5~6.7초) → ORDER(확인 뒤 0.4~1.1초) → COOK. 확인 전 COOK 0건, 임무 완료 10·중단 0.
  - `20261206_02_seat_confirm_v07_demo`(`map_id:=test_map_v07` demo): 같은 순서(확인 6.0~6.4초). 확인 대기 테이블마다 `/api/orders`로 직접 보낸 주문 3건이 모두 "착석이 확인된 뒤에 주문할 수 있습니다."로 거절되고 `ORDER_REJECT seat_unconfirmed occupied=0` 기록, COOK 은 주문 음식 수(4)만큼만. 임무 완료 10·중단 0.
  - `20261206_03_seat_confirm_admin_no_occupancy`(`sim_occupancy:=false`, 손님 1팀 수동): 도착 직후·30초 뒤 주문 모두 거절(`no observation`), 다른 테이블 `SEAT_CONFIRM` 거절, 관리자 `SEAT_CONFIRM` 뒤 IN_USE·COOK 0, 그 뒤 주문에서만 COOK 1.
- 화면(테이블·관리자·손님 시뮬레이터) 표시는 브라우저로 보지 않음(확인 필요). 실물 자리 점유 카메라가 로봇·안내 중 손님을 '사람 있음'으로 보는 경우와 확인까지 걸리는 시간은 실기기 확인 필요.

## T-103 CCBS 공동 계획이 같은 충돌을 되풀이해 16% 실패, 혼자 계획한 SIPP 로 넘어가 21초 대기 (2026-12-09)

### 증상

- 기본 플래너를 ccbs 로 바꾸고 `fleet_bench --scenario rush --check` 를 돌리자 ccbs 만 실패(의도된 대기 20초 1건, 최대 21.6초). 시드 10개로 늘리면 rush·normal(ideal) 에서 ccbs 가 실패(1건·2건)하고 normal/ideal 은 sipp 보다 전체 소요가 22.8초 길었음.
- 20초를 넘긴 3건(rush 시드 2, normal 시드 5·7) 모두 한 로봇이 옆 노드(N153_28, N153_50)에 비켜 서서 맞은편 로봇이 통로를 다 지날 때까지 21.3초 기다린 계획(kind `plan`).

### 원인

- 그 계획은 CCBS 해가 아니라 CCBS 실패 뒤 대체로 쓴 SIPP(혼자 계획) 결과. rush 시드 2 에서 공동 계획 61번 중 17번, 시나리오 3종 x 5시드에서 937번 중 148번(16%)이 탐색 상한(120 노드)에 걸려 실패. 상한을 5000 노드·3초로 늘려도 같음.
- 실패한 호출은 같은 충돌 하나(예: pinky1 x pinky2 @N101_28)를 400번 펼쳐도 그대로였음. 한쪽 가지의 제약이 그 로봇의 **출발 노드**에 걸렸는데, 하위 SIPP 는 출발 노드가 이미 겹치면 물러날 시간(grace 3초, `base.start_interval_end`)을 주도록 되어 있어 제약을 무시하고 같은 경로를 돌려줌. 비용이 같은 그 가지가 계속 먼저 뽑혀 상한까지 반복.
- 한쪽 가지는 충돌한 노드가 아니라 상대 노드(가까운 노드일 수 있음)에 제약을 걸고 확장 범위도 가지마다 달라, 충돌 판정과 제약이 같은 점유를 가리키지 않았음.
- 실패 뒤 대체 계획에는 sipp 모드의 보조(`_yield_instead`, `not self.planner.joint` 조건)가 없어 긴 대기가 그대로 남음.

### 수정

- `planners/ccbs.py` 신규(CCBS = CBS + SIPP). 충돌 판정과 제약을 같은 규칙으로 맞춤: 점유는 base.py 락 규칙(앞 노드 출발 ~ 다음 노드 도착), 충돌은 같은·가까운 노드 + pad 겹침, 가지 제약은 "그 로봇이 자기 노드를 상대 점유 ± pad 동안 비움". 출발 노드 제약은 `SippPlanner.plan(start_limit=)` 로 넘겨 grace 없이 지킴. 지금 서 있는 노드를 지금 비우라는 제약은 해 없음으로 가지를 버림.
- `planners/sipp.py`: `plan()` 에 `start_limit`(기본 INF, 예전과 같음).
- `planners/cbs.py` 는 순수 CBS(Sharon 2015)로 다시 씀: 0.5초 시간 격자 A* 하위 탐색, (노드, 칸) 제약, SIPP 쓰지 않음. 이름 `cbs` 로 새로 등록(비교용). 이전 파일은 `archive/sim_runs_2026-12-09/planner_compare/cbs_before_20261209.py.orig`.
- 기본 플래너는 처음엔 sipp 로 되돌렸다가, 아래 최종 수정 뒤 ccbs 로 변경(2026-12-09, planners/__init__.py DEFAULT_PLANNER·task_manager_node·sim/real/gazebo 런치).

### 검증

- 새 `test_joint_planners.py` 5건(start_limit 기본값 동일, 출발 노드 제약 즉시 → None, 나중 제약 지킴, ccbs·cbs 마주 오는 두 로봇 해·충돌 없음). `frybot_control` pytest 249 passed.
- 공동 계획 성공률(rush·normal·bottleneck x 5시드): ccbs 789/937 → 932/932. cbs(순수) 756/948(실패 20.3%, 칸 하나씩 막는 CBS 특성).
- `fleet_bench --check`(min_cost_eta_rh, 기준선 sipp), 수치는 `archive/sim_runs_2026-12-09/planner_compare/bench_sipp_ccbs_cbs.txt`:
  - 가상 매장 6조건(시나리오 3 x 시간 모델 2, 시드 10): ccbs 6/6 통과, sipp 4/6(rush·bottleneck measured 실패), cbs 3/6.
  - v07 moves measured 시드 30: sipp·cbs 통과, ccbs 실패 1건(시드 28, 대기 25초). CCBS 가 해를 제대로 찾았고, 도착 시각 합을 줄이려 한 대를 오래 세운 계획. CCBS 비용에 대기 한 번 상한이 없어서이며 남은 과제.
- 경량 시뮬·Gazebo 는 돌리지 않음(기본값 결정 뒤 확인). 실기기 확인 필요.
- 추가(같은 날): ccbs 비용에 대기 상한 벌점(한 노드 대기 20초 초과 1초당 10초)을 넣음(`wait_limit`, `wait_penalty`, 순수 CCBS 와 다른 frybot 변형). 같은 비교에서 ccbs 수치가 벌점 전과 같았음. v07 시드 28 은 A5-C3-B5-H1 한 줄 통로에서 pinky2 가 B5 에 계속 머물(hold INF) 예정이라 pinky1 이 먼저 지나가야 하고, pinky2 가 옆 H2 로 물러났다 돌아오는 해는 SIPP 가 출발 노드 재진입을 허용하지 않아(`ivals[start]` 첫 구간만) 만들 수 없음. 남은 해가 27초 대기뿐이라 벌점으로 바뀌지 않음. 재진입을 허용하는 실험은 v07 을 통과시키지만 다른 조건(rush/ideal, bottleneck/measured)에서 새 실패가 생겨 반영하지 않음. 수치 `bench_sipp_ccbs_cbs_penalty.txt`.
- 최종 수정(같은 날): 충돌 없는 해라도 한 노드 대기가 `wait_limit`(20초)를 넘으면 바로 쓰지 않고 상한 안에서 다른 해를 더 찾고, 끝까지 없으면 None 을 돌려 SIPP 로 혼자 계획하게 함(`plan_joint`). 거절 대신 그 해를 끝내 쓰는 변형은 v07 시드 28 이 그대로 실패해 버림. 새 단위 1건(`test_ccbs_rejects_long_wait`), `frybot_control` pytest 251 passed.
- 최종 비교(`bench_final_ccbs_reject.txt`): ccbs 가상 매장 6조건·v07 moves measured 30회 모두 통과(v07 최대 대기 13초, 전체 소요 중앙값 sipp 와 같음). 가상 매장에서 sipp 대비 전체 소요 중앙값 rush -19.9/-56.4초, normal +13.2/-31.8초, bottleneck -13.8/-39.6초(ideal/measured). sipp 는 rush·bottleneck measured 실패, cbs 는 3조건 실패.
- 기본 플래너를 ccbs 로 바꿈(planners/__init__.py, task_manager_node.py, sim·real·gazebo 런치).
- 경량 시뮬(`sim.launch.py rviz:=false` + `scenario --scenario demo`, 플래너 인자 없이 기본값): `runs/20261209_01_ccbs_proto_demo` 임무 완료 10/중단 0, 공동 계획 25/실패 0, 계획 실패 0. `runs/20261209_02_ccbs_v07_demo`(`map_id:=test_map_v07`) 완료 10/중단 0, 공동 계획 28/실패 0, 계획 대기 최대 14.7초. Gazebo·실기기는 확인하지 않음(실기기 확인 필요).
- Gazebo(`gazebo.launch.py rviz:=false`, 기본 플래너 ccbs, `runs/20261209_03_ccbs_gazebo_demo`) demo: 시나리오 완료, 임무 완료 10, 공동 계획 66/실패 0, 계획 실패 1, 통행 허가 대기 최대 24.3초, stalls 27(경량 시뮬보다 큼, 같은 조건 sipp Gazebo 비교는 안 함). 중단 5건은 시험 중 보낸 정지 명령(개별 ESTOP 1, PAUSE 1, ESTOP ALL 3대)으로 생긴 것이며 모두 재개 뒤 완료.
- 같은 실행에서 관리자 명령 확인: 개별 ESTOP(5초간 이동 0, 임무 SUSPENDED E_STOP) → RESUME(멈춘 단계부터 재개), PAUSE(이동 0, PAUSED) → RESUME, ESTOP ALL(3대 이동 0, all_stopped) 중 개별 RESUME 거절 → RESUME ALL(3대 재개). GO_HOME 은 임무 중 로봇을 설계대로 거절했고, 대기 로봇은 1대(61초)·ALL(61초) 모두 홈 도착. 실기기 확인 필요.
