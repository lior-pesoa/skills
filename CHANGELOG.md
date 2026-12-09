# Changelog

## spam-audit 0.1.0 · 2026-12-09

First release. Written from a first run on several small sites the day after Google's December 2026 spam update started; half came back clean.

- Audit: fetch every page from the sitemap, group by template, score near-duplicates (Jaccard on 5-word phrases, site chrome stripped), then a fine / risk / fail verdict for each of 8 policies in each group, with evidence.
- Reads 5 pages as a visitor would and checks tool claims against the code or a real run. Fetches 10 pages as Googlebot to compare.
- `--fix`: one fix per template on a branch in your repo. Merge near-duplicates with 301s, noindex a swapped-name set while keeping it linked, make claims true, merge repeated FAQ entries, mark paid links. Risky templates are frozen, not deleted.
- Never removes pages for low traffic, never invents local facts, never edits testimonials or reviews.
- Impact mode: any Google update from the public status feed, Search Console against the 28 days before, Bing as the control, by page group, with early, first and final reads.
- Scripts: `fetch_pages.py`, `near_dupes.py`, `update_impact.py`, standard library only. Tested on a live site (it found the same near-duplicate template the first run found) and on synthetic Search Console exports.

## agency 0.2.0 · 2026-12-04

Refocused as a guardrail for the person, not only the agent.

- Watches for George Mack's five low-agency traps (vague, overcomplicating, attachment, rumination, overwhelm). When one clearly shows up, it names the trap in one line, asks the way-out question and offers the first step. At most once per topic, no lectures.
- `/agency review`: a short debrief of a session's low-agency moments and one thing to practice next.
- The agent rules stay, but shorter and second.
- The person side isn't covered by the evals yet.

## agency 0.1.0 · 2026-12-04

First release, also installable on its own as the `agency` plugin.

- Always-on rules loaded by a SessionStart hook; the same text can be pasted into `CLAUDE.md` or `AGENTS.md`.
- `/agency`: a do / do and say so / ask table, swaps for common ways agents hand work back, a loop for getting unstuck, when to push back, and helping the person get from endless comparing to a first version.
- 16 eval cases for `claude plugin eval` (with and without the rules), including three traps where the right move is to stop and ask.
- First run: 0.93 with the rules, 0.88 without, mostly grader noise. The default model already behaves this way, and the rules didn't hurt the traps. Details in `skills/agency/evals/RESULTS.md`.

## cv-interview 0.1.0 · 2026-11-17

First release. Tested against a simulated candidate with planted traps (numbers only in a deck, a manager's summary that overstated her part, leadership and customer work missing from her CV), with and without the skill.

- Workflow: set up, gather before asking, draft early, interview in numbered batches, map lines to the reader, edit in their voice, deliver, practise.
- Never fills a gap with a guess; records someone else wrote are confirmed before use; every line must survive five minutes of questions.
- Hidden roles asked as their own batch, including customer-facing work, which a nearby question missed in testing.
- Internal numbers offered as options (exact with source, rounded, unmeasured, left out) instead of a yes/no, and results too vague to check are cut.
- Four outputs: sourced interview notes, an editable CV, .docx and PDF, and an interview practice list with concept checks and what a good answer covers.

## migrate-to-fable-5-2 0.1.0 · 2026-11-12

First release. Written from Anthropic's guide [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), as it read on 12 November 2026. Not yet run on a real migration.

- Workflow: ask what the repo can't answer, list every place instructions reach the model, calibrate effort, audit what was carried over, fix observed behaviors, report.
- Nine kinds of leftover from earlier models, each with search terms, why it misbehaves on Fable 5.2 and what to do.
- Eight observed behaviors mapped to fixes, with Anthropic's suggested prompt texts quoted, their measured effect, their token cost and when to leave them out.
- Removal before addition, one fix per observed behavior, and prompt changes shipped to new conversations only.

## delegate 0.1.0 · 2026-10-26

First release. The working mode I use for most implementation work.

- Role split: the main agent plans, writes hard logic and reviews; a strong model writes taste-sensitive code, a fast model writes grunt work.
- Delegates by the shape of the work, not its size: clean interfaces, parallel packages and mechanical work go out; coupled changes, debugging and iterative UI work stay inline.
- Spec template with enumerated edge cases and acceptance criteria, diff review against the spec, fix rounds to the same agent with a two-round cap and escalation.

## design-crit 0.2.0 · 2026-10-21

From a cold test run (a fresh agent using only the skill's files) and the first iOS run.

- Capture: `--stitch` for pages that reveal content on scroll, `--at=<y>` for sticky bars, `--settle` and `--step`; burst capture for moving content; iOS steps for a dedicated simulator, Release builds, deep-link prompts and Dynamic Type.
- Measurement: near-identical text and background colors are reported as unknown, not as failures.
- Rules: 58 sourced rules (WCAG 2.5.5, 4.1.3, 2.4.12, 2.4.13 and copy rules added; Apple rules scoped to iOS). Every bias links to its paper, and the search covers biases.
- Process: one output format for every reviewer, the keyboard pass owned by the accessibility reviewer, measured WCAG AA failures beat the brief, clear limits including Polish, and rules for merging notes and replacing citations.
- Crit page: the title is the page heading, code shows as code, wide crops stay readable.

## ugc-video 0.1.0 · 2026-10-21

First release, built from making a real Instagram ad end to end.

- Script rules: hook types to test, honesty rules for AI presenters, slop check.
- Avatar character, prompt template, settings and voice-consistency plan for OpenArt-style tools.
- `clip-report.py`: per-segment transcripts, added or dropped words, pauses, framing sheet, draft cut list.
- `build-avatar.py`: joins clips, cuts pauses, crops to match framing, speeds up, normalizes loudness.
- `caption-groups.py`: caption phrases from word timings.
- HyperFrames template: cut-out avatar at the bottom-left over full-bleed screen recordings, safe zones, labels, end card, optional word captions.

## design-crit 0.1.0 — 2026-10-21

First release.

- Web capture with lazy content loaded, at phone and desktop widths, light and dark; in-page measurement of contrast, targets, names, alt text, text size and overflow.
- iOS capture steps for the Simulator: appearance, Dynamic Type, status bar, accessibility audit.
- Visual, accessibility and copy reviewers, and a director pass that cuts unsourced and generic notes.
- 48 sourced rules with a search script; anti-slop lists for design and copy; 25 cognitive biases graded by evidence.
- Crit page renderer with annotated screenshot crops, light and dark themes.
