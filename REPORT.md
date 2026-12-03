# Campus Cabling Planner (Minimum Spanning Tree)

**Course:** Algorithms: Analysis and Design, 2026 | **Task 5**

## 1. Problem
A campus has V buildings and a list of possible cables, each with a cost. We must connect every
building to every other (directly or through other buildings) with the **smallest total cable
cost**. A solution never needs a cycle, so it uses exactly V − 1 cables: a minimum spanning tree (MST).
The project reads a network from a text file, plans the cabling with Kruskal and with Prim, and
reports the cables to lay, the total cost and the saving compared with laying every cable.

## 2. Graph model and algorithms
- **Vertices:** buildings. **Edges:** possible cables, undirected, with a non-negative cost.
- The planner refuses a network that is not connected (no plan can reach every building).

**Kruskal (edge-centered).** Sort all cables by cost. Go through them in order and take a cable
unless its two buildings are already connected, because that would close a cycle. Stop after
V − 1 cables. "Already connected?" is answered by **Union-Find** with path compression and union
by rank, which makes FIND and UNION almost constant time.

**Prim (vertex-centered).** Start from one building. At every step add the cheapest cable that
leaves the current tree. Cables leaving the tree are kept in a **binary min-heap**; a cable whose
other end is already in the tree is skipped when popped (lazy deletion).

Both use the greedy rule justified by the cut property: for any split of the buildings into two
groups, the cheapest cable between the groups belongs to some MST, so taking it is always safe.

## 3. Complexity
V buildings, E possible cables.

| | Main data structure | Time | Extra memory |
|---|---|---|---|
| Kruskal | sorted edge list + Union-Find | O(E log E) = O(E log V) | O(V + E) |
| Prim (heap) | adjacency list + binary heap | O(E log V) | O(V + E) |

The sort dominates Kruskal; the heap operations dominate Prim. Kruskal can stop early, as soon
as V − 1 cables are taken.

## 4. Experiments

**Lecture example (6 buildings, 9 cables, all cables cost 40).** The program reproduces the slides.
Kruskal examines 6 of the 9 cables: B–C 2, D–E 2, A–C 3, E–F 3 are taken, A–B 4 is skipped (it would
close the cycle A–C–B), and C–D 5 is taken. Total = 2 + 2 + 3 + 3 + 5 = **15** with 5 cables, a
saving of 25 (62.5%). Prim from A adds A–C 3, B–C 2, C–D 5, D–E 2, E–F 3, the same total and the
same set of cables.

![plans](results/campus_plans.png)

**Correctness checks (in the unit tests).**
- Kruskal and Prim match a brute-force search over every set of V − 1 cables on 60 small random
  networks (2 to 6 buildings, small costs so that many cables tie).
- On 30 random networks with 60 buildings, both results are spanning trees (V − 1 cables, connected,
  no cycle) and have equal total cost.
- Prim gives cost 15 on the lecture example from every possible start building.

**Scaling** (random connected networks, costs from 1 to 100, best of 3 runs, pure Python):

| V | E | Kruskal (ms) | Prim (ms) | Kruskal examined |
|---|---|---|---|---|
| 400 | 1,199 | 1.23 | 1.29 | 80.7% of E |
| 1,600 | 4,799 | 6.13 | 7.26 | 94.2% |
| 3,200 | 9,599 | 14.13 | 17.70 | 99.2% |
| 200 | 5,174 | 2.33 | 3.83 | 11.3% |
| 400 | 20,349 | 12.32 | 19.94 | 11.4% |
| 600 | 45,524 | 31.26 | 46.35 | 4.3% |

(first three rows: sparse networks, E about 3V; last three rows: dense networks, E about V²/8)

![scaling](results/scaling.png)

Observations:
1. **Both algorithms always returned the same total cost**, as the theory says.
2. **Time grows a little faster than linearly in E**: doubling E in the sparse runs multiplied
   Kruskal's time by 2.0 to 2.4, consistent with O(E log V).
3. **In our implementation Kruskal was faster than Prim in all but the smallest case** (V = 100
   sparse: 0.25 ms vs 0.23 ms), by about 1.5 to 1.6 times on dense networks with V ≥ 200. The
   difference is a constant factor; both are O(E log V).
4. **Kruskal's early stop helps on dense networks**: it looked at only 4% to 21% of the cables,
   because many cheap cables connect everything quickly. On sparse networks it needed 72% to 99%.
5. **The savings are large**: the MST cost 86% to 89% less than laying all cables on sparse
   networks and over 97% less on dense ones.

## 5. Conclusion
A minimum-cost cabling plan comes from a simple greedy rule: always take the cheapest cable that
is safe. Kruskal expresses "safe" as "no cycle" with Union-Find; Prim expresses it as "leaves the
tree" with a heap. Both are optimal and gave identical totals in every test.

Limitations: the lecture suggests Prim for very dense networks using an O(V²) plain array. We only
implemented the heap version, so we did not test that claim, and our timing comparison applies to
this Python code and to random graphs with uniform costs only. The planner also assumes one cost
per cable and does not model capacity or reliability.

## 6. Reflection
(Edit in your own words before submitting.)
- What surprised me: that Kruskal looked at only a small part of the cables on dense networks.
- Union-Find is a small data structure but it is what makes the cycle check cheap.
- Next steps: implement Prim with the O(V²) array and compare, add a "k clusters" mode by
  stopping Kruskal early, and let the user force certain cables to be included.
