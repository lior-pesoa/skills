# Report format

Write `spam-audit-<YYYY-MM-DD>.md` in the work folder. Plain words, numbers over adjectives. Every verdict carries its evidence.

```markdown
# Spam audit: example.com, <date>

**Headline:** 40 city pages shared most of their text; noindexed the 34 without local content of their own, the rest of the site is clean.

Read: 120 pages (0 errors, 0 already noindex). Googlebot check: 10 pages, all match.
Update context: <update name>, <begin> to <end or "rolling out">.

## Verdicts

Groups: city pages (40), service pages (8), glossary (30), guides (12), tools (4), locale homes (6), hubs and legal (20).

| Policy | city pages | services | glossary | guides | tools | locales | hubs |
|---|---|---|---|---|---|---|---|
| Scaled content | **fail** | fine | risk | fine | fine | fine | fine |
| Doorway | **fail** | fine | n/a | n/a | n/a | fine | n/a |
| Misleading functionality | n/a | n/a | n/a | n/a | fine | n/a | n/a |
| Keyword stuffing | risk | fine | fine | fine | fine | fine | fine |
| Hidden text, cloaking | fine | fine | fine | fine | fine | fine | fine |
| Redirects, links | fine | fine | fine | fine | fine | fine | fine |
| Scraping, affiliation | fine | fine | fine | fine | fine | fine | fine |
| Trust | fine | fine | fine | fine | fine | fine | flag |

## Evidence

1. **Scaled content.** <pages per week, the spike if any, median words and unique phrases per group, the 5 pages read and what each gives a reader>
2. **Doorway.** <the swap-the-name test per set, share of sitemap>
3. ... one paragraph per policy

## Near-duplicate pairs

<count per group, then the top 10 with scores and URLs; the full list is in pairs.csv>

## Fixes

<with --fix: per group, the policy, the evidence, the change, how it was checked, the branch or PR>
<without --fix: per group, the fix to make and where in the code it lives>

## Frozen templates

<template, why, what clears it>

## Flags for the owner

<testimonials, reviews, brand claims you couldn't verify; nothing changed>

## Not checked

<what you couldn't check and why: IP cloaking, client-rendered pages, exact-phrase search, dev server>
```

Headline examples:
- "14 city pages were 80% the same text; merged 9 into their region page, rest clean"
- "All 300 pages read; no fails and no near-duplicates. One risk: 150 tool pages in one launch week, so no new tool pages until the next audit"
- "The site says the app works offline in 6 places; it needs a connection to sync"

Impact read, one block per update:

```markdown
## <update name> (<begin> to <end>), first read

Google impressions -4% a day against the 28 days before, position +0.3, clicks -2%. Bing -3%.
Groups: guides +6%, tools -1%, city pages -38% (noindexed during the window, expected).
Losers share: <pattern>. Winners share: <pattern>.
Verdict at the final read on <end + 28 days>.
```
