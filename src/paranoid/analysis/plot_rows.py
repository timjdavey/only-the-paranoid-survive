"""What the comparison and trait plots share: each row's numbers, its kind's colour and where a label goes.

See docs/specs/analysis/comparison-plots.md#every-comparison-plot.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

import pandas as pd
from matplotlib.axes import Axes

from paranoid.engine import SCENARIOS
from paranoid.harness import bootstrap

from .keys import ResultKey, label
from .marks import marks_of
from .pool import arrays, each_key, pooled
from .scores import mean_bar

Bar = tuple[float, float, float]  # a score, then the low and high ends of its bar
KINDS = {  # the word on the legend, the colour and the marker, so a kind is never told by colour alone
    "llm": ("LLM", "#D55E00", "o"),
    "jev": ("Decision model", "#0072B2", "s"),
    "timestral": ("Forecaster", "#009E73", "^"),
    "baseline": ("Baseline", "#595959", "D"),
}
HOLD = ("no_change", "one_shock")  # the two scenarios that ask the agent to hold, see docs/design/scoring.md#traits
MOVE = tuple(name for name in SCENARIOS if name not in HOLD)
PLAYERS = {"complacent": "Complacent", "hedge_rule": "Hedge rule", "scout_rule": "Scout rule"}  # marks drawn as players
INK, MUTED, FAINT = "#262626", "#737373", "#d9d9d9"
CHARACTER = 0.58  # a character's width as a share of the font size, for DejaVu Sans, so no label reads a font metric


@dataclass(frozen=True)
class Entry:
    """One result row as a comparison plot draws it."""

    key: ResultKey
    label: str
    short: str
    kind: str
    scores: Mapping[str, Bar]  # by scenario
    headline: Bar
    hold: Bar | None  # the plain mean of the hold scenarios, None unless it scored every one
    move: Bar | None

    @property
    def weakest(self) -> str:
        return min(self.scores, key=lambda s: self.scores[s][0])


def entries(runs: pd.DataFrame, labels: Mapping[ResultKey, str] | None = None) -> list[Entry]:
    """Every result row of the table, best headline first. A tie goes to the label."""
    found = []
    for key, groups in each_key(runs):
        scores = {s: (pooled(g), *bootstrap(*arrays(g))) for s, g in groups.items()}
        part = lambda names: mean_bar({s: groups[s] for s in names}) if all(s in groups for s in names) else None  # noqa: E731
        name = labels[key] if labels else label(key)
        kind = str(runs.loc[groups[next(iter(groups))].index[0], "kind"])
        found.append(Entry(key, name, name, kind, scores, mean_bar(groups), part(HOLD), part(MOVE)))
    shorts = [label(e.key).rsplit("/", 1)[-1] for e in found]  # no provider path and no knob
    clear = len(set(shorts)) == len(shorts)  # a short label only when no two rows would share one
    found = [replace(e, short=s) for e, s in zip(found, shorts)] if clear else found
    return sorted(found, key=lambda e: (-e.headline[0], e.label))


def marks(runs: pd.DataFrame) -> dict[str, dict[str, float]]:
    """Each mark's pooled score by scenario, each seed counted once, with its `headline`, `hold` and `move` means."""
    table = marks_of(runs).set_index("scenario")
    found = {}
    for mark in (*PLAYERS, "perfect"):
        by = {s: float(table.loc[s, mark]) for s in table.index if table.loc[s, mark] == table.loc[s, mark]}
        mean = lambda names: sum(by[s] for s in names) / len(names) if names and all(s in by for s in names) else None  # noqa: E731
        found[mark] = by | {"headline": mean(list(by)), "hold": mean(HOLD), "move": mean(MOVE)}
    return found


def style(kind: str) -> tuple[str, str, str]:
    return KINDS.get(kind, KINDS["llm"])


def kind_legend(axis: Axes, rows: Sequence[Entry], **kwargs) -> None:
    """One legend entry per kind among the rows, in `KINDS` order."""
    handles = []
    for kind, (word, colour, marker) in KINDS.items():
        if any(e.kind == kind for e in rows):
            handles.append(axis.scatter([], [], color=colour, marker=marker, s=22, label=word))
    axis.legend(handles=handles, frameon=False, fontsize=7, **kwargs)


def label_room(texts: Sequence[str], size: float = 7) -> float:
    """The inches the longest of these labels needs beside the axes, worked out from its character count."""
    return max(1.6, CHARACTER * size * max((len(text) for text in texts), default=0) / 72 + 0.35)


def place_labels(axis: Axes, points: Sequence[tuple[Bar, Bar]], texts: Sequence[str], size: float = 6.5) -> None:
    """Each text beside its point, at the first of eight places that least covers a point, a bar or an earlier text.

    A point is its x and its y, each with its bar. Sizes are worked out from the character count, never from a
    font metric, so the bytes are the same anywhere. A place that leaves the axes counts as covered.
    """
    scale = axis.figure.dpi_scale_trans.inverted()
    inches = lambda x, y: scale.transform(axis.transData.transform((x, y))) * 72  # noqa: E731, data to points
    frame = axis.get_position()
    wide, tall = axis.figure.get_figwidth() * 72, axis.figure.get_figheight() * 72
    inside = (frame.x0 * wide, frame.y0 * tall, frame.x1 * wide, frame.y1 * tall)
    at, taken = [], []
    for (x, x_lo, x_hi), (y, y_lo, y_hi) in points:
        px, py = inches(x, y)
        at.append((px, py))
        taken.append((px - 4, py - 4, px + 4, py + 4))
        taken.append((inches(x_lo, y)[0], py - 1, inches(x_hi, y)[0], py + 1))
        taken.append((px - 1, inches(x, y_lo)[1], px + 1, inches(x, y_hi)[1]))
    gap = 5.0
    for (x, y), point, text in zip(at, points, texts):
        long, high = CHARACTER * size * len(text), size * 1.1
        places = [(gap, -high / 2), (-gap - long, -high / 2), (-long / 2, gap), (-long / 2, -gap - high)]
        places += [(gap, gap), (gap, -gap - high), (-gap - long, gap), (-gap - long, -gap - high)]
        boxes = [(x + dx, y + dy, x + dx + long, y + dy + high) for dx, dy in places]
        cover = [sum(overlap(box, other) for other in taken) + 4 * (long * high - overlap(box, inside)) for box in boxes]
        best = min(range(len(boxes)), key=lambda i: (round(cover[i], 6), i))
        taken.append(boxes[best])
        axis.annotate(text, (point[0][0], point[1][0]), xytext=places[best], textcoords="offset points", fontsize=size,
                      color=INK, va="bottom")  # fmt: skip


def overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    """The area two boxes share, each (left, bottom, right, top)."""
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
