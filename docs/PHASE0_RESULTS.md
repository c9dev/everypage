# Phase 0 results

23 December 2026. Question: does AI on top of auto-tagging clearly reduce the manual work left?

## Answer

**Not reliably, and the gap we planned to fill is mostly taken. Recommendation: do not start Phase 1 as planned.**

1. On the 10 planned files, AI cut corrections from 82 to 33 (-60%), above the 30% target.
2. On 3 extra files picked after the AI prompt was frozen, it made no difference: 27 before, 27 after. One file got clearly worse.
3. On all 8 real documents together the cut is 29%. Without the easy items (title, language, image descriptions) it is 15%.
4. Several open source projects already offer local tagging with human review, and Stirling-PDF added tag editing this month.

| Criterion in the brief | Result |
|---|---|
| At least 30% fewer corrections | Met on the planned set, **not met** on unseen files |
| Harmful suggestions rare and easy to spot | **Not met.** About 14 of 130 suggestions did harm, 13 of them in one file |
| Acceptable speed on ordinary hardware | **Not measured.** 262 s per page on a 4-core cloud CPU; the owner's NVIDIA card was not available |

## What was compared

- **A:** Accessure 1.0.2 alone.
- **B:** A plus suggestions from Qwen3-VL 8B (4-bit), run locally, **all accepted without review**. A reviewer would catch some of the harm but has to spend time on every suggestion.
- A correction is one thing a person still has to fix: a wrong tag or level, a missed table, wrong table headers, a block in the wrong place, page furniture read aloud, a missing or poor description, title or language.

## Corrections still needed

| File | A | B | A, structure only | B, structure only | AI suggestions |
|---|--:|--:|--:|--:|--:|
| g1 report | 6 | 2 | 4 | 2 | 8 |
| g2 newsletter, 2 columns | 4 | 1 | 1 | 1 | 5 |
| g3 tables | 6 | 2 | 4 | 2 | 6 |
| g4 images | 9 | 0 | 4 | 0 | 9 |
| g5 Spanish leaflet | 7 | 0 | 5 | 0 | 9 |
| r1 DOJ rule | 12 | 10 | 11 | 10 | 8 |
| r2 NOAA fishing limits | 8 | 4 | 7 | 4 | 8 |
| r3 OSHA notice | 7 | 1 | 5 | 1 | 14 |
| r4 Logic Mill paper | 12 | 9 | 10 | 9 | 5 |
| r5 hair disease paper | 11 | 4 | 7 | 3 | 17 |
| **Planned set (17 pages)** | **82** | **33 (-60%)** | **58** | **32 (-45%)** | **89** |
| h1 malware paper | 9 | **16** | 8 | **16** | 25 |
| h2 concepts paper | 9 | 5 | 6 | 4 | 8 |
| h3 trading paper | 9 | 6 | 7 | 5 | 8 |
| **Holdout (6 pages)** | **27** | **27 (0%)** | **21** | **25 (+19%)** | **41** |
| All 8 real documents | 77 | 55 (-29%) | 61 | 52 (-15%) | 93 |

g = generated, r = real, h = holdout (also real). "Structure only" leaves out title, language and image descriptions, which auto-tagging does not attempt.
One correction in r3 (an empty table) was removed by a fixed rule, not by the AI.

| Correct items, all 13 files | A | B |
|---|--:|--:|
| Headings with the right level | 23 of 51 | 39 of 51 |
| Tables fully right | 9 of 19 | 10 of 19 |
| Blocks in the right order | 229 of 230 | 229 of 230 |
| Failed veraPDF rules, summed over files | 55 | 26 |

Image descriptions: 6 usable, 2 need editing, 0 wrong. One decorative image was correctly hidden.

## What worked

- Numbered headings that Accessure took for list items (g1, r5), and headings the same size as the text (g5: 1 of 5 right before, 5 of 5 after).
- Splitting merged blocks. In r3 Accessure put half a page into one paragraph; the AI separated it and found the headings inside.
- Charts with printed numbers were copied exactly.

## What failed

- **Tables the tagger missed (h1).** The AI saw loose text pieces and tagged them as list items and headings: 12 new errors. It also replaced a correct document title with a wrong one.
- **Table captions as headings (r1, r2).** Left as H1 on several pages although the prompt says a caption is never a heading.
- **Changes it did not make.** Most errors left in r1 and r4 are ones where the AI kept the tagger's wrong answer.
- **Values read from a chart without labels (r5).** It said the loss settles "around 0.25"; the line ends near 0.35.
- **Reading order is untested in practice.** Accessure got all but one block right, so there was nothing to improve. The model often answered that the order was wrong and then returned the same order, or left blocks out. Those answers were not applied.

## veraPDF does not measure this

Auto-tagged files fail only 3 to 7 rules each, mostly for title and language, while needing 4 to 12 corrections. h1 passes *more* rules after the AI made it worse.
Accessure also writes placeholder descriptions such as "image 1", so missing descriptions are not reported.
The PDF/UA marker is left out on purpose, so rule 5-1 always fails in B.

## Safety checks

All 23 pages render identically before and after, and the text is the same apart from spaces. Every suggestion and raw answer is saved in `phase0/runs/B_qwen3vl8b/`.

## Other projects

From search summaries of the projects' own pages. **We did not run them or read their code**, except for accesspdf and pdf-a11y, whose published source was read.

| Project | Licence | Overlap with our plan |
|---|---|---|
| [Aelira-core](https://github.com/Aelira-AI/aelira-core) | AGPL 3.0 | Partial fixes to tags, tables and descriptions that wait for human review; local AI through Ollama is optional; says it uses veraPDF. Latest release found: v0.15.0. Needs PostgreSQL and Redis, aimed at higher education |
| [pdfua-remediator](https://github.com/sahil7882/pdfua-remediator) | Apache 2.0 | **Closest to our plan.** Local; a layout model proposes structure, a person reviews it in the browser, tags go into a copy, veraPDF checks. Local AI endpoint for descriptions. Pre-alpha, changes merged on 21 December 2026 |
| [PDF-Remediation](https://github.com/iaminvester86/PDF-Remediation) | Apache 2.0 | Local tagging, veraPDF, accessible web review of headings, order and descriptions |
| [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF) | MIT core, some parts proprietary | About 99,500 stars. Version 3.6 (December 2026) added a PDF/UA checker, tag editing, auto-tagging and an early reading-order mode |
| [pdf-a11y](https://pypi.org/project/pdf-a11y/), [accesspdf](https://pypi.org/project/accesspdf/) | Apache 2.0 | Rule-based tagging; AI and review for image descriptions only |

What we did not find elsewhere: AI suggestions for headings and table headers under local review, and published quality results. The first is the part that did not hold up on unseen files.

## Limits of this test

- 13 files and 23 pages is a small sample, and the holdout is 3 academic papers.
- The known answers and description ratings were made by Claude, not by an accessibility specialist. They were committed before any AI output existed; the owner should spot-check `phase0/truth/`.
- The prompt was written after seeing Accessure's errors on the 10 planned files. That is why the holdout was added, and why its result should count more.
- No brochures or forms; many typical public sites were not reachable from this workspace.
- r5 was already tagged, so its tags were removed first. Real documents were cut to 2 or 3 pages.
- One model and one prompt were tried. Accessure's optional Docling mode, which may find more tables, was not.

## Options

1. **Join an existing project (recommended).** Try pdfua-remediator and Stirling-PDF on this test set first. If one is sound, contribute there.
2. **Publish the test itself.** Turn this into an open benchmark of PDF tagging tools. Small, useful to all of these projects, and we found no equivalent.
3. **One more technical attempt,** as the brief allows: better table detection, and a rule that stops the AI from touching text that looks like a table. Needs new holdout files.
4. **Continue as planned.** Not advised.
