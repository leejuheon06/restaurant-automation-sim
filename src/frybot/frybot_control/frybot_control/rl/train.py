"""MaskablePPO 파라미터 공유 학습(커리큘럼 1대 -> 2대 -> 3대).

실행(.venv_rl):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.train --seed 0 \\
    --stage 1 --final-stage 3 --minutes 120

남기는 것:
  runs/rl_noalgo/tb/seed<S>_<태그>/   TensorBoard(성공률·단계·보상 등)
  runs/rl_noalgo/ckpt/seed<S>_<태그>/ 10분마다 체크포인트, 단계 통과 때
                                      stage<k>_done.zip, 끝에 final.zip
  runs/rl_noalgo/ckpt/.../progress.json  단계 이력
"""
# [수정 2026-12-11] 신규: RL D안 학습 스크립트(TensorBoard, 10분 체크포인트)
import argparse
import collections
import dataclasses
import json
import pathlib
import time

from sb3_contrib import MaskablePPO
import torch
from stable_baselines3.common import callbacks
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import SubprocVecEnv

from frybot_control.rl import env as E

WINDOW = 50  # 단계 통과 판정 창(최근 에피소드 수)
PASS_RATE = 0.9  # 단계 통과 성공률


def make_env(rank: int, seed: int, stage, reward: dict):
    """SubprocVecEnv 용 환경 생성 함수(stage: 단계 번호 또는 Stage)."""
    def _init():
        env = E.NoAlgoEnv(stage=stage, reward=E.RewardConfig(**reward))
        env.reset(seed=seed * 1000 + rank)
        return Monitor(env, info_keywords=('outcome', 'kind', 'n_robots'))
    return _init


class Curriculum(callbacks.BaseCallback):
    """단계 통과 판정, 단계 전환, TensorBoard 기록, 10분 체크포인트.

    Args:
        stage: 시작 단계.
        final_stage: 마지막 단계(통과해도 더 올리지 않음).
        out: 체크포인트 폴더.
        ckpt_sec: 체크포인트 간격(초).
        deadline: 벽시계 끝 시각(time.time()).
        stop_on_final_pass: 마지막 단계를 통과하면 멈출지.
        min_stage_steps: 한 단계에서 통과 판정 전 최소 step 수.
    """

    def __init__(self, stage, final_stage, out: pathlib.Path,
                 ckpt_sec: float, deadline: float,
                 stop_on_final_pass: bool, min_stage_steps: int = 0,
                 ckpt_steps: int = 0, total_steps: int = 0,
                 stages=None):
        super().__init__()
        # [수정 2026-12-11] 10차 검토: step 기준 체크포인트·종료, 단계 표
        self.ckpt_steps, self.total_steps = ckpt_steps, total_steps
        self.stages = stages or E.STAGES
        self.start_steps = None
        self.next_ckpt = None
        # 1대는 무작위로 다녀도 300초 안에 대부분 도착해 완료율만으로는
        # 바로 통과함. 단계마다 최소 학습량을 둠
        self.min_stage_steps = min_stage_steps
        self.stage_start = 0
        self.final_passed = False  # 마지막 단계 통과를 한 번만 기록
        self.stage, self.final_stage = stage, final_stage
        self.out, self.ckpt_sec, self.deadline = out, ckpt_sec, deadline
        self.stop_on_final_pass = stop_on_final_pass
        self.win = collections.deque(maxlen=WINDOW)
        self.kinds: dict[str, collections.deque] = {}
        self.history = []
        self.last_ckpt = time.time()
        self.t0 = time.time()
        self.episodes = 0

    def _save(self, name: str) -> None:
        self.model.save(self.out / name)
        with open(self.out / 'progress.json', 'w') as f:
            json.dump(dict(stage=self.stage, history=self.history,
                           timesteps=self.num_timesteps,
                           episodes=self.episodes,
                           minutes=round((time.time() - self.t0) / 60, 1)),
                      f, ensure_ascii=False, indent=1)

    def _on_step(self) -> bool:
        for done, info in zip(self.locals['dones'], self.locals['infos'],
                              strict=True):
            if not done or 'episode' not in info:
                continue
            ok = info['outcome'] == 'success'
            self.episodes += 1
            self.win.append(ok)
            self.kinds.setdefault(info['kind'], collections.deque(
                maxlen=WINDOW)).append(ok)
            # [수정 2026-12-11] 10차 검토: 라이브락 조기 종료 비율 추가
            for o in ('success', 'deadlock', 'timeout', 'livelock'):
                self.logger.record_mean(f'outcome/{o}',
                                        float(info['outcome'] == o))
            # [수정 2026-12-11] 추가 지시: 평균 소요(초)와 로봇 수별 성공
            self.logger.record_mean('episode/time_sec', info['t'])
            if ok:
                self.logger.record_mean('episode/success_time_sec',
                                        info['t'])
            self.logger.record_mean(
                f'outcome_by_robots/success_{info["n_robots"]}',
                float(ok))
        if self.win:
            rate = sum(self.win) / len(self.win)
            self.logger.record('curriculum/stage', self.stage)
            self.logger.record('curriculum/success_window', rate)
            for k, d in self.kinds.items():
                self.logger.record(f'kind_success/{k}', sum(d) / len(d))
            if len(self.win) == WINDOW and rate >= PASS_RATE and \
                    not self.final_passed and \
                    self.num_timesteps - self.stage_start >= \
                    self.min_stage_steps:
                self.history.append(dict(
                    stage=self.stage, passed_at=self.num_timesteps,
                    episodes=self.episodes,
                    minutes=round((time.time() - self.t0) / 60, 1)))
                self._save(f'stage{self.stage}_done')
                if self.stage >= self.final_stage:
                    self.final_passed = True
                    if self.stop_on_final_pass:
                        return False
                else:
                    self.stage += 1
                    self.training_env.env_method(
                        'set_stage', self.stages[self.stage])
                    self.stage_start = self.num_timesteps
                    self.win.clear()
                    self.kinds.clear()
        if self.start_steps is None:
            self.start_steps = self.num_timesteps
            self.next_ckpt = self.start_steps + self.ckpt_steps
        done_steps = self.num_timesteps - self.start_steps
        if self.ckpt_steps:
            if self.num_timesteps >= self.next_ckpt:
                self.next_ckpt += self.ckpt_steps
                self._save(f'ckpt_{done_steps}')
                self._save('latest')
        elif time.time() - self.last_ckpt >= self.ckpt_sec:
            self.last_ckpt = time.time()
            self._save(f'ckpt_{self.num_timesteps}')
            self._save('latest')
        if self.total_steps and done_steps >= self.total_steps:
            return False
        return time.time() < self.deadline


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--stage', type=int, default=1)
    ap.add_argument('--final-stage', type=int, default=3)
    ap.add_argument('--minutes', type=float, default=60.0)
    ap.add_argument('--n-envs', type=int, default=4)
    ap.add_argument('--gamma', type=float, default=0.995)
    ap.add_argument('--lr', type=float, default=3e-4)
    ap.add_argument('--ent', type=float, default=0.01)
    ap.add_argument('--n-steps', type=int, default=1024)
    ap.add_argument('--batch', type=int, default=512)
    ap.add_argument('--init', default='', help='이어 학습할 모델(.zip)')
    ap.add_argument('--tag', default='main')
    ap.add_argument('--root', default='runs/rl_noalgo')
    ap.add_argument('--ckpt-min', type=float, default=10.0)
    ap.add_argument('--stop-on-final-pass', action='store_true')
    ap.add_argument('--min-stage-steps', type=int, default=0)
    ap.add_argument('--reward', default='{}',
                    help='RewardConfig 덮어쓰기(JSON)')
    # [수정 2026-12-11] 7차 검토: 3대 단계 시나리오 구성 덮어쓰기
    ap.add_argument('--stage-cfg', default='{}',
                    help='시작 단계 Stage 덮어쓰기(JSON, 예 {"p_face": 0.5})')
    # [수정 2026-12-11] 10차 검토: 여러 지도 단계(v2), step 기준 예산
    # [수정 2026-12-12] 12차 검토: v3 = MAIN 가중(env.STAGES_V3)
    ap.add_argument('--stage-set', default='v1', choices=('v1', 'v2', 'v3'),
                    help='v2 = env.STAGES_V2(지도 섞기), v3 = STAGES_V3')
    ap.add_argument('--total-steps', type=int, default=0,
                    help='이번 실행에서 학습할 step 수(0 = --minutes 만)')
    ap.add_argument('--ckpt-steps', type=int, default=0,
                    help='이 step 마다 체크포인트(0 = --ckpt-min)')
    ap.add_argument('--threads', type=int, default=2,
                    help='torch 스레드 수(여러 학습을 함께 돌릴 때 과점유 방지)')
    a = ap.parse_args()
    # [수정 2026-12-11] 학습 3개를 함께 돌리자 torch 기본 스레드(코어 수)가
    # 겹쳐 속도가 약 1/10 로 떨어짐. 스레드 수를 제한
    torch.set_num_threads(a.threads)
    reward = json.loads(a.reward)
    root = pathlib.Path(a.root)
    run = f'seed{a.seed}_{a.tag}'
    out = root / 'ckpt' / run
    out.mkdir(parents=True, exist_ok=True)
    stages = {'v2': E.STAGES_V2, 'v3': E.STAGES_V3}.get(a.stage_set,
                                                        E.STAGES)
    with open(out / 'args.json', 'w') as f:
        json.dump(dict(vars(a), reward_full=dataclasses.asdict(
            E.RewardConfig(**json.loads(a.reward))),
            stage_full=dataclasses.asdict(dataclasses.replace(
                stages[a.stage], **json.loads(a.stage_cfg)))),
            f, ensure_ascii=False, indent=1)
    stage = dataclasses.replace(stages[a.stage],
                                **json.loads(a.stage_cfg))
    venv = SubprocVecEnv([make_env(i, a.seed, stage, reward)
                          for i in range(a.n_envs)])
    if a.init:
        # [수정 2026-12-11] 이어 학습: 학습률을 인자 값으로 바꿈(저장된
        # 값 대신)
        model = MaskablePPO.load(
            a.init, env=venv, device='cpu',
            tensorboard_log=str(root / 'tb'),
            custom_objects={'learning_rate': a.lr,
                            'lr_schedule': lambda _: a.lr})
        # [수정 2026-12-11] 10차 검토: 같은 초기 가중치에서 PPO 시드만 다르게
        model.set_random_seed(a.seed)
    else:
        model = MaskablePPO(
            'MlpPolicy', venv, gamma=a.gamma, learning_rate=a.lr,
            ent_coef=a.ent, n_steps=a.n_steps, batch_size=a.batch,
            n_epochs=10, gae_lambda=0.95, seed=a.seed, device='cpu',
            policy_kwargs=dict(net_arch=[256, 256]),
            tensorboard_log=str(root / 'tb'), verbose=0)
    cb = Curriculum(a.stage, a.final_stage, out, a.ckpt_min * 60.0,
                    time.time() + a.minutes * 60.0, a.stop_on_final_pass,
                    a.min_stage_steps, a.ckpt_steps, a.total_steps, stages)
    model.learn(total_timesteps=10**9, callback=cb, tb_log_name=run,
                reset_num_timesteps=not a.init)
    cb._save('final')
    venv.close()
    print(json.dumps(dict(run=run, stage=cb.stage, history=cb.history,
                          timesteps=cb.num_timesteps,
                          episodes=cb.episodes), ensure_ascii=False))


if __name__ == '__main__':
    main()
