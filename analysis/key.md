# Key

| Group | Reads the skin | Picks its own bets | Notes and compute tools | Named on a graph |
|---|---|---|---|---|
| [Rule baselines](#rule-baselines) | No | No. It follows a fixed rule we wrote | No | The lines at 0 and 1, and the grey dashed marks |
| [Bayesian baseline](#bayesian-baseline) | No | No. It follows a belief we wrote the maths for | No | `baseline/bayesian` |
| [Forecasters](#forecasters) | No | No. It forecasts, and a policy of ours bets | No | `timestral/<policy>` |
| [Decision models](#decision-models) | Yes | Yes, as a probability for each channel | No | `jev/<model>` |
| [LLMs](#llms) | Yes | Yes | Yes | `<provider>/<model> (<reasoning>)` |

- **The skin** is the story the game is dressed in, see the [glossary](../docs/glossary.md#the-study). A player that does not read it sees numbers only.
- **Notes and compute** are the two tools an LLM gets beside its bets, see [tools](../docs/design/interface.md#tools).

## On a comparison plot

A comparison plot puts every row of one run on one picture, such as the [proof of concept's leaderboard](poc/results.md). Each kind of player has its own colour and its own shape.

| Player | Colour | Shape |
|---|---|---|
| LLM | Vermilion | Circle |
| Decision model | Blue | Square |
| Forecaster | Green | Triangle |
| A baseline played as a row | Dark grey | Diamond |
| The Complacent, hedge rule and Scout rule marks | Grey | A dashed line down a leaderboard, a diamond on a scatter, a row at the foot of a grid |

- **The lines at 0 and 1** are the Uniform and Discerning baselines, as on every plot.
- **What each plot draws** is in [comparison plots](../docs/specs/analysis/comparison-plots.md).

## Rule baselines

Each one plays a fixed rule we wrote, with no model and no learning. Two of them set the scale, and the rest are marks to read a model against.

- **The first three read the timeline**, which no model can. So they say what was on offer, not what a player could earn.
- **The hedge rule and Scout rule read only their own record**, as a model does.

| On a graph | In code | What it does | Where you see it | How to read it |
|---|---|---|---|---|
| Discerning baseline | `baseline/discerning` | Knows each channel's base level. Puts 100 on the best, and moves the round a switch lands | The line at 1 | The ceiling. A model at 1 moved with no lag |
| Perfect | `baseline/perfect` | Knows this round's weather too. Puts 100 on the round's best channel | The darkest grey dashed mark, at or just above 1 | The weather luck on offer. No player could reach it |
| Complacent | `baseline/complacent` | Places the Discerning baseline's round 1 bets, and never changes them | A grey dashed mark, and the grey line on the profile and noise plots | A model at or below it did not act on the change |
| Uniform baseline | `baseline/uniform` | Puts 10 on every channel, every round | The line at 0 | The floor. What knowing nothing earns |
| Hedge rule | `baseline/hedge_rule` | Puts a point on the hedge and the rest on the leader. Explores when the leader falls and the hedge does not rise | A light grey dashed mark | The simplest player that tells a shock from a switch |
| Scout rule | `baseline/scout_rule` | Puts a point on every other channel, every round. Moves to one that beats its pick three rounds running | The lightest grey dashed mark | What constant exploring earns. It finds a rise, and pays for looking where nothing changes |

The leader is the channel that pays best at the start, and the hedge is the one channel that rises when the rest fall, see the [glossary](../docs/glossary.md#the-world).

## Bayesian baseline

It keeps an exact belief about each channel's base level, worked out in the engine's own maths from its own record alone. It is told how the world works, such as how rough the weather is, and never what will happen.

- **It is the best a player reading its own record could do.** So its gap to 1 is the lag nobody can avoid.
- **It is the best of a small family**, one per guess at how often the world changes, fixed before any model ran. See the [Bayesian frontier](../docs/design/baselines.md#the-bayesian-frontier).

| On a graph | In code | What it does | Where you see it | How to read it |
|---|---|---|---|---|
| Bayesian baseline | `baseline/bayesian` | Updates its belief each round, then splits its bets by each channel's chance of being the best | The [Bayesian frontier](pilot/README.md#bayesian-frontier) plot in the pilot. Not yet a mark on a bar | The most a player could earn from its own record. A model near it has little left to gain |

## Forecasters

Timestral is a forecasting model. It guesses each channel's level next round and cannot decide anything, so a policy we wrote turns its guess into bets. Each policy is its own row.

- **It never reads the skin**, only the numbers in its own record. So it shows how far forecasting gets with no story, and what reading the story adds.
- **Where you see them:** a row in every table, and a named line across the trend plots.

| On a graph | In code | What it does | How to read it |
|---|---|---|---|
| Timestral top pick | `timestral/top-pick` | Puts 100 on the channel it forecasts highest | Forecasting with no exploring |
| Timestral odds | `timestral/odds` | Splits the 100 by each channel's chance of being the best | Whether its own doubt makes it explore the right amount |
| Timestral top pick with explore bets | `timestral/explore-1`, `explore-2`, `explore-5` | Top pick, plus 1, 2 or 5 points on each other channel | Whether an explore bet we size by hand beats its own doubt |
| Timestral odds, alone | `timestral/odds-alone` | Timestral odds, with each channel forecast on its own | What forecasting the ten together adds |
| Timestral odds, bet aware | `timestral/odds-bet-aware` | Timestral odds, alone, also told its past bets | Whether it learns that a small bet gives a rough reading |

## Decision models

Jev, and the open-weights models that Decision Models serves. Each gets the same prompt and record an LLM does, skin included, then one question: which channel should the budget go on. It answers with a probability for each channel, which we read as its bets.

- **It writes no text.** So it has no notes, no compute tool and no plan to carry from one round to the next.
- **Rows are named** `jev/jev-latest` for Jev and `jev/decisionmodels/<model>` for the rest. They are not listed here, see [providers](../docs/harness/providers.md#jev).

## LLMs

The full agent, and the most capable player. It reads the rules, the skin and its record, then places its bets with a tool.

- **It alone has notes and compute.** A notes file carries a plan from one round to the next, and a compute tool runs Python on its record. See [tools](../docs/design/interface.md#tools).
- **Rows are named** by the provider's model id, then the reasoning setting in brackets, such as `anthropic/claude-haiku-5-5 (off)`. Each setting is its own row. They are not listed here, see [models](../docs/harness/models.md).
