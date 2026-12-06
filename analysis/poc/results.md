# Proof of concept: what the plots show

The clearest plots of the proof of concept on `amber`, with what each one says. This page is written by hand. Every table and every other plot is on the [results page](README.md), which `paranoid analyse` writes.

- **Two fixed rules beat every row.** The hedge rule's headline is 0.88 and the Scout rule's is 0.85. The best row, a forecaster with one explore point, scores 0.84. Both rules are told which channel leads and which is the hedge, and no model is.
- **Sonnet is ninth of 14, at 0.75.** Six rows beat it by a gap that is real. All six are forecasters or decision models, and none of them has notes or compute.
- **The rows differ in how they move, not in how they hold.** Sonnet holds as well as the leader, 0.88 against 0.87. It moves worse, 0.71 against 0.83.
- **Doubt is the weakest trait of six rows**, both Claude rows among them.
- **Four rows score below the Complacent baseline**, which never changes its bets: Jev, Haiku, `s1-fast-2` and `explore-5`.

## Before you read them

- **This is a proof of concept, not the headline.** 14 rows, one held-out skin, 16 public seeds a scenario, played on 2026-11-13. The settings and what went wrong are in [model findings](../../docs/pilot/model-findings.md#the-proof-of-concept-on-amber).
- **A score runs from the Uniform baseline at 0 to the Discerning baseline at 1.** The headline is the plain mean of eight scenario scores, each named for a trait, see [scoring](../../docs/design/scoring.md#traits).
- **Who each player is** is in the [key](../key.md#on-a-comparison-plot). Colour and shape say its kind: an LLM, a decision model or a forecaster.
- **Sonnet played at `tool_choice auto` and every other row at `any`**, as it refuses a forced tool call. The plots put it beside the rest and say so in its label.
- **Haiku's score is pulled down by sums.** 15 of its 128 runs gave up on bets that missed 100, and each scores as the Uniform baseline, see [Haiku gives up](../../docs/pilot/model-findings.md#haiku-gives-up-on-one-run-in-eight).
- **A bar is a 95% interval over seeds.** With 16 seeds it is wide on the switch scenarios.

## The leaderboard

![The headline of every row, best first, with its bar and the span of its eight scenario scores](plots/amber-public-leaderboard.svg)

**How to read it.** The big marker is the headline, with its bar. The small dots on the faint line are the eight scenario scores, and the lowest is named for its trait. The dashed lines are the headlines of three fixed baselines.

- **Saw.** `explore-1` leads at 0.84. Sonnet is ninth at 0.75 and Haiku twelfth at 0.53. The Complacent baseline's headline is 0.71, so Sonnet is 0.04 above doing nothing, and four rows are below it.
- **The best rows are the narrow ones.** `explore-1`'s eight scores span 0.83 to 0.87. `top-pick`, second, spans 0.63 to 0.97. A wide line is a row that bought its hold scores with its move scores.
- **The weakest trait is Doubt for six rows**, Recall for four, Conviction for three and Curiosity for one.
- **Means.** No row reads a change as well as the simplest rule that looks for one. Both rules are told which channel leads in round 1 and which is the hedge, see [baselines](../../docs/design/baselines.md#fixed-baselines), so they are a mark for what reading the record can earn, not a floor.

## The trait grid

![Each row's eight scenario scores as a grid of cells, with the headline at the right](plots/amber-public-traits.svg)

**How to read it.** One row a player and one column a trait. Darker is higher. The first two columns ask the agent to hold and the next six ask it to move. The three baselines are at the foot.

- **Saw.** Both hold columns are at 0.78 or more for 11 rows of 14. The light cells are in Doubt and Conviction: 0.59 and 0.65 for Sonnet, 0.31 and 0.32 for Haiku, 0.63 and 0.66 for `top-pick`. Those are the two scenarios the Complacent baseline scores lowest on, at 0.39 each.
- **`explore-1` is flat**, 0.83 to 0.87 in every column. It gives up about 0.10 on each hold column against `top-pick`, which is the same forecaster with no explore bet, and gains 0.20 on Doubt and 0.17 on both Curiosity and Conviction.
- **`explore-5` and `s1-fast-2` are flat near 0.5.** `explore-5` puts 45 of its 100 points on explore bets by design, so it sits half way to the Uniform baseline everywhere. `s1-fast-2` scores as if it did the same.
- **Means.** One point on every other channel turns a good forecaster into the best row. A small, steady explore bet costs little where nothing changes and pays wherever something does. The same grid as a gap to the Complacent baseline is [here](plots/amber-public-traits-against-complacent.svg).

## Hold and move

![Each row's mean score on the two hold scenarios against its mean on the six move scenarios](plots/amber-public-hold-and-move.svg)

**How to read it.** Across is the mean of the two hold scenario scores, and up is the mean of the six move scenario scores. Right is better at holding, and up is better at moving. A row below the diagonal holds better than it moves. The grey diamonds are the three baselines.

| Row | Hold | Move |
|---|---|---|
| Hedge rule | 0.97 | 0.85 |
| Scout rule | 0.90 | 0.83 |
| `explore-1` | 0.87 | 0.83 |
| `top-pick` | 0.97 | 0.75 |
| `s1-pro-3` | 0.86 | 0.76 |
| Sonnet 5.5, `low` | 0.88 | 0.71 |
| Complacent | 1.00 | 0.61 |
| Haiku 5.5, `off` | 0.76 | 0.45 |

- **Saw.** Every row is below the diagonal, so every row holds better than it moves. The 11 best rows hold between 0.78 and 0.97, and move between 0.62 and 0.83.
- **Sonnet sits between the Complacent baseline and the rules.** It gives up 0.12 of hold against doing nothing and gains 0.10 of move. The hedge rule gives up 0.03 and gains 0.24.
- **Haiku is below the Complacent baseline on both.** Three rows move worse than a player that never moves: Haiku, `s1-fast-2` and `explore-5`.
- **Means.** This is the study's question in one picture. Most rows hold well, and what separates them is how soon each acts on a change.

## Is the gap to Sonnet real

![Each row's headline minus Sonnet's, paired by seed, with its bar](plots/amber-public-gaps.svg)

**How to read it.** Each row's headline minus Sonnet's, on the same seeds, so the luck of the world cancels, see [error bars](../../docs/design/scoring.md#error-bars). A bar that crosses the line at 0 cannot tell the two rows apart, and its number ends in a `?`.

- **Saw.** Six rows are above Sonnet with a bar clear of 0: `explore-1` by 0.09, `top-pick` by 0.05, then `odds`, `s1-pro-3` and `odds-alone` by 0.04 and `odds-bet-aware` by 0.03. Four are below: Jev by 0.08, Haiku by 0.22, `s1-fast-2` by 0.25 and `explore-5` by 0.27.
- **Three rows are not told apart from Sonnet**: `reax-1-20261021` at +0.02, `explore-2` at +0.01 and `s1-pro-5` at −0.02.
- **Means.** One decision model beats Sonnet for sure, not two. The [finding](../../docs/pilot/model-findings.md#sonnet-scores-below-the-best-forecasters-and-decision-models) read the headlines alone and counted `reax-1-20261021` too.
- **Open.** Sonnet is the one row at `tool_choice auto`. On the example skin `auto` cost Haiku a little, see [tool choice](../../docs/pilot/provider-findings.md#tool-choice-auto-costs-haiku-a-little-and-any-does-not-force-a-split), and Sonnet has no `any` to compare. So some of each gap may be the knob.

## One row, seed by seed

![Haiku's run score on each seed, one panel a scenario, with the pooled score and the baselines' marks](plots/amber-public-strip-anthropic-claude-haiku-5-5-off.svg)

**How to read it.** One panel a scenario and one dot a seed. The orange marker is the pooled score with its bar. The dashed lines are the baselines' marks. Every row has a strip like this, linked from the [results page](README.md).

- **Saw.** The dots on the line at 0 are the runs that gave up. Without them Haiku's dots on Composure and Patience sit between 0.5 and 1.
- **Means.** A headline hides this. Haiku's 0.53 is a mix of runs it played and runs it lost to a sum, so read its row as a floor.

## Every other plot

All of them are in the `plots/` folder beside this page, and the [results page](README.md) links each one.

| Plot | What it draws | Why it is not above |
|---|---|---|
| [Gap to the Complacent baseline](plots/amber-public-traits-against-complacent.svg) | The trait grid, with each cell as the score minus the Complacent mark | A second grid says little the first does not. Use it to see where acting paid |
| [Stars](plots/amber-public-stars.svg) | One small star per row over the Complacent baseline's star | Good for one row's shape. Hard to compare 14, and a star has no bars |
| [Tensions](plots/amber-public-tensions.svg) | Composure against Curiosity, Conviction against Recall, Patience against Doubt | The rows bunch, so the labels crowd. Hold and move says the same more plainly |
| [Profile](plots/amber-public-profile.svg) | The eight scores of every row as lines | 13 lines on eight colours cannot be told apart. The trait grid replaces it |
| Strips | Each row's run scores by seed | One a row. Haiku's is above |

## What these plots cannot show

- **What a row did round by round.** How much of the budget sat on the best channel after a switch needs the bets, which were only in the logs. The proof of concept's logs are lost, see [`TODO.md`](../../TODO.md#pilot).
- **Whether the story sways a model.** That needs a second held-out skin, and only `amber` was played.
- **The flags.** A comparison plot does not mark a row whose runs gave up. The scores table on the [results page](README.md) does.
- **The marks are to two decimals**, as they were copied from that page once the logs were gone. No reading above turns on the third decimal.
