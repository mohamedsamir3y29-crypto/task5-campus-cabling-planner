"""Campus cabling planner.

  python main.py plan examples/campus.txt                 # Kruskal and Prim, text report
  python main.py plan examples/campus.txt --algo kruskal --steps
  python main.py plan examples/campus.txt --png plan.png
  python main.py generate --buildings 12 --extra 15 --seed 3 > my_campus.txt
"""
import argparse
import sys

from cabling import parse_network, random_network, kruskal, prim, NetworkError
from cabling.render import report, steps_table


def network_text(net):
    lines = ["building %s %s" % (b, n) for b, n in net.names.items()]
    lines += ["cable %s %s %s" % c for c in net.cables]
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description="Campus cabling planner (minimum spanning tree)")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("plan")
    s.add_argument("file")
    s.add_argument("--algo", choices=["kruskal", "prim", "both"], default="both")
    s.add_argument("--start", help="start building for Prim (default: the first one)")
    s.add_argument("--steps", action="store_true", help="show every decision")
    s.add_argument("--png", help="save a picture of the plan")
    g = sub.add_parser("generate")
    g.add_argument("--buildings", type=int, default=10)
    g.add_argument("--extra", type=int, default=10, help="cables beyond the minimum needed to connect everything")
    g.add_argument("--seed", type=int, default=None)
    args = p.parse_args(argv)

    if args.cmd == "generate":
        print(network_text(random_network(args.buildings, args.extra, args.seed)))
        return 0
    try:
        with open(args.file, encoding="utf-8") as f:
            net = parse_network(f.read())
        plans = []
        if args.algo in ("kruskal", "both"):
            plans.append(kruskal(net))
        if args.algo in ("prim", "both"):
            plans.append(prim(net, args.start))
    except (OSError, NetworkError) as e:
        print("error:", e, file=sys.stderr)
        return 1
    for plan in plans:
        print(report(net, plan))
        if args.steps:
            print()
            print(steps_table(plan))
        print()
    if args.png:
        from cabling.render import save_png
        save_png(net, plans, args.png)
        print("saved", args.png)
    return 0


if __name__ == "__main__":
    sys.exit(main())
