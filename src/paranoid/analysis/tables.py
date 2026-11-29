"""write_results: the results page, its CSV and its plots. See docs/specs/analysis/tables.md#the-results-page.

The page is built in memory from the logs alone, every file name is checked before anything is written, and the
page is never read first, so the same logs give the same bytes.
"""

from datetime import date
from pathlib import Path

import pandas as pd

from paranoid.engine import SCENARIOS
from paranoid.harness import ModelRow, load_models

from .gap_tables import Page, noise_tables, public_gaps, sensitivity, skin_sensitivity
from .keys import rows_of
from .layout import Layout, layout_of
from .marks import marks_csv_text, marks_of, read_runs
from .names import bar, design_name, markdown_table, number
from .plot_files import MARKS_FILE, PAGE, PLOTS, RUNS, Plot, check_names, links, noise_jobs, plot_jobs
from .pool import scored, share
from .run_csv import run_csv_text
from .runs import mean_over_epochs
from .scores import RETRY_FLAG, headlines, scenario_scores
from .spread import sampling_share, spread

HEADER = [
    "Written by `paranoid analyse` from the logs, and never edited by hand.",
    "",
    "- One table per setting, and a skin is its name only.",
    "- Scores run from the Uniform baseline at 0 to the Discerning baseline at 1, and the headline is their plain mean.",
    "- `Tools` is how often each tool was used, as a share of rounds played.",
]
SCORE_COLUMNS = ["Model", *(design_name(s) for s in SCENARIOS), "Headline", "Weakest trait", "Tools"]
MARK_COLUMNS = {"complacent": "Complacent", "hedge_rule": "Hedge rule", "scout_rule": "Scout rule", "perfect": "Perfect"}


def write_results(
    runs: pd.DataFrame,
    out: Path,
    name: str,
    *,
    models: Path | None = None,
    recognition: pd.DataFrame | None = None,
    plots: bool = False,
    eci_read_on: date | None = None,
    dry_run: bool = False,
) -> list[Path]:
    """out/README.md, out/runs.csv, out/marks.csv and with plots out/plots/*.svg. Returns what it wrote, or would."""
    if not name or "/" in name or "\\" in name or ".." in name:
        raise ValueError(f"--name must be a bare file stem, got {name!r}")
    rows = models_for(models, plots, eci_read_on)
    averaged = mean_over_epochs(runs)
    text, jobs = page_text(runs, averaged, name, rows, recognition, plots, eci_read_on)
    files = check_names(out, jobs)
    paths = [out / PAGE, out / RUNS, out / MARKS_FILE, *files]
    if dry_run:
        return paths
    out.mkdir(parents=True, exist_ok=True)
    paths[0].write_text(text, encoding="utf-8")
    paths[1].write_text(run_csv_text(averaged), encoding="utf-8")
    paths[2].write_text(marks_csv_text(averaged), encoding="utf-8")
    return paths[:3] + drawn(files, jobs)


def write_plots(
    folder: Path, *, models: Path | None = None, eci_read_on: date | None = None, dry_run: bool = False
) -> list[Path]:
    """folder/plots/*.svg, drawn from folder/runs.csv and folder/marks.csv, so a folder with no log keeps its plots."""
    rows = models_for(models, True, eci_read_on)
    averaged = read_runs(folder)
    scores, heads = scenario_scores(averaged), headlines(averaged)
    layout = layout_of(averaged, heads, rows)
    jobs = [job for found in plot_jobs(averaged, scores, heads, layout, rows, eci_read_on).values() for job in found]
    jobs += noise_jobs(averaged, noise_tables(averaged, page_of(layout), None)[1])
    files = check_names(folder, jobs)
    return files if dry_run else drawn(files, jobs)


def models_for(models: Path | None, plots: bool, eci_read_on: date | None) -> list[ModelRow] | None:
    rows = load_models(models) if models is not None else None
    if plots and rows and any(row.eci is not None for row in rows) and eci_read_on is None:
        raise ValueError("the models file has eci values, so the ECI plot needs --eci-read-on for Epoch AI's credit")
    return rows


def drawn(files: list[Path], jobs: list[Plot]) -> list[Path]:
    return [draw(path) for path, (_, _, draw) in zip(files, jobs)]


def page_of(layout: Layout) -> Page:
    return Page(layout.keys, layout.heading_of, layout.label_of)


def page_text(runs, averaged, name, models, recognition, plots, eci_read_on) -> tuple[str, list[Plot]]:
    scores = scenario_scores(averaged, recognition=recognition)
    heads = headlines(averaged, recognition=recognition)
    layout = layout_of(averaged, heads, models)
    found = plot_jobs(averaged, scores, heads, layout, models, eci_read_on) if plots else {}
    lines = [f"# Results: {name}", "", *HEADER, "", stamp(runs, averaged), ""]
    for (where, title), jobs in found.items():
        lines += links(jobs, f"Plots of every row, {title}") if where == "group" else []
    for setting in layout.settings:
        title = layout.heading_of(setting)
        lines += setting_section(title, layout.section(setting), averaged, runs, scores, heads, layout.label_of)
        lines += links(found["section", title]) if plots else []
    page = page_of(layout)
    lines += sensitivity(averaged, page) + public_gaps(averaged, page) + skin_sensitivity(averaged, page)
    link = (lambda file: f"Plot: [{file}]({PLOTS}/{file})") if plots else None
    noise, curves = noise_tables(averaged, page, link)
    every = [job for jobs in found.values() for job in jobs] + noise_jobs(averaged, curves)
    return "\n".join(lines + noise).rstrip() + "\n", every


def stamp(runs: pd.DataFrame, averaged: pd.DataFrame) -> str:
    versions = ", ".join(sorted(set(runs["harness_version"].dropna())))
    when = runs["started"].max().date().isoformat() if len(runs) else "no date"
    count = len(runs.attrs.get("report", {}).get("read", [])) or runs["log"].nunique()
    text = f"Written by paranoid analyse from {count} logs at harness version {versions} on {when}, see {RUNS}."
    errored = int(averaged["errored"].sum())
    return text + (f" {errored} samples errored and are in no score." if errored else "")


def setting_section(title, keys, averaged, runs, scores, heads, label_of) -> list[str]:
    """The heading, the versions line, the scores table and its legend, then Marks and Spread."""
    mine = pd.concat([rows_of(averaged, k) for k in keys])
    first = keys[0].setting
    versions = sorted({k.setting.harness_version for k in keys})
    lines = [f"## {title}", ""]
    lines += [
        f"Prompt hash {first.prompt_hash}, generator version {first.generator_version}, release {first.release}, "
        f"harness version {', '.join(versions)}.",
        "",
    ]
    rows = [score_row(k, rows_of(scores, k), rows_of(heads, k).iloc[0], rows_of(averaged, k), label_of) for k in keys]
    lines += markdown_table(SCORE_COLUMNS, rows) + [""]
    legend = legend_of(pd.concat([rows_of(scores, k) for k in keys]))
    lines += ([legend, ""] if legend else []) + ["### Marks", ""] + marks_table(mine) + [""]
    lines += ["### Spread", ""] + spread_table(keys, mine, runs, label_of) + [""]
    return lines


def score_row(key, scores, head, rows, label_of) -> list[str]:
    by = scores.set_index("scenario")
    cells = [
        (bar(r["score"], r["lo"], r["hi"]) + (f" {r['flags']}" if r["flags"] else "")) if s in by.index else ""
        for s in SCENARIOS
        for r in [by.loc[s] if s in by.index else None]
    ]
    headline = bar(head["headline"], head["lo"], head["hi"])
    headline += f" of {head['scenarios']}" if head["scenarios"] < len(SCENARIOS) else ""
    headline += f" {head['flags']}" if head["flags"] else ""
    weak = by.loc[head["weakest_scenario"]]
    weakest = f"{head['weakest_trait'].capitalize()} {bar(weak['score'], weak['lo'], weak['hi'])}"
    played = scored(rows)
    provider = (played["kind"] != "llm").all()
    tools = (
        ""
        if provider or key.setting.tools == "none"
        else (f"notes {number(share(played, 'notes_rounds'))}, compute {number(share(played, 'compute_rounds'))}")
    )
    return [label_of(key), *cells, headline, weakest, tools]


def legend_of(scores: pd.DataFrame) -> str:
    used = "".join(scores["flags"])
    parts = []
    if "†" in used:
        failed = int(scores["failed"].sum())
        parts.append(f"† {failed} {'run' if failed == 1 else 'runs'} gave up and scored as the Uniform baseline.")
    if "‡" in used:
        parts.append(f"‡ Retry share over {RETRY_FLAG}.")
    if "§" in used:
        parts.append("§ Recognised the prompt on over a quarter of probes.")
    if "¶" in used:
        parts.append("¶ Finished the canary, see recognition.")
    return " ".join(parts)


def marks_table(rows: pd.DataFrame) -> list[str]:
    """The fixed baselines' pooled scores per scenario, on the seeds the table scored. A mark is the world's."""
    body = [[design_name(row.scenario), *(number(getattr(row, mark)) for mark in MARK_COLUMNS)] for row in marks_of(rows).itertuples()]
    return markdown_table(["Scenario", *MARK_COLUMNS.values()], body)


def spread_table(keys, rows, runs, label_of) -> list[str]:
    spreads = spread(rows)
    sampled = (runs["epochs"] > 1).any() if len(runs) else False
    shares = sampling_share(pd.concat([rows_of(runs, k) for k in keys])) if sampled else None
    body = []
    for key in keys:
        for row in rows_of(spreads, key).itertuples():
            cells = [label_of(key), design_name(row.scenario), number(row.sd), number(row.p10), str(row.n)]
            if shares is not None:
                mine = rows_of(shares, key).set_index("scenario")
                cells.append(number(mine.loc[row.scenario, "share"]) if row.scenario in mine.index else "")
            body.append(cells)
    columns = ["Model", "Scenario", "SD", "10th percentile", "Seeds"] + (["Sampling share"] if shares is not None else [])
    return markdown_table(columns, body)
