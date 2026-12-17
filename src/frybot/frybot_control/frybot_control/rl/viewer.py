"""학습 진행을 보는 2D 지도 뷰어(학습과 별도 프로세스).

runs/rl_noalgo/ckpt 아래 가장 최근 체크포인트(.zip)를 주기적으로 확인해,
바뀌었을 때만 불러온다. v07 S1·S2 를 평가 실행기(executor.py, dt=0.1,
같은 락 규칙)로 결정적 재생하고 화면에 그린다. 체크포인트가 없으면 탐욕
기준선('최단 경로 + 락만')으로 재생한다.

실행(.venv_rl, 화면이 있는 터미널):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.viewer --speed 4
  # 특정 학습만: --run seed0_d2   특정 모델: --model 경로.zip
  # GIF 저장 후 종료: --gif runs/rl_noalgo/gif

학습 속도에 영향을 주지 않도록 nice 19, torch 스레드 1개로 돌고, 재생은
미리 계산한 틱 기록을 그리기만 한다.
"""
# [수정 2026-12-11] 신규: 추가 지시 2) 2D 지도 뷰어
import argparse
import os
import pathlib
import time
import warnings

from frybot_control.rl import common as C
from frybot_control.rl import executor as X
from frybot_control.rl import features as F

COLORS = ('tab:red', 'tab:blue', 'tab:green')  # 로봇 번호 순 색


def latest_ckpt(root: pathlib.Path, run: str = '') -> pathlib.Path | None:
    """가장 최근에 저장된 체크포인트(.zip). 없으면 None."""
    pat = f'{run}/*.zip' if run else '*/*.zip'
    zips = [p for p in root.glob(pat) if p.is_file()]
    return max(zips, key=lambda p: p.stat().st_mtime) if zips else None


def load_policy(path: pathlib.Path):
    """(행동 함수, 학습 step 수)."""
    import torch
    from sb3_contrib import MaskablePPO
    torch.set_num_threads(1)
    model = MaskablePPO.load(str(path), device='cpu')
    # [수정 2026-12-11] 옛 225 모델도 재생(새 라이브락 관측 열을 뺌)
    cols = None
    if model.observation_space.shape[0] != F.FULL_DIM:
        from frybot_control.rl import expand_input
        cols = expand_input.column_map()

    def act(obs, mask):
        x = obs if cols is None else obs[cols]
        a, _ = model.predict(x, action_masks=mask, deterministic=True)
        return int(a)
    return act, int(model.num_timesteps)


def record(sc: C.Scenario, controller) -> tuple[list[dict], dict]:
    """시나리오를 실행기로 돌리며 틱마다 상태를 기록한다."""
    g = C.load_graph(sc.map_id)
    ex = X.Executor(g, sc.starts, sc.goals, keep_log=False)
    frames = []

    def snap():
        frames.append(dict(
            t=ex.t,
            pos=[(b.x, b.y) for b in ex.bots],
            locks=dict(ex.locks)))

    snap()
    while True:
        if ex.all_at_goal():
            ex.done_reason = 'success'
            break
        if ex.t - ex.last_progress >= ex.deadlock_sec - 1e-9:
            ex.done_reason = 'deadlock'
            break
        if ex.t >= ex.time_limit - 1e-9:
            ex.done_reason = 'timeout'
            break
        ex.step(controller)
        snap()
    return frames, ex.result()


class View:
    """matplotlib 그림 한 장(노드·간선·로봇·락·목표·글자)."""

    # [수정 2026-12-11] 4일차 나란히 보기용: 바깥에서 축(ax)을 받을 수 있게 함
    def __init__(self, map_id: str, ax=None):
        import matplotlib.pyplot as plt
        self.plt = plt
        self.g = C.load_graph(map_id)
        if ax is None:
            self.fig, self.ax = plt.subplots(figsize=(10, 4.6))
        else:
            self.fig, self.ax = ax.figure, ax
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        g = self.g
        for a, b in g.edges:
            (x0, y0), (x1, y1) = g.nodes[a], g.nodes[b]
            self.ax.plot([x0, x1], [y0, y1], color='0.75', lw=2, zorder=1)
        self.node_art = {}
        for n, (x, y) in g.nodes.items():
            self.node_art[n] = self.ax.scatter(
                [x], [y], s=620, color='white', edgecolors='0.4',
                linewidths=1, zorder=2)
            self.ax.annotate(n, (x, y), xytext=(0, -21),
                             textcoords='offset points', ha='center',
                             fontsize=7, color='0.35')
        self.goal_art = []
        self.robot_art = []
        self.robot_txt = []
        for i in range(3):
            self.goal_art.append(self.ax.scatter(
                [], [], marker='*', s=420, facecolors='none',
                edgecolors=COLORS[i], linewidths=2, zorder=3))
            self.robot_art.append(self.ax.scatter(
                [], [], s=300, color=COLORS[i], zorder=4))
            self.robot_txt.append(self.ax.text(
                0, 0, str(i + 1), color='white', ha='center',
                va='center', fontsize=9, weight='bold', zorder=5))
        self.title = self.ax.set_title('', fontsize=10, loc='left')
        xs = [p[0] for p in g.nodes.values()]
        ys = [p[1] for p in g.nodes.values()]
        self.ax.set_xlim(min(xs) - 0.1, max(xs) + 0.1)
        self.ax.set_ylim(min(ys) - 0.12, max(ys) + 0.1)
        self.fig.tight_layout()

    def draw(self, sc, fr, head: str, result: str) -> None:
        """한 틱을 그린다."""
        import matplotlib
        rid_idx = {rid: i for i, rid in enumerate(C.ROBOT_IDS)}
        for n, art in self.node_art.items():
            owner = fr['locks'].get(n)
            if owner is None:
                art.set_facecolor('white')
                art.set_edgecolor('0.4')
                art.set_linewidth(1)
            else:   # 락: 로봇 색 테두리 고리 + 옅은 채움
                color = matplotlib.colors.to_rgba(COLORS[rid_idx[owner]])
                art.set_facecolor(color[:3] + (0.25,))
                art.set_edgecolor(color)
                art.set_linewidth(3)
        for i in range(3):
            if i < len(sc.goals):
                gx, gy = self.g.nodes[sc.goals[i]]
                self.goal_art[i].set_offsets([[gx, gy]])
                x, y = fr['pos'][i]
                self.robot_art[i].set_offsets([[x, y]])
                self.robot_txt[i].set_position((x, y))
                self.robot_txt[i].set_visible(True)
            else:
                self.goal_art[i].set_offsets([[float('nan')] * 2])
                self.robot_art[i].set_offsets([[float('nan')] * 2])
                self.robot_txt[i].set_visible(False)
        self.title.set_text(
            f"{sc.name}  t={fr['t']:5.1f}s   {head}\n"
            f'결과: {result}   (별=목표, 색 고리=락)')


def _font():
    """한글 글꼴이 있으면 씀(없으면 기본 글꼴)."""
    import matplotlib
    from matplotlib import font_manager
    for name in ('Noto Sans CJK KR', 'NanumGothic', 'Noto Sans KR',
                 'UnDotum'):
        if any(f.name == name for f in font_manager.fontManager.ttflist):
            matplotlib.rcParams['font.family'] = name
            break
    matplotlib.rcParams['axes.unicode_minus'] = False


def _result_text(res: dict) -> str:
    names = {'success': '성공', 'deadlock': '교착', 'timeout': '시간 초과'}
    return (f"{names.get(res['reason'], res['reason'])} "
            f"{res['makespan']}s, 도착 {res['at_goal']}/3, "
            f"락 위반 {res['lock_violations']}")


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='runs/rl_noalgo/ckpt')
    ap.add_argument('--run', default='', help='예: seed0_d2 (비우면 전체)')
    ap.add_argument('--model', default='', help='고정 모델(.zip)')
    ap.add_argument('--interval', type=float, default=120.0,
                    help='새 체크포인트 확인 간격(초)')
    ap.add_argument('--speed', type=float, default=4.0, help='재생 배속')
    ap.add_argument('--gif', default='',
                    help='S1·S2 GIF 를 이 폴더에 저장하고 끝냄')
    ap.add_argument('--fps', type=int, default=10)
    a = ap.parse_args()
    warnings.filterwarnings('ignore', message='Unable to import Axes3D')
    try:
        os.nice(19)  # 학습보다 낮은 우선순위
    except OSError:
        pass
    import matplotlib
    if a.gif:
        matplotlib.use('Agg')
    _font()
    root = pathlib.Path(a.root)
    scen = [C.SCENARIOS['S1'], C.SCENARIOS['S2']]

    def load():
        path = pathlib.Path(a.model) if a.model else latest_ckpt(root, a.run)
        if path is None:
            return None, '탐욕 기준선(체크포인트 없음)', None
        act, steps = load_policy(path)
        label = f'{path.parent.name}/{path.name}  step {steps:,}'
        return act, label, path

    def replays(act):
        out = []
        for sc in scen:
            ctl = (X.PolicyController(act) if act
                   else X.GreedyController())
            frames, res = record(sc, ctl)
            out.append((sc, frames, res))
        return out

    act, label, cur = load()
    plays = replays(act)
    view = View(C.MAIN_MAP)
    if a.gif:
        from matplotlib import animation
        out = pathlib.Path(a.gif)
        out.mkdir(parents=True, exist_ok=True)
        stride = max(1, round(a.speed / (C.DT * a.fps)))
        tag = cur.stem if cur else 'greedy'
        run = cur.parent.name if cur else 'baseline'
        for sc, frames, res in plays:
            sel = frames[::stride] + [frames[-1]] * a.fps
            text = _result_text(res)

            def upd(k, sc=sc, sel=sel, text=text):
                view.draw(sc, sel[k], label, text)
                return []
            anim = animation.FuncAnimation(view.fig, upd,
                                           frames=len(sel), blit=False)
            path = out / f'{sc.name}_{run}_{tag}.gif'
            anim.save(path, writer=animation.PillowWriter(fps=a.fps))
            print('wrote', path, text)
        return
    plt = view.plt
    plt.ion()
    plt.show()
    last_check = time.time()
    while plt.fignum_exists(view.fig.number):
        for sc, frames, res in plays:
            text = _result_text(res)
            t_start = time.time()
            k = 0
            while k < len(frames) and plt.fignum_exists(view.fig.number):
                view.draw(sc, frames[k], label, text)
                plt.pause(0.001)
                k = int((time.time() - t_start) * a.speed / C.DT)
            view.draw(sc, frames[-1], label, text)
            plt.pause(1.5)
        if not a.model and time.time() - last_check >= a.interval:
            last_check = time.time()
            path = latest_ckpt(root, a.run)
            if path is not None and path != cur:
                act, label, cur = load()
                plays = replays(act)


if __name__ == '__main__':
    main()
