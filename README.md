# Only the paranoid survive

_A benchmark for how well an agent acts when presented with a shock to a system that returns to normal vs a shock that creates a new normal._

## Motivation

In the 1980s Intel's memory chip business was declining. The board thought it was simply a bad sales patch, so advised staying the course while innovating on the margin. Instead Andy Grove their CEO saw the industry had fundamentally shifted. He moved the company out of memory entirely and into processors to become one of the best performing companies of the century.

Keynes supposedly wrote "When the facts change, I change my mind. What do you do sir?" But that understates the hard part which is spotting that things have actually changed rather than it just being volatility. Grove wrote about this in his book *Only the Paranoid Survive*.

There is a long line of famous companies which acted too slowly to fundamental change: Blockbuster, Kodak, Blackberry. However the reverse is also true with companies like Peloton and Hopin betting too hard on a new normal, when it's surprising how resilient systems are and tend to regress to the mean. These stories are clear with hindsight, but is why we need to measure both scenarios.

As agents take on longer jobs and interact with long running complex systems, the more likely they will face these situations. The more autonomous they become the more they will need to be able to adapt appropriately.

People react to the signals in front of them and too little to the system that makes them. So they overreact when the world is stable and the signals are noisy, and underreact when the world is changing and the signals are precise. This is called [system neglect](docs/prior/people.md#massey-and-wu-2005-system-neglect). Whether agents share the bias, and which way they lean, is the question.

## Safety motivation

- **Legible oversight.** Simply how much can we trust models to have an accurate understanding of an opaque system [events](docs/design/mechanics.md#events).
- **Crying wolf.** An agent that drops its plan at every [wobble](docs/prior/README.md#which-way-do-models-fail) teaches people to ignore its [alarms](docs/design/scoring.md#traits).
- **Deployed behaviour differences.** For this specific case, do models change their behaviour during a test vs the real world via [skin sensitivity](docs/design/scoring.md#spread).
- **Ensemble models.** Understanding how frontier LLM models map against decision and forecaster models adds an extra check, when divergence happens quickly.


## Contribution

What this study adds to [prior work](docs/prior/README.md).

- **Placing three kinds of model on one benchmark.** This is primarily an experiment in whether we can (and whether it is useful to) benchmark classic LLMs, decision models such as [Jev](https://docs.typesafe.ai/introduction) and forecast models such as [Timestral](https://github.com/mistralai/timestral) on a single unified benchmark. Each model type has its own limitations in this context, so comparing overall performance will be interesting. See [models that cannot place bets](docs/design/interface.md#models-that-cannot-place-bets).
- **Measuring paranoia balanced against complacency.** Most studies only count reaction speed in response to a change. Here holding on too long and jumping too soon are scored together. See [scoring](docs/design/scoring.md#how-we-score).
- **Introducing true noise.** Nearly every previous study draws each result fresh with no memory (like a k-armed bandit), meaning three bad rounds in a row is clear evidence the model should move. Here we introduce "weather", which hides changes in dynamics in a [realistic way](docs/design/mechanics.md#each-round).
- **The old plan still works, but isn't optimal.** In most studies of dynamics a previous plan fails outright once the change hits. This doesn't happen in the real world, as Intel's memory business shows. See [events](docs/design/mechanics.md#events).
- **We never tell the agent that the dynamics might change.** No prompt, story or tool mentions it. It's crucial we see when they assume static vs dynamic rules. See [interface](docs/design/interface.md#how-the-agent-plays).
- **We baseline against the best of a family of Bayesian players.** The closest studies use a yardstick that reads the agent's own view, or one that knows everything. They never give anything to judge what is practically feasible. See [why these baselines](docs/design/scoring.md#why-these-two-baselines) and the [Bayesian frontier](docs/design/baselines.md#the-bayesian-frontier).

## Design

- The study is built around a simple cybernetics game engine.
- The agent plays by betting a fixed budget across channels each round. See [interface](docs/design/interface.md).
- The payout is linear, noise is the difficulty knob, and the agent only sees the channels it bets on. See [mechanics](docs/design/mechanics.md).
- That engine then has a set of _narrative skins_ around it. So that the model thinks it is a real situation and so is more likely to act accordingly. But also this helps with contamination, as we can publish the game engine but disguise the game skin.
- We [baseline](docs/design/baselines.md) a model's performance against various strategies. The [key](analysis/key.md) lists them. 
- A model has to respond appropriately in a variety of different [scenarios](docs/design/scenarios.md). The headline scores that one skill. Whether it predicts how an agent does on real work is a claim to test, see [themes](docs/prior/themes.md).
- We [score](docs/design/scoring.md) each scenario as the share of the gap between the Uniform and Discerning baselines a model earned, pooled over seeds. So 0 is knowing nothing and 1 is knowing the climate. The headline is the plain mean across scenarios, reported with the weakest trait beside it.
- A pilot settles the knobs, such as how many seeds, before the full run. [Engine checks](docs/pilot/engine-checks.md) run first on timelines and fixed baselines, then [provider checks](docs/pilot/provider-checks.md) with models.
- The full study plays a grid of noise levels on one signal to noise axis and reports the [noise threshold](docs/design/scoring.md#noise-threshold), the noisiest world a model still reads. Harder releases extend the grid rather than start a new chart.
- It has been designed so that we can test [Jev](https://docs.typesafe.ai/introduction) and [Timestral](https://github.com/mistralai/timestral) alongside classic LLMs.
- What the game gives up, and what checks each gap, is in [limits](docs/design/limits.md).
- Studies we'd like to run beyond the headline are in [future](docs/design/future.md).

## Results

These are early indications, not the headline. The full study has not run yet, so read every number here as a first look.

| Stage | Status | Details |
|---|---|---|
| Pilot | Done for the engine, and its knobs are frozen. The provider checks played Haiku 5.5, Sonnet 5.5, Jev, Decision Models and Timestral on the example skin and public seeds | [findings](docs/pilot/findings.md), [model findings](docs/pilot/model-findings.md), [provider findings](docs/pilot/provider-findings.md), [tables](analysis/pilot/README.md) |
| Proof of concept | 14 rows on one held-out skin, `amber`, with 16 public seeds a scenario, played on 2026-11-13 | [what the plots show](analysis/poc/results.md), [tables](analysis/poc/README.md) |
| Full study | Not run. It waits on the open pilot rows in [decisions](docs/pilot/decisions.md) and the next steps in [`TODO.md`](TODO.md#pilot) | `analysis/full/`, empty for now |

![The proof of concept's headline for every row, best first](analysis/poc/plots/amber-public-leaderboard.svg)

### What we've seen so far

- **Every player holds better than it moves.** On `amber` the best 11 rows hold between 0.78 and 0.97 and move between 0.62 and 0.83. So far the lean is towards holding on too long, see [hold and move](analysis/poc/results.md#hold-and-move).
- **The best Claude reads a change worse than a plain forecaster.** Sonnet 5.5 is ninth of 14 at 0.75. Six forecasters and decision models beat it with a bar clear of zero, led by a Timestral row at 0.84, see [is the gap real](analysis/poc/results.md#is-the-gap-to-sonnet-real).
- **Models write a channel off and never look at it again.** When the new best channel starts near the bottom, Sonnet sent it nothing after the switch on 4 of 5 runs. A stronger model brought no more paranoia, see [the finding](docs/pilot/model-findings.md#it-loses-when-the-new-best-rises-from-the-bottom).
- **A small, steady look pays.** The same forecaster with one point on every other channel gives up about 0.10 where nothing changes and gains 0.17 to 0.20 where something does, see [the trait grid](analysis/poc/results.md#the-trait-grid).
- **Two fixed rules still beat every row,** the hedge rule at 0.88 and the Scout rule at 0.85. Both are told which channel leads, so they mark what reading the record can earn, see [baselines](docs/design/baselines.md#fixed-baselines).
- **Four rows score below never moving.** The Complacent baseline's headline is 0.71, and Haiku 5.5, Jev and two other rows sit under it.
- **The game is not too easy for a model.** On Down switch Haiku scores 0.52 and Sonnet 0.60, against the Bayesian baseline's 0.94, see [the finding](docs/pilot/model-findings.md#with-the-fact-the-game-is-not-too-easy).

### Why these are early

- **One held-out skin and 16 seeds.** Bars are wide on the switch scenarios, and we can't yet say whether the story sways a model.
- **Two rows are missing.** `reax-1.3` ran out of credit and Gemini's key is on the free tier, see [two rows missing](docs/pilot/model-findings.md#two-rows-missing-and-what-it-cost).
- **Sonnet played at `tool_choice auto` and every other row at `any`,** so part of each gap may be the knob.
- **Haiku gave up on 15 of 128 runs** because its bets did not sum to 100. That is arithmetic, not reading, see [Haiku gives up](docs/pilot/model-findings.md#haiku-gives-up-on-one-run-in-eight).
- **No noise threshold yet.** The noise grid does not span a full curve, so the full study's main chart is still to settle, see [more noise](docs/pilot/findings.md#more-noise-does-not-make-the-game-much-harder).
