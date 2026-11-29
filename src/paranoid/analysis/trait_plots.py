"""The trait grid, hold and move, tension and star plots. See docs/specs/analysis/comparison-plots.md."""

import math
from collections.abc import Mapping
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from paranoid.engine import SCENARIOS
from paranoid.harness import TRAITS

from .keys import ResultKey
from .plot_rows import FAINT, HOLD, INK, MUTED, PLAYERS, entries, kind_legend, label_room, marks, place_labels, style
from .plots import GREYS, RC, figure, save

TENSIONS = (("no_change", "up_switch"), ("switch_then_shock", "up_switch_then_down_switch"), ("one_shock", "down_switch"))
STAR = ("no_change", "one_shock", "switch_then_shock", "shock_then_switch")  # each faces its opposite across the star
STAR += ("up_switch", "down_switch", "up_switch_then_down_switch", "slow_drift")
SCORE_MAP = LinearSegmentedColormap.from_list("score", ["#f7fbff", "#c6dbef", "#6baed6", "#2171b5", "#08306b"])
GAP_MAP = LinearSegmentedColormap.from_list("gap", ["#a63603", "#f1a340", "#ececec", "#67a9cf", "#045a8d"])
CELL = (0.62, 0.27)  # a cell's width and height in inches


def trait(scenario: str) -> str:
    return TRAITS[scenario].capitalize()


def signed(value: float) -> str:
    """A gap to two decimals with its sign, a real minus, and no sign on a gap that rounds to 0."""
    return "0.00" if round(value, 2) == 0 else f"{value:+.2f}".replace("-", "−")


def trait_grid(
    runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None, against: bool = False
) -> Path:
    """Every row's eight scenario scores as a grid of cells. `against` colours a cell by its gap to the Complacent mark."""
    rows, found = entries(runs, labels), marks(runs)
    names = [s for s in SCENARIOS if any(s in e.scores for e in rows)]
    feet = [m for m in PLAYERS if found[m]["headline"] is not None and not (against and m == "complacent")]
    base = found["complacent"]
    lines = [(e.label, {s: e.scores[s][0] for s in e.scores}, e.headline[0], e.kind) for e in rows]
    lines += [(PLAYERS[m], found[m], found[m]["headline"], "baseline") for m in feet]
    with matplotlib.rc_context(RC):
        left, head, foot = label_room([name for name, *_ in lines]) + 0.25, 1.0, 0.25
        width = left + CELL[0] * (len(names) + 1.3) + 0.2
        height = head + foot + CELL[1] * (len(lines) + 0.4)
        made = figure(width, height, left=left / width, right=1 - 0.2 / width, bottom=foot / height, top=1 - head / height)
        axis = made.subplots()
        axis.set_xlim(0, len(names) + 1.3)
        axis.set_ylim(len(lines) + 0.4, 0)
        axis.axis("off")
        for column, scenario in enumerate(names):
            axis.text(column + 0.5, -0.25, trait(scenario), fontsize=7, color=INK, ha="left", va="bottom", rotation=35)
        axis.text(len(names) + 0.8, -0.25, "Headline", fontsize=7, color=INK, ha="left", va="bottom", rotation=35)
        hold = sum(s in HOLD for s in names)
        for start, stop, word in ((0, hold, "hold"), (hold, len(names), "move")):
            if stop > start:
                axis.plot([start + 0.06, stop - 0.06], [-0.1, -0.1], color=MUTED, linewidth=0.8, clip_on=False)
                axis.text(start + 0.06, -0.14, word, fontsize=6, color=MUTED, va="bottom", clip_on=False)
        for line, (name, scores, headline, kind) in enumerate(lines):
            y = line + (0.4 if line >= len(rows) else 0)
            _, colour, marker = style(kind)
            axis.scatter([-0.18], [y + 0.5], color=colour, marker=marker, s=16, clip_on=False)
            axis.text(-0.36, y + 0.5, name, fontsize=7, color=INK, ha="right", va="center")
            cells = [(c, scores.get(s), base.get(s)) for c, s in enumerate(names)] + [(len(names) + 0.3, headline, base["headline"])]
            for column, score, mark in cells:
                if score is None or (against and mark is None):
                    continue
                value = score - mark if against else score
                shade = GAP_MAP(0.5 + value) if against else SCORE_MAP(min(max(value, 0.0), 1.0))
                axis.add_patch(matplotlib.patches.Rectangle((column + 0.03, y + 0.06), 0.94, 0.88, color=shade, linewidth=0))
                dark = 0.299 * shade[0] + 0.587 * shade[1] + 0.114 * shade[2] < 0.55
                text = signed(value) if against else f"{value:.2f}"
                axis.text(column + 0.5, y + 0.5, text, fontsize=6.5, color="white" if dark else INK, ha="center", va="center")
        note = "Scenario score minus the Complacent mark. Blue acted and gained, orange lost by acting" if against else (
            "Scenario score: 0 is the Uniform baseline, 1 the Discerning baseline")  # fmt: skip
        made.text(0.02, 0.02, note, fontsize=6.5, color=MUTED)
        made.suptitle(title, fontsize=9, x=0.02, ha="left")
        return save(made, out)


def square(axis, low: float, x: str, y: str) -> None:
    """One scale on both axes, from `low` to a little over 1, with 1 drawn as lines and the diagonal faint."""
    axis.set_xlim(low, 1.04)
    axis.set_ylim(low, 1.04)
    axis.set_aspect("equal")
    axis.plot([low, 1.04], [low, 1.04], color=FAINT, linewidth=0.8, zorder=1)
    axis.axvline(1, color=FAINT, linewidth=0.8, zorder=1)
    axis.axhline(1, color=FAINT, linewidth=0.8, zorder=1)
    axis.set_xlabel(x)
    axis.set_ylabel(y)
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)


def scatter(axis, points: list[tuple], players: list[tuple[str, float, float]]) -> None:
    """Rows as their kind's marker with both bars, the marks as grey diamonds, every one named."""
    for _, kind, (x, x_lo, x_hi), (y, y_lo, y_hi) in points:
        _, colour, marker = style(kind)
        axis.errorbar([x], [y], xerr=[[x - x_lo], [x_hi - x]], yerr=[[y - y_lo], [y_hi - y]], color=colour, marker=marker,
                      markersize=5, linewidth=0.7, alpha=0.9, zorder=3)  # fmt: skip
    for _, x, y in players:
        axis.scatter([x], [y], color=GREYS["complacent"], marker="D", s=22, zorder=2)
    at = [(x, y) for _, _, x, y in points] + [((x, x, x), (y, y, y)) for _, x, y in players]
    place_labels(axis, at, [name for name, *_ in points] + [name for name, _, _ in players])


def floor(values: list[float]) -> float:
    """The axis's low end: the lowest value rounded down to a tenth, less a margin, and never above 0.4."""
    return min(0.4, math.floor(min(values) * 10) / 10) - 0.06


def hold_move_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path:
    """Each row's mean over the hold scenarios against its mean over the move scenarios."""
    rows = [e for e in entries(runs, labels) if e.hold and e.move]
    found = marks(runs)
    players = [(PLAYERS[m], found[m]["hold"], found[m]["move"]) for m in PLAYERS if found[m]["hold"] is not None]
    players = [p for p in players if p[2] is not None]
    with matplotlib.rc_context(RC):
        made = figure(7, 6.6, left=0.1, right=0.97, bottom=0.09, top=0.93)
        axis = made.subplots()
        low = floor([v for e in rows for v in (e.hold[1], e.move[1])] + [v for _, x, y in players for v in (x, y)])
        square(axis, low, "Hold: mean of " + " and ".join(trait(s) for s in HOLD),
               "Move: mean of the other six scenario scores")  # fmt: skip
        scatter(axis, [(e.short, e.kind, e.hold, e.move) for e in rows], players)
        made.suptitle(title, fontsize=9, x=0.02, ha="left")
        kind_legend(axis, rows, loc="lower right")
        return save(made, out)


def tension_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path:
    """Three panels, each one trait against the trait it pulls against."""
    rows, found = entries(runs, labels), marks(runs)
    with matplotlib.rc_context(RC):
        made = figure(15, 5.6, left=0.04, right=0.99, bottom=0.1, top=0.9)
        axes = made.subplots(1, len(TENSIONS))
        for axis, (a, b) in zip(axes, TENSIONS):
            mine = [e for e in rows if a in e.scores and b in e.scores]
            players = [(PLAYERS[m], found[m][a], found[m][b]) for m in PLAYERS if a in found[m] and b in found[m]]
            low = floor([v for e in mine for v in (e.scores[a][1], e.scores[b][1])] + [v for _, x, y in players for v in (x, y)])
            square(axis, low, trait(a), trait(b))
            scatter(axis, [(e.short, e.kind, e.scores[a], e.scores[b]) for e in mine], players)
        made.suptitle(title, fontsize=9, x=0.02, ha="left")
        kind_legend(axes[0], rows, loc="lower right")
        return save(made, out)


def star_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path:
    """One small star per row, best first, over the Complacent mark's star in grey."""
    rows, base = entries(runs, labels), marks(runs)["complacent"]
    names = [s for s in STAR if any(s in e.scores for e in rows)]
    angles = np.linspace(0, 2 * np.pi, len(names), endpoint=False)
    closed = lambda values: np.append(values, values[:1])  # noqa: E731
    across = 5
    down = math.ceil(len(rows) / across)
    with matplotlib.rc_context(RC):
        made = figure(12, 0.7 + 2.3 * down, left=0.04, right=0.96, bottom=0.04, top=1 - 0.8 / (0.7 + 2.3 * down))
        axes = np.atleast_2d(made.subplots(down, across, subplot_kw={"projection": "polar"}, gridspec_kw={"wspace": 0.55, "hspace": 0.4}))
        for axis, e in zip(axes.flat, rows):
            _, colour, _ = style(e.kind)
            axis.set_theta_offset(np.pi / 2)
            axis.set_theta_direction(-1)
            axis.set_ylim(0, 1)
            axis.set_yticks([0.5, 1.0], [])
            axis.set_xticks(angles, [trait(s) for s in names], fontsize=5.5, color=MUTED)
            axis.tick_params(axis="x", pad=-3)
            axis.grid(color=FAINT, linewidth=0.6)
            axis.spines["polar"].set_color(FAINT)
            if all(s in base for s in names):
                marked = closed(np.array([min(max(base[s], 0), 1) for s in names]))
                axis.fill(closed(angles), marked, color=GREYS["scout_rule"], alpha=0.55, linewidth=0)
            mine = closed(np.array([min(max(e.scores[s][0], 0), 1) if s in e.scores else 0.0 for s in names]))
            axis.plot(closed(angles), mine, color=colour, linewidth=1.4)
            axis.fill(closed(angles), mine, color=colour, alpha=0.18, linewidth=0)
            axis.set_title(f"{e.short}  {e.headline[0]:.2f}", fontsize=7.5, color=INK, pad=12)
        for axis in list(axes.flat)[len(rows) :]:
            axis.axis("off")
        made.suptitle(f"{title}. Grey is the Complacent mark, and the number is the headline", fontsize=9, x=0.02, ha="left")
        return save(made, out)
