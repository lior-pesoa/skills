# The policies, and where the lines fall

Quotes are from Google's [spam policies](https://developers.google.com/search/docs/essentials/spam-policies) (page last updated 2026-11-23) and [spam updates](https://developers.google.com/search/docs/ranking/spam-updates) (2026-12-01), read on 2026-12-09. Re-read them when you can; they change.

## Scaled content abuse

"Scaled content abuse is when many pages are generated for the primary purpose of manipulating search rankings and not helping users. This abusive practice is typically focused on creating large amounts of unoriginal content that provides little to no value to users, no matter how it's created."

Google's examples include "using generative AI tools or other similar tools to generate many pages without adding value for users", "scraping feeds, search results, or other content to generate many pages (including through automated transformations like synonymizing, translating, or other obfuscation techniques)", and "stitching or combining content from different web pages without adding value".

What the policy says to do with it: "If you're hosting such content on your site, exclude it from Search." That's why `noindex, follow` is a real fix and not a dodge.

Where the line falls in practice:
- **Volume alone is a signal, not a verdict.** A launch week with 200 pages is `risk` if the pages are good, `fail` if they're a template with names swapped.
- **Near-duplicate scores find candidates.** Jaccard 0.5 on 5-word shingles, after the site chrome is stripped, means half the phrases on the two pages are shared. Read the pairs before calling it.
- **A short page isn't thin when the tool is the content.** A working calculator with 120 words of help is fine. A 120-word definition that says what every dictionary says is `risk`.
- **The test for a page:** what does it give that the top results don't? A working tool, original data or calculations, worked examples, first-hand steps in a real product, sourced facts brought together in one place. If the honest answer is "a rewritten summary of what already ranks", it's `fail`.

## Doorway abuse

"Doorway abuse is when sites or pages are created to rank for specific, similar search queries. They lead users to intermediate pages that aren't as useful as the final destination." Examples include "having multiple domain names or pages targeted at specific regions or cities that funnel users to one page" and "creating substantially similar pages that are closer to search results than a clearly defined, browseable hierarchy".

- **The test:** take two pages from the set and swap the names. If both still read as true, the set is a doorway set.
- **What makes a set fine:** each page has something the others don't, and it's sourced. Local prices, laws, opening hours, climate data, a table only that page has.
- **Size makes it worse.** A doorway set that's close to half the sitemap tells Google what the site is for.
- **Translations are not doorways** when hreflang is complete and the copy is a real translation. English left in the main copy, or a machine translation nobody read, moves a locale to `risk`.

## Misleading functionality

"Intentionally creating sites that trick users into thinking they would be able to access some content or services but in reality can't." Google's examples are a fake generator and a site that claims a function "but intentionally leads users to deceptive ads rather than providing the claimed services".

The audit holds tools to a stricter bar than "intentionally", because an honest mistake reads the same to a user:
- Every claim on the page, in the title and in the description must be true today: "free", "no account", "private", "nothing leaves your browser", "works offline".
- Check the claim against the code (network calls, storage, a login gate) or a real run in a browser.
- Features claimed across the site count too: a footer, structured data or a pricing page that names a platform the app hasn't launched on yet.

## Keyword stuffing

"Filling a web page with keywords or numbers in an attempt to manipulate rankings." Examples: "blocks of text that list cities and regions that a web page is trying to rank for" and "repeating the same words or phrases so often that it sounds unnatural".

Common in templated sites: an FAQ that asks the same question with a different number each time; a place name repeated in every other sentence; a list of "also serving" towns in the footer. The repeated-phrase count in `near_dupes.py` finds candidates; read them aloud to decide.

## Cloaking and hidden text

Cloaking is "presenting different content to users and search engines", for example "inserting text or keywords into a page only when the user agent that is requesting the page is a search engine". Hidden text includes white text on white, text off-screen, font size or opacity 0.

What's fine, per Google: "Accordion or tabbed content that toggle between hiding and showing additional content", slideshows, tooltips, menus. `sr-only` text for screen readers is fine when it says what the visible content says.

`fetch_pages.py` compares a Googlebot User-Agent fetch with a browser fetch. That catches User-Agent cloaking only. Cloaking by IP address needs Search Console's URL Inspection > View crawled page.

## Sneaky redirects, link spam, back button hijacking

- **Sneaky redirects:** sending users somewhere other than what they asked for, or showing search engines one thing and users another. Device-based routing to the right app store is fine when the link says that's where it goes.
- **Link spam:** paid links are "not a violation of our policies … as long as they are qualified with a rel="nofollow" or rel="sponsored" attribute value". Also footer blocks of links to unrelated sites, and link swaps.
- **Back button hijacking:** a site that manipulates browser history so the back button doesn't return the user. Often comes from ad scripts.

After a link spam update, Google says fixing things "might not generate an improvement", because the links it stopped counting won't be counted again.

## Scraping and thin affiliation

- **Scraping:** "taking content from other sites, often through automated means, and hosting it". Spot-check distinctive sentences against the pages a site cites and the top results.
- **Thin affiliation:** affiliate pages "where the product descriptions and reviews are copied directly from the original merchant without any original content or added value".

Don't run automated queries against Google Search to check for copies. "Machine-generated traffic", including "scraping results for rank-checking purposes", is itself against Google's policies. Use a search API you have access to, or fetch the cited pages directly.

## Other policies to keep in mind

Expired domain abuse, hacked content, site reputation abuse (third-party pages hosted to borrow a site's ranking), user-generated spam, and scam and fraud. They rarely show up on a small site the owner writes. Mention them only with evidence.

## Recovery

"Sites that violate our policies may rank lower in results or not appear in results at all. Making changes may help a site improve if our automated systems learn over a period of months that the site complies with our spam policies." A manual action is different: it shows in Search Console under Security & Manual Actions and needs a reconsideration request.
