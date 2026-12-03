# Task 5: Campus Cabling Planner (Kruskal and Prim)

Project from the Greedy Algorithms lecture: *Campus Cabling Planner: plan the cables that connect
all campus buildings at the lowest total cost.* It is a **minimum spanning tree** problem, solved
with two greedy algorithms: **Kruskal** (sort cables, skip the ones that make a cycle, using
Union-Find) and **Prim** (grow one tree from a start building with a min-heap).

![plans](results/campus_plans.png)

## Usage

```bash
python main.py plan examples/campus.txt                    # Kruskal and Prim, text report
python main.py plan examples/campus.txt --algo kruskal --steps   # every take / skip decision
python main.py plan examples/campus.txt --png plan.png     # picture (needs matplotlib)
python main.py plan examples/campus.txt --algo prim --start A
python main.py generate --buildings 12 --extra 15 --seed 3 > my_campus.txt
```

Input format (`examples/campus.txt` is the 6-building example from the lecture):

```
building A Server Room
cable A B 4              # cable <building> <building> <cost>
pos A 0 1                # optional, drawing position only
```

## Tests and experiments

```bash
python -m unittest discover -s tests -v     # 17 tests
pip install -r requirements.txt             # matplotlib, only for pictures and the experiment
python scripts/experiment.py                # writes results/summary.txt and the PNGs
```

## Layout

```
cabling/network.py     Network class, file parser, random network generator
cabling/unionfind.py   Union-Find with path compression and union by rank
cabling/mst.py         kruskal() and prim() with a record of every decision
cabling/render.py      text report and PNG drawing
main.py                command line
examples/campus.txt    the lecture example (answer: 5 cables, total 15)
tests/test_cabling.py  17 tests (lecture example, brute-force check, errors, CLI)
scripts/experiment.py  scaling experiment
results/               summary.txt and PNGs
REPORT.md              report
```
