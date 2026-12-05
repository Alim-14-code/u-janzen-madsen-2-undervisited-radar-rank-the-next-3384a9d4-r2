"""Undervisited Radar R2 — rank the Roblox games likeliest to break out.

Reads one 14-day snapshot from /input/<id>.in, writes {"ranked": [...]}
to /output/<id>.out: at most 10 eligible games (under 25,000 total visits),
likeliest first, expected to pass 100,000 visits within 30 days — or an
empty list when the week looks like nothing will break out.

Method (see STRATEGY.md for the full reasoning):
  * log-linear growth slope fitted on ACTIVE (non-zero) days only, shrunk
    by n/(n+7) and capped by a cap that grows with the number of active
    days — 0.04 + 0.06*min(n,14)/14, so a 3-day launch caps near 0.053/day
    while a full 14-day history caps at 0.10/day (a slope fitted on 3
    points is mostly noise; one fitted on 14 points is evidence);
  * level = median of the last 3 active days; 30-day projection assumes the
    shrunk slope continues exponentially, so the projection is the SUM of
    thirty daily levels level*exp(slope*t) — not a single end-of-month
    snapshot — because a breakout is reached by accumulating visits, and a
    game that crosses 100,000 on day 20 counts the same as one that
    crosses it on day 30;
  * penalties: residual noise around the log fit; a one-day spike measured
    as the largest POSITIVE residual from the fitted log trend (a real
    spike is one day far above its own trend, not a last day far above the
    median — max/median punishes steady growers whose trend is the spike);
    -0.7 for games with <=2 active days, -1.2 for favorites share <2%;
  * week type from platform drift (median raw slope of ineligible games):
    viral > 0.015 (up to 10 picks), normal -0.002..0.015 (5 picks),
    quiet < -0.002 (2 picks); drift <= -0.018 means a no-breakout week
    and returns an empty list.
Stdlib only. Runs in well under the 2 s cap.
"""

import json
import math
import os
import sys

SLOPE_CAP_LO = 0.04
SLOPE_CAP_HI = 0.06
SHRINK_K = 7.0
RESIDUAL_W = 2.0
SLOPE_W = 5.0
SPIKE_LOG = 0.788  # ln(2.2): a one-day jump counts as a spike past ~2.2x trend
SPIKE_W = 2.0
THIN_DAYS = 2
THIN_PENALTY = 0.7
FAV_SHARE_FLOOR = 0.02
FAV_PENALTY = 1.2
DRIFT_VIRAL = 0.015
DRIFT_QUIET = -0.002
DRIFT_GATE = -0.018


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return 0.0
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def fit_log_slope(daily):
    """OLS slope of log(daily visits) on day index, active days only.

    Returns (intercept, slope, residual_rms, n_active, max_pos_resid, level).
    max_pos_resid is the largest positive residual from the fitted log
    trend: a one-day spike that fades shows up here, while a steady
    climb does not.
    """
    act = [(i, v) for i, v in enumerate(daily) if v > 0]
    n = len(act)
    if n == 0:
        return None
    xs = [i for i, _ in act]
    ys = [math.log(v) for _, v in act]
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        slope = 0.0
        intercept = my
    else:
        slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
        intercept = my - slope * mx
    resids = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    resid = math.sqrt(sum(r * r for r in resids) / n)
    max_pos = max(resids)
    level = median([v for _, v in act[-3:]])
    return intercept, slope, resid, n, max_pos, level


def score_game(game):
    """Score an eligible game; higher means likelier to break out."""
    fit = fit_log_slope(game["daily_visits"])
    if fit is None:
        return None
    _a, raw_slope, resid, n, max_pos, level = fit
    cap = SLOPE_CAP_LO + SLOPE_CAP_HI * min(n, 14) / 14.0
    slope = raw_slope * n / (n + SHRINK_K)
    if slope > cap:
        slope = cap
    elif slope < -cap:
        slope = -cap
    if slope == 0.0:
        proj = level * 30.0
    else:
        proj = level * sum(math.exp(slope * t) for t in range(1, 31))
    visits = game["visits"]
    needed = 100000 - visits
    if proj <= 0 or needed <= 0:
        return None
    fav_share = (game.get("favorites", 0) or 0) / visits if visits else 0.0
    sess = game.get("avg_session_min", 0) or 0
    score = math.log(proj / needed) + SLOPE_W * slope - RESIDUAL_W * resid
    if max_pos > SPIKE_LOG:
        score -= SPIKE_W * (max_pos - SPIKE_LOG)
    if n <= THIN_DAYS:
        score -= THIN_PENALTY
    if fav_share < FAV_SHARE_FLOOR:
        score -= FAV_PENALTY
    score += 0.5 * min(fav_share / 0.05, 1.0)
    score += 0.02 * min(sess, 15.0)
    return score, raw_slope


def rank(snapshot):
    games = snapshot["games"]
    eligible = [g for g in games if g["visits"] < 25000]
    # Platform drift: median raw log-slope of the ineligible (established) games.
    drift_slopes = []
    for g in games:
        if g["visits"] >= 25000:
            fit = fit_log_slope(g["daily_visits"])
            if fit is not None:
                drift_slopes.append(fit[1])
    drift = median(drift_slopes) if drift_slopes else 0.0
    if drift <= DRIFT_GATE:
        return []
    if drift > DRIFT_VIRAL:
        max_picks = 10
    elif drift >= DRIFT_QUIET:
        max_picks = 5
    else:
        max_picks = 2
    scored = []
    for g in eligible:
        s = score_game(g)
        if s is not None:
            scored.append((s[0], g["id"]))
    scored.sort(key=lambda t: -t[0])
    return [gid for _s, gid in scored[:max_picks]]


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        in_files = [f for f in os.listdir("/input") if f.endswith(".in")]
        if not in_files:
            return
        cid = in_files[0][:-3]
        in_path = "/input/" + in_files[0]
        out_path = "/output/" + cid + ".out"
    with open(in_path, "r", encoding="utf-8") as fh:
        snapshot = json.load(fh)
    answer = {"ranked": rank(snapshot)}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(answer, fh)


if __name__ == "__main__":
    main()
