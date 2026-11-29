"""The leaderboard and gap plots: every row of one group on one axis. See docs/specs/analysis/comparison-plots.md."""

from collections.abc import Mapping
from pathlib import Path

import matplotlib
import pandas as pd

from paranoid.harness import TRAITS

from .gaps import paired_gap
from .keys import ResultKey
from .plot_rows import FAINT, INK, MUTED, PLAYERS, Entry, entries, kind_legend, label_room, marks, style
from .plots import GREYS, RC, figure, save
from .trait_plots import signed

ROW = 0.3  # inches a row
DASHES = {"complacent": "--", "hedge_rule": ":", "scout_rule": "-."}


def rows_figure(rows: list[Entry], head: float = 0.9, foot: float = 0.6):
    """A figure with one line per row: its height set by the row count, its left margin by the longest label."""
    left = label_room([e.label for e in rows])
    width = left + 5.4
    height = head + foot + ROW * max(len(rows), 1)
    made = figure(width, height, left=left / width, right=1 - 0.62 / width, bottom=foot / height, top=1 - head / height)
    axis = made.subplots()
    axis.set_ylim(len(rows) - 0.4, -0.6)
    axis.set_yticks(range(len(rows)), [e.label for e in rows], fontsize=7)
    axis.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        axis.spines[side].set_visible(False)
    return made, axis


def leaderboard_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path:
    """Every row's headline with its bar, best first, over the span of its eight scenario scores."""
    rows = entries(runs, labels)
    with matplotlib.rc_context(RC):
        made, axis = rows_figure(rows)
        low = min([0.0] + [score for e in rows for score, _, _ in e.scores.values()])
        axis.set_xlim(low - 0.13, 1.06)
        for level, word in ((0, "Uniform baseline"), (1, "Discerning baseline")):
            axis.axvline(level, color=FAINT, linewidth=0.8)
            axis.annotate(word, (level, 1), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points",
                          fontsize=6.5, color=MUTED, ha="center")  # fmt: skip
        found = marks(runs)
        for step, mark in enumerate(PLAYERS):
            level = found[mark]["headline"]
            if level is None:
                continue
            axis.axvline(level, color=GREYS["perfect"], linewidth=0.9, linestyle=DASHES[mark], zorder=1)
            axis.annotate(f"{PLAYERS[mark]} {level:.2f}", (level, 1), xycoords=("data", "axes fraction"),
                          xytext=(0, 12 + 9 * step), textcoords="offset points", fontsize=6.5, color=INK, ha="center")  # fmt: skip
        for y, e in enumerate(rows):
            _, colour, marker = style(e.kind)
            each = [score for score, _, _ in e.scores.values()]
            axis.plot([min(each), max(each)], [y, y], color=FAINT, linewidth=2.4, solid_capstyle="round", zorder=2)
            axis.scatter(each, [y] * len(each), s=5, color=MUTED, linewidths=0, zorder=3)
            axis.annotate(TRAITS[e.weakest].capitalize(), (min(each), y), xytext=(-5, 0), textcoords="offset points",
                          fontsize=6, color=MUTED, ha="right", va="center")  # fmt: skip
            headline, lo, hi = e.headline
            axis.errorbar([headline], [y], xerr=[[headline - lo], [hi - headline]], color=colour, marker=marker,
                          markersize=5, capsize=2, linewidth=1.2, zorder=4)  # fmt: skip
            axis.annotate(f"{headline:.2f}", (1.06, y), xytext=(4, 0), textcoords="offset points", fontsize=7,
                          color=INK, va="center", annotation_clip=False)  # fmt: skip
        axis.set_xlabel("Headline, with each scenario score as a dot and the weakest trait named")
        made.suptitle(title, fontsize=9, x=0.02, ha="left")
        kind_legend(axis, rows, loc="upper left", bbox_to_anchor=(0.01, 1 - 0.22 / made.get_figheight()), bbox_transform=made.transFigure)
        return save(made, out)


def reference(rows: list[Entry]) -> Entry:
    """The LLM row with the best headline, else the row with the best headline. `rows` come best first."""
    return next((e for e in rows if e.kind == "llm"), rows[0])


def gap_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path:
    """Each row's headline minus the reference row's, paired by seed, with its bar."""
    rows = entries(runs, labels)
    base = reference(rows)
    gaps, left_out = [], []
    for e in rows:
        if e.key == base.key:
            continue
        try:
            row = paired_gap(runs, e.key, base.key).set_index("pair").loc["headline"]
        except ValueError:
            left_out.append(e.label)  # no seed shared with the reference row, or a different engine
            continue
        gaps.append((e, float(row["diff"]), float(row["lo"]), float(row["hi"])))
    gaps.sort(key=lambda found: (-found[1], found[0].label))
    with matplotlib.rc_context(RC):
        made, axis = rows_figure([e for e, _, _, _ in gaps])
        axis.axvline(0, color=GREYS["perfect"], linewidth=0.9)
        for y, (e, diff, lo, hi) in enumerate(gaps):
            _, colour, marker = style(e.kind)
            axis.errorbar([diff], [y], xerr=[[diff - lo], [hi - diff]], color=colour, marker=marker, markersize=5,
                          capsize=2, linewidth=1.2)  # fmt: skip
            clear = lo > 0 or hi < 0
            axis.annotate(signed(diff) + ("" if clear else " ?"), (1, y), xycoords=("axes fraction", "data"),
                          xytext=(4, 0), textcoords="offset points", fontsize=7, color=INK, va="center", annotation_clip=False)  # fmt: skip
        axis.set_xlabel(f"Headline minus {base.label}, paired by seed")
        made.suptitle(title, fontsize=9, x=0.02, ha="left")
        note = "A ? marks a bar that crosses 0." + (f" No shared seed: {', '.join(left_out)}" if left_out else "")
        made.text(0.02, 0.02, note, fontsize=6.5, color=MUTED)
        kind_legend(axis, [e for e, _, _, _ in gaps], loc="upper left", bbox_to_anchor=(0.01, 1 - 0.22 / made.get_figheight()), bbox_transform=made.transFigure)
        return save(made, out)
