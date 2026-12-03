"""Text report and PNG drawing of a cabling plan."""
import math


def label(net, b):
    return "%s (%s)" % (b, net.names[b]) if net.names[b] != b else b


def report(net, plan):
    lines = ["%s plan: %d cables, total cost %s" % (plan.algorithm, len(plan.cables), plan.total), ""]
    lines.append("%-4s %-34s %6s" % ("#", "Cable", "Cost"))
    for i, (u, v, c) in enumerate(plan.cables, 1):
        lines.append("%-4d %-34s %6s" % (i, "%s -- %s" % (net.names[u], net.names[v]), c))
    everything = net.total_cost()
    saved = everything - plan.total
    lines.append("")
    lines.append("Cost if all %d possible cables were laid: %s" % (len(net.cables), everything))
    lines.append("Saved by the plan: %s (%.1f%%)" % (saved, 100 * saved / everything if everything else 0))
    return "\n".join(lines)


def steps_table(plan):
    lines = ["%-8s %6s  %s" % ("Cable", "Cost", "Decision")]
    for s in plan.steps:
        u, v, c = s.cable
        lines.append("%-8s %6s  %s" % ("%s-%s" % (u, v), c, s.decision if s.decision == "take" else "skip: cycle"))
    return "\n".join(lines)


def layout(net):
    ids = net.buildings
    if all(b in net.pos for b in ids):
        return dict(net.pos)
    n = len(ids)
    return {b: (math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i, b in enumerate(ids)}


def save_png(net, plans, filename):
    """One panel per plan: chosen cables thick green, other cables thin grey."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pos = layout(net)
    fig, axes = plt.subplots(1, len(plans), figsize=(5.2 * len(plans), 4.6))
    if len(plans) == 1:
        axes = [axes]
    for ax, plan in zip(axes, plans):
        picked = {frozenset((u, v)) for u, v, _ in plan.cables}
        for u, v, c in net.cables:
            chosen = frozenset((u, v)) in picked
            (x1, y1), (x2, y2) = pos[u], pos[v]
            ax.plot([x1, x2], [y1, y2], color="#2a9d8f" if chosen else "#b8bec4",
                    linewidth=3.2 if chosen else 1.2, zorder=1, linestyle="-" if chosen else "--")
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(c), fontsize=9, ha="center", va="center", zorder=3,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
        for b, (x, y) in pos.items():
            ax.scatter([x], [y], s=520, color="#264653", zorder=2)
            ax.text(x, y, b, color="white", ha="center", va="center", fontweight="bold", zorder=4)
        ax.set_title("%s: %d cables, total cost %s" % (plan.algorithm, len(plan.cables), plan.total), fontsize=11)
        ax.set_axis_off()
        ax.margins(0.12)
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)
