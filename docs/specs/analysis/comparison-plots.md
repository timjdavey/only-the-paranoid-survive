# Comparison plots

## Purpose

Seven plots that put every row of one [comparison group](tables.md#groups) on one picture: the leaderboard, the two trait grids, hold and move, the tensions, the stars and the gaps. Each is one function from the run table to an SVG file. The plots of one row or one setting are in [plots](plots.md). What the scores mean is in [traits](../../design/scoring.md#traits).

## Interface

```python
def leaderboard_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path
def trait_grid(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None,
               against: bool = False) -> Path
def hold_move_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path
def tension_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path
def star_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path
def gap_plot(runs: pd.DataFrame, out: Path, *, title: str, labels: Mapping[ResultKey, str] | None = None) -> Path
```

- **`runs`** is the run table after [`mean_over_epochs`](runs.md#mean-over-epochs), holding the rows to draw and no other.
- **`title`** is drawn top left. `write_results` passes the group's heading.
- **`labels`** names each result row. Without it a row is named by its model and reasoning setting.

## Behaviour

### Every comparison plot

- **Rows go best headline first.** A tie goes to the label, in string order.
- **A row's kind picks its colour and its marker**, so a kind is never told by colour alone. A kind not in the table is drawn as an LLM.

| `kind` | Legend | Colour | Marker |
|---|---|---|---|
| `llm` | LLM | `#D55E00` | Circle |
| `jev` | Decision model | `#0072B2` | Square |
| `timestral` | Forecaster | `#009E73` | Triangle |
| `baseline` | Baseline | `#595959` | Diamond |

- **Three marks are drawn as players**: the Complacent, hedge rule and Scout rule baselines, in grey. Each is pooled over the seeds the rows scored, each seed counted once, as the [Marks table](tables.md#the-scores-table) does. A mark's headline is the plain mean of its scenario marks. A mark has no bar, and the Perfect baseline is not drawn.
- **A hold scenario is No change or One shock, and a move scenario is one of the other six**, see [traits](../../design/scoring.md#traits). A row's hold score is the plain mean of its two hold scenario scores, and its move score the plain mean of the six. Each has a bar made as the [headline's](scores.md#headlines) is, with seeds resampled inside each scenario.
- **A short label** is the row's model and reasoning setting after the last `/`, such as `explore-1` or `claude-sonnet-5-5 (low)`. The hold and move, tension and star plots use it when no two rows would share one, else the whole label.
- **A label on a scatter goes in the first of eight places round its point** that least covers a point, a bar, an earlier label or the edge of the axes. Its size is worked out from its character count, never from a font metric, so the bytes stay equal.
- **The rules in [every plot](plots.md#every-plot) hold**, bar the fixed sizes. The leaderboard, grids, stars and gaps grow with the row count, at a fixed number of inches a row. The left margin of the leaderboard, grids and gaps fits the longest label, again by its character count.
- **A scale never hides a score.** A score below 0 widens the leaderboard's axis. A grid cell prints its number whatever its colour.

### Leaderboard

One line per row. It is the plot to read first.

- **The headline** is the row's marker with its bar, and its number at the right edge.
- **The eight scenario scores** are small dots on a faint line from the lowest to the highest. The lowest is named for its trait, so the weakest trait sits beside the headline as on the [scores table](tables.md#the-scores-table).
- **Lines down the plot** are the Uniform baseline at 0, the Discerning baseline at 1, and the headline of each of the three marks, named with its number above the axes.

### Trait grids

One row of cells per result row, one column per scenario in `SCENARIOS` order under its trait's name, then the headline. The hold scenarios come first, under a `hold` rule, and the rest under `move`.

- **Each cell prints its number.** The rows of the three marks sit at the foot, apart from the rest.
- **The plain grid** colours a cell by its score, one hue, darker for higher, from 0 to 1.
- **With `against`** a cell holds the score minus the Complacent mark of that scenario, signed. Blue is above the mark, orange below and grey at it, from −0.5 to 0.5. The Complacent row is left out, as it would be all zeros. So a blue cell is a row that acted and gained, and an orange cell in a hold column is what acting cost it.

### Hold and move

One point per row: its hold score across, its move score up, each with its bar.

- **Both axes share one scale**, from a little below the lowest value to a little above 1, with 1 drawn on each and the diagonal faint. A row below the diagonal holds better than it moves.
- **The three marks are grey diamonds.** The Complacent baseline sits at 1 across and low up.
- **A row that did not score all eight scenarios is left out.**

### Tensions

Three panels, each one trait against a trait it pulls against, drawn as hold and move is.

| Across | Up | Why the pair |
|---|---|---|
| Composure | Curiosity | Every explore bet costs in one and is the only way to score in the other |
| Conviction | Recall | Always going back scores in one, and never going back in the other |
| Patience | Doubt | Twin timelines on one seed. A move at onset is a false alarm on one and a hit on the other |

### Stars

One small star per row, five across, best first, each titled with its short label and headline.

- **Eight spokes from 0 at the centre to 1 at the rim**, each trait facing the one it pulls against: Composure, Patience, Conviction and Unlearning face Curiosity, Doubt, Recall and Vigilance. A score outside 0 to 1 is drawn at the nearer end.
- **The Complacent mark's star is grey behind each one**, so a row that reaches past the grey acted and gained.

### Gaps

One line per row but the reference row: its headline minus the reference row's, [paired by seed](scores.md#gaps), with its bar and its number.

- **The reference row** is the `llm` row with the best headline, else the row with the best headline. The axis label names it.
- **A `?` after the number** marks a bar that crosses 0, so the two rows are not told apart. The footer says so.
- **A row that shares no seed with the reference row**, or played another engine, is left out and named in the footer.

## Invariants

- Each function called twice on the same inputs writes byte-identical files.
- No comparison plot reads anything the run table does not hold, or opens a file but the one it writes.
- Every number drawn is a pooled score, a plain mean of pooled scores, or a gap between two.

## Not decided

- **Whether a flag belongs on a comparison plot.** A row whose runs gave up, such as Haiku's in the proof of concept, looks like any other here. The scores table still flags it.
- **Whether the results page should show any of these inline**, not only link them. A page written by hand picks and shows them for now.

## Checked

Run on 2026-11-29 with the dataviz skill's palette validator, on a light surface.

| Question | Answer |
|---|---|
| Do the three model kinds' colours hold for a colour blind reader | Yes. The worst pair is green against vermilion at ΔE 11.0 under deuteranopia, over the target of 8 |
| Are any two too close in normal vision | No. The worst pair is green against blue at ΔE 18.7, over the floor of 15 |
