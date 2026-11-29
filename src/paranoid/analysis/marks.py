"""The fixed baselines' pooled marks as a file, and a run table read back from a folder's CSVs.

See docs/specs/analysis/tables.md#the-marks-csv. The run CSV holds no baseline's output, so a folder with no log
still needs the marks to draw them. One row per section and scenario, the four marks pooled over the seeds scored.
"""

import csv
import io
from pathlib import Path

import pandas as pd

from .keys import SETTING_FIELDS, UNCOMPARED, compared, is_provider, keys_in, rows_of
from .pool import by_scenario, pooled, scored
from .run_csv import CSV_COLUMNS, text
from .runs import DTYPES, RUN_COLUMNS
from .scores import MARKS

SECTION = tuple(name for name in SETTING_FIELDS if name != UNCOMPARED)  # what one section of the page shares
MARKS_COLUMNS: tuple[str, ...] = (*SECTION, "scenario", "seeds", *MARKS)
READ = {"keep_default_na": False, "na_values": [""]}  # so `n/a` and `none` stay the words they are


def marks_of(rows: pd.DataFrame) -> pd.DataFrame:
    """One section's marks: a row per scenario, each seed counted once, from a row that scored it."""
    groups = by_scenario(scored(rows).drop_duplicates(["scenario", "seed_index"]))
    body = [{"scenario": s, "seeds": len(g)} | {mark: pooled(g, mark) for mark in MARKS} for s, g in groups.items()]
    return pd.DataFrame(body, columns=["scenario", "seeds", *MARKS])


def marks_csv_text(averaged: pd.DataFrame) -> str:
    """The file's text, one row per section and scenario, sections in the order their rows first appear."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(MARKS_COLUMNS)
    keys = keys_in(scored(averaged))
    for setting in dict.fromkeys(compared(k.setting) for k in keys):
        mine = pd.concat([rows_of(averaged, k) for k in keys if compared(k.setting) == setting])
        for row in marks_of(mine).itertuples(index=False):
            cells = [getattr(setting, name) for name in SECTION] + list(row)
            writer.writerow([text(value.item() if hasattr(value, "item") else value) for value in cells])
    return out.getvalue()


def read_runs(folder: Path) -> pd.DataFrame:
    """The run table of a folder `write_results` wrote, from runs.csv and marks.csv, as mean_over_epochs gives it.

    A column the CSV does not hold is NA, bar four. `uniform` is 0, `discerning` the gap and `output` the gain, so
    every pooled score is the CSV's. Each mark is its section's pooled mark times the gap, so it pools to that mark.
    """
    table = pd.read_csv(folder / "runs.csv", dtype="str", **READ)
    missing = [column for column in CSV_COLUMNS if column not in table.columns]
    if missing:
        raise ValueError(f"{folder / 'runs.csv'} has no {', '.join(missing)} column")
    columns = [c for c in RUN_COLUMNS if c not in ("epoch", "started")]
    runs = typed(table.reindex(columns=columns))
    runs["kind"] = pd.array([m.split("/")[0] if is_provider(m) else "llm" for m in runs["model"]], dtype="str")
    runs["errored"] = pd.array([False] * len(runs), dtype="boolean")
    runs["uniform"], runs["discerning"], runs["output"] = 0.0, runs["gap"], runs["gain"]
    marks = folder / "marks.csv"
    if not marks.exists():
        return runs
    levels = typed(pd.read_csv(marks, dtype="str", **READ)[[*SECTION, "scenario", *MARKS]])
    joined = runs.drop(columns=list(MARKS)).merge(levels, on=[*SECTION, "scenario"], how="left", sort=False)
    for mark in MARKS:  # the merge keeps the runs' order, so the two tables line up row for row
        runs[mark] = joined[mark].to_numpy(dtype=float) * runs["gap"].to_numpy(dtype=float)
    return runs


def typed(table: pd.DataFrame) -> pd.DataFrame:
    """Every column at the run table's dtype, read from text. A bool is 1 or 0 in both files."""
    data = {}
    for column in table.columns:
        kind, values = DTYPES[column], table[column]
        if kind == "boolean":
            values = values.map({"1": True, "0": False})
        data[column] = pd.array(values.astype("float64") if kind in ("Int64", "float64") else values, dtype=kind)
    return pd.DataFrame(data)
