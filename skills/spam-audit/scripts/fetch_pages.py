#!/usr/bin/env python3
"""Fetch a site's pages and save the main text of each one.

Finds the sitemap from robots.txt (or /sitemap.xml), fetches every URL with a
normal browser User-Agent at one request a second, and saves the main content
(no nav, header, footer, scripts) as plain text. Then it fetches a spread of
pages again as Googlebot and compares the two texts, to catch cloaking.

Standard library only.

  python3 fetch_pages.py https://example.com --out ./spam-audit/pages
  python3 fetch_pages.py https://example.com --out DIR --urls more-urls.txt
  python3 fetch_pages.py https://example.com --out DIR --max 300 --googlebot 10

Writes to DIR:
  <slug>.txt        main text of each page
  <slug>.gb.txt     main text as Googlebot saw it (for the Googlebot sample)
  meta.json         per URL: status, final URL, words, title, description,
                    noindex, canonical, sitemap lastmod, Googlebot similarity
"""
import argparse
import gzip
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
GOOGLEBOT_UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
LOCALE_RE = re.compile(r"^[a-z]{2}(?:[-_][a-zA-Z]{2,4})?$")


def get(url, ua, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read()
        if url.endswith(".gz") or r.headers.get("Content-Encoding") == "gzip":
            try:
                body = gzip.decompress(body)
            except OSError:
                pass
        return r.status, r.geturl(), body.decode("utf-8", "replace")


def sitemap_urls(site):
    """Return {url: lastmod} from robots.txt sitemaps, or /sitemap.xml."""
    roots = []
    try:
        _, _, robots = get(urllib.parse.urljoin(site, "/robots.txt"), BROWSER_UA)
        roots = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots)
    except Exception:
        pass
    if not roots:
        roots = [urllib.parse.urljoin(site, "/sitemap.xml")]
    found, seen, queue = {}, set(), list(roots)
    while queue:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            _, _, xml = get(sm, BROWSER_UA)
        except Exception as e:
            print(f"sitemap failed: {sm} ({e})", file=sys.stderr)
            continue
        if "<sitemapindex" in xml:
            queue += [html.unescape(u) for u in re.findall(r"(?is)<sitemap>.*?<loc>\s*(.*?)\s*</loc>", xml)]
            continue
        for block in re.findall(r"(?is)<url>(.*?)</url>", xml):
            loc = re.search(r"(?is)<loc>\s*(.*?)\s*</loc>", block)
            if not loc:
                continue
            mod = re.search(r"(?is)<lastmod>\s*(.*?)\s*</lastmod>", block)
            found[html.unescape(loc.group(1))] = mod.group(1)[:10] if mod else ""
    return found


def main_text(page):
    page = re.sub(r"(?is)<(script|style|noscript|svg|template)[^>]*>.*?</\1>", " ", page)
    m = re.search(r"(?is)<main[^>]*>(.*)</main>", page) or re.search(r"(?is)<article[^>]*>(.*)</article>", page)
    body = m.group(1) if m else (re.search(r"(?is)<body[^>]*>(.*)</body>", page) or [None, page])[1]
    body = re.sub(r"(?is)<(header|footer|nav|aside)[^>]*>.*?</\1>", " ", body)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", text).strip()


def slug(url, host):
    p = urllib.parse.urlparse(url)
    s = (p.path.strip("/") or "home") + (("?" + p.query) if p.query else "")
    s = re.sub(r"[^A-Za-z0-9._-]+", "__", s)
    return s if p.netloc == host else re.sub(r"[^A-Za-z0-9]+", "_", p.netloc) + "__" + s


def first_segment(url):
    seg = urllib.parse.urlparse(url).path.strip("/").split("/")[0]
    return seg if LOCALE_RE.match(seg) else ""


def shingles(text, n=5):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def jaccard(a, b):
    A, B = shingles(a), shingles(b)
    if not A and not B:
        return 1.0
    return len(A & B) / len(A | B) if (A or B) else 0.0


def sample(urls, max_urls):
    """All non-locale URLs, plus an even sample of each locale folder."""
    if len(urls) <= max_urls:
        return urls
    base = [u for u in urls if not first_segment(u)]
    locales = {}
    for u in urls:
        loc = first_segment(u)
        if loc:
            locales.setdefault(loc, []).append(u)
    room = max(max_urls - len(base), 0)
    total_loc = sum(len(v) for v in locales.values()) or 1
    picked = list(base)
    for loc, us in sorted(locales.items()):
        k = max(1, round(len(us) * min(0.2, room / total_loc)))
        step = max(1, len(us) // k)
        picked += us[::step][:k]
    print(f"{len(urls)} URLs: kept {len(base)} non-locale pages and sampled {len(picked) - len(base)} "
          f"from {len(locales)} locale folders", file=sys.stderr)
    return picked


def spread(urls, n):
    """Pick n URLs spread across first path segments."""
    by = {}
    for u in urls:
        by.setdefault(urllib.parse.urlparse(u).path.strip("/").split("/")[0], []).append(u)
    out, i = [], 0
    while len(out) < min(n, len(urls)):
        for us in by.values():
            if i < len(us) and len(out) < n:
                out.append(us[i])
        i += 1
    return out


def run():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", help="site root, e.g. https://example.com")
    ap.add_argument("--out", required=True, help="folder for the page texts")
    ap.add_argument("--urls", help="file with extra URLs, one per line (pages missing from the sitemap)")
    ap.add_argument("--max", type=int, default=300, help="above this, sample locale folders (default 300)")
    ap.add_argument("--googlebot", type=int, default=10, help="pages to refetch as Googlebot (default 10)")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1)")
    a = ap.parse_args()

    site = a.site.rstrip("/") + "/"
    host = urllib.parse.urlparse(site).netloc
    os.makedirs(a.out, exist_ok=True)

    lastmod = sitemap_urls(site)
    urls = list(lastmod)
    if a.urls:
        for line in open(a.urls):
            u = line.strip()
            if u and not u.startswith("#") and u not in lastmod:
                urls.append(u)
                lastmod[u] = ""
    if not urls:
        sys.exit("No URLs found. Pass --urls with a list of pages.")
    print(f"{len(urls)} URLs from the sitemap and --urls", file=sys.stderr)
    urls = sample(urls, a.max)

    meta = {}
    for i, u in enumerate(urls, 1):
        try:
            status, final, page = get(u, BROWSER_UA)
        except Exception as e:
            meta[u] = {"error": str(e)}
            print(f"[{i}/{len(urls)}] ERROR {u} {e}", file=sys.stderr)
            time.sleep(a.delay)
            continue
        s = slug(u, host)
        text = main_text(page)
        with open(os.path.join(a.out, s + ".txt"), "w") as f:
            f.write(text)
        title = re.search(r"(?is)<title[^>]*>(.*?)</title>", page)
        desc = re.search(r'(?is)<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', page)
        canon = re.search(r'(?is)<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']*)', page)
        robots = re.search(r'(?is)<meta[^>]+name=["\'](?:robots|googlebot)["\'][^>]+content=["\']([^"\']*)', page)
        meta[u] = {
            "slug": s, "status": status, "final": final, "words": len(text.split()),
            "title": html.unescape(title.group(1).strip()) if title else "",
            "description": html.unescape(desc.group(1)) if desc else "",
            "canonical": canon.group(1) if canon else "",
            "noindex": bool(robots and "noindex" in robots.group(1).lower()),
            "lastmod": lastmod.get(u, ""),
        }
        print(f"[{i}/{len(urls)}] {status} {meta[u]['words']:>5}w {u}", file=sys.stderr)
        time.sleep(a.delay)

    ok = [u for u, m in meta.items() if m.get("status") == 200]
    for u in spread(ok, a.googlebot):
        try:
            status, _, page = get(u, GOOGLEBOT_UA)
            gb = main_text(page)
            with open(os.path.join(a.out, meta[u]["slug"] + ".gb.txt"), "w") as f:
                f.write(gb)
            with open(os.path.join(a.out, meta[u]["slug"] + ".txt")) as f:
                meta[u]["googlebot_similarity"] = round(jaccard(f.read(), gb), 3)
            meta[u]["googlebot_status"] = status
        except Exception as e:
            meta[u]["googlebot_error"] = str(e)
        time.sleep(a.delay)

    with open(os.path.join(a.out, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)

    errors = [u for u, m in meta.items() if "error" in m]
    gb = {u: m["googlebot_similarity"] for u, m in meta.items() if "googlebot_similarity" in m}
    print(f"\nFetched {len(ok)} pages, {len(errors)} errors, "
          f"{sum(1 for m in meta.values() if m.get('noindex'))} already noindex.")
    print(f"Googlebot check on {len(gb)} pages: "
          + (", ".join(f"{u} {s}" for u, s in gb.items() if s < 0.9) or "all match the browser fetch (>= 0.9)"))
    print(f"Saved to {a.out}/meta.json")


if __name__ == "__main__":
    run()
