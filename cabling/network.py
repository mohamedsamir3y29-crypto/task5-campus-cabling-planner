"""A campus network: buildings (vertices) and possible cables with a cost (weighted edges)."""
import random
from collections import defaultdict


class NetworkError(ValueError):
    pass


class Network:
    def __init__(self):
        self.names = {}          # building id -> readable name
        self.cables = []         # (u, v, cost)
        self.pos = {}            # optional drawing positions

    def add_building(self, b, name=None):
        self.names.setdefault(b, name or b)

    def add_cable(self, u, v, cost):
        if u == v:
            raise NetworkError("a cable must join two different buildings: %s-%s" % (u, v))
        if cost < 0:
            raise NetworkError("negative cost on cable %s-%s" % (u, v))
        self.add_building(u)
        self.add_building(v)
        self.cables.append((u, v, cost))

    @property
    def buildings(self):
        return list(self.names)

    def adjacency(self):
        adj = defaultdict(list)
        for u, v, c in self.cables:
            adj[u].append((v, c))
            adj[v].append((u, c))
        return adj

    def total_cost(self):
        return sum(c for _, _, c in self.cables)

    def is_connected(self):
        if not self.names:
            return True
        adj = self.adjacency()
        start = next(iter(self.names))
        seen, stack = {start}, [start]
        while stack:
            for nb, _ in adj[stack.pop()]:
                if nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        return len(seen) == len(self.names)


def parse_network(text):
    """Parse the text format (see examples/campus.txt). Lines starting with # are comments."""
    net = Network()
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        kind = parts[0].lower()
        try:
            if kind == "building":
                net.add_building(parts[1], " ".join(parts[2:]) or parts[1])
            elif kind == "cable":
                net.add_cable(parts[1], parts[2], float(parts[3]) if "." in parts[3] else int(parts[3]))
            elif kind == "pos":
                net.pos[parts[1]] = (float(parts[2]), float(parts[3]))
            else:
                raise NetworkError("line %d: unknown keyword %r" % (lineno, parts[0]))
        except (IndexError, ValueError) as e:
            if isinstance(e, NetworkError):
                raise
            raise NetworkError("line %d: cannot read %r" % (lineno, raw.strip()))
    if not net.names:
        raise NetworkError("the file has no buildings")
    return net


def random_network(v, extra_edges, seed=None, max_cost=100):
    """Random connected network: a random spanning tree plus `extra_edges` more cables."""
    rng = random.Random(seed)
    net = Network()
    ids = ["B%d" % i for i in range(v)]
    for b in ids:
        net.add_building(b)
    order = ids[:]
    rng.shuffle(order)
    have = set()
    for i in range(1, v):
        u, w = order[rng.randrange(i)], order[i]
        net.add_cable(u, w, rng.randint(1, max_cost))
        have.add(frozenset((u, w)))
    max_possible = v * (v - 1) // 2
    target = min(extra_edges, max_possible - len(have))
    while target > 0:
        u, w = rng.sample(ids, 2)
        key = frozenset((u, w))
        if key not in have:
            have.add(key)
            net.add_cable(u, w, rng.randint(1, max_cost))
            target -= 1
    return net
