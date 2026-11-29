"""AP4 to AP7: the comparison plots. See docs/specs/analysis/tests.md#plots."""

import xml.etree.ElementTree as ElementTree

import pytest
from inspect_ai.log import read_eval_log

from paranoid.analysis import (
    gap_plot,
    headlines,
    hold_move_plot,
    leaderboard_plot,
    load_runs,
    mean_over_epochs,
    result_key,
    star_plot,
    tension_plot,
    trait_grid,
)

DRAWN = {
    "leaderboard": leaderboard_plot,
    "traits": trait_grid,
    "against": lambda runs, out, **named: trait_grid(runs, out, against=True, **named),
    "hold": hold_move_plot,
    "tensions": tension_plot,
    "stars": star_plot,
    "gaps": gap_plot,
}


@pytest.fixture(scope="module")
def runs(logs):
    return mean_over_epochs(load_runs([logs.folder]))


def draw(runs, out, **named):
    return {name: plot(runs, out / f"{name}.svg", title="a title", **named) for name, plot in DRAWN.items()}


def test_ap4_every_comparison_plot_is_svg_and_stable(runs, tmp_path):
    first, second = draw(runs, tmp_path / "one"), draw(runs, tmp_path / "two")
    for name, path in first.items():
        ElementTree.parse(path)
        assert path.read_bytes() == second[name].read_bytes(), name
        assert "a title" in path.read_text(), name


def test_ap5_the_leaderboard_names_every_row_and_mark(runs, tmp_path):
    text = leaderboard_plot(runs, tmp_path / "leaderboard.svg", title="a title").read_text()
    for row in headlines(runs).itertuples():
        assert row.model in text and f"{row.headline:.2f}" in text
    for word in ("Uniform baseline", "Discerning baseline", "Complacent", "Hedge rule", "Scout rule", "LLM", "Baseline"):
        assert word in text, word
    assert "Decision model" not in text and "Forecaster" not in text  # the legend holds the kinds played, no other
    seeds = runs["seed"].dropna().astype(int)
    assert not any(f"seed {seed}" in text for seed in seeds)


def test_ap6_the_gap_plot_picks_the_llm_and_names_who_shares_no_seed(runs, tmp_path):
    text = gap_plot(runs, tmp_path / "gaps.svg", title="a title").read_text()
    assert "Headline minus mockllm/model (off)" in text and "No shared seed" not in text
    apart = runs.copy()
    apart.loc[apart["model"] == "baseline/uniform", "seed_index"] += 100
    text = gap_plot(apart, tmp_path / "apart.svg", title="a title").read_text()
    assert "No shared seed: baseline/uniform" in text
    baselines = runs[runs["model"] != "mockllm/model"]
    text = gap_plot(baselines, tmp_path / "baselines.svg", title="a title").read_text()
    assert "Headline minus baseline/discerning" in text


def test_ap7_labels_short_labels_and_missing_marks(runs, logs, tmp_path):
    text = hold_move_plot(runs, tmp_path / "hold.svg", title="a title").read_text()
    assert "<!-- model (off) -->" in text and "<!-- uniform -->" in text and "baseline/uniform" not in text
    paths = (logs.uniform, logs.discerning, logs.complacent, logs.mockllm)
    named = {result_key(read_eval_log(str(path))): f"row {i}" for i, path in enumerate(paths)}
    text = leaderboard_plot(runs, tmp_path / "named.svg", title="a title", labels=named).read_text()
    assert all(f"<!-- row {i} -->" in text for i in range(4)) and "mockllm/model" not in text
    bare = runs.copy()
    bare[["complacent", "hedge_rule", "scout_rule", "perfect"]] = float("nan")
    for name, path in draw(bare, tmp_path / "bare").items():
        ElementTree.parse(path)
        text = path.read_text()
        assert "Hedge rule" not in text and "Scout rule" not in text, name
