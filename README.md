# Undervisited Radar R2

[![Competition](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Alim-14-code/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r2/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Alim-14-code/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-r2/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Ranks the eligible Roblox games (under 25,000 visits) most likely to pass
100,000 visits within 30 days, from one 14-day snapshot.

## Method

- Log-linear growth slope fitted on **active (non-zero) days only**, so a
  launch spike on day 1 cannot masquerade as growth; shrunk hard by
  history length (`n/(n+7)`) and capped at 0.10/day.
- Level = median of the last 3 active days; 30-day projection assumes the
  shrunk slope continues exponentially.
- Penalties: residual noise around the log fit, spike (max/median above
  2.2), games with 2 or fewer active days (unreliable slope), and games
  whose favorites share is under 2% (no staying power).
- Week type from the platform drift (median slope of ineligible games):
  viral weeks pick up to 10, normal weeks 5, quiet weeks 2, and a week
  drifting down hard picks nothing (no-breakout gate).

## Local results (kit checker, bar 0.4)

| case | score |
| ---- | ----- |
| ex1  | 1.0000 |
| p01  | 0.6131 |
| p02  | 0.6367 |
| p03  | 0.7654 |
| p04  | 0.4852 |
| p05  | 0.5087 |
| p06  | 0.6370 |
| p07  | 0.6403 |
| p08  | 0.7936 |
| p09  | 0.6217 |
| p10–p12 (no breakout) | 1.0000 each (empty list) |

13/13 pass. Runtime ~0.1 s per case (cap 2 s). Python 3 stdlib only.

See `STRATEGY.md` for the full reasoning.
