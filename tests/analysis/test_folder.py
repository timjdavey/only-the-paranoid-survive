"""AT20 to AT22: the marks CSV, a folder read back, and the groups. See docs/specs/analysis/tests.md#tables."""

import shutil

import numpy as np
import pandas as pd
import pytest

from paranoid.analysis import headlines, load_runs, mean_over_epochs, read_runs, scenario_scores, write_plots, write_results

MARKS = ["complacent", "hedge_rule", "scout_rule", "perfect"]
READ = {"keep_default_na": False, "na_values": [""]}


@pytest.fixture(scope="module")
def runs(logs):
    return load_runs([logs.folder])


def by_row(table: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    return table.sort_values(["model", "reasoning", *columns[:1]]).reset_index(drop=True)


def test_at20_the_marks_csv_and_a_folder_read_back(runs, tmp_path):
    out = tmp_path / "out"
    paths = write_results(runs, out, "t")
    assert [path.name for path in paths] == ["README.md", "runs.csv", "marks.csv"]
    marks = pd.read_csv(out / "marks.csv", **READ)
    scores = scenario_scores(mean_over_epochs(runs))
    assert len(marks) == scores["scenario"].nunique() and (marks["seeds"] == 5).all()
    assert "harness_version" not in marks.columns and {"skin", "seed_set", "tools", "tool_choice"} <= set(marks.columns)
    first = scores.drop_duplicates("scenario").set_index("scenario")
    for row in marks.itertuples():
        assert [getattr(row, mark) for mark in MARKS] == pytest.approx(list(first.loc[row.scenario, MARKS]), abs=1e-12)
    back = read_runs(out)
    assert set(back["kind"]) == {"baseline", "llm"} and not back["errored"].any() and (back["uniform"] == 0).all()
    again = scenario_scores(back)
    numbers = ["score", "lo", "hi", *MARKS, "retry_share"]
    left, right = by_row(scores, ["scenario"]), by_row(again, ["scenario"])
    assert list(left["flags"]) == list(right["flags"])
    np.testing.assert_allclose(left[numbers].to_numpy(float), right[numbers].to_numpy(float), atol=1e-9)
    left, right = by_row(headlines(mean_over_epochs(runs)), ["headline"]), by_row(headlines(back), ["headline"])
    np.testing.assert_allclose(left[["headline", "lo", "hi"]].to_numpy(float), right[["headline", "lo", "hi"]].to_numpy(float))
    (out / "marks.csv").unlink()
    assert scenario_scores(read_runs(out))[MARKS].isna().all().all()
    (out / "runs.csv").write_text("model,reasoning\n")
    with pytest.raises(ValueError, match="has no skin"):
        read_runs(out)


def test_at21_write_plots_draws_what_write_results_drew(runs, tmp_path):
    out, copy = tmp_path / "out", tmp_path / "copy"
    paths = write_results(runs, out, "t", plots=True)
    plots = [path for path in paths if path.suffix == ".svg"]
    copy.mkdir()
    for name in ("README.md", "runs.csv", "marks.csv"):
        shutil.copy(out / name, copy / name)
    would = write_plots(copy, dry_run=True)
    assert not (copy / "plots").exists()
    drawn = write_plots(copy)
    assert drawn == would and [path.name for path in drawn] == [path.name for path in plots]
    for mine, theirs in zip(drawn, plots):
        assert mine.read_bytes() == theirs.read_bytes(), mine.name
    assert sorted(path.name for path in copy.iterdir()) == ["README.md", "marks.csv", "plots", "runs.csv"]
    assert (copy / "README.md").read_bytes() == (out / "README.md").read_bytes()


def test_at22_a_group_spans_the_settings_that_differ_in_how_a_row_is_played(logs, tmp_path, helpers):
    auto = helpers.edit(logs.mockllm, tmp_path / "logs" / "auto.eval", lambda log: helpers.set_metadata(log, tool_choice="auto"))
    both = load_runs([logs.mockllm, logs.complacent, auto])
    paths = write_results(both, tmp_path / "out", "t", plots=True)
    names = [path.name for path in paths]
    group = [name for name in names if name.startswith("example-public-rounds-20-") and "tools-none" not in name]
    kinds = ["leaderboard", "traits", "traits-against-complacent", "hold-and-move", "tensions", "stars", "gaps"]
    assert group == [f"example-public-rounds-20-{kind}.svg" for kind in kinds]
    page = (tmp_path / "out" / "README.md").read_text()
    assert page.count("Plots of every row, example, public, rounds 20: ") == 1 and page.index("Plots of every row") < page.index("## ")
    assert page.count("\n## example, public, rounds 20, tools none") == 2  # two sections, one group
    board = (tmp_path / "out" / "plots" / "example-public-rounds-20-leaderboard.svg").read_text()
    for label in ("mockllm/model (off), tools none", "mockllm/model (off), tools none, tool_choice auto", "baseline/complacent, tools none"):
        assert f"<!-- {label} -->" in board, label
    alone = write_results(load_runs([logs.mockllm]), tmp_path / "alone", "t", plots=True)
    assert not any("leaderboard" in path.name for path in alone)
    assert "Plots of every row" not in (tmp_path / "alone" / "README.md").read_text()
