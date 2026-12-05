# STRATEGY — Undervisited Radar R2

## Premise
A breakout needs roughly 3,000 extra visits/day for 30 days
(`(100,000 − visits) / 30`). No eligible game is anywhere near that level
today (typical level is 200–1,500/day), so a breakout is a game whose daily
visits keep *growing*. The only question the snapshot can answer is: which
games are on a real, sustained growth path, and which are fakes — a
one-day spike, a launch that opened big and went flat, or a new game with
two days of history and no signal at all.

## Approach
For each eligible game, fit a log-linear slope on its **active (non-zero)
days only**, average the full-history slope with the last-7 slope, shrink it
hard by history length (`n/(n+7)`), cap it at 0.10/day, and project 30 days
of exponential growth from the level (median of the last 3 active days).
Score = `log(projected / needed)` plus a small session-length term, minus
residual noise, minus a spike penalty. Rank by score, take the top few.

## Signals and why each
- **Slope on active days only.** R1-style slopes over all 14 days treat
  pre-release zeros as data. A game released 3 days ago at 2,500 visits/day
  gets an enormous fake slope from `0 → 2500`; fitting only active days
  kills that artifact.
- **Shrinkage `n/(n+7)` + cap 0.10/day.** A 2–4 day history cannot pin a
  growth rate: the practice decoys with 3-day slopes near 1.6/day all faded.
  Shrinking toward zero (and capping) makes short histories prove themselves
  through level and retention instead of slope.
- **Level (median last 3 active days).** Medians resist single-day spikes;
  the level is the base the projection grows from.
- **Residual around the log fit.** Steady growers fit a straight line in
  log space; spike-and-fade games do not. Penalised at 0.5×.
- **Spike (max / median above 2.2).** A one-day spike that fades within
  days is the kit's named trap; penalised at 0.2× the excess.
- **Favorites share < 2% → −1.2.** Staying power shows, noisily, in
  favorites and session length. In practice, the worst top-ranked miss
  (p09) had favorites 0.6% and a 3-minute session; genuine breakouts
  almost never sit that low.
- **≤ 2 active days → −0.7 (×0.6 in viral weeks).** Two points carry no
  slope information, and high-launch 2-day games are the classic fading
  launch. In viral weeks they are softened, because viral weeks really do
  contain 1-day-old breakouts — but only as filler, never at the top.
- **Session length.** Small term (`0.4 × (min(session,30) − 15)/15`):
  longer sessions weakly predict continuation.

## Form (pick count) and the gate
The DCG denominator is `max(#picks, #breakouts)`, so over-picking in a
quiet week (2–4 breakouts) is the most expensive mistake in the comp, and
any pick in a no-breakout week scores 0. The week's platform drift —
median slope of the *ineligible* (established) games — reads the week type
without touching the candidates: viral drift ≈ +0.027 → up to 10 picks;
normal drift ≈ 0 → 5; quiet drift ≈ −0.01 → 2; drift below −0.018, or
below −0.015 with no candidate scoring above 0.3 → empty list. A score
gate of −0.5 drops hopeless candidates in every week. On practice this
gate returns the empty list on all three no-breakout weeks (scores 1.0
each) while never emptying a breakout week.

## p02 diagnosis (the R1 failure)
R1 scored p02 at 0.3904: it ranked one breakout first, then three decoys,
and missed the second breakout entirely. The decoys were 3-day-old games
that launched at ~2,000–3,300 visits/day and went flat (`g35112`,
`g18253`, `g33492`) — their zero-inflated last-7 slopes (~1.6/day) made
them look like the fastest growers in the snapshot, while the true second
breakout (`g245`, launched at 316/day and growing 316 → 492 → 702) looked
slower. The fix is exactly the active-days-only slope plus the
≤2-active-day penalty: under R2 the flat launches project near their
level (far below `needed`), `g245` ranks second, and p02 scores 0.6367.

## Distinctiveness
R2 is not a re-tuned R1: the slope is defined on a different domain
(active days), the shrinkage is far stronger, the pick count is driven by
platform drift with a hard no-breakout gate, and two explicit penalties
(short history, near-zero favorites) target the exact failure modes the
practice data shows. Worst practice week is 0.4852 (p04); every practice
week clears the 0.4 bar with margin, and the example scores 1.0.
