"""시험이 실기기와 같은 ROS 도메인을 쓰지 못하는지(T-148).

[수정 2026-12-17] 신규. 터미널이 도메인 73, SUBNET 인 것처럼 pytest 를 따로
켜서, 켜는 폴더와 관계없이 시험용 도메인으로 바뀌는지 본다. 73 으로는 아무것도
보내지 않는다(도메인 번호만 읽음).
"""
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PACKAGES = ROOT / 'src' / 'frybot'
HEADER = 'ROS 시험 격리: 도메인 99, LOCALHOST'
LIVE = {'ROS_DOMAIN_ID': '73', 'ROS_AUTOMATIC_DISCOVERY_RANGE': 'SUBNET',
        'ROS_STATIC_PEERS': '192.0.2.1'}
CHILD = ('import os, rclpy; rclpy.init(); '
         'print(rclpy.get_default_context().get_domain_id(), '
         'os.environ["ROS_AUTOMATIC_DISCOVERY_RANGE"], '
         'os.environ.get("ROS_STATIC_PEERS"))')


def _pytest(cwd: pathlib.Path, *args: str) -> str:
    """실기기용 터미널처럼 pytest 를 켠 출력."""
    done = subprocess.run(
        [sys.executable, '-m', 'pytest', '-p', 'no:cacheprovider', *args],
        cwd=cwd, env=dict(os.environ, **LIVE), capture_output=True,
        text=True, timeout=120, check=False)
    return done.stdout + done.stderr


def test_this_process_and_its_child_are_isolated():
    """이 시험과 여기서 띄운 하위 프로세스의 실제 도메인이 99 다."""
    assert os.environ['ROS_DOMAIN_ID'] == '99'
    out = subprocess.run([sys.executable, '-c', CHILD], capture_output=True,
                         text=True, check=True).stdout
    assert out.split() == ['99', 'LOCALHOST', 'None']


def test_live_terminal_is_overridden():
    """도메인 73 터미널에서 켜도 위의 시험이 통과한다."""
    out = _pytest(ROOT, f'{pathlib.Path(__file__)}::'
                        'test_this_process_and_its_child_are_isolated')
    assert '1 passed' in out, out


@pytest.mark.parametrize('folder', [
    *sorted(p.parent for p in PACKAGES.glob('*/test')),
    *sorted(PACKAGES.glob('*/test')), PACKAGES, ROOT / 'scripts',
    ROOT / 'scripts' / 'tests'], ids=lambda p: str(p.relative_to(ROOT)))
def test_every_folder_finds_the_isolation(folder):
    """패키지·시험 폴더 어디서 켜도 격리 머리글이 나온다."""
    out = _pytest(folder, '--collect-only', '--ignore-glob=*')
    assert HEADER in out, out


@pytest.mark.parametrize('args', [
    ('src/frybot',), ('scripts',), ('src/frybot', 'scripts'),
    ('src/frybot/frybot_arm/test/test_fms_starvation.py',)])
def test_from_the_workspace(args):
    """작업 폴더에서 경로를 적어 켜도 같다."""
    out = _pytest(ROOT, '--collect-only', '--ignore-glob=*', *args)
    assert HEADER in out, out
