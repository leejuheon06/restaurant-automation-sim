#!/usr/bin/env python3
"""자이로·바퀴 오도메트리·AMCL 의 회전각 비교 (작업 지시 60).

[수정 2026-12-15] 신규. IMU 를 위치 추정에 섞을지 판단하려고, 같은 bag 의
imu_raw 각속도 z 를 적분한 회전각과 odom·amcl_pose 의 회전각을 비교한다.
시각은 모두 로봇이 찍은 header.stamp 를 쓴다(기록 PC 의 지연과 무관).

    source install/setup.bash
    python3 scripts/yaw_compare.py runs/<run_id>/imu_bag [--robot pinky1]
        [--still 3.0] [--csv out.csv]

출력: 구간 전체의 누적 회전각(deg)과, AMCL 을 기준으로 한 차이(끝·최대).
자이로는 그대로 적분한 값과, 처음 --still 초(정지해 있어야 함)의 평균을 빼고
적분한 값을 함께 낸다. AMCL 도 참값은 아니며 amcl_pose 는 자세가 갱신될 때만
나온다(약 0.1 rad 마다).
"""
import argparse
import csv
import math
import sys

import numpy as np
from rclpy.serialization import deserialize_message
from rclpy.time import Time
import rosbag2_py
from rosidl_runtime_py.utilities import get_message

TOPICS = ('imu_raw', 'odom', 'amcl_pose')
GAP_SEC = 0.5  # 이보다 긴 IMU 공백은 적분이 틀릴 수 있어 알림
MOVING_RAD_S = 0.05  # 정지 구간에서 odom 각속도가 이보다 크면 알림


def _yaw(q) -> float:
    """사원수의 yaw(rad)."""
    return math.atan2(2 * (q.w * q.z + q.x * q.y),
                      1 - 2 * (q.y * q.y + q.z * q.z))


def read_bag(path: str, robot: str) -> dict[str, np.ndarray]:
    """Bag 에서 세 토픽을 읽는다.

    Args:
        path: bag 폴더.
        robot: 로봇 이름.

    Returns:
        토픽 이름 -> 시각 순서의 [시각(s), 값, 각속도] 배열. 값은 imu_raw 이면
        각속도 z(rad/s), 나머지는 yaw(rad). 각속도는 odom 에만 있다(나머지 0).
    """
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=path, storage_id=''),
                rosbag2_py.ConverterOptions('', ''))
    names = {f'/{robot}/{name}': name for name in TOPICS}
    classes = {t.name: get_message(t.type)
               for t in reader.get_all_topics_and_types() if t.name in names}
    rows = {name: [] for name in TOPICS}
    while reader.has_next():
        topic, data, _ = reader.read_next()
        if topic not in classes:
            continue
        msg = deserialize_message(data, classes[topic])
        stamp = Time.from_msg(msg.header.stamp).nanoseconds / 1e9
        name = names[topic]
        if name == 'imu_raw':
            row = (stamp, msg.angular_velocity.z, 0.0)
        else:
            rate = msg.twist.twist.angular.z if name == 'odom' else 0.0
            row = (stamp, _yaw(msg.pose.pose.orientation), rate)
        rows[name].append(row)
    return {name: np.array(sorted(r)).reshape(-1, 3)
            for name, r in rows.items()}


def compare(data: dict[str, np.ndarray],
            still: float) -> tuple[np.ndarray, float]:
    """AMCL 이 나온 시각마다 세 회전각을 맞춘다.

    Args:
        data: read_bag 의 결과.
        still: 자이로 치우침을 재는 처음 정지 구간(s).

    Returns:
        ([시각, 자이로, 자이로(치우침 뺌), odom, AMCL] 배열, 치우침(rad/s)).
        각도는 첫 시각을 0 으로 한 누적 회전각(rad).

    Raises:
        ValueError: 겹치는 구간이 없거나 AMCL 이 두 번보다 적을 때.
    """
    imu, odom, amcl = (data[name] for name in TOPICS)
    for name in TOPICS:
        if len(data[name]) < 2:
            raise ValueError(f'{name} 이 {len(data[name])}건뿐입니다')
    start = max(imu[0, 0], odom[0, 0])
    end = min(imu[-1, 0], odom[-1, 0])
    # 기록을 켜기 전의 마지막 AMCL 자세(latched)는 그 뒤로 움직이지 않았다는
    # 뜻이므로 시작 시각의 값으로 씀
    before = amcl[:, 0] <= start
    amcl_yaw = np.unwrap(amcl[:, 1])
    inside = (amcl[:, 0] > start) & (amcl[:, 0] <= end)
    times, yaws = amcl[inside, 0], amcl_yaw[inside]
    if before.any():
        times = np.insert(times, 0, start)
        yaws = np.insert(yaws, 0, amcl_yaw[before][-1])
    if len(times) < 2:
        raise ValueError('IMU·odom 과 겹치는 AMCL 자세가 2건보다 적습니다')

    quiet = imu[imu[:, 0] < imu[0, 0] + still]
    bias = float(quiet[:, 1].mean())
    step = np.diff(imu[:, 0])
    gyro = np.concatenate(
        ([0.0], np.cumsum(step * (imu[1:, 1] + imu[:-1, 1]) / 2)))
    unbiased = gyro - bias * (imu[:, 0] - imu[0, 0])
    columns = [np.interp(times, imu[:, 0], gyro),
               np.interp(times, imu[:, 0], unbiased),
               np.interp(times, odom[:, 0], np.unwrap(odom[:, 1])), yaws]
    return np.column_stack([times] + [c - c[0] for c in columns]), bias


def main() -> int:
    """명령행 진입점.

    Returns:
        종료 코드. 비교할 수 없으면 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('bag')
    parser.add_argument('--robot', default='pinky1')
    parser.add_argument('--still', type=float, default=3.0,
                        help='처음 정지 구간(s), 자이로 치우침 계산')
    parser.add_argument('--csv', help='시각별 회전각(deg)을 남길 파일')
    args = parser.parse_args()
    data = read_bag(args.bag, args.robot)
    try:
        rows, bias = compare(data, args.still)
    except ValueError as error:
        print(f'비교할 수 없습니다: {error}', file=sys.stderr)
        return 1

    imu, odom = data['imu_raw'], data['odom']
    gap = np.diff(imu[:, 0]).max()
    print(f'{args.robot}: {rows[-1, 0] - rows[0, 0]:.1f} s, AMCL {len(rows)}건,'
          f' IMU {len(imu)}건(최대 공백 {gap * 1000:.0f} ms)')
    if gap > GAP_SEC:
        print(f'주의: IMU 공백이 {GAP_SEC} s 를 넘어 적분이 틀릴 수 있음')
    quiet = odom[odom[:, 0] < imu[0, 0] + args.still]
    if len(quiet) and np.abs(quiet[:, 2]).max() > MOVING_RAD_S:
        print(f'주의: 처음 {args.still} s 에 회전이 있어 치우침이 틀림')
    print(f'자이로 z 치우침 {math.degrees(bias):+.3f} deg/s')
    turns = np.degrees(rows[:, 1:])
    print('방법                누적 회전(deg)  AMCL 과 차이: 끝  최대')
    for i, name in enumerate(('gyro', 'gyro - bias', 'wheel odom', 'AMCL')):
        diff = turns[:, i] - turns[:, 3]
        print(f'{name:<18}{turns[-1, i]:>15.2f}{diff[-1]:>19.2f}'
              f'{np.abs(diff).max():>6.2f}')
    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['stamp', 'gyro_deg', 'gyro_unbiased_deg',
                             'odom_deg', 'amcl_deg'])
            for stamp, turn in zip(rows[:, 0], turns, strict=True):
                writer.writerow([f'{stamp:.3f}', *(f'{v:.3f}' for v in turn)])
    return 0


if __name__ == '__main__':
    sys.exit(main())
