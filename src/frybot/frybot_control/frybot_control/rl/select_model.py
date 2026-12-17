"""3일차 모델 선택(7차 검토 선택 규칙, DEV 로만).

후보 체크포인트마다 다음을 평가하고 규칙 순서대로 고른다.
  1. S1·S2 결정적 성공 + jitter 0.2 5/5(필수)
  2. 2대 마주 보기 20/20
  3. DEV 성공 수가 가장 많음
  4. 동률이면 DEV 소요비(RL / ccbs 0.9) 중앙값이 가장 작음
GEN 은 여기서 쓰지 않는다.

실행(.venv_rl):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.select_model \\
    --cands 'runs/rl_noalgo/ckpt/seed*_d3ft/*.zip' --out runs/rl_noalgo/select
"""
# [수정 2026-12-11] 신규: 7차 검토 모델 선택 규칙
import argparse
import concurrent.futures
import glob
import json
import os
import pathlib


def _eval_one(path: str) -> dict:
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    import torch
    torch.set_num_threads(1)
    from frybot_control.rl import common as C
    from frybot_control.rl import evaluate as V
    act = V.load_act(path)
    tg = {sc.name: V.run_policy(act, sc) for sc in C.SCENARIOS.values()}
    jit = {sc.name: sum(V.run_policy(act, sc, jitter=0.2, seed=s)['success']
                        for s in range(5))
           for sc in C.SCENARIOS.values()}
    face = [V.run_policy(act, sc) for sc in V.face2_cases()]
    dev = V.run_dev(act)
    r1 = all(r['success'] for r in tg.values()) and all(
        v == 5 for v in jit.values())
    return dict(
        path=path,
        rule1=r1,
        s1=tg['S1']['makespan'] if tg['S1']['success'] else None,
        s2=tg['S2']['makespan'] if tg['S2']['success'] else None,
        jitter={k: f'{v}/5' for k, v in jit.items()},
        face2=sum(r['reason'] == 'success' for r in face),
        face2_fail=[sc.name for sc, r in zip(V.face2_cases(), face,
                                             strict=True)
                    if r['reason'] != 'success'],
        dev_success=dev['success'], dev_ratio_med=dev['ratio_med'],
        dev_fail=[r['name'] + ':' + r['reason'] for r in dev['rows']
                  if not r['success']])


def rank_key(r: dict):
    """선택 규칙 순서의 정렬 키(작을수록 좋음)."""
    return (not r['rule1'], r['face2'] < 20, -r['dev_success'],
            r['dev_ratio_med'] if r['dev_ratio_med'] is not None else 1e9)


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--cands', nargs='+', required=True,
                    help='후보 .zip 경로 또는 glob')
    ap.add_argument('--out', default='runs/rl_noalgo/select')
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    paths = sorted({p for g in a.cands for p in glob.glob(g)})
    paths = [p for p in paths if not p.endswith('latest.zip')]
    from frybot_control.rl import evaluate as V
    V.dev_ccbs()   # 기준값을 먼저 만들어 병렬 작업이 같은 파일을 씀
    with concurrent.futures.ProcessPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(_eval_one, paths))
    rows.sort(key=rank_key)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'select.json').write_text(json.dumps(rows, ensure_ascii=False,
                                                indent=1))
    for r in rows:
        print(json.dumps({k: v for k, v in r.items() if k != 'dev_fail'},
                         ensure_ascii=False))
    print('selected', rows[0]['path'] if rows else None)


if __name__ == '__main__':
    main()
