"""기존 모델(관측 225)의 입력층을 233 으로 늘린다(10차 검토 (1)).

pi·vf 첫 층(mlp_extractor.policy_net.0, value_net.0)의 가중치에 새 입력
열 8개(로컬 라이브락 2 + 전역 로봇별 2 x 3)를 0 으로 넣는다. 그래서 이식
직후에는 새 관측이 출력에 영향을 주지 않아 기존 모델과 같은 행동을 한다.
VecNormalize 는 쓰지 않으므로 늘릴 통계가 없다.

열 대응(옛 -> 새):
  로컬 0~55 -> 0~55, 새 56·57 = 0
  전역 로봇 r 의 j(0~55): 56 + 56r + j -> 58 + 58r + j, 새 58+58r+56·57 = 0
  경과 시간 224 -> 232

실행(.venv_rl):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.expand_input \\
    runs/rl_noalgo/frozen/d3_selected/seed1_d3ft_ckpt_7778910.zip \\
    runs/rl_noalgo_v2/init/d3_selected_233.zip
"""
# [수정 2026-12-11] 신규: 10차 검토 입력층 확장(0 초기화)
import argparse
import pathlib

import gymnasium as gym
import numpy as np
import torch
from sb3_contrib import MaskablePPO

from frybot_control.rl import common as C
from frybot_control.rl import features as F

OLD_LOCAL = F.OLD_OBS_DIM  # 56
OLD_FULL = OLD_LOCAL + 3 * OLD_LOCAL + 1  # 225


def column_map() -> np.ndarray:
    """새 입력 열 번호 배열(옛 열 i 가 새 열 column_map()[i] 로 감)."""
    cols = list(range(OLD_LOCAL))
    for r in range(3):
        cols += [F.OBS_DIM + F.OBS_DIM * r + j for j in range(OLD_LOCAL)]
    cols.append(F.FULL_DIM - 1)
    assert len(cols) == OLD_FULL
    return np.asarray(cols)


class _Dummy(gym.Env):
    observation_space = gym.spaces.Box(-1.0, 1.0, shape=(F.FULL_DIM,),
                                       dtype=np.float32)
    action_space = gym.spaces.Discrete(C.N_ACTIONS)

    def reset(self, *, seed=None, options=None):
        return np.zeros(F.FULL_DIM, dtype=np.float32), {}

    def step(self, action):
        return np.zeros(F.FULL_DIM, dtype=np.float32), 0.0, True, False, {}

    def action_masks(self):
        return np.ones(C.N_ACTIONS, dtype=bool)


def expand(src: str, dst: str) -> dict:
    """src(225) 를 읽어 입력층을 늘린 모델을 dst 에 저장한다."""
    old = MaskablePPO.load(src, device='cpu')
    if old.observation_space.shape != (OLD_FULL,):
        raise ValueError(f'관측 차원이 {OLD_FULL} 이 아님: '
                         f'{old.observation_space.shape}')
    new = MaskablePPO(
        'MlpPolicy', _Dummy(), gamma=old.gamma,
        learning_rate=old.learning_rate, ent_coef=old.ent_coef,
        n_steps=old.n_steps, batch_size=old.batch_size,
        n_epochs=old.n_epochs, gae_lambda=old.gae_lambda,
        policy_kwargs=old.policy_kwargs, device='cpu', seed=0)
    sd = old.policy.state_dict()
    nsd = new.policy.state_dict()
    cols = torch.as_tensor(column_map())
    changed = []
    for k, v in sd.items():
        if v.shape == nsd[k].shape:
            nsd[k] = v.clone()
            continue
        if v.dim() == 2 and v.shape[1] == OLD_FULL and \
                nsd[k].shape[1] == F.FULL_DIM:
            w = torch.zeros_like(nsd[k])
            w[:, cols] = v
            nsd[k] = w
            changed.append(k)
            continue
        raise ValueError(f'예상 밖 모양: {k} {tuple(v.shape)}')
    new.policy.load_state_dict(nsd)
    new.num_timesteps = old.num_timesteps
    pathlib.Path(dst).parent.mkdir(parents=True, exist_ok=True)
    new.save(dst)
    return dict(changed=changed, num_timesteps=old.num_timesteps)


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    a = ap.parse_args()
    print(expand(a.src, a.dst))


if __name__ == '__main__':
    main()
