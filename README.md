# Skills

Agent skills I use to build and ship my own apps, published so you can use them too. They work in Claude Code and in other agents that read `SKILL.md` files.

## design-crit

A design review of a real, rendered product, the way a senior product designer gives one. It looks at screenshots of your web page or iOS app, grounds every note in a named principle or a measurement, cuts notes that are only taste, and gives you a crit page with each note marked on the screenshot.

![A design-crit page: header with coverage and brief, what's working, then numbered notes with screenshot crops](docs/design-crit-example.png)

What you get for each note:
- **What's wrong and where**, marked on the screenshot.
- **The principle behind it**, linked to its source (WCAG, Apple HIG, Nielsen Norman Group, research on cognitive biases), with how strong the evidence is.
- **What the user experiences** because of it.
- **The fix**, with values: colors, sizes, exact replacement text.

It also tells you what's working, so nobody "fixes" it, and what it couldn't check.

How it works:
1. Reads your `PRODUCT.md`, `DESIGN.md` and design tokens to learn what the screen is for and what direction you chose. It defends that direction instead of pushing its own taste.
2. Captures the screens: phone and desktop widths, light and dark, for web; light, dark and the largest Dynamic Type size in the iOS Simulator. Measures contrast, tap targets, labels and text size from the live page.
3. Runs three reviewers in parallel: visual, accessibility and copy.
4. A director pass cuts anything without a source, anything that would fit any screen, and anything that fights your brief. It merges duplicates and keeps the best 8.
5. Writes `crit.json` and renders the crit page.

It checks for generic, AI-default design and copy (the identical icon-card grid, the purple gradient, "Supercharge your workflow") using dated, sourced lists, and it says "reads generic", never "AI-written".

### Use

```
/design-crit                           # screens touched by your current changes
/design-crit https://example.com       # a URL or a local dev server
/design-crit high                      # the whole flow, all states, 200% zoom
/design-crit a11y                      # one reviewer only
/design-crit --fix                     # apply the Must and Should fixes after the crit
```

Effort levels: `low` (one screen, up to 4 notes), `medium` (default, up to 8), `high` (whole flow, up to 12), `max` (adds a comparison with strong products in the same category).

### Requirements

- Web: Node 18+ and Google Chrome. The capture script uses Playwright (`npm i playwright` in any scratch folder; the skill tells the agent how).
- iOS: Xcode with an iOS Simulator. iOS capture is newer and less tested than web.
- Python 3 for the rule search and the page renderer (standard library only).

## ugc-video

A UGC-style video ad for Instagram Reels, TikTok or Shorts: an AI avatar talks to camera from the bottom-left corner while real screen recordings of your product fill the frame behind. It reads like a creator's tip, and everything on screen is real.

What it does:
1. **Script.** Four short lines (one per avatar clip) and three hooks of different types to test, each line matched to the screen that plays behind it. The avatar never claims to use your product, never claims results, and says no made-up numbers.
2. **Avatar.** The character's background story, a ready-to-paste prompt per clip, the settings, and a plan to keep the voice the same across clips (written from OpenArt, and it maps to similar tools).
3. **Clip check.** Transcribes every clip and flags words the model added or dropped, measures pauses, and lines up framing across clips.
4. **Edit.** Joins the clips into one fast cut (pauses removed, slightly sped up, loudness evened out), removes the background so the avatar stands in the corner like a green-screen creator, and builds the video with [HyperFrames](https://hyperframes.heygen.com): screens cut on the avatar's words, kept clear of the platform's buttons and captions.
5. **Posting notes.** Caption, timed lines for native captions, AI disclosure, music and cover, and an ad link with UTM tags.

### Use

```
/ugc-video                              # start with the brief and the script
/ugc-video avatar                       # character, prompts and settings for your video tool
/ugc-video clip1.mp4 clip2.mp4 ...      # check and edit clips you've made
```

### Requirements

- ffmpeg, and `whisper-cli` (whisper.cpp) with an English model. `npx hyperframes transcribe` downloads one.
- Node 18+ for `npx hyperframes` (render, transcription, background removal; runs locally).
- Python 3, standard library only.
- An account with an AI avatar video tool, and screen recordings of your product from a real phone.

## delegate

A working mode for coding agents: the main agent plans, solves the hard logic and reviews every diff, and subagents on cheaper models write the code from precise specs. A strong model (Opus in Claude Code) gets the code where taste matters; a fast one (Sonnet) gets boilerplate, tests and mechanical edits.

It only delegates work that splits cleanly. Every handoff loses context and adds latency, so changes that are tightly coupled to reasoning the main agent just did, debugging, and iterative UI work stay with the main agent. This follows Anthropic's advice on [when to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop): split along clean interfaces, not along roles.

How it works:
1. **Plan.** The main agent reads the code and solves the hard parts itself: algorithms, concurrency, invariants. "Handle the race condition appropriately" never goes in a spec.
2. **Split.** Work becomes packages that can each be built and reviewed on their own, ideally touching different files, each assigned a model.
3. **Spec.** Every package gets a self-contained spec: context, goal, files to touch and not touch, interfaces, invariants, enumerated edge cases, acceptance criteria with the exact verify command.
4. **Dispatch.** Independent packages run in parallel.
5. **Review.** The main agent reads the real diff against the spec, never the agent's summary. It checks for scope creep, "improved" reference code and the most common failure: the happy path built, the edge cases skipped.
6. **Fix.** Findings go back to the same agent, at most two rounds, then it escalates to a stronger model or the main agent takes the package over.
7. **Verify.** The main agent runs the tests and build itself and reports which model built what and what review caught.

### Use

```
/delegate                               # or just ask for a feature; it triggers on separable implementation work
```

### Requirements

- An agent that can start subagents and pick their model. It's written for Claude Code (Agent tool with `model: "opus"` or `"sonnet"`, SendMessage for fix rounds).
- A git repo, so the main agent can review diffs.

## migrate-to-fable-5-2

A migration pass for prompts and agent setups moving to Claude Fable 5.2 or Claude Mythos 5.2. It follows Anthropic's guide, [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), which lists what to change when you carry a prompt, a skill or a harness over from an earlier model.

The API changes in a new model return a 400, so you find them. The changes in this guide don't raise errors: an effort level tuned on another model, a system prompt line that stopped working, a memory file full of old cautions. They show up as cost, slow turns and worse results.

How it works:
1. **Ask.** Reads the repo first, then asks what it can't find there: the model you're moving from, whether someone watches the agent work, what you've seen on Fable 5.2 so far, and whether to edit or only report.
2. **Inventory.** Lists every place instructions reach the model: system prompts, `CLAUDE.md`, skills, agent files, memory, notes, tool descriptions and the code that builds requests.
3. **Effort.** Sets `effort` to `high` explicitly and plans a sweep at `medium` and `xhigh` on your evals. It won't call a level tuned when nothing measured it.
4. **Audit.** Checks the inventory for nine kinds of leftover from earlier models: standing orders to delegate, a token budget shown to the model, code that edits earlier turns, "treat that answer as done" lines, "don't think" lines, hard style rules, cautions that piled up in memory, requests to write reasoning into the response, and approval rules that are too broad.
5. **Fix what you saw.** Matches each behavior you observed (early stops, unneeded approvals, silent turns, too many subagents, duplicated code, dense reports, refusals, slow easy requests) to the fix from the guide, with Anthropic's suggested text, its measured effect and its token cost.
6. **Report.** Findings with file and line, what changed, what it left alone and why, and what to measure next.

It adds a fix only for a behavior someone observed. Each one costs tokens: in Anthropic's testing the finishing text raised output tokens by about 30% and the code-ownership sentence by 70 to 80%. Adding them all up front makes the agent slower and hides which change did what.

### Use

```
/migrate-to-fable-5-2                   # or describe what changed since you switched; it triggers on the symptoms too
```

### Requirements

- An agent that reads `SKILL.md` files. There are no scripts to install.
- It covers prompts and behavior. For the API changes (model IDs, parameters that now return a 400), use Anthropic's [migration guide](https://platform.claude.com/docs/en/models/fable-5-2/migration-guide), or `/claude-api migrate this project to claude-fable-5-2` in Claude Code.

## cv-interview

An interview that turns an experienced person's career into a strong CV, the way a good recruiter or career coach would. Most people with years of experience undersell themselves: the old CV lists duties, leaves out the numbers, and hides whole roles they took on. This skill asks the questions that draw those out, and never invents a fact or a number.

How it works:
1. **Set up.** The target role, where they are (still employed, between jobs, changing fields), the market, and which sources it may read.
2. **Gather before asking.** Reads the old CV, a LinkedIn PDF, a portfolio and documents they share, and keeps a list of each fact with its source. Records someone else wrote are treated as leads to confirm, not facts.
3. **Draft early.** A full first draft with the gaps marked (`[number?]`, `[your part vs the team's?]`), so they react to something concrete.
4. **Interview.** Short numbered batches of questions answerable in a line: scale and results, documents that hold the numbers they forgot, the roles a CV hides (leading people, customer work, gaps nobody owned), how they really use each tool, and "could you talk about this for five minutes?"
5. **Map to the reader.** What a hiring manager reads from each line, which requirement of the target role it answers, and which requirements have no line yet.
6. **Edit in their voice.** Offers options instead of overwriting, keeps their words, and holds edits until they say "apply".
7. **Deliver.** Interview notes with a source for every fact, the CV as an editable doc, the CV as .docx and PDF, and a practice list of the questions an interviewer will ask about each line, with what a good answer covers.

The CV rules come from published research on how CVs are read, summarised with sources and evidence strength in `references/cv-rules.md`.

### Use

```
/cv-interview                           # or ask to rewrite or strengthen a CV; it triggers on that too
```

### Requirements

- An agent that reads `SKILL.md` files. There are no scripts to install.
- For the .docx and PDF: a docx or PDF skill, or `pandoc`.

## agency

A high-agency guardrail for you, not just for your agent. It notices your low-agency moments as they happen, names the trap in one line, asks the question that gets you out, and helps you take the first step. Over time you start catching the traps yourself. Based on George Mack's [High Agency in 30 Minutes](https://www.highagency.com/).

The five traps it watches for:
- **Vague:** a lot of thinking, no clear problem. *What exactly is the problem, in one sentence?*
- **Overcomplicating:** a big plan before anything works. *What's the simple version?*
- **Attachment:** "we can't, because..." with a reason nobody has checked. *What would I do with 10x the agency?*
- **Rumination:** another round on the same cheap, reversible choice. *How can I act on this now?* It picks one with a confidence level, names the smallest first version and starts building it.
- **Overwhelm:** not knowing where to start. *What's level 1?*

It flags each topic at most once, drops it if you say "not now", and never comments on your personality. `/agency review` gives you a short debrief of a session: what moved, up to three low-agency moments with the faster move for each, and one thing to practice next time.

It also keeps the agent from handing work back to you: it does cheap, reversible steps and reports them, asks before anything hard to undo, recommends one option instead of a menu, fixes errors instead of reporting them, and says what it checked.

**Does it work?** It ships with 16 eval cases for `claude plugin eval`, each run with and without the rules. They test the agent side so far. On the first run (Claude Code's default model, 96 runs) the result was a near-tie: the model already does most of this on its own, and the rules didn't make it reckless on any of the "stop and ask" traps. Details, including what the graders got wrong, are in [`skills/agency/evals/RESULTS.md`](skills/agency/evals/RESULTS.md). The trap guardrail for the person hasn't been measured yet.

### Use

Install the plugin and the rules apply in every session. Then, when you're stuck:

```
/agency                                 # or say you're stuck, going in circles, or can't decide
/agency review                          # a debrief of your low-agency moments in this session
```

Not on Claude Code? Paste [`skills/agency/hooks/rules.md`](skills/agency/hooks/rules.md) into your `CLAUDE.md` or `AGENTS.md`.

### Requirements

- Claude Code for the hook. The rules and the skill work in any agent that reads `SKILL.md` or `AGENTS.md`.
- To rerun the evals: Claude Code 2.1.326 or later, and `sqlite3`.

## spam-audit

An audit of your site against Google's spam policies, run before a spam update instead of after one. Google judges value and volume, not the tool: scaled content abuse is "creating large amounts of unoriginal content that provides little to no value to users, no matter how it's created" ([spam policies](https://developers.google.com/search/docs/essentials/spam-policies)). So pages written with AI help are fine, and a template that swaps a city name into the same text dozens of times is not. Recovery after a spam update takes "a period of months" ([spam updates](https://developers.google.com/search/docs/ranking/spam-updates)), which is why the audit is worth more before one.

What you get:
- **A verdict per policy and template group** (fine, risk or fail) with the evidence: scores, URL pairs, quotes. Scaled content, doorways, misleading functionality, keyword stuffing, hidden text and cloaking, redirects and paid links, scraping, and trust.
- **The near-duplicate pairs**, scored inside each template group, so you see which template repeats itself and how much.
- **Fixes made in the template, not page by page**, on a branch in your repo when you pass `--fix`: merge near-duplicates with 301s, noindex a swapped-name set while keeping it linked, make tool claims true, merge repeated FAQ entries, mark paid links `sponsored`.
- **An update-impact read** for any Google update: Search Console against the 28 days before, Bing as the control, by page group.

How it works:
1. **Fetch.** Reads your sitemap, fetches every page at one request a second, saves the main text, and fetches 10 pages again as Googlebot to compare.
2. **Group.** Sorts pages by template (guides, tools, city or country sets, glossary, locales) and scores every pair inside a group: Jaccard similarity on 5-word phrases, with the site's nav and footer stripped first.
3. **Look.** Checks each policy for each group, then reads 5 pages the way a visitor would and asks what each one gives that the top results don't. It checks every tool's claims ("free", "no account", "nothing leaves your browser") against the code or a real run.
4. **Decide.** One fix per template, riskiest first. Templates at risk get frozen (no new pages until the next audit) instead of deleted.
5. **Report.** A Markdown report with the verdict table, the pairs, the fixes and what it couldn't check.

It never removes a page because its traffic is low, never removes translations from a young site, never invents local facts to make a templated page look unique, and never edits a testimonial or review. It flags those for you.

**Has it been tested?** It was written from a first run on several small sites made with AI help, the day after Google's December 2026 spam update started. It found a month-by-month page set that was mostly one text, single-item author pages that made up close to half a sitemap, and an app site claiming a platform it hadn't launched on. Half the sites came back clean. The patterns are in [`skills/spam-audit/references/examples.md`](skills/spam-audit/references/examples.md).

### Use

```
/spam-audit https://example.com                         # audit and report, changes nothing
/spam-audit https://example.com --repo ../site --fix    # report, then a branch with the fixes
/spam-audit impact                                      # what the latest Google update did to the site
```

### Requirements

- Python 3 (standard library only).
- For impact mode: a Search Console export (or the Search Console API), and optionally a Bing Webmaster Tools export.
- For `--fix`: the site's repo. It works on a branch and doesn't push.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills):

```sh
npx skills add lior-pesoa/skills --skill design-crit
npx skills add lior-pesoa/skills --skill ugc-video
npx skills add lior-pesoa/skills --skill delegate
npx skills add lior-pesoa/skills --skill migrate-to-fable-5-2
npx skills add lior-pesoa/skills --skill cv-interview
npx skills add lior-pesoa/skills --skill agency
npx skills add lior-pesoa/skills --skill spam-audit
```

As a Claude Code plugin:

```
/plugin marketplace add lior-pesoa/skills
/plugin install lior-skills@lior-pesoa
/plugin install agency@lior-pesoa       # agency on its own, with the always-on hook
```

Or copy `skills/design-crit`, `skills/ugc-video`, `skills/delegate`, `skills/migrate-to-fable-5-2`, `skills/cv-interview`, `skills/agency` or `skills/spam-audit` into `~/.claude/skills/`.

## What's inside

```
skills/design-crit/
  SKILL.md                 the crit process
  specialists/             visual, a11y, copy reviewers and the director pass
  references/              rules.csv (sourced rules), anti-slop lists, biases, capture steps, crit.json format
  scripts/                 capture.cjs, measure.js, search.py, render.py
  assets/                  crit page styles and an example run

skills/ugc-video/
  SKILL.md                 brief → script → avatar → clip check → edit → posting notes
  references/              script and hook rules, avatar prompts and voice, layout and safe zones, posting
  scripts/                 clip-report.py, build-avatar.py, caption-groups.py
  templates/index.html     the HyperFrames composition

skills/delegate/
  SKILL.md                 when to delegate, the spec template, review and fix loop

skills/migrate-to-fable-5-2/
  SKILL.md                 questions → inventory → effort → audit → fixes → report
  references/              leftovers from earlier models and how to find them; observed behaviors and their fixes

skills/cv-interview/
  SKILL.md                 set up → gather → draft → interview → map → edit → deliver → practice
  references/              CV rules with sources, question bank, output formats

skills/agency/
  SKILL.md                 five traps → in the moment → first version → /agency review → the agent's own agency
  hooks/rules.md           the always-on rules, loaded by hooks/hooks.json at session start
  evals/                   16 cases for claude plugin eval, and RESULTS.md

skills/spam-audit/
  SKILL.md                 setup → fetch → group → look → decide → fix → report; impact mode
  references/              the policies and where the lines fall, real cases, report format
  scripts/                 fetch_pages.py, near_dupes.py, update_impact.py
```

## License

MIT. See [LICENSE](LICENSE).

Made by [Lior Pesoa](https://www.liorpesoa.com).
