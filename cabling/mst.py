"""Kruskal and Prim: two greedy algorithms for the minimum spanning tree (cheapest cabling)."""
import heapq
from dataclasses import dataclass, field
from typing import List, Tuple

from .network import NetworkError
from .unionfind import UnionFind


@dataclass
class Step:
    cable: Tuple[str, str, float]
    decision: str                 # "take" or "skip"


@dataclass
class Plan:
    algorithm: str
    cables: List[Tuple[str, str, float]]       # the chosen cables, in the order they were taken
    total: float
    steps: List[Step] = field(default_factory=list)
    examined: int = 0             # cables looked at (Kruskal) or heap entries popped (Prim)


def _check(net):
    if not net.is_connected():
        raise NetworkError("the network is not connected: no plan can reach every building")


def kruskal(net):
    """Sort the cables by cost; take a cable unless its two ends are already connected.
    Stops after V - 1 cables. O(E log E) = O(E log V)."""
    _check(net)
    uf = UnionFind(net.buildings)
    need = len(net.names) - 1
    chosen, steps, total, examined = [], [], 0, 0
    for u, v, c in sorted(net.cables, key=lambda e: e[2]):      # stable sort keeps file order on ties
        if len(chosen) == need:
            break
        examined += 1
        if uf.union(u, v):
            chosen.append((u, v, c))
            total += c
            steps.append(Step((u, v, c), "take"))
        else:
            steps.append(Step((u, v, c), "skip"))
    return Plan("Kruskal", chosen, total, steps, examined)


def prim(net, start=None):
    """Grow one tree from `start`: always add the cheapest cable that leaves the tree.
    Binary heap with lazy deletion. O(E log V)."""
    _check(net)
    adj = net.adjacency()
    start = start if start is not None else net.buildings[0]
    if start not in net.names:
        raise NetworkError("unknown building %r" % start)
    in_tree = {start}
    heap = [(c, start, nb) for nb, c in adj[start]]
    heapq.heapify(heap)
    chosen, steps, total, examined = [], [], 0, 0
    need = len(net.names) - 1
    while heap and len(chosen) < need:
        c, u, v = heapq.heappop(heap)
        examined += 1
        if v in in_tree:
            continue                            # stale entry: both ends already in the tree
        in_tree.add(v)
        chosen.append((u, v, c))
        steps.append(Step((u, v, c), "take"))
        total += c
        for nb, cost in adj[v]:
            if nb not in in_tree:
                heapq.heappush(heap, (cost, v, nb))
    return Plan("Prim", chosen, total, steps, examined)
