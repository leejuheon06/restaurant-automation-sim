"""학습·시험용 생성 그래프(10차 검토 (2)).

layout.Graph 는 roadmap.json 에서만 만들어지므로, 같은 속성(nodes, adj,
edges, conflict, sp_from 등)을 채운 하위 클래스를 rl/ 안에서 만든다.
layout.py 는 고치지 않는다.

제약: 연결 그래프, 최대 차수 <= 4(C.MAX_DEGREE), 노드 12~25, 순환 수
(간선 - 노드 + 1) 1~6. 간선 길이는 학습 실제 지도(v07·v04·v03·v002·
v001) 간선 길이의 5~95% 구간(0.06~0.3875 m)에서 균일하게 뽑는다.
형태 3종(씨앗 % 3): 0 사다리, 1 격자, 2 단일 순환 + 가지.

지도 이름은 'gen:<씨앗>' 이며 common.load_graph 가 이 모듈로 만든다.
씨앗 구간: 학습 풀 0~1,999, VAL_GEN 1,000,000~, HOLDOUT_GEN 2,000,000~.
"""
# [수정 2026-12-11] 신규: 10차 검토 생성 그래프(사다리·격자·순환+가지)
import math
import random

from frybot_control.layout import Graph
from frybot_control.layout import SAFE_DIST

LEN_LO = 0.06  # 실제 지도 간선 길이 5% 값(m)
LEN_HI = 0.3875  # 95% 값(m)
N_MIN, N_MAX = 12, 25
CYC_MIN, CYC_MAX = 1, 6
POOL = 2000  # 학습 풀 씨앗 0 ~ POOL-1
SHAPES = ('ladder', 'grid', 'ring')


class GenGraph(Graph):
    """layout.Graph 와 같은 속성을 가진 생성 그래프.

    Args:
        map_id: 'gen:<씨앗>'.
        nodes: 노드 -> (x, y) m.
        edges: [(a, b)].
        shape: 형태 이름.
    """

    def __init__(self, map_id: str, nodes: dict, edges: list, shape: str):
        # layout.Graph.__init__ 은 roadmap.json 을 읽으므로 부르지 않음
        self.map_id = map_id
        self.shape = shape
        self.nodes = dict(nodes)
        self.edges = list(edges)
        self.adj = {n: [] for n in self.nodes}
        for a, b in self.edges:
            d = math.dist(self.nodes[a], self.nodes[b])
            self.adj[a].append((b, d))
            self.adj[b].append((a, d))
        self.conflict = {n: {k for k in self.nodes if k != n and math.dist(
            self.nodes[n], self.nodes[k]) < SAFE_DIST} for n in self.nodes}
        self._sp = {}
        self.alias = {}
        self.table_nodes = {}
        self.standby_nodes = []
        self.bay_nodes = set()
        self.home_nodes = set()

    def home_of(self, rid):
        """생성 그래프에는 출발 노드 표가 없음."""
        raise ValueError(f'{self.map_id}: homes 없음')


def _gaps(rng: random.Random, k: int) -> list[float]:
    """간격 k 개의 누적 좌표(0 부터)."""
    xs = [0.0]
    for _ in range(k):
        xs.append(xs[-1] + rng.uniform(LEN_LO, LEN_HI))
    return xs


def _ladder(rng):
    m = rng.randint(6, 10)  # 레일 한 줄 노드 수
    xs, h = _gaps(rng, m - 1), rng.uniform(LEN_LO, LEN_HI)
    nodes, edges = {}, []
    for i, x in enumerate(xs):
        nodes[f'L{i}'], nodes[f'U{i}'] = (x, 0.0), (x, h)
        if i:
            edges += [(f'L{i - 1}', f'L{i}'), (f'U{i - 1}', f'U{i}')]
    n_rung = rng.randint(4, min(8, m))
    rungs = sorted(rng.sample(range(m), n_rung))
    drop = int(n_rung * rng.uniform(0.0, 0.4))
    for _ in range(drop):
        if len(rungs) > 2:
            rungs.remove(rng.choice(rungs))
    while len(rungs) > CYC_MAX + 1:
        rungs.remove(rng.choice(rungs))
    edges += [(f'L{i}', f'U{i}') for i in rungs]
    # 막다른 가지(레일 바깥쪽 수직, 길이 1~2)
    spots = [(f'L{i}', -1.0) for i in range(m)] + [
        (f'U{i}', 1.0) for i in range(m)]
    for k, (base, sgn) in enumerate(rng.sample(spots, rng.randint(0, 3))):
        x, y = nodes[base]
        prev = base
        for j in range(rng.randint(1, 2)):
            y += sgn * rng.uniform(LEN_LO, LEN_HI)
            name = f'S{k}_{j}'
            nodes[name] = (x, y)
            edges.append((prev, name))
            prev = name
    return nodes, edges


def _grid(rng):
    while True:
        r, c = rng.randint(3, 4), rng.randint(3, 5)
        if r * c >= N_MIN:
            break
    xs, ys = _gaps(rng, c - 1), _gaps(rng, r - 1)
    nodes = {f'G{i}_{j}': (xs[j], ys[i]) for i in range(r) for j in range(c)}
    edges = []
    for i in range(r):
        for j in range(c):
            if j + 1 < c:
                edges.append((f'G{i}_{j}', f'G{i}_{j + 1}'))
            if i + 1 < r:
                edges.append((f'G{i}_{j}', f'G{i + 1}_{j}'))
    target = int(round(len(edges) * rng.uniform(0.1, 0.3)))
    removed = 0
    order = list(edges)
    rng.shuffle(order)
    for e in order:
        cyc = len(edges) - len(nodes) + 1
        if removed >= target and cyc <= CYC_MAX:
            break
        trial = [x for x in edges if x != e]
        if _connected(nodes, trial):
            edges, removed = trial, removed + 1
    return nodes, edges


def _ring(rng):
    w, h = rng.randint(3, 6), rng.randint(2, 4)
    xs, ys = _gaps(rng, w - 1), _gaps(rng, h - 1)
    ring = ([(j, 0) for j in range(w)] + [(w - 1, i) for i in range(1, h)]
            + [(j, h - 1) for j in range(w - 2, -1, -1)]
            + [(0, i) for i in range(h - 2, 0, -1)])
    nodes = {f'R{k}': (xs[j], ys[i]) for k, (j, i) in enumerate(ring)}
    edges = [(f'R{k}', f'R{(k + 1) % len(ring)}') for k in range(len(ring))]
    # 바깥쪽 가지: 모서리가 아닌 변 위 노드에서 수직으로
    side = []
    for k, (j, i) in enumerate(ring):
        corner = j in (0, w - 1) and i in (0, h - 1)
        if corner:
            continue
        if i == 0:
            side.append((f'R{k}', (0.0, -1.0)))
        elif i == h - 1:
            side.append((f'R{k}', (0.0, 1.0)))
        elif j == 0:
            side.append((f'R{k}', (-1.0, 0.0)))
        else:
            side.append((f'R{k}', (1.0, 0.0)))
    nb = min(len(side), rng.randint(1, 5))
    for k, (base, (dx, dy)) in enumerate(rng.sample(side, nb)):
        x, y = nodes[base]
        prev = base
        for j in range(rng.randint(1, 2)):
            step = rng.uniform(LEN_LO, LEN_HI)
            x, y = x + dx * step, y + dy * step
            name = f'B{k}_{j}'
            nodes[name] = (x, y)
            edges.append((prev, name))
            prev = name
    return nodes, edges


def _connected(nodes, edges) -> bool:
    adj = {n: set() for n in nodes}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    start = next(iter(nodes))
    seen, stack = {start}, [start]
    while stack:
        for v in adj[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(nodes)


def _spread_capacity(g: GenGraph) -> int:
    """서로 충돌하지 않는 노드를 욕심껏 고른 개수(3대 배치 가능성 확인)."""
    chosen = []
    for n in sorted(g.nodes, key=lambda n: len(g.conflict[n])):
        if all(n != c and c not in g.conflict[n] for c in chosen):
            chosen.append(n)
    return len(chosen)


def check(g: GenGraph) -> str:
    """제약 위반 사유(없으면 빈 문자열)."""
    n, e = len(g.nodes), len(g.edges)
    if not N_MIN <= n <= N_MAX:
        return f'노드 {n}'
    if not _connected(g.nodes, g.edges):
        return '비연결'
    if max(len(v) for v in g.adj.values()) > 4:
        return '차수'
    if not CYC_MIN <= e - n + 1 <= CYC_MAX:
        return f'순환 {e - n + 1}'
    # 노드끼리 겹치지 않음(간선이 아닌 두 노드가 LEN_LO 보다 가까우면 버림)
    names = sorted(g.nodes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if math.dist(g.nodes[a], g.nodes[b]) < LEN_LO * 0.99:
                return '겹침'
    if _spread_capacity(g) < 6:
        return '배치 여유'
    return ''


def make(seed: int) -> GenGraph:
    """씨앗 하나로 그래프를 만든다(같은 씨앗이면 같은 그래프).

    형태는 씨앗 % 3 으로 정하고, 제약을 만족할 때까지 같은 난수열로
    다시 뽑는다.
    """
    shape = SHAPES[seed % 3]
    rng = random.Random(seed * 7919 + 17)
    fn = {'ladder': _ladder, 'grid': _grid, 'ring': _ring}[shape]
    for _ in range(1000):
        nodes, edges = fn(rng)
        g = GenGraph(f'gen:{seed}', nodes, edges, shape)
        if not check(g):
            return g
    raise RuntimeError(f'gen:{seed} 생성 실패')


def wl_hash(g) -> str:
    """구조(동형) 비교용 WL 해시(좌표·이름 무시)."""
    import networkx as nx
    G = nx.Graph()
    G.add_nodes_from(g.nodes)
    G.add_edges_from((a, b) for a, b in g.edges)
    return nx.weisfeiler_lehman_graph_hash(G, iterations=4)
