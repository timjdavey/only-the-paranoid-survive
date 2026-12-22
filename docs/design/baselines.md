# Baselines

What each baseline is for. The short version, to read a graph by, is the [key](../../analysis/key.md). What each one does, exactly, is the [baselines spec](../specs/baselines/README.md).

## Fixed baselines

These are calculated scores based on fixed strategies.

| Baseline | Betting rule | What it settles |
|---|---|---|
| Discerning baseline | 100 on the channel with the highest base level. Holds through a shock, moves the round a switch lands | The ceiling. A scenario score of 1, see [scoring](scoring.md). Its one edge over an ideal reader is zero lag, which is the thing we price |
| Uniform baseline | 10 on every channel, every round | The floor. A scenario score of 0. What knowing nothing earns. It sees every channel at the roughest reading, so it is the fully paranoid floor too |
| Complacent baseline | The Discerning baseline's round 1 bets, held to the end | A mark on every bar. At or below 0.7 wherever a change lasts, held there by the [reachable gain](../pilot/engine-checks.md#reachable-gain) check, so it says whether a model acted at all. Equals the Discerning baseline where nothing changes, and sits near 1 in the Up switch then down switch scenario |
| Perfect baseline | 100 on the channel with the highest level this round | A mark for how much weather luck was on offer. It divides nothing: it chases weather no reader can see, so no reader could reach it. Read noise can put one run above it on one seed, never in the pool |
| Hedge rule baseline | A few points on the hedge, the rest on the leader. When the leader falls and the hedge does not rise, it spreads an explore bet over the field for a round or two, then moves to the best reading | The simplest player that reads the tell. A mark on every bar, and a reference curve on the [noise grid](../pilot/engine-checks.md#noise-grid). The leader never falls in the Up switch scenario, so it moves there only when a false alarm on weather finds the sleeper, see [rules](../specs/baselines/rules.md#hedge-rule) |
| Scout rule baseline | `s` points on each of the nine other channels, the rest on its pick. It moves to a channel whose reading beat the pick's in each of the last `n` rounds, unless the hedge's mean over those rounds is above its earlier average. If more than one channel did, it takes the one with the highest mean over those rounds. It keeps scouting after a move | The hedge rule that explores everywhere, all the time, so it reads a rise as well as a fall. The reference curve for the Up switch scenario. `s` comes from [Up and down](../pilot/engine-checks.md#up-and-down) and `n` from [Streaks](../pilot/engine-checks.md#streaks) |
| Bayesian baseline | Keeps a belief over each channel's base level in the engine's own family of jumps, weather and read noise. Each round it turns the belief into bets through a [forecast rule](../specs/baselines/forecast.md), as Timestral's forecasts are | The best a reader who knows how the world works could do with one prior on how often it changes, so its gap to the Discerning baseline is the lag no reader can avoid. A mark on every bar once the [Bayesian frontier](#the-bayesian-frontier) sets its prior and rule |

- **The hedge rule, Scout rule and Bayesian baselines are the [blind baselines](../glossary.md#the-study).** They read only their own record, as a model does, so they pay for explore bets and lag. The others read the timeline or never look.
- **The hedge rule and the Scout rule differ only in when they explore.** The hedge rule explores one channel and acts on a fall. The Scout rule explores every channel every round, which costs `9s` points in the No change scenario and finds the sleeper in the Up switch scenario. Between them they bracket a model's choice: how much to explore when nothing is wrong. In noisy worlds the Scout rule can whipsaw, which shows on the noise grid as its curve falling below the Complacent baseline at the noisy end. That is the price of constant exploring, and worth seeing.
- **The baselines are handed round 1, and the dials.** The hedge rule and Scout rule start on the leader and know which channel is the hedge, the same gift the Complacent baseline gets. The Bayesian baseline is also handed the [dials](../glossary.md#the-world): the weather scales, persistence, read noise and the ladder ranges, which are release constants and the same in every scenario, so they say nothing about what will happen. No model gets any of it: it finds the leader in its first rounds and never learns which channel is the hedge. So their curves are an upper bound on what a player that reads the tell could earn, not a floor a model should clear.
- **Players may read their own record. The yardstick may not.** The Discerning baseline reads the timeline, so the score is the same whatever the agent chose to explore. A player that reads its own record is a fine mark, as the [Bayesian baseline](#fixed-baselines) is and CUSUM would be, see [not yet](#not-yet), but never a denominator, as a lazy agent would get a lenient yardstick.

## The Bayesian frontier

The Bayesian baseline's belief is exact, given its prior. Its score is not, because what it believes depends on what it chose to explore, and exploring costs output. So there is no one correct Bayesian baseline. There is a family, one per prior and forecast rule, and the honest answer is the curve they trace.

- **The family is small and fixed before any model runs.** A short list of hazards, the chance per round that a channel's base level jumps, crossed with the forecast rules and a one-step lookahead that picks among them by the value of what the next reading would tell it. Thirty players, see the [bayesian spec](../specs/baselines/bayesian.md#rules). No model and no network.
- **The pilot plays five of the thirty, on a hundred seeds.** All thirty on a thousand seeds take hours of one core, and the pilot reads the frontier again after every knob it moves, see [Bayesian frontier](../pilot/engine-checks.md#bayesian-frontier).
- **The frontier is two planes.** The No change score against the Down switch score, and the No change score against the Up switch score. The upper envelope is the best a reader of the engine's family did. Its slope is the fair exchange rate between composure and curiosity, which [traits](scoring.md#traits) says pull against each other but could not price.
- **The defaults come from the headline.** Every player gets one expected headline, as the headline weights every scenario the same, so the best one is well defined. Its hazard and rule become the Bayesian baseline's defaults. They are chosen on one half of the seeds and reported on the other, so the pick carries no lucky-draw bonus. See [Bayesian frontier](../pilot/engine-checks.md#bayesian-frontier).
- **What a model's point says.** A model whose No change and Down switch scores sit on the frontier reads evidence as well as any player in the family, and its failing is its prior about how often the world changes, which is the study's own question, see [system neglect](../prior/people.md#massey-and-wu-2005-system-neglect). A model well inside it is worse at reading evidence than any prior would make it. The scenario score alone cannot tell those apart.
- **It is a mark, never the denominator.** It reads only its own record, so what it could know depends on what it explored, see [why these two baselines](scoring.md#why-these-two-baselines).

## Timestral

[Timestral](https://github.com/mistralai/timestral) is a forecaster. It guesses each channel's level next round, and a policy we wrote turns that guess into bets. It only learns about a channel by betting on it.

- **What it sees:** each channel's past readings, but only for the rounds it bet on that channel. Every other round is a blank, which Timestral handles.
- **Why a blank and not a 0:** a reading is what each point on a channel was paid, so a channel with no bet has no reading. Timestral would read a 0 as a channel that pays nothing, put 0 on it and never return. It reads the same record every other player does.
- **What it gives back:** a range of guesses, low to high, for each channel's level next round. That is 21 quantiles per channel.
- **What it never sees:** the skin. So it shows how much reading the story helps.

The policy that turns the forecast into bets is ours. One run per row. The bets are whole numbers to 100, as on the [interface](interface.md) page.

| Baseline | How it bets | What it tells us |
|---|---|---|
| Timestral top pick | 100 on the channel it forecasts highest. The other channels go dark, so it only moves when its own channel's forecast falls below its last memory of another | How far forecasting gets you with no exploring |
| Timestral odds | Splits the 100 by each channel's chance of being the best. The less sure it is, the more it spreads, and so the more it explores | Whether a forecaster's own doubt makes it explore the right amount. Dropped if it fails the [gap test](../pilot/provider-checks.md#timestral-checks) |
| Timestral top pick with explore bets, 1 / 2 / 5 | 1, 2 or 5 points on each of the other nine channels, the rest on its top pick, which gets 91, 82 or 55 | Whether an explore bet size we choose by hand does better than Timestral's own doubt |
| Timestral odds, alone | As Timestral odds, but each channel is forecast on its own. A channel that has gone dark can no longer lean on the channels still read | What forecasting the ten together adds. It is also the fair mark for the row below, which must forecast each channel alone |
| Timestral odds, bet aware | As Timestral odds, alone, but its past bets go in alongside the readings. Forecasting each channel alone is the only way Timestral can tie a bet to its channel | Whether it learns that a small bet gives a rough reading. Read it against Timestral odds, alone, as the bets are the one thing between them |

## Checks

- **Timestral** must pass a gap test and a rounding watch before we trust it, see [pilot](../pilot/provider-checks.md#timestral-checks).
- **The baselines must land in the expected order** in the Down switch, Up switch and No change scenarios, see [pilot](../pilot/engine-checks.md#baseline-order).

## Not yet

| Baseline | Why not yet |
|---|---|
| CUSUM | The textbook change detector: sum how much each reading favours a change, move when the sum crosses a line. Swept from hasty to patient it draws the trade between delay and false alarms. The [Bayesian frontier](#the-bayesian-frontier) draws that trade already, with the prior in place of the line, so CUSUM waits until the pilot wants the one-channel textbook curve beside it |
| Barbell | Leader plus the round 1 runner-up. A cheap win when only the leader falls, a decoy when a [sleeper](mechanics.md#events) rises, and blind in the Up switch scenario as it never explores past the runner-up. Add it once the [pilot](../pilot/engine-checks.md#up-and-down) shows how often a sleeper rises |

## Rejected

| Baseline | Why not |
|---|---|
| Fixed split | The leader plus a fixed split that never acts pays for an explore bet it never uses, so it sits below the Complacent baseline and marks nothing. With a switch rule it is the hedge rule, or the Timestral top pick with explore bets row |
