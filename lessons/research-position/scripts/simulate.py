# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy"]
# ///
"""Fictional study behind the research-talk sample (and its short version, research-position): detect stockouts from POS sales gaps.

Everything here is made up: 20 stores, 20 items each, 4 weeks, open 9:00-21:00.
Two ways to find a stockout are simulated on the same random draws:
  patrol  - staff look at the shelf at 9:00, 12:00 and 18:00 (3 times a day, uneven gaps)
  alert   - patrol, plus an alert when an item has not sold for k times its usual gap (60/lambda min)
Time runs in open minutes only (the store is closed at night, so there are no sales and no shelf checks).

Run:  uv run scripts/simulate.py        (writes data/*.json and prints the numbers the slides quote)
The theory on the appendix slides is checked against the simulation at the end (assert).
"""
import json
import math
from pathlib import Path

import numpy as np

SEED = 20261221
STORES, ITEMS, DAYS = 20, 20, 28
DAY = 720                     # open minutes per day (9:00-21:00)
PATROL = (0, 180, 540)        # 9:00, 12:00, 18:00 in open minutes
RESTOCK = 10                  # minutes from detection to a full shelf
K_MAIN = 10                   # alert when the gap exceeds k times the usual gap
K_TABLE = (6, 8, 10, 12, 14)
LAMBDA = (3.0, 30.0)          # usual sales per hour, log-uniform over items
HAZARD = 0.012                # stockouts per open hour while in stock (base, varied by store)
SLOW = 0.8                    # traffic on slow days (rain), relative to usual
N_SLOW = 7                    # slow days in the 4 weeks (same days for every store: same region)

OUT = Path(__file__).resolve().parent.parent / "data"


def next_patrol(t):
    """First patrol strictly after t (open minutes)."""
    d, r = divmod(t, DAY)
    for p in PATROL:
        if p > r:
            return d * DAY + p
    return (d + 1) * DAY + PATROL[0]


def draw_world(rng):
    slow_days = set(rng.choice(DAYS, N_SLOW, replace=False).tolist())
    mult = np.array([SLOW if d in slow_days else 1.0 for d in range(DAYS)])
    stores = []
    for s in range(STORES):
        size = rng.uniform(0.7, 1.3)
        hazard = HAZARD * rng.uniform(0.6, 1.4)
        items = []
        for i in range(ITEMS):
            lam = math.exp(rng.uniform(math.log(LAMBDA[0]), math.log(LAMBDA[1]))) * size  # per hour
            # demand: Poisson per day at lam * mult[d]; stockout triggers: Poisson at hazard (thinned later)
            demand = []
            for d in range(DAYS):
                rate = lam * mult[d] / 60
                n = rng.poisson(rate * DAY)
                demand.append(np.sort(rng.uniform(0, DAY, n)) + d * DAY)
            demand = np.concatenate(demand)
            n_so = rng.poisson(hazard / 60 * DAY * DAYS)
            triggers = np.sort(rng.uniform(0, DAY * DAYS, n_so))
            items.append({"lam": lam, "demand": demand, "triggers": triggers})
        stores.append({"items": items})
    return mult, stores


def run_item(item, mult, k):
    """Simulate one item. k=None: patrol only. Returns stockout records and false alarms."""
    lam, demand, triggers = item["lam"], item["demand"], item["triggers"]
    T = k * 60 / lam if k else math.inf
    end = DAY * DAYS
    t, anchor = 0.0, 0.0           # anchor: last sale or last reset of the alert clock
    di, ti = 0, 0
    records, false_alarms = [], []
    while True:
        # in stock: next stockout trigger after t
        while ti < len(triggers) and triggers[ti] < t:
            ti += 1
        s = triggers[ti] if ti < len(triggers) else end
        # walk sales and false alarms up to s
        while True:
            a = anchor + T
            d = demand[di] if di < len(demand) else math.inf
            if a < min(d, s) and a < end:
                false_alarms.append(int(a // DAY))
                anchor = a
            elif d < s:
                anchor = d
                di += 1
            else:
                break
        if s >= end:
            break
        ti += 1
        # out of stock from s: no sales; detect by patrol or alert
        p = next_patrol(s)
        a = anchor + T
        by_alert = a < p
        det = a if by_alert else p
        back = det + RESTOCK
        j = di
        while j < len(demand) and demand[j] < back:
            j += 1
        lost = j - di
        di = j
        records.append({"start": float(s), "day": int(s // DAY), "delay": det - s, "lost": lost, "alert": bool(by_alert), "slow": bool(mult[int(s // DAY)] < 1)})
        t = anchor = back
        if t >= end:
            break
    return records, false_alarms


def simulate(mult, stores, k):
    res = []
    for st in stores:
        rs = []
        for it in st["items"]:
            recs, fa = run_item(it, mult, k)
            rs.append({"lam": it["lam"], "recs": recs, "fa": fa})
        res.append(rs)
    return res


def five(v):
    q = np.percentile(v, [0, 25, 50, 75, 100])
    return [round(float(x), 2) for x in q]


def main():
    rng = np.random.default_rng(SEED)
    mult, stores = draw_world(rng)
    slow = [d for d in range(DAYS) if mult[d] < 1]
    patrol = simulate(mult, stores, None)
    runs = {k: simulate(mult, stores, k) for k in sorted(set(K_TABLE) | {K_MAIN})}
    store_days = STORES * DAYS

    def flat(res, key):
        return [r[key] for rs in res for it in rs for r in it["recs"]]

    def summary(res):
        recs = [r for rs in res for it in rs for r in it["recs"]]
        fa = [d for rs in res for it in rs for d in it["fa"]]
        true = sum(r["alert"] for r in recs)
        return {
            "stockouts": len(recs),
            "alerts": true + len(fa),
            "true": true,
            "false": len(fa),
            "false_share": round(len(fa) / max(1, true + len(fa)), 3),
            "detect_h": round(float(np.mean([r["delay"] for r in recs])) / 60, 2),
            "lost_per_store_day": round(sum(r["lost"] for r in recs) / store_days, 1),
            "false_per_store_day": round(len(fa) / store_days, 2),
        }

    base = summary(patrol)
    main_res = runs[K_MAIN]
    main = summary(main_res)
    OUT.mkdir(exist_ok=True)

    def dump(name, obj):
        (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")

    # slide 2 (kpi) and slide 12 (bars)
    dump("kpi.json", {"cards": [
        {"label": "棚の巡回", "value": len(PATROL), "unit": " 回／日"},
        {"label": "欠品から検知まで", "value": base["detect_h"], "digits": 1, "unit": " 時間", "tone": "emph"},
        {"label": "機会損失", "value": base["lost_per_store_day"], "digits": 0, "unit": " 個／店・日", "note": "検知までの間の売り逃し"},
    ]})
    dump("lost.json", {"groups": [
        {"label": "巡回だけ", "value": base["lost_per_store_day"], "tone": "muted"},
        {"label": "巡回＋通知", "value": main["lost_per_store_day"], "tone": "emph"},
    ]})
    # slide 6 (cards)
    dump("data-cards.json", {"cards": [
        {"n": "店", "title": f"{STORES} 店", "text": "架空の食品スーパー"},
        {"n": "品", "title": f"各 {ITEMS} 品", "text": "1 時間に 3〜30 個売れる品"},
        {"n": "期", "title": f"{DAYS // 7} 週間", "text": f"うち {N_SLOW} 日は客の少ない日"},
        {"n": "巡", "title": "巡回 1 日 3 回", "text": "9 時・12 時・18 時"},
    ]})
    # slide 7 (curves): a store-day where an item ran out in the early afternoon and stayed out until the 18:00 patrol
    ex = None
    for si, rs in enumerate(patrol):
        for ii, it in enumerate(rs):
            for r in it["recs"]:
                h0 = (r["start"] % DAY) / 60 + 9
                if not r["slow"] and 10 <= it["lam"] <= 16 and 13 <= h0 <= 14:
                    ex = (si, ii, r)
                    break
            if ex:
                break
        if ex:
            break
    si, ii, r = ex
    lo = r["day"] * DAY
    out_from, out_to = r["start"] - lo, r["start"] + r["delay"] + RESTOCK - lo
    lam0 = stores[si]["items"][ii]["lam"]
    others = [j for _, j in sorted((abs(it["lam"] - lam0), j) for j, it in enumerate(stores[si]["items"]) if j != ii)[:2]]

    def cum_series(j, gap=None):
        d = stores[si]["items"][j]["demand"]
        d = d[(d >= lo) & (d < lo + DAY)] - lo
        if gap:
            d = d[(d < gap[0]) | (d >= gap[1])]
        pts, c = [[9, 0]], 0
        for x in d:
            h = round(9 + x / 60, 3)
            pts += [[h, c], [h, c + 1]]
            c += 1
        pts.append([21, c])
        return pts

    curves = [
        {"label": "品 B", "pts": cum_series(others[0]), "tone": "muted", "step": 1},
        {"label": "品 C", "pts": cum_series(others[1]), "tone": "muted", "step": 1},
        {"label": "品 A（欠品）", "pts": cum_series(ii, (out_from, out_to)), "tone": "emph", "step": 2, "labelAt": 16.5, "anchor": "below"},
    ]
    ymax = max(c["pts"][-1][1] for c in curves)
    dump("cumulative.json", curves)
    example = {"out_h": round(9 + out_from / 60, 2), "found_h": round(9 + (r["start"] + r["delay"] - lo) / 60, 2),
               "lam": round(lam0, 1), "ymax": ymax}

    # slide 9 (curves): expected false alarms per store and day against k, usual and slow days
    sum_lam = float(np.mean([sum(it["lam"] for it in st["items"]) for st in stores]))
    c_usual = round(sum_lam * DAY / 60, 1)          # sales per store-day on a usual day
    fa_curves = [
        {"label": "通常の日", "f": f"{c_usual} * exp(-x)", "tone": "term", "step": 1, "labelAt": 7},
        {"label": "客の少ない日", "f": f"{c_usual} * {SLOW} * exp(-{SLOW} * x)", "tone": "emph", "step": 2, "labelAt": 11.5, "anchor": "above"},
        {"label": f"k = {K_MAIN}", "pts": [[K_MAIN, 0], [K_MAIN, 3]], "tone": "fg", "dash": True, "step": 3, "anchor": "right", "ly": 2.6},
    ]
    dump("false-k.json", fa_curves)

    # slide 11 (boxplot): hours from stockout to detection
    d_pat = [x / 60 for x in flat(patrol, "delay")]
    d_alt = [x / 60 for x in flat(main_res, "delay")]
    dump("delay-box.json", {"groups": [
        {"label": "巡回だけ", "five": five(d_pat), "tone": "muted"},
        {"label": "巡回＋通知", "five": five(d_alt), "tone": "emph"},
    ]})

    # slide 13 (scatter): usual gap of an item (min) against its mean delay when the alert found the stockout
    pts, gaps = [], []
    for rs in main_res:
        for it in rs:
            ds = [r["delay"] for r in it["recs"] if r["alert"] and not r["slow"]]
            if ds:
                g = 60 / it["lam"]
                pts.append([round(g, 2), round(float(np.mean(ds)), 1)])
                gaps.append(g)
    slope = K_MAIN - 1 + math.exp(-K_MAIN)
    gmax = math.ceil(max(gaps))
    dump("scatter.json", {"series": [{"label": "品（通知で検知、通常の日）", "points": pts, "tone": "term"}],
                          "trend": {"pts": [[0, 0], [gmax, round(slope * gmax, 1)]], "label": f"理論 {K_MAIN - 1} × 間隔", "tone": "emph", "dash": True}})

    # slide 14 (ctable): alerts by day type
    def alerts_by(res, slow_flag):
        t = sum(1 for rs in res for it in rs for r in it["recs"] if r["alert"] and r["slow"] == slow_flag)
        f = sum(1 for rs in res for it in rs for d in it["fa"] if (mult[d] < 1) == slow_flag)
        return t, f
    tu, fu = alerts_by(main_res, False)
    ts, fs = alerts_by(main_res, True)
    dump("ctable.json", {"kind": "contingency", "rows": [f"通常の日（{DAYS - N_SLOW} 日）", f"客の少ない日（{N_SLOW} 日）"],
                         "cols": ["欠品だった", "誤検知"], "n": [[tu, fu], [ts, fs]]})

    # appendix A4 (ctable table): k against alerts, false share, detection time, lost sales
    rows = []
    for k in K_TABLE:
        m = summary(runs[k])
        rows.append([f"{k} 倍" + ("（本研究）" if k == K_MAIN else ""), f"{m['alerts']}", f"{round(m['false_share'] * 100)} %",
                     f"{m['detect_h']:.2f} 時間", f"{m['lost_per_store_day']:.1f} 個"])
    dump("k-table.json", {"kind": "table", "header": ["閾値 k", "通知", "うち誤検知", "検知まで", "機会損失／店・日"], "rows": rows})

    # appendix A5: per store
    store_rows = []
    for s in range(STORES):
        bp, bm = summary([patrol[s]]), summary([main_res[s]])
        lp = sum(r["lost"] for it in patrol[s] for r in it["recs"]) / DAYS
        lm = sum(r["lost"] for it in main_res[s] for r in it["recs"]) / DAYS
        store_rows.append({"store": f"{s + 1} 号店", "stockouts": bm["stockouts"], "alerts": bm["alerts"],
                           "false_pct": round(bm["false_share"] * 100), "detect_patrol": bp["detect_h"],
                           "detect_alert": bm["detect_h"], "lost_patrol": round(lp, 1), "lost_alert": round(lm, 1)})
    dump("stores.json", store_rows)

    # theory checks (appendix A1-A3)
    gaps_usual = []
    for st in stores:
        for it in st["items"]:
            d = it["demand"]
            day = (d // DAY).astype(int)
            g = np.diff(d)[(np.diff(day) == 0) & (mult[day[1:]] == 1)]
            gaps_usual.append(g * it["lam"] / 60)          # in units of the usual gap
    gu = np.concatenate(gaps_usual)
    a1 = {k: {"sim": float(np.mean(gu > k)), "theory": math.exp(-k)} for k in (1, 2, 3)}
    for k, v in a1.items():
        assert abs(v["sim"] - v["theory"]) < 0.01, (k, v)
    gaps = np.diff(list(PATROL) + [DAY])
    a2_theory = float(np.sum(gaps ** 2) / (2 * np.sum(gaps)) / 60)
    a2_sim = base["detect_h"]
    assert abs(a2_sim - a2_theory) < 0.1, (a2_sim, a2_theory)
    hi = [(r["delay"], it["lam"]) for rs in main_res for it in rs for r in it["recs"]
          if r["alert"] and not r["slow"] and it["lam"] >= 10]
    a3_sim = float(np.mean([d * lam / 60 for d, lam in hi]))   # delay in units of the usual gap
    assert abs(a3_sim - slope) < 0.3, (a3_sim, slope)
    fa_theory = (DAYS - N_SLOW) * c_usual * math.exp(-K_MAIN) + N_SLOW * c_usual * SLOW * math.exp(-SLOW * K_MAIN)
    fa_sim = main["false"] / STORES

    numbers = {
        "k": K_MAIN, "patrol": base, "alert": main, "example": example,
        "sales_per_store_day": c_usual,
        "alerts_usual": [tu, fu], "alerts_slow": [ts, fs],
        "false_per_day_usual": round(fu / STORES / (DAYS - N_SLOW), 3),
        "false_per_day_slow": round(fs / STORES / N_SLOW, 3),
        "A1": {k: {"sim": round(v["sim"], 4), "theory": round(v["theory"], 4)} for k, v in a1.items()},
        "A2": {"gaps_h": [int(g) // 60 for g in gaps], "theory_h": round(a2_theory, 2), "sim_h": a2_sim,
               "even_h": round(DAY / len(PATROL) / 2 / 60, 2)},
        "A3": {"theory_gaps": round(slope, 3), "sim_gaps": round(a3_sim, 2), "n": len(hi)},
        "false_alarms_per_store_4w": {"theory": round(fa_theory, 1), "sim": round(fa_sim, 1)},
        "false_per_day_theory": {"usual": round(c_usual * math.exp(-K_MAIN), 3),
                                 "slow": round(c_usual * SLOW * math.exp(-SLOW * K_MAIN), 3)},
        "slow_vs_usual_false_rate": round((fs / N_SLOW) / (fu / (DAYS - N_SLOW)), 1),
        "lost_ratio": round(main["lost_per_store_day"] / base["lost_per_store_day"], 2),
        "detect_ratio": round(main["detect_h"] / base["detect_h"], 2),
        "share_alert_detected": round(main["true"] / main["stockouts"], 3),
    }
    dump("numbers.json", numbers)
    # appendix A5 is an inline SVG table inside m-scroll in deck.html (SVG text is a figure, not body text); pasted as is
    cols = [("店", 20, "start"), ("欠品", 230, "end"), ("通知", 350, "end"), ("誤検知", 500, "end"),
            ("検知まで（時間）", 770, "end"), ("機会損失（個／日）", 1080, "end")]
    rh, W = 44, 1100
    H = rh * (len(store_rows) + 1) + 12
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="店ごとの結果の表">',
           f'  <g style="font-size:26px;fill:var(--fg)">']
    out.append('    <g style="font-weight:bold">' + "".join(
        f'<text x="{x}" y="32" text-anchor="{an}">{h}</text>' for h, x, an in cols) + '</g>')
    out.append(f'    <line x1="0" y1="{rh}" x2="{W}" y2="{rh}" style="stroke:var(--line);stroke-width:2"/>')
    for i, r in enumerate(store_rows, 1):
        y = rh * i + 32
        cells = [r["store"], r["stockouts"], r["alerts"], f'{r["false_pct"]} %',
                 f'{r["detect_patrol"]:.1f} → {r["detect_alert"]:.1f}', f'{r["lost_patrol"]:.0f} → {r["lost_alert"]:.0f}']
        step = {8: ' data-scroll-step="1"', 15: ' data-scroll-step="2"'}.get(i, "")
        out.append(f'    <g{step}>' + "".join(
            f'<text x="{x}" y="{y}" text-anchor="{an}">{c}</text>' for c, (_, x, an) in zip(cells, cols)) + '</g>')
    out += ['  </g>', '</svg>']
    (OUT / "stores-table.svg").write_text("\n".join(out) + "\n")
    assert all(r["detect_alert"] < r["detect_patrol"] and r["lost_alert"] < r["lost_patrol"] for r in store_rows)
    print(json.dumps(numbers, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
