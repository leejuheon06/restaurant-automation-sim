# 39) ROS 2 통신 미들웨어 Zenoh 기술조사 (Fast DDS 비교)

> 상태: Confluence 39번 페이지(47743002)에 게시한 내용의 원고. 작성 2026-12-15. 문헌 조사이며 Zenoh는 아직 설치하거나 측정하지 않음.

### 기술조사 목적

FryBot은 관제 PC 1대가 Pinky 3대, JetCobot 3대와 Wi-Fi로 통신하며 전체 임무를 관리하는 중앙 관제 구조이다. 현재는 ROS 2 Jazzy의 기본 미들웨어인 Fast DDS를 사용한다.

2026년에 출시된 ROS 2 Lyrical에서는 Fast DDS 외에 Zenoh도 미들웨어로 선택할 수 있다 [11]. Zenoh는 라우터를 중심으로 기기를 연결하므로, 관제 PC를 중심으로 통신하는 FryBot에 더 적합할 가능성이 있다.

현재 사용하는 Jazzy에서도 Zenoh 패키지(`ros-jazzy-rmw-zenoh-cpp`)를 별도로 설치해 적용할 수 있음을 확인하였다. 따라서 ROS 2 버전을 올리지 않고도 두 방식을 비교할 수 있다. 이에 Zenoh의 통신 구조와 Fast DDS와의 차이를 조사하고, FryBot에서 비교 시험할 항목을 정리하였다.

### 기술조사 결과

**현재는 Fast DDS를 유지하고, Jazzy에 Zenoh를 별도로 설치해 PC 시뮬레이션부터 비교 시험한다.** Zenoh는 중앙 관제 구조에 맞을 가능성이 있지만, FryBot 환경에서 측정한 값이 없다. 11월 시험의 연결 지연은 공유기에 연결된 기기가 많아 생긴 문제로, 전용 공유기로 바꾼 뒤 해결되어 교체가 급하지 않다.

| 구분 | Fast DDS (현재) | Zenoh (rmw_zenoh_cpp) |
| --- | --- | --- |
| ROS 2 Jazzy에서의 위치 | 기본 미들웨어, 함께 설치됨 [1] | 별도 설치하는 비(非) DDS 미들웨어 [2] |
| 상대를 찾는 방식 | 참가자끼리 직접 탐색, 기본은 멀티캐스트 [4] | 라우터가 상대를 알려 줌, 멀티캐스트는 기본 꺼짐 [6], [7] |
| 별도 프로세스 | 필요 없음 | 라우터(rmw_zenohd) 실행 필요 [6] |
| 기본 전송 | UDP, 같은 기기는 공유 메모리 [5] | TCP, 공유 메모리는 기본 꺼짐 [7] |
| 기기 간 데이터 경로 | 노드끼리 직접 | 기본 설정에서는 라우터를 거침 [7] |
| 탐색 범위 설정 | ROS_AUTOMATIC_DISCOVERY_RANGE, ROS_STATIC_PEERS | 두 변수를 지원하지 않음 [3]. Zenoh 설정으로 지정 |
| 중단 시 영향이 큰 지점 | 중앙 프로세스 없음 | 라우터 |

### 기술조사 내용

**1. Zenoh와 rmw_zenoh**

Zenoh는 발행·구독(pub/sub)과 질의(query)를 함께 제공하는 통신 프로토콜이다 [8]. ROS 2는 통신 계층을 RMW(ROS Middleware)라는 공통 인터페이스로 분리해 두었고, rmw_zenoh_cpp는 이 자리에 Zenoh를 넣는 구현이다. 노드 코드는 그대로 두고 환경 변수 `RMW_IMPLEMENTATION`으로 선택한다.

**2. 상대를 찾는 방식**

![Fast DDS와 Zenoh의 탐색 방식 비교](images/2026-12-15/zenoh_discovery.png)

*그림 1. 탐색 방식 비교. 점선은 탐색 관계, 실선은 데이터 전달을 나타낸다.*

Fast DDS의 기본 탐색은 참가자를 찾는 단계(PDP)와 토픽의 송수신자를 맞추는 단계(EDP)로 나뉜다 [4]. 참가자끼리 정보를 주고받으므로 참가자가 n개이면 탐색 관계는 n(n−1)/2쌍이 된다. 5개일 때 10쌍, 50개일 때 1,225쌍이다. 이는 관계의 수이며, 실제 통신량은 참가자마다 가진 송수신자 수에 따라서도 달라진다 [9].

rmw_zenoh의 노드는 실행할 때 라우터에 연결하고, 라우터에게서 다른 노드의 정보를 받는다. 같은 기기 안에서는 상대를 찾은 뒤 데이터를 노드끼리 직접 주고받는다 [6], [7].

Zenoh 개발사는 탐색 통신량이 97~99.9% 줄었다고 발표하였다 [9]. 다만 2021년에 로봇 1대와 노트북 1대로 시험한 결과이고, rmw_zenoh가 아닌 DDS 연결용 브리지를 사용했다. FryBot에서 같은 효과가 난다는 근거로 쓸 수는 없다.

Fast DDS에도 탐색 정보를 서버로 모으는 Discovery Server 기능이 있다 [10]. 탐색 통신을 줄이는 방법이므로 Zenoh와 함께 비교할 수 있는 대안이다.

**3. FryBot에 적용할 때의 구성**

![현재 구성과 Zenoh 적용 구성안](images/2026-12-15/zenoh_frybot_layout.png)

*그림 2. 현재 구성과 Zenoh 적용 구성안. 오른쪽은 문서를 바탕으로 한 안이며 시험하지 않았다.*

현재는 `ROS_STATIC_PEERS`로 탐색 상대를 제한해 Pinky끼리 서로 찾지 않게 한다. Zenoh에서는 이 변수를 쓸 수 없으므로 기기마다 라우터를 띄우고, 각 라우터를 관제 PC의 라우터에 연결하는 구성이 적합하다. 관제 PC에만 라우터를 두면 로봇 안의 노드끼리도 상대를 찾거나 통신할 때 Wi-Fi에 의존하게 된다.

적용에 필요한 작업은 다음과 같다.

- 관제 PC, Pinky 3대, JetCobot 3대에 rmw_zenoh_cpp를 설치한다.
- 기동 프로그램에서 탐색 상대를 지정하는 부분을 라우터 실행과 주소 설정으로 바꾼다.
- 전체 기기를 한 번에 전환한다. Zenoh는 DDS와 프로토콜이 달라 일부만 바꾸면 서로 통신할 수 없다.

**4. 기대 효과와 주의할 점**

| 항목 | 내용 | FryBot에서 확인할 것 |
| --- | --- | --- |
| 기동 시간 | 탐색 통신이 줄면 연결이 빨라질 수 있음 | 전용 공유기에서 두 미들웨어의 연결 시간 비교 |
| Wi-Fi 손실 | 손실된 데이터를 TCP가 재전송함 | 생존 신호가 밀렸다가 늦게 도착할 때 1초 끊김 판정이 어떻게 반응하는지 |
| 라우터 중단 | 그림 2의 구성에서는 기기 간 데이터가 라우터를 거치므로, 관제 PC의 라우터가 멈추면 통신이 끊길 것으로 예상됨(시험 전) | 로봇이 안전하게 멈추는지, 라우터를 다시 띄우면 복구되는지 |
| QoS | Deadline과 Lifespan은 구현되지 않음 [7] | FryBot 자체 Python 노드에서는 사용처를 찾지 못함. Nav2 등 외부 패키지는 확인 필요 |
| 기동 시 부하 | CPU 부하가 높으면 일부 서비스 호출이나 저장된 메시지가 빠질 수 있다는 알려진 문제가 있음 [6] | 지도처럼 한 번만 보내는 토픽과 Nav2 기동 |

**5. 비교 시험 제안**

1. 관제 PC에서 같은 시뮬레이션을 두 미들웨어로 실행해 임무 완료 수와 오류를 비교한다.
2. 통과하면 같은 전용 공유기와 지도에서 실기기를 시험한다. 기동 시간, 수신 끊김, CPU, 비상 정지, 라우터 중단 후 복구를 비교한다.

### 참고 문헌

- [1] ROS 2 Documentation, "Different ROS 2 middleware vendors," Jazzy. [원문](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Different-Middleware-Vendors.rst)
- [2] ROS 2 Documentation, "RMW implementations," Jazzy. [원문](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Installation/RMW-Implementations.rst)
- [3] ROS 2 Documentation, "Improved Dynamic Discovery," Jazzy. [원문](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Tutorials/Advanced/Improved-Dynamic-Discovery.rst)
- [4] eProsima, "Fast DDS: Discovery." [원문](https://fast-dds.docs.eprosima.com/en/latest/fastdds/discovery/discovery.html)
- [5] eProsima, "Fast DDS: Transport Layer." [원문](https://fast-dds.docs.eprosima.com/en/latest/fastdds/transport/transport.html)
- [6] ros2/rmw_zenoh, "README," jazzy branch. [원문](https://github.com/ros2/rmw_zenoh/blob/jazzy/README.md)
- [7] ros2/rmw_zenoh, "Design," jazzy branch. [원문](https://github.com/ros2/rmw_zenoh/blob/jazzy/docs/design.md)
- [8] Eclipse Zenoh, "What is Zenoh?" [원문](https://zenoh.io/docs/overview/what-is-zenoh/)
- [9] A. Corsaro, "Minimizing Discovery Overhead in ROS2," 2021. [원문](https://zenoh.io/blog/2021-03-23-discovery/)
- [10] eProsima, "Fast DDS: Discovery Server." [원문](https://fast-dds.docs.eprosima.com/en/latest/fastdds/discovery/discovery_server.html)
- [11] ROS 2 Documentation, "RMW implementations," Lyrical. [원문](https://docs.ros.org/en/lyrical/Installation/RMW-Implementations.html)
