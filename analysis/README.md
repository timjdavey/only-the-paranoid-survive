# Analysis

What `paranoid analyse` writes from the logs, one folder per kind of run. Each folder opens on a `README.md` page that sums up its runs, and the runs themselves sit beside it. Both are written by `paranoid analyse` and never edited by hand. This page, the key and each folder's `results.md` are the only ones written by hand.

- **Reading a graph or a table?** The [key](key.md) says who each line, mark and row is.

| Folder | What's in it |
|---|---|
| [pilot](pilot/README.md) | The pilot's tables and plots, with each table's CSV and each plot in `runs/`. The decisions taken from them are in [decisions](../docs/pilot/decisions.md) |
| [poc](poc/README.md) | The proof of concept on `amber`, 14 rows on 2026-11-13, with one row per run in `runs.csv` and every plot in `plots/`. Start at [results](poc/results.md), which shows the clearest plots and says what each means. The run's settings and what went wrong are in [model findings](../docs/pilot/model-findings.md#the-proof-of-concept-on-amber) |
| `full/` | Empty until the headline run |

- **`runs.csv` is the result.** One row per run, with the model, skin, scenario, seed set, seed and score, see [the run CSV](../docs/specs/analysis/tables.md#the-run-csv). The page is built from the same runs.
- **`marks.csv` holds the baselines' marks**, four pooled scores per scenario, so the plots can be drawn again from the two CSVs with `uv run paranoid analyse plots <folder>`, see [reading a folder back](../docs/specs/analysis/tables.md#reading-a-folder-back).
- **The proof of concept's `marks.csv` is to two decimals.** Its logs were lost before the file existed, so it was copied from the page's Marks tables. A run analysed from its logs gets full precision.
- **Logs are not here.** A log holds the whole prompt, so a log that played a held-out skin or seed lives in the private repo, see [contamination](../docs/harness/contamination.md#public-and-held-out).
- **How to rebuild a folder** is in the [analysis command](../docs/specs/analysis/command.md).
