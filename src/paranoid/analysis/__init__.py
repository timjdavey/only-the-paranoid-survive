"""Logs into tables and plots. See docs/specs/analysis/README.md#exports."""

from .cli import analyse
from .cost import write_cost
from .comparison_plots import gap_plot, leaderboard_plot
from .gaps import GAP_COLUMNS, paired_gap, public_gap, scenario_gap
from .keys import ResultKey, Setting, result_key
from .kinds import switch_kinds
from .marks import read_runs
from .pilot import BAYESIAN_GAIN_PERCENTAGE_FLOOR, BAYESIAN_MOVE_SHARE_FLOOR, REACHABLE_GAIN_FLOOR, SECTIONS, write_pilot
from .plots import noise_plot, profile_plot, strip_plot, trend_plot
from .run_csv import CSV_COLUMNS, write_run_csv
from .runs import RUN_COLUMNS, load_runs, mean_over_epochs
from .scores import RECOGNITION_FLAG, RETRY_FLAG, headlines, load_recognition, scenario_scores
from .spread import sampling_share, spread
from .tables import write_plots, write_results
from .threshold import Threshold, noise_threshold, signal_points
from .trait_plots import hold_move_plot, star_plot, tension_plot, trait_grid

__all__ = [
    "load_runs",
    "mean_over_epochs",
    "RUN_COLUMNS",
    "Setting",
    "ResultKey",
    "result_key",
    "scenario_scores",
    "headlines",
    "load_recognition",
    "RETRY_FLAG",
    "RECOGNITION_FLAG",
    "paired_gap",
    "scenario_gap",
    "public_gap",
    "GAP_COLUMNS",
    "spread",
    "sampling_share",
    "switch_kinds",
    "noise_threshold",
    "Threshold",
    "signal_points",
    "write_run_csv",
    "write_cost",
    "CSV_COLUMNS",
    "strip_plot",
    "profile_plot",
    "trend_plot",
    "noise_plot",
    "write_results",
    "write_plots",
    "read_runs",
    "leaderboard_plot",
    "trait_grid",
    "hold_move_plot",
    "tension_plot",
    "star_plot",
    "gap_plot",
    "write_pilot",
    "SECTIONS",
    "REACHABLE_GAIN_FLOOR",
    "BAYESIAN_GAIN_PERCENTAGE_FLOOR",
    "BAYESIAN_MOVE_SHARE_FLOOR",
    "analyse",
]
