# What fail, risk and fine look like

Patterns from the first runs of this audit, on small sites written with AI help, the day after Google's December 2026 spam update started. Sites, URLs and exact numbers are left out on purpose; the numbers below are rounded or illustrative.

## Fail: a swapped-month set

A travel site had a "what to pack for <place> in <month>" page for every place and month. Apart from one climate sentence, every page was the same list. Most pairs inside a place scored well over 0.5, the closest pairs (neighbouring summer months) near 0.8, and many pairs matched across places too. The cause was in the code: the list changed only by climate band, so every month in a hot place produced the same page.

The set had been planned as the site's main content, built to scale by adding one data entry per place.

Fix: one rule in the template. A month page is indexed only when it has its own sourced note about that month. The rest got `noindex, follow` and left the sitemap. They stayed live and linked for visitors, and writing a sourced note for a month indexes it again with no other change.

Why noindex and not merge: a rework needs a real, sourced note for every month, and merging into one page per place would restructure the site during a rolling update.

## Fail: one-item author pages

A content site had an author page for every author, from one template, and most held a single item. Nearly all pairs scored over 0.5, and the set was close to half the sitemap. Fix: `noindex, follow` and out of the sitemap. The dev server wouldn't start without the database environment, so the report listed what to check on production after the merge.

## Fail: a feature that didn't exist yet

An app's site said, in the footer, the structured data and several pages, that the app ran on a platform it hadn't launched on yet. That's misleading functionality even though nobody meant it. Fix: every mention of that platform now depends on the store link existing.

## Risk, fixed: a stuffed FAQ

A converter tool had several FAQ entries asking the same question with a different number in each. Merged into fewer entries. The auditor also ran every calculator on the site in a browser and checked the results by hand: `fine`.

## Risk, frozen: templates that weren't failing

- A batch of glossary pages shipped on one day from one outline. Not copies of each other, but a thin template set.
- Category pages with little on each.
- Guides that cite no sources.
- A launch week that added a few hundred URLs, most of them tool pages in many languages.

None was deleted. The rule was "no new pages of this template until the next audit clears it".

## Flag, never change: a testimonial

A homepage showed a 5-star quote from a named early user. There was no review markup, so it wasn't a structured-data problem, and the auditor couldn't tell whether the person was real. A fabricated review is a trust problem no SEO fix covers, so it went to the owner and the page was left as it was.

## Fine: what passed

- Translated locale pages with complete hreflang and real translations, with a few English strings left in the nav.
- Calculators that run in the browser with no network calls, whose "free, no account" claims were true.
- An original data table compiled from manufacturers' specs.
- Pages fetched as Googlebot that matched the browser fetch word for word.

## How the runs went wrong, so yours doesn't

- **A per-PR page cap didn't fit.** A cap of 15 pages per PR met a template with dozens of failing pages and one fix. Count fixes per template, not URLs.
- **Dev servers wouldn't start** without environment variables. The build passed, and the check moved to production after the merge.
- **No exact-phrase search** in a headless run. The scraping check compared against cited sources and was marked partial.
- **A style checker read non-English pages as English.** Run language-specific checks with the page's language set.
