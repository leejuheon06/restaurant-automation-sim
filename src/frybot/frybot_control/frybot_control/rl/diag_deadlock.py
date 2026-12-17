"""11차 검토 ② 교착 진단(학습 없음, 해석용).

v2 선택 모델의 교착 사례를 다시 돌려 결정마다 마스크·행동 확률(대기 대
이동)·새 관측 2개(재방문·되돌아가기)를 기록한다. 그리고 추론 때 새 관측
열(로컬 56·57, 전역 로봇별 56·57)을 0 으로 바꿔 같은 사례를 다시 돌린다.

판단(11차 검토): 교착 구간(마지막 진행 뒤 60초)과 그 직전 30초에서
  - 이동이 가능한데(마스크에 이동 있음) 대기 확률 >= 0.9 -> 정책 선택
  - 마스크에 이동이 하나도 없음 -> 구조적 교착
실행(.venv_rl):
  cd ~/frybot_ws && OMP_NUM_THREADS=1 PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.diag_deadlock \\
    --out runs/rl_noalgo_v3/diag
"""
# [수정 2026-12-12] 신규: 11차 검토 ② 교착 진단
import argparse
import json
import pathlib

import numpy as np
import torch

from frybot_control.rl import common as C
from frybot_control.rl import eval_v2
from frybot_control.rl import executor as X
from frybot_control.rl import features as F

MODEL = 'runs/rl_noalgo_v2/frozen/v2_selected_seed1_ckpt_3500001.zip'
CASES = ('G4', 'HO_2000005_0', 'HO_2000017_0', 'HO_2000018_2',
         'VAL_1000015_2')
NEW_COLS = [F.OBS_DIM - 2, F.OBS_DIM - 1] + [
    F.OBS_DIM + F.OBS_DIM * r + j for r in range(3)
    for j in (F.OBS_DIM - 2, F.OBS_DIM - 1)]


def _scenarios() -> dict:
    out = {}
    for v in eval_v2.groups().values():
        for sc, j in v:
            if j is None:
                out[sc.name] = sc
    return out


def run_case(model, sc, zero_new: bool) -> dict:
    """한 사례 실행과 결정 기록."""
    g = C.load_graph(sc.map_id)
    ex = X.Executor(g, sc.starts, sc.goals, rids=C.ROBOT_IDS[:3],
                    keep_log=False)
    log = []
    ctx = {}

    def act(obs, mask):
        x = obs.copy()
        if zero_new:
            x[NEW_COLS] = 0.0
        with torch.no_grad():
            t = torch.as_tensor(x[None])
            d = model.policy.get_distribution(t, action_masks=mask[None])
            p = d.distribution.probs[0].numpy()
        a = int(np.argmax(np.where(mask, p, -1)))
        log.append(dict(t=round(ex.t, 1), rid=ctx['rid'],
                        move_ok=bool(mask[:C.WAIT_ACTION].any()),
                        p_wait=round(float(p[C.WAIT_ACTION]), 3),
                        a=a, revisit=round(float(obs[F.OBS_DIM - 2]), 3),
                        backtrack=round(float(obs[F.OBS_DIM - 1]), 3)))
        return a

    ctl = X.PolicyController(act)
    orig = ctl.decide

    def decide(e, ready):
        ctx['rid'] = ready[0].rid
        return orig(e, ready)
    ctl.decide = decide
    res = ex.run(ctl)
    t_end = res['makespan']
    out = dict(name=sc.name, zero_new=zero_new, reason=res['reason'],
               makespan=t_end, at_goal=res['at_goal'])
    if res['reason'] == 'deadlock':
        stall0 = t_end - C.DEADLOCK_SEC
        for lab, lo, hi in (('pre30', stall0 - 30, stall0),
                            ('stall60', stall0, t_end + 1e-6)):
            seg = [x for x in log if lo - 1e-6 <= x['t'] < hi]
            per = {}
            for rid in C.ROBOT_IDS[:3]:
                s = [x for x in seg if x['rid'] == rid]
                mv = [x for x in s if x['move_ok']]
                per[rid] = dict(
                    decisions=len(s), move_possible=len(mv),
                    p_wait_mean=(round(float(np.mean(
                        [x['p_wait'] for x in mv])), 3) if mv else None),
                    p_wait_ge_0_9=sum(x['p_wait'] >= 0.9 for x in mv),
                    revisit_obs_max=max((x['revisit'] for x in s),
                                        default=None),
                    backtrack_obs_max=max((x['backtrack'] for x in s),
                                          default=None))
            out[lab] = per
        goal = {b.rid: (b.node, b.goal) for b in ex.bots}
        out['final_pos'] = goal
    out['log_tail'] = log[-40:]
    return out


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default=MODEL)
    ap.add_argument('--out', default='runs/rl_noalgo_v3/diag')
    a = ap.parse_args()
    torch.set_num_threads(1)
    from sb3_contrib import MaskablePPO
    model = MaskablePPO.load(a.model, device='cpu')
    scs = _scenarios()
    res = [run_case(model, scs[n], z) for n in CASES for z in (False, True)]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'diag.json').write_text(json.dumps(res, ensure_ascii=False,
                                              indent=1))
    for r in res:
        brief = {k: v for k, v in r.items() if k not in ('log_tail',)}
        print(json.dumps(brief, ensure_ascii=False))


if __name__ == '__main__':
    main()
