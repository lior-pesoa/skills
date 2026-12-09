#!/usr/bin/env python3
"""Read how a Google update moved a site, with Bing as the control.

Takes Google's public list of ranking updates, picks one, and compares the
update window (begin to end, or to 3 days ago while it rolls out) with the
28 days before it. Daily averages, so the two periods can differ in length.

Standard library only. Data comes from files you export:

  --gsc-daily   Search Console > Performance > Export, the "Dates" sheet as CSV
                (Date, Clicks, Impressions, CTR, Position)
  --gsc-rows    or rows from the Search Console API as CSV with
                date, page, clicks, impressions, position (gives page groups)
  --pages-before / --pages-after
                or two "Pages" exports: one for the 28 days before, one for the
                update window (gives page groups without the API)
  --bing        Bing Webmaster Tools > Search Performance export as CSV
                (Date, Clicks, Impressions, ...), the control

  python3 update_impact.py --list
  python3 update_impact.py --update "December 2026 spam update" --gsc-daily Dates.csv --bing bing.csv
  python3 update_impact.py --gsc-rows rows.csv --groups groups.json --json out.json
"""
import argparse
import collections
import csv
import datetime as dt
import json
import re
import sys
import urllib.parse
import urllib.request

INCIDENTS = "https://status.search.google.com/incidents.json"
TODAY = dt.date.today()


def updates():
    req = urllib.request.Request(INCIDENTS, headers={"User-Agent": "spam-audit-skill"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    out = []
    for e in data:
        if not e.get("begin"):
            continue
        out.append({"name": e.get("external_desc", "").strip(),
                    "begin": dt.date.fromisoformat(e["begin"][:10]),
                    "end": dt.date.fromisoformat(e["end"][:10]) if e.get("end") else None,
                    "uri": "https://status.search.google.com/" + e.get("uri", "")})
    return sorted(out, key=lambda u: u["begin"], reverse=True)


def num(v):
    v = (v or "").strip().replace(",", "").replace("%", "")
    try:
        return float(v)
    except ValueError:
        return None


def parse_date(v):
    v = (v or "").strip()[:10]
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return dt.datetime.strptime(v, fmt).date()
        except ValueError:
            pass
    return None


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return [], {}
    cols = {}
    for c in rows[0]:
        lc = c.lower()
        for key, words in (("date", ["date", "day"]), ("page", ["page", "url", "top pages", "address"]),
                           ("clicks", ["click"]), ("impressions", ["impression"]),
                           ("position", ["position"])):
            if key not in cols and any(w in lc for w in words) and not (key == "page" and "date" in lc):
                cols[key] = c
    return rows, cols


def daily_series(path):
    """{date: (clicks, impressions, position)} from a daily export."""
    rows, c = read_csv(path)
    if "date" not in c:
        sys.exit(f"{path}: no date column found ({list(rows[0]) if rows else 'empty'})")
    out = {}
    for r in rows:
        d = parse_date(r[c["date"]])
        if d:
            out[d] = (num(r.get(c.get("clicks"), "")) or 0, num(r.get(c.get("impressions"), "")) or 0,
                      num(r.get(c.get("position"), "")) if "position" in c else None)
    return out


def period_avg(series, start, end):
    days = [series[d] for d in series if start <= d <= end]
    if not days:
        return None
    clicks = sum(x[0] for x in days) / len(days)
    imps = sum(x[1] for x in days) / len(days)
    w = [(x[2], x[1]) for x in days if x[2] is not None and x[1]]
    pos = sum(p * i for p, i in w) / sum(i for _, i in w) if w else None
    return {"days": len(days), "clicks": clicks, "impressions": imps, "position": pos}


def pct(a, b):
    return None if not a else (b - a) / a * 100


def fmt_pct(v):
    return "n/a" if v is None else f"{v:+.0f}%"


def group_of(url, rules):
    p = urllib.parse.urlparse(url).path.rstrip("/") or "/"
    if rules:
        return next((n for n, rx in rules if rx.search(p)), "other")
    segs = p.strip("/").split("/")
    return "home" if p == "/" else f"/{segs[0]}/" + ("*" if len(segs) > 1 else "")


def page_totals_from_rows(path, start, end):
    rows, c = read_csv(path)
    tot = collections.defaultdict(lambda: [0.0, 0.0, 0.0, set()])
    for r in rows:
        d = parse_date(r[c["date"]])
        if not d or not (start <= d <= end):
            continue
        t = tot[r[c["page"]]]
        clicks, imps = num(r[c["clicks"]]) or 0, num(r[c["impressions"]]) or 0
        t[0] += clicks
        t[1] += imps
        t[2] += (num(r.get(c.get("position"), "")) or 0) * imps
        t[3].add(d)
    days = max((end - start).days + 1, 1)
    return {p: {"clicks": v[0] / days, "impressions": v[1] / days,
                "position": v[2] / v[1] if v[1] else None} for p, v in tot.items()}


def page_totals_from_export(path, days):
    rows, c = read_csv(path)
    out = {}
    for r in rows:
        imps = num(r[c["impressions"]]) or 0
        out[r[c["page"]]] = {"clicks": (num(r[c["clicks"]]) or 0) / days, "impressions": imps / days,
                             "position": num(r.get(c.get("position"), "")) if "position" in c else None}
    return out


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="list Google's recent updates and exit")
    ap.add_argument("--update", help="update name (default: the latest one that has started)")
    ap.add_argument("--gsc-daily")
    ap.add_argument("--gsc-rows")
    ap.add_argument("--pages-before")
    ap.add_argument("--pages-after")
    ap.add_argument("--bing")
    ap.add_argument("--groups", help="JSON file: {group name: regex on the URL path}")
    ap.add_argument("--json", help="also write the numbers to this file")
    a = ap.parse_args()

    ups = updates()
    if a.list:
        for u in ups:
            print(f"{u['begin']} .. {str(u['end'] or 'rolling out'):11}  {u['name']}")
        return
    if a.update:
        match = [u for u in ups if a.update.lower() in u["name"].lower()]
        if not match:
            sys.exit(f"No update matching '{a.update}'. Run with --list.")
        up = match[0]
    else:
        up = next(u for u in ups if u["begin"] <= TODAY)

    begin = up["begin"]
    end = up["end"] or (TODAY - dt.timedelta(days=3))
    base_start, base_end = begin - dt.timedelta(days=28), begin - dt.timedelta(days=1)
    if not up["end"]:
        stage = "early (still rolling out: no conclusions, no changes)"
    elif TODAY < up["end"] + dt.timedelta(days=7):
        stage = f"early (rollout ended {up['end']}; first read on {up['end'] + dt.timedelta(days=7)})"
    elif TODAY < up["end"] + dt.timedelta(days=28):
        stage = f"first read (final read on {up['end'] + dt.timedelta(days=28)})"
    else:
        stage = "final read"
    # Search Console data lags about 2 days; never read past it.
    end = min(end, TODAY - dt.timedelta(days=3))
    if end < begin:
        print(f"{up['name']} began {begin}. Search Console data lags about 3 days, so there is nothing "
              f"to read before {begin + dt.timedelta(days=3)}. Run this again then.")
        return

    print(f"{up['name']}  ({begin} .. {up['end'] or 'rolling out'})  {up['uri']}")
    print(f"Baseline {base_start} .. {base_end}   Window {begin} .. {end}   Stage: {stage}\n")
    result = {"update": up["name"], "begin": str(begin), "end": str(up["end"]) if up["end"] else None,
              "window_end_used": str(end), "stage": stage}

    rules = [(n, re.compile(rx)) for n, rx in json.load(open(a.groups)).items()] if a.groups else None
    base_imps = None

    if a.gsc_daily or a.gsc_rows:
        if a.gsc_daily:
            series = daily_series(a.gsc_daily)
        else:
            rows, c = read_csv(a.gsc_rows)
            agg = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
            for r in rows:
                d = parse_date(r[c["date"]])
                if d:
                    imps = num(r[c["impressions"]]) or 0
                    agg[d][0] += num(r[c["clicks"]]) or 0
                    agg[d][1] += imps
                    agg[d][2] += (num(r.get(c.get("position"), "")) or 0) * imps
            series = {d: (v[0], v[1], v[2] / v[1] if v[1] else None) for d, v in agg.items()}
        b, w = period_avg(series, base_start, base_end), period_avg(series, begin, end)
        if b and w:
            base_imps = b["impressions"] * b["days"]
            dpos = (w["position"] - b["position"]) if (w["position"] and b["position"]) else None
            print("Google, daily average      baseline    window   change")
            print(f"  clicks                  {b['clicks']:>8.1f}  {w['clicks']:>8.1f}   {fmt_pct(pct(b['clicks'], w['clicks']))}")
            print(f"  impressions             {b['impressions']:>8.1f}  {w['impressions']:>8.1f}   {fmt_pct(pct(b['impressions'], w['impressions']))}")
            if dpos is not None:
                print(f"  position (lower=better) {b['position']:>8.1f}  {w['position']:>8.1f}   {dpos:+.1f}")
            result["google"] = {"baseline": b, "window": w, "impressions_pct": pct(b["impressions"], w["impressions"]),
                                "clicks_pct": pct(b["clicks"], w["clicks"]), "position_change": dpos}
        else:
            print("Google: the export doesn't cover both the baseline and the window. Export at least "
                  f"{base_start} to {end}.")

    if a.bing:
        bs = daily_series(a.bing)
        b, w = period_avg(bs, base_start, base_end), period_avg(bs, begin, end)
        if b and w:
            print(f"\nBing (control) impressions {b['impressions']:>8.1f}  {w['impressions']:>8.1f}   "
                  f"{fmt_pct(pct(b['impressions'], w['impressions']))}")
            result["bing"] = {"impressions_pct": pct(b["impressions"], w["impressions"]),
                              "clicks_pct": pct(b["clicks"], w["clicks"])}
            g = result.get("google", {}).get("impressions_pct")
            bp = result["bing"]["impressions_pct"]
            if g is not None and bp is not None:
                gap = g - bp
                result["google_minus_bing"] = gap
                print(f"Google minus Bing: {gap:+.0f} points"
                      + ("  (Google moved and Bing didn't: Google's re-ranking)" if abs(gap) >= 15 else ""))
        else:
            print("\nBing: the export doesn't cover both periods.")

    before = after = None
    if a.gsc_rows:
        before = page_totals_from_rows(a.gsc_rows, base_start, base_end)
        after = page_totals_from_rows(a.gsc_rows, begin, end)
    elif a.pages_before and a.pages_after:
        before = page_totals_from_export(a.pages_before, 28)
        after = page_totals_from_export(a.pages_after, (end - begin).days + 1)
    if before is not None:
        groups = collections.defaultdict(lambda: [0.0, 0.0, 0])
        for p in set(before) | set(after):
            g = group_of(p, rules)
            groups[g][0] += before.get(p, {}).get("impressions", 0)
            groups[g][1] += after.get(p, {}).get("impressions", 0)
            groups[g][2] += 1
        print("\nBy page group, impressions per day   baseline   window   change   pages")
        rows = sorted(groups.items(), key=lambda kv: -kv[1][0])
        for g, (x, y, n) in rows:
            print(f"  {g[:34]:34} {x:>9.1f} {y:>8.1f}   {fmt_pct(pct(x, y)):>6}   {n:>5}")
        result["groups"] = {g: {"baseline": x, "window": y, "pct": pct(x, y), "pages": n} for g, (x, y, n) in rows}

        moves = []
        for p in set(before) | set(after):
            x, y = before.get(p, {}), after.get(p, {})
            dpos = (y["position"] - x["position"]) if x.get("position") and y.get("position") else None
            moves.append((y.get("impressions", 0) - x.get("impressions", 0), p, dpos))
        moves.sort()
        losers = [m for m in moves if m[0] < 0][:5]
        winners = [m for m in moves[::-1] if m[0] > 0][:5]
        show = lambda m: f"  {m[0]:+8.1f}/day  pos {'n/a' if m[2] is None else f'{m[2]:+.1f}':>5}  {m[1]}"
        print("\nBiggest losers")
        for m in losers or [(0, "none", None)]:
            print(show(m))
        print("Biggest winners")
        for m in winners or [(0, "none", None)]:
            print(show(m))
        result["losers"] = [{"page": m[1], "impressions_per_day": m[0], "position_change": m[2]} for m in losers]
        result["winners"] = [{"page": m[1], "impressions_per_day": m[0], "position_change": m[2]} for m in winners]

    if base_imps is not None and base_imps < 500:
        print(f"\nOnly {base_imps:.0f} impressions in the baseline: too few to call. Verdict: unclear.")
        result["verdict_hint"] = "unclear"
    if a.json:
        with open(a.json, "w") as f:
            json.dump(result, f, indent=1, default=str)


if __name__ == "__main__":
    run()
