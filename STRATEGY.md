# STRATEGY — Undervisited Radar R2

## Where R1 lost its points

R1 finished round 1 at rank 3,525/6,338 with score 92 — the modal score of
the whole field: 11/12 practice × 8 pts + example 4 pts. The one practice
week it missed was **p02, at 0.3904 against the 0.4 bar**. The final is
decided on 17 hidden tests (15 breakout weeks × 6 pts, 2 no-breakout weeks
× 5 pts), so the cheapest 8 points available are p02 — and every hidden
week is a fresh draw of the same four week kinds, so the fix has to
generalise, not just patch p02.

## The p02 diagnosis

R1 fitted its slope on the last 7 days with zeros included. In p02 that
made three 3-day-old flat launches (~2,000–3,300 visits/day, then flat)
look like the fastest growers in the snapshot: zeros before release drag
the fitted line down at the left, so a flat launch reads as a steep climb.
Meanwhile the true second breakout grew 316 → 492 → 702 across its three
active days — a real climb that R1's formula ranked below the flat ones.
The diagnosis is about the estimator, not the weights: **zeros are not
data**. A game released 3 days ago has 3 observations, not 14 with 11
zeros.

## The R2 estimator

1. **Active-days-only log-linear slope.** Fit log(daily visits) on day
   index using only days with visits > 0. A flat launch now has slope
   ≈ 0 instead of a fake steep one; a genuine 316 → 492 → 702 climb
   keeps its slope.
2. **Shrinkage.** Slope × n/(n+7). Three points of evidence should not
   move the forecast as much as fourteen.
3. **Evidence-dependent cap.** Cap = 0.04 + 0.06·min(n,14)/14 per day.
   A 3-day launch caps near 0.053/day; a full 14-day history caps at
   0.10/day. The first R2 draft used a flat 0.10 cap and p01 still failed
   at 0.3869: a 4-day-old launch with a raw slope of 0.307 (shrunk to the
   0.10 cap) projected ~200× its level and outranked the real breakout.
   Capping young slopes harder fixed p01 (0.3869 → 0.6131) without
   touching the reliable full-history slopes.
4. **Level and projection.** Level = median of the last 3 active days.
   The 30-day projection is the SUM of thirty daily levels
   `level·exp(slope·t)`, not a single end-of-month value: a breakout is
   reached by accumulating visits, and crossing 100,000 on day 20 counts
   the same as crossing it on day 30.
5. **Score.** `log(projected / needed)` + 5.0·slope − 2.0·residual, plus
   small staying-power bonuses (favorites share up to +0.5, session
   length up to +0.3), minus the penalties below.

## Penalties

- **Residual noise** (−2.0 × RMS of the log residuals): a jagged history
  is less trustworthy than a clean trend at the same slope.
- **One-day spike, measured against the trend.** The first R2 draft used
  max/median > 2.2. That punishes the wrong games: a steady grower whose
  last days are far above its median (e.g. p06's g43886, daily visits
  50 → 458 across 14 days) reads as "spiky" when it is just growing.
  R2 measures the spike as the **largest positive residual from the
  fitted log trend** and penalises 2.0 × max(0, residual − ln 2.2). A
  single day far above its own trend counts; a steady climb does not.
  Switching to this measure lifted p06 0.429 → 0.567, p08 0.766 → 0.860
  and p09 0.580 → 0.703, and raised the worst breakout week to 0.553.
- **Thin history** (−0.7 for ≤2 active days): two points always fit a
  perfect line, so they must not outrank real trends.
- **Weak staying power** (−1.2 for favorites share < 2%): the kit's
  simulation says staying power shows, noisily, in favorites share and
  session length.

## Week type and pick count

The week kind is not in the snapshot, but it shows in the platform drift:
the median raw log-slope of the ineligible (≥25,000 visits) games.
Measured on practice:

| kind | drift range | picks |
| ---- | ----------: | ----: |
| viral | +0.026 to +0.027 | up to 10 |
| normal | −0.0002 to +0.003 | 5 |
| quiet | −0.012 to −0.003 | 2 |
| no-breakout | −0.025 to −0.022 | 0 (empty list) |

Thresholds used: drift > 0.015 → viral (10 picks); −0.002 to 0.015 →
normal (5); below −0.002 → quiet (2). The gaps between kinds are wide:
the quietest breakout week sits at −0.0119 and the noisiest no-breakout
week at −0.0219, so the gate at −0.018 has margin on both sides.

Pick discipline matters most in quiet weeks: with only 2–4 breakouts,
every wrong pick above a correct one pushes it down the DCG, and every
pick past the breakout count inflates the denominator. Quiet weeks never
take more than the 2 highest-confidence games.

## No-breakout gate

Drift ≤ −0.018 returns an empty list. All three no-breakout practice
weeks fire the gate (score 1.0 each). A false negative on a breakout week
would cost that week's 6 points, but the gate's threshold sits in a wide
empty band of the drift distribution, and the practice evidence is 3/3
correct on both sides.

## What cannot be fixed

Two kinds of breakout are invisible in the snapshot by construction, and
the kit's rules say so: a game flat at the snapshot that starts rising
only inside the 30 days (p06's g22940: ~550/day flat, then 178,550 in
30 days), and a 1-day-old launch with a single day of history (p06's
g29550: one day of 1,293 visits, then 167,149). No estimator recovers
those; the design accepts losing them and wins on the games whose signal
is actually in the snapshot.

## Local results (kit checker, verified)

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

13/13 pass. Worst breakout week 0.5531 (p05) — above the 0.45 target and
the 0.4 bar. Mean breakout-week score 0.6765; 7 of 9 breakout weeks at or
above 0.6. No week below 0.4.
