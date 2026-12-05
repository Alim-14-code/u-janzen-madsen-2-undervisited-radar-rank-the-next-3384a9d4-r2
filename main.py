"""Undervisited Radar R2: rank eligible games by projected 30-day visits.

Slope is fitted on active (non-zero) days only, shrunk hard by history
length (n/(n+7)) and capped at 0.10/day, so a 2-day launch spike cannot
outrank a steady grower. Games with <=2 active days and games whose
favorites share is under 2% are penalised; the week's platform drift
(median slope of ineligible games) sets the pick cap and the
no-breakout gate.
"""
import json, math, os, glob

def slope(xs):
    n = len(xs)
    if n < 2:
        return 0.0
    ys = [math.log(x if x > 0 else 1) for x in xs]
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    den = sum((i - mx) ** 2 for i in range(n))
    if den == 0:
        return 0.0
    return sum((i - mx) * (ys[i] - my) for i in range(n)) / den

def resid(xs, s):
    n = len(xs)
    if n < 3:
        return 0.0
    ys = [math.log(x if x > 0 else 1) for x in xs]
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    a = my - s * mx
    return math.sqrt(sum((ys[i] - (a + s * i)) ** 2 for i in range(n)) / n)

def feats(g):
    d = g.get("daily_visits") or []
    v = g.get("visits", 0)
    act = [x for x in d if x > 0]
    n = len(act)
    lvl = sorted(act[-3:])[1] if n >= 3 else (act[-1] if n else 0)
    sa = slope(act) if n >= 2 else 0.0
    sr = slope(act[-7:]) if n >= 2 else 0.0
    med = sorted(act)[n // 2] if n else 1
    return {
        "id": g["id"], "fav": g.get("favorites", 0) / max(1, v),
        "sess": g.get("avg_session_min", 0) or 0, "n": n, "lvl": lvl,
        "sa": sa, "sr": sr, "res": resid(act, sa),
        "spike": max(act) / max(1, med) if n else 1.0,
        "need": (100000 - v) / 30.0,
    }

def score(f, viral):
    s = 0.5 * f["sa"] + 0.5 * f["sr"]
    if f["n"] >= 2:
        s *= f["n"] / (f["n"] + 7.0)
    else:
        s = 0.0
    s = min(max(s, -0.05), 0.10)
    fac = 1.0 if abs(s) < 1e-9 else (math.exp(s * 30) - 1) / (s * 30)
    sc = math.log(max(f["lvl"] * fac, 1) / max(f["need"], 1))
    sc += 0.4 * (min(f["sess"], 30) - 15) / 15.0
    sc -= 0.5 * f["res"] + 0.2 * max(0.0, f["spike"] - 2.2)
    if f["n"] <= 2:
        sc -= 0.7 * (0.6 if viral else 1.0)
    if f["fav"] < 0.02:
        sc -= 1.2
    return sc

def main():
    ins = sorted(glob.glob("/input/*.in"))
    if not ins:
        return
    src = ins[0]
    with open(src) as fh:
        snap = json.load(fh)
    games = snap.get("games", [])
    elig, inel = [], []
    for g in games:
        (elig if g.get("visits", 0) < 25000 else inel).append(feats(g))
    ds = sorted(f["sa"] for f in inel)
    drift = ds[len(ds) // 2] if ds else 0.0
    viral = drift > 0.01
    scored = sorted(((score(f, viral), f["id"]) for f in elig), key=lambda x: -x[0])
    if viral:
        cap = 10
    elif drift < -0.018:
        cap = 0
    elif drift < -0.005:
        cap = 2
    else:
        cap = 5
    if -0.018 <= drift < -0.015 and scored and scored[0][0] <= 0.3:
        cap = 0
    picks = [i for sc, i in scored[:cap] if sc > -0.5]
    stem = os.path.splitext(os.path.basename(src))[0]
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w") as fh:
        json.dump({"ranked": picks}, fh)

if __name__ == "__main__":
    main()
