"""10차 검토 (3): v06·v06b 비교와 학습 지도 점검(d1_check 항목).

실행(.venv_rl):
  cd ~/frybot_ws && PYTHONPATH=src/frybot/frybot_control \\
    .venv_rl/bin/python -m frybot_control.rl.v2_mapcheck \\
    --out runs/rl_noalgo_v2/mapcheck.json
"""
# [수정 2026-12-11] 신규: 10차 검토 지도 점검
import argparse
import json
import math
import pathlib

import numpy as np

from frybot_control.rl import common as C
from frybot_control.rl import d1_check as D
from frybot_control.rl import env as E


def compare_v06() -> dict:
    """v06 과 v06b 의 roadmap(노드 좌표·간선) 비교."""
    a, b = C.load_graph('test_map_v06'), C.load_graph('test_map_v06b')
    na, nb = set(a.nodes), set(b.nodes)
    ea = {frozenset(e) for e in a.edges}
    eb = {frozenset(e) for e in b.edges}
    common = sorted(na & nb)
    moved = {n: round(math.dist(a.nodes[n], b.nodes[n]), 4)
             for n in common if math.dist(a.nodes[n], b.nodes[n]) > 1e-6}
    v07 = C.load_graph('test_map_v07')
    e7 = {frozenset(e) for e in v07.edges}
    return dict(
        v06=dict(nodes=len(na), edges=len(ea), max_degree=C.max_degree(a)),
        v06b=dict(nodes=len(nb), edges=len(eb), max_degree=C.max_degree(b)),
        only_v06_nodes=sorted(na - nb), only_v06b_nodes=sorted(nb - na),
        only_v06_edges=sorted(sorted(e) for e in ea - eb),
        only_v06b_edges=sorted(sorted(e) for e in eb - ea),
        moved_nodes=moved,
        max_move_m=max(moved.values()) if moved else 0.0,
        v06b_vs_v07_same_edges=len(eb & e7), v06b_vs_v07_diff_edges=len(
            eb ^ e7),
        v06b_v07_moved_max_m=round(max(
            (math.dist(b.nodes[n], v07.nodes[n])
             for n in set(b.nodes) & set(v07.nodes)), default=0.0), 4))


def check_map(map_id: str, episodes: int = 200) -> dict:
    """차수, 구간 틱(MockFleet 대조), 3대 배치, 무작위 롤아웃 락 위반."""
    g = C.load_graph(map_id)
    deg, at = C.max_degree(g)
    seg = D.check_segments(map_id)
    scs = D.random_scenarios(map_id, 20, 3, 1)
    st = E.Stage(3, p_target=0.0, p_face=0.5, p_lane=0.2, p_alt_map=0.0)
    env = E.NoAlgoEnv(stage=st, main_map=map_id, alt_map=None)
    rng = np.random.default_rng(0)
    viol = bad_obs = 0
    for ep in range(episodes):
        obs, _ = env.reset(seed=ep)
        while True:
            obs, _, te, tr, _ = env.step(int(rng.choice(np.flatnonzero(
                env.action_masks()))))
            viol += env.lock_violation()
            bad_obs += int(np.any(np.abs(obs) > 1.0 + 1e-6))
            if te or tr:
                break
    return dict(nodes=len(g.nodes), edges=len(g.edges), max_degree=deg,
                max_degree_node=at, degree_ok=deg <= C.MAX_DEGREE,
                segments=dict((k, v) for k, v in seg.items()
                              if k != 'rows'),
                three_robot_scenarios=len(scs), env_episodes=episodes,
                lock_violations=viol, obs_out_of_range=bad_obs)


def main():
    """명령행 진입점."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='runs/rl_noalgo_v2/mapcheck.json')
    a = ap.parse_args()
    res = dict(v06_vs_v06b=compare_v06(),
               train_maps={m: check_map(m)
                           for m in (C.MAIN_MAP, *E.OTHER_MAPS)})
    p = pathlib.Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1)[:6000])


if __name__ == '__main__':
    main()
