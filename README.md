# Undervisited Radar R2

[![Competition](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Alim-14-code/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r2/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Alim-14-code/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r2/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Ranks the Roblox games in one 14-day snapshot most likely to pass 100,000
total visits within the 30 days after it. Reads `/input/<id>.in`, writes
`{"ranked": [...]}` to `/output/<id>.out`: at most 10 eligible games (under
25,000 visits), likeliest first — or an empty list when the week looks like
nothing will break out.

## Method

- **Growth slope, active days only.** A log-linear slope fitted on non-zero
  days only. R1's zero-inflated last-7 slope made 3-day-old flat launches
  look like the fastest growers; the true breakouts were the games growing
  day after day.
- **Shrunk and capped by evidence.** Slope shrunk by n/(n+7) and capped at
  0.04 + 0.06·min(n,14)/14 per day — a 3-day launch caps near 0.053/day,
  a full 14-day history at 0.10/day.
- **Level and projection.** Level is the median of the last 3 active days;
  the 30-day projection sums thirty daily levels `level·exp(slope·t)`,
  because a breakout is reached by accumulating visits.
- **Penalties.** Residual noise around the log fit; a one-day spike measured
  as the largest positive residual from the fitted trend (a real spike is
  one day far above its own trend, not a last day far above the median);
  −0.7 for ≤2 active days; −1.2 for favorites share below 2%.
- **Week type from platform drift.** Median raw slope of the ineligible
  (established) games: viral weeks (>0.015) take up to 10 picks, normal
  weeks 5, quiet weeks 2. Drift at or below −0.018 means a no-breakout
  week: return an empty list.

Full reasoning: see `STRATEGY.md`.

## Local results (kit checker, example + 12 practice snapshots)

| case | week | score | bar | result |
| ---- | ---- | ----: | --: | ------ |
| ex1  | example | 1.0000 | 1.0 | pass |
| p01  | quiet | 0.6131 | 0.4 | pass |
| p02  | quiet | 0.6131 | 0.4 | pass |
| p03  | quiet | 0.7654 | 0.4 | pass |
| p04  | normal | 0.7860 | 0.4 | pass |
| p05  | normal | 0.5531 | 0.4 | pass |
| p06  | normal | 0.5667 | 0.4 | pass |
| p07  | viral | 0.6281 | 0.4 | pass |
| p08  | viral | 0.8604 | 0.4 | pass |
| p09  | viral | 0.7026 | 0.4 | pass |
| p10  | no-breakout | 1.0000 | 0.4 | pass |
| p11  | no-breakout | 1.0000 | 0.4 | pass |
| p12  | no-breakout | 1.0000 | 0.4 | pass |

13/13 pass. Worst breakout week 0.5531 (p05), mean breakout-week score
0.6765, 7 of 9 breakout weeks at or above 0.6. Runtime ~0.08 s per case,
far inside the 2 s cap. Python 3 stdlib only.
