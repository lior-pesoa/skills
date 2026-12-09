#!/usr/bin/env python3
"""Group pages by template and find near-duplicates, thin pages and stuffing.

Reads the folder written by fetch_pages.py. Groups URLs by their path shape
(or by your own regexes), strips sentences that repeat across most templates
(site chrome), then compares every pair of pages inside each group with
Jaccard similarity on 5-word shingles.

Standard library only.

  python3 near_dupes.py ./spam-audit/pages
  python3 near_dupes.py DIR --groups groups.json --threshold 0.5

groups.json maps a group name to a regex on the URL path, checked in order:
  {"city pages": "^/locations/[^/]+$", "guides": "^/guides/"}

Writes DIR/analysis.json and DIR/pairs.csv, and prints a summary per group.
"""
import argparse
import collections
import csv
import datetime
import itertools
import json
import os
import re
import statistics
import urllib.parse

LOCALE_RE = re.compile(r"^[a-z]{2}(?:[-_][a-zA-Z]{2,4})?$")


def shingles(text, n=5):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 4]


def path_of(url):
    return urllib.parse.urlparse(url).path.rstrip("/") or "/"


def auto_groups(urls):
    """Group by path shape: keep a segment literal when few values occur there."""
    buckets = collections.defaultdict(list)
    for u in urls:
        segs = path_of(u).strip("/").split("/") if path_of(u) != "/" else []
        buckets[(segs[0] if segs else "", len(segs))].append((u, segs))
    out = {}
    for (first, depth), items in buckets.items():
        if depth == 0:
            for u, _ in items:
                out[u] = "home"
            continue
        # The first segment names the section. After it, a segment with more than
        # two values is a variable (country, month, slug), so it becomes "*".
        literal = [True] + [len({segs[i] for _, segs in items}) <= 2 for i in range(1, depth)]
        for u, segs in items:
            shape = "/" + "/".join(s if literal[i] else "*" for i, s in enumerate(segs))
            if LOCALE_RE.match(segs[0]) and depth == 1:
                shape = "/<locale>"
            out[u] = shape
    return out


def regex_groups(urls, spec):
    rules = [(name, re.compile(rx)) for name, rx in spec.items()]
    out = {}
    for u in urls:
        p = path_of(u)
        out[u] = next((name for name, rx in rules if rx.search(p)), "other")
    return out


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", help="folder written by fetch_pages.py")
    ap.add_argument("--groups", help="JSON file: {group name: regex on the URL path}")
    ap.add_argument("--threshold", type=float, default=0.5, help="Jaccard score that counts as near-duplicate (default 0.5)")
    ap.add_argument("--thin", type=int, default=300, help="words of non-boilerplate text below which a page is thin (default 300)")
    a = ap.parse_args()

    meta = json.load(open(os.path.join(a.dir, "meta.json")))
    texts = {}
    for u, m in meta.items():
        f = os.path.join(a.dir, m.get("slug", "") + ".txt")
        if m.get("status") == 200 and os.path.exists(f):
            texts[u] = open(f).read()

    group_of = regex_groups(texts, json.load(open(a.groups))) if a.groups else auto_groups(texts)
    groups = collections.defaultdict(list)
    for u, g in group_of.items():
        groups[g].append(u)

    # Boilerplate: a sentence found in more than half of the groups (with 3+ groups) is site chrome.
    sent_groups = collections.defaultdict(set)
    for u, t in texts.items():
        for s in set(sentences(t)):
            sent_groups[s].add(group_of[u])
    n_groups = len(groups)
    boiler = {s for s, gs in sent_groups.items() if n_groups >= 3 and len(gs) > n_groups / 2}

    clean = {}
    for u, t in texts.items():
        for s in boiler:
            t = t.replace(s, " ")
        clean[u] = re.sub(r"\s+", " ", t).strip()
    sh = {u: shingles(t) for u, t in clean.items()}

    def jac(x, y):
        A, B = sh[x], sh[y]
        return len(A & B) / len(A | B) if A and B else 0.0

    pairs, summary = [], {}
    for g, us in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        n_pairs, high, best = 0, 0, 0.0
        for x, y in itertools.combinations(sorted(us), 2):
            j = jac(x, y)
            n_pairs += 1
            best = max(best, j)
            if j >= a.threshold:
                high += 1
                pairs.append((round(j, 3), g, x, y))
        words = [len(clean[u].split()) for u in us]
        # 5-grams on this page that no other page in the group has
        uniq = []
        for u in us:
            others = set().union(*(sh[o] for o in us if o != u)) if len(us) > 1 else set()
            uniq.append(len(sh[u] - others))
        thin = sorted(path_of(u) for u in us if len(clean[u].split()) < a.thin)
        summary[g] = {
            "pages": len(us), "share_of_site": round(len(us) / max(len(texts), 1), 3),
            "median_words": int(statistics.median(words)), "median_unique_5grams": int(statistics.median(uniq)),
            "pairs": n_pairs, "pairs_over_threshold": high, "max_jaccard": round(best, 3),
            "thin_pages": len(thin), "thin_examples": thin[:5],
            "noindex": sum(1 for u in us if meta[u].get("noindex")),
        }

    # Cross-group pairs: a template copied under two paths.
    cross = []
    for x, y in itertools.combinations(texts, 2):
        if group_of[x] != group_of[y]:
            j = jac(x, y)
            if j >= a.threshold:
                cross.append((round(j, 3), f"{group_of[x]} | {group_of[y]}", x, y))
    pairs += cross

    # Keyword stuffing: the most repeated 3-word phrase per 1,000 words.
    stuffing = []
    for u, t in clean.items():
        w = re.findall(r"\w+", t.lower())
        if len(w) < 80:
            continue
        # Skip phrases with no real word in them (table rows such as "16 c 61").
        tri = collections.Counter(" ".join(w[i:i + 3]) for i in range(len(w) - 2)
                                  if any(len(t) >= 3 and t.isalpha() for t in w[i:i + 3]))
        if not tri:
            continue
        phrase, count = tri.most_common(1)[0]
        per_k = count * 1000 / len(w)
        if per_k > 8 and count >= 5:
            stuffing.append({"url": u, "phrase": phrase, "count": count, "per_1000_words": round(per_k, 1)})
    stuffing.sort(key=lambda r: -r["per_1000_words"])

    # Publish dates from the sitemap (often the build date, so confirm with git log).
    weeks = collections.Counter()
    for u in texts:
        d = meta[u].get("lastmod", "")
        if re.match(r"\d{4}-\d{2}-\d{2}", d):
            y, m_, dd = map(int, d[:10].split("-"))
            iso = datetime.date(y, m_, dd).isocalendar()
            weeks[f"{iso[0]}-W{iso[1]:02d}"] += 1

    pairs.sort(key=lambda p: -p[0])
    with open(os.path.join(a.dir, "pairs.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["jaccard", "group", "url_a", "url_b"])
        wr.writerows(pairs)
    with open(os.path.join(a.dir, "analysis.json"), "w") as f:
        json.dump({"threshold": a.threshold, "boilerplate_sentences": len(boiler), "groups": summary,
                   "group_of": group_of, "cross_group_pairs": len(cross), "stuffing": stuffing,
                   "sitemap_lastmod_per_week": dict(sorted(weeks.items()))}, f, indent=1)

    print(f"{len(texts)} pages in {len(groups)} groups; {len(boiler)} boilerplate sentences removed before scoring\n")
    print(f"{'group':40} {'pages':>5} {'site%':>5} {'words':>5} {'uniq':>5} {'pairs>=t':>12} {'max':>5} {'thin':>4}")
    singles = [g for g, s in summary.items() if s["pages"] == 1]
    for g, s in summary.items():
        if s["pages"] == 1:
            continue
        print(f"{g[:40]:40} {s['pages']:>5} {s['share_of_site'] * 100:>4.0f}% {s['median_words']:>5} "
              f"{s['median_unique_5grams']:>5} {s['pairs_over_threshold']:>5}/{s['pairs']:<6} "
              f"{s['max_jaccard']:>5} {s['thin_pages']:>4}")
    if singles:
        print(f"{len(singles)} single pages (hubs, tools, legal): {', '.join(singles[:12])}"
              + (" ..." if len(singles) > 12 else ""))
    print(f"\nTop pairs (Jaccard >= {a.threshold}):")
    for j, g, x, y in pairs[:15]:
        print(f"  {j:.2f}  {path_of(x)}  ~  {path_of(y)}   [{g}]")
    if not pairs:
        print("  none")
    print(f"Cross-group pairs: {len(cross)}")
    if stuffing:
        print("\nRepeated phrases (more than 8 per 1,000 words):")
        for r in stuffing[:10]:
            print(f"  {r['per_1000_words']:>5}  \"{r['phrase']}\" x{r['count']}  {path_of(r['url'])}")
    if weeks:
        print("\nPages per week by sitemap lastmod (check against git log; lastmod is often the build date):")
        for wk, c in sorted(weeks.items())[-13:]:
            print(f"  {wk}  {c}")
    print(f"\nWrote {a.dir}/analysis.json and {a.dir}/pairs.csv")


if __name__ == "__main__":
    run()
