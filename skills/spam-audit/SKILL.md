---
name: spam-audit
description: Audit a website against Google's spam policies before a spam update hits it, and read what an update did to it afterwards. Fetches every page, groups pages by template, scores near-duplicates, checks doorway sets, tool claims, keyword stuffing, cloaking, redirects, paid links and copied text, and gives a verdict per policy and template group with the evidence. With --fix it ships the fixes in the user's repo (merge near-duplicates with 301s, noindex a swapped-name template, make tool claims true, de-stuff FAQs, mark paid links). Impact mode compares Search Console data for an update's window with the 28 days before, using Bing as the control. Use it when someone worries that AI-written or templated pages will be hit, asks whether their site is safe for a Google spam or core update, has many city, country, "X for Y" or programmatic pages, saw traffic drop after an update, or says "spam audit", "scaled content abuse" or "doorway pages", even if they never name the policy.
---

# Spam audit

Find what Google's spam policies would punish on a site before an update does, fix it in the template it comes from, and read each update's effect on the site afterwards.

## The rule this skill works from

Google's spam policies judge value and volume, not the tool that wrote the page. Scaled content abuse is "creating large amounts of unoriginal content that provides little to no value to users, no matter how it's created", and the policy names "using generative AI tools or other similar tools to generate many pages without adding value for users" as one example ([spam policies](https://developers.google.com/search/docs/essentials/spam-policies)). Doorway abuse covers "pages targeted at specific regions or cities" that funnel users along and "substantially similar pages" that sit closer to search results than to a real page.

After a spam update, recovery takes "a period of months" once a site fixes its problems ([spam updates](https://developers.google.com/search/docs/ranking/spam-updates)). So an audit is worth most before an update and much less after one.

If you can fetch web pages, read both Google pages at the start of a run and prefer them over this file where they differ. They were last checked for this skill on 2026-12-09.

## Modes

```
/spam-audit https://example.com                    # audit and report, changes nothing
/spam-audit https://example.com --repo ../site     # also read the source to explain what it finds
/spam-audit https://example.com --repo ../site --fix   # report, then a branch with the fixes
/spam-audit impact                                 # read the latest Google update's effect
/spam-audit impact "December 2026 spam update"     # a named update
```

## Setup

Gather before asking. Look in the repo, the conversation and the site itself first. Ask only for what you can't find, in one message:

1. **Site URL.** Required.
2. **Local repo path.** Optional. Needed for `--fix`, and it helps explain why a template repeats (one component, one data file).
3. **Search Console data.** Optional for the audit, needed for impact mode. Use a Search Console MCP server or the API if one is connected. Otherwise ask for an export from Search Console > Performance: the Dates sheet as CSV, and for page groups either API rows (date, page, clicks, impressions, position) or two Pages exports (28 days before the update, and the update window).
4. **Bing Webmaster Tools export.** Optional. The control for impact mode: Google moved and Bing didn't means Google re-ranked the site.

Work in a folder outside the repo (a scratch or temp folder). Never read the page dumps into context in bulk. The scripts summarise them; open single pages only when you read them as a person would.

## Audit

### 1. Fetch

```
python3 scripts/fetch_pages.py https://example.com --out <work>/pages
```

It reads the sitemap from robots.txt (or `/sitemap.xml`), fetches every page at one request a second with a browser User-Agent, saves the main text of each page, and refetches 10 pages spread across sections as Googlebot to compare. Over 300 URLs it keeps every non-locale page and samples 20% of each locale folder. Pass `--urls file.txt` for pages the sitemap misses (orphans, pages you suspect, pages already noindexed that still get links).

Report how many pages it read, how many failed, and how many were already noindex.

### 2. Group by template

```
python3 scripts/near_dupes.py <work>/pages
```

It groups URLs by path shape, strips sentences shared across most templates (site chrome), and for each group prints pages, share of the site, median words, median unique 5-word phrases, pairs at Jaccard 0.5 or more on 5-word shingles, the highest score, and thin pages (under 300 words that aren't boilerplate). It also lists the most repeated 3-word phrase per page and pages per week by sitemap `lastmod`.

Check the groups make sense. If the path shape mixes two templates, or splits one, write a `groups.json` (`{"group name": "regex on the path"}`) and run it again with `--groups`. Typical groups: guides, tools, compare or list pages, country / city / destination sets, "X for Y" sets, glossary, locale copies, hubs, legal and about.

Get publish dates from git when there's a repo (sitemap `lastmod` is often the build date):

```
git log --diff-filter=A --format='%ad' --date=format:'%G-W%V' -- <content folder> | sort | uniq -c
```

### 3. Look: one verdict per policy and group

Give each policy a verdict for each group: `fine`, `risk` or `fail`, with the evidence in numbers or quotes. `risk` means it could become a problem if it grows or isn't watched; `fail` means it matches what the policy describes today.

1. **Scaled content abuse.** Pages per week over the last 90 days and whether it spiked. Near-duplicate pairs within each group. Thin pages, except tools where the tool is the content. Then read 5 pages yourself, the newest guides and the biggest templated group, and ask: what does this page give that the top results don't? A working tool, original data or calculations, worked examples, first-hand product steps, sourced facts brought together in one place. "A rewritten summary of what already ranks" is `fail`.
2. **Doorway abuse.** Every country, city, destination, "X for Y" or other set built from one template: does each page carry substance the others don't (local facts, prices, laws, rules, data), or only a swapped name? A set where most pages are the same text with a swapped name is `fail`, and a set that is a large share of the sitemap makes it worse. Translated locales are fine when hreflang is right and the copy is a real translation, not a machine copy with English left in.
3. **Misleading functionality.** Every tool, calculator, generator or checker: does it do what its title and description say, with no signup or payment the page doesn't mention? A "tool" that is a form leading to an app store is `fail`. Check claims such as "free", "no account", "private" and "nothing leaves your browser" against the code or a real run. Check features the site claims across pages, footers and structured data too, such as an app on a store it isn't on yet.
4. **Keyword stuffing.** The main query repeated unnaturally, keyword or place-name lists, FAQ entries that restate one question with a different number or place.
5. **Hidden text and cloaking.** Text hidden by default that isn't a real UI pattern (tabs, accordions and menus are fine). The Googlebot comparison from step 1: a page under 0.9 similarity needs a look. This only catches User-Agent cloaking, not cloaking by IP address; say so in the report.
6. **Sneaky redirects and link spam.** Redirects (server config, middleware, `/go/` routes) that send people somewhere other than where the link says. Paid, affiliate or swapped links without `rel="sponsored"` or `nofollow`. Footer blocks of links to unrelated sites. Scripts that rewrite browser history so the back button doesn't return the user (back button hijacking, often from ad code).
7. **Scraping and thin affiliation.** Take 10 distinctive sentences from the newest pages and compare them with the pages they cite or the top results for their topic. Long copied passages are `fail`. Affiliate pages that add nothing to the merchant's own text are `fail`.
8. **Trust.** Does the site say who's behind it (about page, contact)? Are facts sourced? Are reviews and testimonials real and attributable? A testimonial you can't verify is a flag for the owner, never something you change.

Read [references/policies.md](references/policies.md) for the edge cases of each policy and [references/examples.md](references/examples.md) for what `fail`, `risk` and `fine` looked like on real sites.

### 4. Decide the fixes

Fix the template, not the page. One fix per template group, riskiest first. A noindex rule on a 50-page template is one fix; editing 50 pages by hand is not.

| Finding | Fix |
|---|---|
| Near-duplicates in a group | Merge into the best page with a 301 and fold in anything unique. Or add the substance that makes each page different, when it exists and can be sourced. |
| Swapped-name doorway set | `noindex, follow` the pages without their own substance, drop them from the sitemap, keep them live and linked for visitors. A page earns indexing back when it gets real, sourced content of its own. |
| Thin page with no unique value | Rework it so it answers the question better than what ranks. If it can't, noindex it or 301 it to the page that does the job. |
| Tool or feature claim that isn't true | Fix the tool, or change the claim to what it does today. Make claims about unreleased things depend on the real thing existing (show a platform only when its store link exists). |
| Stuffed FAQ or repeated phrase | Merge restated questions into one entry; rewrite the repetition. |
| Hidden text, cloaking, sneaky redirect | Fix in place. |
| Paid or affiliate link | Add `rel="sponsored"`. |
| Risky template that isn't failing yet | Freeze it: no new pages of that template until the fixes ship and the next audit clears it. Don't delete it. |

Never do these:
- **Remove or noindex a page because its traffic is low.** This audit is about value to a reader. Say why a page fails its reader, not its numbers.
- **Remove translated locales on a young domain.** Low traffic on a new locale is normal.
- **Invent local facts, prices, laws, reviews or data** to make a templated page look unique. Unsourced substance is worse than a noindex.
- **Change testimonials, reviews, author names or brand claims.** Flag them to the owner.
- **Restructure the site while an update is rolling out**, or in the weeks a site-wide drop is still settling. Fix what fails; save merges of whole sections for after.

### 5. Fix (only with `--fix`)

Work on a new branch in the user's repo (`spam-audit-<date>`), never on the default branch. For each fix group:
- Make the change in the template, data file or config it comes from.
- Every 301 also updates the sitemap, internal links and any `llms.txt`.
- Build. Then check the result on the dev server or a preview: robots meta on a fixed and an unfixed page, the sitemap count, the redirect target.
- If the dev server won't start (missing environment variables, a database it can't reach), say so, check what you can from the build output and the source, and list what must be checked on production after the merge.

Commit per fix group. Open a pull request only if the user asked for one; pushing is the user's call. The PR body lists, per group: the policy, the evidence and the fix.

### 6. Report

Write `spam-audit-<date>.md` in the work folder using [references/report.md](references/report.md): a one-line headline, the policy × group verdict table, evidence per policy, the near-duplicate pairs, what shipped (or what to fix, without `--fix`), what's frozen, and what you couldn't check and why. Then give the user the headline, the fails and the path to the report.

## Impact mode

Read what a Google update did to the site. Applies to core, spam, reviews and any other update on Google's status page.

```
python3 scripts/update_impact.py --list
python3 scripts/update_impact.py --update "spam update" --gsc-daily Dates.csv --bing bing.csv \
    [--gsc-rows rows.csv | --pages-before before.csv --pages-after after.csv] [--groups groups.json]
```

It pulls Google's update list from `https://status.search.google.com/incidents.json` (public, no key), takes the update's `begin` and `end`, and compares daily averages in the window (begin to end, or to 3 days ago while it rolls out) with the 28 days before. Site clicks, impressions and average position; Bing over the same days; then page groups and the five biggest winning and losing pages.

When to read, and what you may conclude:
- **While it rolls out, and in the 7 days after:** an early read. One line, no conclusions, no changes.
- **End + 7 days:** first read. Name the losing pattern: what the losers share (template, age, length, topic) against the winners.
- **End + 28 days:** final read and verdict: `hit`, `gained`, `neutral`, or `unclear` when the baseline had under about 500 impressions.

What to do with it:
- A Google-only fall of 20% or more at the first read of a **spam** update, or a fall concentrated in one page group at any update: run the audit now.
- A core update loss: the losing pages are candidates for a rewrite, with the pattern attached. It is not a spam finding.
- Pages younger than 28 days are still settling. Report them on their own.
- If impressions fell to near zero, ask the user to check Search Console > Security & Manual Actions > Manual actions. A manual action needs a reconsideration request, not a wait.

## Fallbacks

- **No sitemap:** ask for a URL list, or crawl from the homepage's internal links to two levels and say the list may be incomplete.
- **The site blocks the fetch (403, a bot challenge):** slow down with `--delay 3`. If it still fails, ask for a URL list and the rendered HTML, or use a browser tool if you have one. Don't get around a bot block.
- **Pages render client-side** (main text near zero words on pages that look full in a browser): the HTML fetch can't see them. Read them with a browser tool, or from the source in the repo, and say Google has to render them too.
- **No exact-phrase web search:** for scraping checks, compare against the pages the site cites and the top results you can fetch. Say the check was partial.
- **No Search Console data:** the audit still runs. Impact mode needs it; say what to export.
- **No repo:** report fixes as instructions instead of changes.

## Rules

- Evidence for every verdict: a number, a pair of URLs, a quote. No verdict from a hunch.
- Say "reads generic" or "swapped-name template", never "AI-written". Google doesn't judge the tool, and neither does this audit.
- Read pages as a reader would before calling a group `fail`. The scores find candidates; reading decides.
- Leave what's fine alone, and say it was checked.
- Respect the site's servers: one request a second, no more than the pages you need.
- Never send automated queries to Google Search to check rankings or copied text. Google's policies count that as machine-generated traffic.
