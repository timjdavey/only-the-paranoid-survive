"""Which plots a results folder holds, and what each is called. See docs/specs/analysis/tables.md#headings-and-file-names.

One list for the page that links the plots and for the command that draws them again from the CSVs.
"""

from collections.abc import Callable
from datetime import date
from functools import partial
from pathlib import Path

import pandas as pd

from paranoid.harness import ModelRow

from .comparison_plots import gap_plot, leaderboard_plot
from .keys import ResultKey, rows_of
from .layout import Layout
from .names import slug
from .plots import noise_plot, profile_plot, strip_plot, trend_plot
from .threshold import Threshold
from .trait_plots import hold_move_plot, star_plot, tension_plot, trait_grid

PAGE, RUNS, MARKS_FILE, PLOTS = "README.md", "runs.csv", "marks.csv", "plots"  # what write_results writes under out
Plot = tuple[str, str, Callable[[Path], Path]]  # file name, the row or heading it is for, and how to draw it
GROUP_PLOTS: dict[str, Callable[..., Path]] = {  # one of each per group, in the order the page links them
    "leaderboard": leaderboard_plot,
    "traits": trait_grid,
    "traits-against-complacent": partial(trait_grid, against=True),
    "hold-and-move": hold_move_plot,
    "tensions": tension_plot,
    "stars": star_plot,
    "gaps": gap_plot,
}


def section_plots(title, keys, averaged, scores, heads, models, eci_read_on, label_of) -> list[Plot]:
    """One section's plots: a strip per row, the profile, and each trend plot that has a point."""
    base = slug(title)
    jobs: list[Plot] = []
    for key in keys:
        jobs.append((f"{base}-strip-{slug(label_of(key))}.svg", label_of(key), lambda path, k=key: strip_plot(averaged, k, path)))
    mine = pd.concat([rows_of(scores, k) for k in keys])
    jobs.append((f"{base}-profile.svg", title, lambda path: profile_plot(mine, path)))
    if models is not None:
        heads_here = pd.concat([rows_of(heads, k) for k in keys])
        for x in ("released", "eci"):
            if any(getattr(row, x) is not None for row in models if row.id in {k.model for k in keys}):
                draw = lambda path, x=x: trend_plot(heads_here, models, x, path, eci_read_on=eci_read_on)  # noqa: E731
                jobs.append((f"{base}-trend-{x}.svg", title, draw))
    return jobs


def group_plots(title: str, keys: list[ResultKey], averaged: pd.DataFrame, label_of: Callable[[ResultKey], str]) -> list[Plot]:
    """One group's plots: each of `GROUP_PLOTS`, with every row of the group on it."""
    mine = pd.concat([rows_of(averaged, k) for k in keys])
    labels = {key: label_of(key) for key in keys}
    return [
        (f"{slug(title)}-{name}.svg", f"{title}, across settings", lambda path, d=draw: d(mine, path, title=title, labels=labels))
        for name, draw in GROUP_PLOTS.items()
    ]


def plot_jobs(
    averaged: pd.DataFrame,
    scores: pd.DataFrame,
    heads: pd.DataFrame,
    layout: Layout,
    models: list[ModelRow] | None,
    eci_read_on: date | None,
) -> dict[tuple[str, str], list[Plot]]:
    """Every section's plots, then every group's, each under ("section" or "group", its heading)."""
    found: dict[tuple[str, str], list[Plot]] = {}
    for setting in layout.settings:
        title, keys = layout.heading_of(setting), layout.section(setting)
        found["section", title] = section_plots(title, keys, averaged, scores, heads, models, eci_read_on, layout.label_of)
    for title, keys in layout.groups().items():
        found["group", title] = group_plots(title, keys, averaged, layout.group_label)
    return found


def noise_jobs(averaged: pd.DataFrame, curves: list[tuple[str, list[Threshold]]]) -> list[Plot]:
    return [(file, file, lambda path, t=thresholds: noise_plot(averaged, t, path)) for file, thresholds in curves]


def links(jobs: list[Plot], lead: str = "Plots") -> list[str]:
    """The line that links a list of plots, and the blank line after it."""
    return [f"{lead}: " + ", ".join(f"[{file}]({PLOTS}/{file})" for file, _, _ in jobs), ""]


def check_names(out: Path, jobs: list[Plot]) -> list[Path]:
    """Each plot's path, after checking no two share one."""
    seen: dict[str, str] = {}
    for file, row, _ in jobs:
        if file in seen:
            raise ValueError(f"two plots would share the name {file}: {seen[file]} and {row}")
        seen[file] = row
    return [out / PLOTS / file for file, _, _ in jobs]
