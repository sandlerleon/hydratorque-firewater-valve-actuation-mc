# -*- coding: utf-8 -*-
"""Schematic figures of the Process Safety Progress manuscript: competing safety barriers and the conditional deployment framework.
    python psp_figures.py   -> figures/PSP_barriers.png, figures/PSP_decision.png"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")


def box(ax, x, y, w, h, text, fc="#eef3fa", ec="#1f5fa8", fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.04", fc=fc, ec=ec, lw=1.1))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2, text=None, color="#333333", fs=7, style="-|>"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11, color=color, lw=1.1))
    if text:
        vertical = abs(x2 - x1) < 0.05
        ax.text((x1 + x2) / 2 + (0.12 if vertical else 0.0), (y1 + y2) / 2 + (0.0 if vertical else 0.18), text, fontsize=fs, ha="left" if vertical else "center", va="center", color=color)


def barriers():
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    box(ax, 1.4, 5.1, 2.4, 0.8, "Loss of power or\ninstrument air", "#fdeaea", "#d1495b", bold=True)
    box(ax, 5.0, 5.1, 2.8, 0.8, "Emergency isolation needed\n(release, fire escalation)", "#fdeaea", "#d1495b", bold=True)
    box(ax, 8.6, 5.1, 2.4, 0.8, "Firefighting demand\n(same event)", "#fdeaea", "#d1495b", bold=True)
    box(ax, 5.0, 3.6, 3.2, 0.9, "Firewater-powered valve operator\n(draws on the firewater ring)", "#eef3fa", "#1f5fa8", bold=True)
    box(ax, 8.6, 3.6, 2.4, 0.9, "Firewater system\n(pumps, ring, reserve)", "#eaf6f3", "#2a9d8f", bold=True)
    box(ax, 1.6, 2.0, 2.6, 0.9, "S  valve isolated\n(barrier restored)", "#eaf6f3", "#2a9d8f")
    box(ax, 4.6, 2.0, 2.6, 0.9, "T / D  allowable stem torque\nexceeded / stem damaged", "#fdeaea", "#d1495b")
    box(ax, 7.9, 2.0, 2.8, 0.9, "F  firefighting reserve\nviolated", "#fdeaea", "#d1495b")
    box(ax, 5.0, 0.55, 9.4, 0.7, "Acceptable intervention = S and not (T, F, D);   barrier impairment = T or F or D   (both evaluated on the same draws)", "#f6f6f6", "#666666", fs=7.5)
    arrow(ax, 2.6, 5.1, 3.6, 5.1)
    arrow(ax, 7.4, 5.1, 6.4, 5.1, style="<|-|>", text="correlated")
    arrow(ax, 5.0, 4.7, 5.0, 4.05)
    arrow(ax, 8.6, 4.7, 8.6, 4.05)
    arrow(ax, 7.4, 3.6, 6.6, 3.6, text="shared\nsupply", style="<|-|>")
    arrow(ax, 4.2, 3.15, 2.2, 2.45, text="torque")
    arrow(ax, 5.0, 3.15, 4.8, 2.45)
    ax.text(5.05, 2.78, "surge, relief error,\nweak stem", fontsize=7, ha="left", va="center", color="#333333")
    arrow(ax, 6.0, 3.15, 7.5, 2.45)
    ax.text(6.95, 3.0, "withdrawal", fontsize=7, ha="left", va="center", color="#333333")
    arrow(ax, 8.6, 3.15, 8.3, 2.45)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "PSP_barriers.png"), dpi=300)
    plt.close(fig)


def decision():
    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
    q = "#fff7e6"; qe = "#e9a03b"
    box(ax, 3.6, 7.4, 4.6, 0.7, "Isolation demand during loss of utilities", "#fdeaea", "#d1495b", bold=True)
    box(ax, 3.6, 6.2, 4.6, 0.8, "Q1  Is the firewater reserve at the time of use known\n(pumps running, current fire demand, spare flow)?", q, qe)
    box(ax, 3.6, 4.85, 4.6, 0.8, "Q2  Is the spare flow at least the tool's flow limit\nwhile the design fire flow remains available?", q, qe)
    box(ax, 3.6, 3.5, 4.6, 0.8, "Q3  Is the stem's allowable torque verified\n(inspection, valve data, no prior overload)?", q, qe)
    box(ax, 3.6, 2.15, 4.6, 0.8, "Deploy: relief set from the verified torque,\naccumulator fitted, creep at start and end of travel", "#eaf6f3", "#2a9d8f", bold=True)
    box(ax, 8.4, 6.2, 2.8, 0.8, "Do not draw on the ring:\ndedicated source (fire truck)\nor other isolation means", "#f6f6f6", "#666666", fs=7.5)
    box(ax, 8.4, 3.5, 2.8, 0.8, "Deploy with a derated relief\n(stem assumed 0.6 x data sheet)\nor use another means", "#f6f6f6", "#666666", fs=7.5)
    box(ax, 3.6, 0.8, 4.6, 0.7, "Record outcome; verify valve and reserve after the event", "#f6f6f6", "#666666", fs=7.5)
    arrow(ax, 3.6, 7.05, 3.6, 6.6)
    arrow(ax, 3.6, 5.8, 3.6, 5.25, text="yes")
    arrow(ax, 3.6, 4.45, 3.6, 3.9, text="yes")
    arrow(ax, 3.6, 3.1, 3.6, 2.55, text="yes")
    arrow(ax, 3.6, 1.75, 3.6, 1.15)
    arrow(ax, 5.9, 6.2, 7.0, 6.2, text="no")
    arrow(ax, 5.9, 4.85, 7.6, 5.8, text="no")
    arrow(ax, 5.9, 3.5, 7.0, 3.5, text="no")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "PSP_decision.png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    barriers()
    decision()
    print("ok")
