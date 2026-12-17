"""학습 전후 나란히 GIF(8차 검토 (4)-5).

S1·S2 각각 네 칸을 같은 배속으로 나란히 재생한다. 칸: 탐욕+락(최단 경로와
노드 락만), D2 final 시드 0, D3 선택 모델, ccbs 이상적 공동 계획(배율
1.0). 모두 평가 실행기(dt 0.1초, 로봇 번호 순 허가) 규칙이다. 프레임마다
칸별 시각·락(로봇 색 고리)·결과를 표시하고, 먼저 끝난 칸은 마지막
상태에 멈춰 둔다.

실행(.venv_rl):
  cd ~/frybot_ws && OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.compare_gif \\
    --out runs/rl_noalgo/gif
"""
# [수정 2026-12-11] 신규: 학습 전후 네 칸 GIF
import argparse
import pathlib
import warnings

from frybot_control.rl import common as C
from frybot_control.rl import executor as X
from frybot_control.rl import viewer as VW

D2_SEED0 = 'runs/rl_noalgo/frozen/d2_final/seed0_d2b_final.zip'
D3_SEL = 'runs/rl_noalgo/frozen/d3_selected/seed1_d3ft_ckpt_7778910.zip'


def panels():
    """(칸 제목, 제어기 생성 함수) 네 개."""
    from frybot_control.rl import evaluate as V
    d2 = V.load_act(D2_SEED0)
    d3 = V.load_act(D3_SEL)
    return [
        ('탐욕+락(최단 경로, 학습 전)', X.GreedyController),
        ('RL D2 final 시드 0', lambda: X.PolicyController(d2)),
        ('RL D3 선택 모델', lambda: X.PolicyController(d3)),
        ('ccbs 이상적 공동 계획(1.0)',
         lambda: X.CcbsController(plan_speed=C.SPEED * 1.0)),
    ]


def make_gif(sc: C.Scenario, out: pathlib.Path, speed: float,
             fps: int) -> str:
    """한 시나리오의 네 칸 GIF 를 저장하고 경로를 돌려준다."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import animation
    VW._font()
    runs = []
    for title, mk in panels():
        frames, res = VW.record(sc, mk())
        runs.append((title, frames, res))
    fig, axes = plt.subplots(2, 2, figsize=(16, 9))
    views = [VW.View(sc.map_id, ax=ax) for ax in axes.flat]
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.9,
                        wspace=0.05, hspace=0.3)
    step = max(1, round(speed / (fps * C.DT)))
    n = max(len(f) for _, f, _ in runs)
    idx = list(range(0, n, step)) + [n - 1] + [n - 1] * fps * 2
    sup = fig.suptitle('', fontsize=12)

    def upd(k):
        for v, (title, frames, res) in zip(views, runs, strict=True):
            fr = frames[min(k, len(frames) - 1)]
            done = k >= len(frames) - 1
            v.draw(sc, fr, title,
                   VW._result_text(res) if done else '진행 중')
        sup.set_text(f'{sc.name}  공통 시각 t={k * C.DT:5.1f}s  '
                     f'(같은 배속 x{speed:g}, 색 고리 = 락)')
        return []
    ani = animation.FuncAnimation(fig, upd, frames=idx, blit=False)
    path = out / f'{sc.name}_compare4.gif'
    ani.save(path, writer=animation.PillowWriter(fps=fps))
    plt.close(fig)
    return f'{path} ' + ' / '.join(
        f'{t}: {VW._result_text(r)}' for t, _, r in runs)


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='runs/rl_noalgo/gif')
    ap.add_argument('--speed', type=float, default=8.0)
    ap.add_argument('--fps', type=int, default=10)
    a = ap.parse_args()
    warnings.filterwarnings('ignore', message='Unable to import Axes3D')
    import torch
    torch.set_num_threads(1)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in ('S1', 'S2'):
        print(make_gif(C.SCENARIOS[name], out, a.speed, a.fps))


if __name__ == '__main__':
    main()
