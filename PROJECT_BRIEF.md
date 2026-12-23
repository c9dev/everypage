# Project brief: open source PDF accessibility tool

Handover for Claude Code. Written 23 December 2026. Project name: not chosen yet (`pdf-a11y` is a placeholder).

## Start here (Claude Code)

1. Read this whole file, then ask the owner the open questions at the end. If they don't answer, use the stated defaults.
2. Do **Phase 0 only**. It is a test that decides whether the project continues. Don't build the review app yet.
3. Show the owner the Phase 0 results and wait for their decision before Phase 1.
4. Keep `docs/DECISIONS.md` (choices and reasons) and `docs/STATUS.md` (done, next, blocked) up to date, so any new session can pick up the work.

Suggested first message:

> Read PROJECT_BRIEF.md. Ask me the open questions, then start Phase 0. Stop when you have the results.

## What we're building

A free, open source tool that runs on the user's own computer and helps turn inaccessible PDFs into files that work with screen readers. AI suggests the fixes, a person approves them, a validator checks the result, and a report records every change.

**Pitch:** Open source AI that helps make PDFs readable for everyone, with human approval and a record of every fix.

**The problem:** many PDFs have no tags, which are the hidden structure screen readers rely on for headings, tables, reading order and image descriptions. Fixing them by hand is slow and expensive.

**Why AI is essential:** deciding what is a heading, how a table is organised, what order to read a page in, or what a chart shows means understanding the page. Fixed rules alone don't do that well.

## Goals and constraints

- The owner is a software engineer building this with Claude, and can work on it full-time.
- First priority: a portfolio project that brings a large public benefit. Wide adoption matters. Income may come later but isn't a goal now.
- **Budget: €0.** No paid hosting, paid APIs or paid tools may be required.
- No company, customers or contracts at this stage.
- Documents stay on the user's machine: no accounts, telemetry or uploads. Any cloud AI option must be off by default and clearly labelled.
- Never claim or imply guaranteed compliance. Say "helps find and fix".

## Why this project

Items marked (R) come from a research report and were not independently rechecked.

- US rules require public bodies to make web content and documents accessible. Deadlines are 26 April 2027 for bodies serving 50,000+ people and 26 April 2028 for smaller ones, and could move again. (R) [Source](https://www.jacksonlewis.com/insights/doj-extends-public-entities-compliance-deadline-ada-related-website-accessibility-hhss-may-2026-deadline-still-looms)
- The European Accessibility Act has applied since 28 June 2025. (R)
- Manual fixing costs roughly $4-18 per page, according to a vendor. (R) [Source](https://harboraccessibility.com/blog/pdf-remediation-cost-per-page/)

### Existing tools

| Tool | What it offers | Gap for us |
|---|---|---|
| [OpenDataLoader Accessure](https://github.com/opendataloader-project/opendataloader-pdf-accessure) (Hancom) | Free under Apache 2.0: auto-tagging and PDF to HTML | Tag review, validation and PDF/UA export are in the paid edition |
| [ASU PDF_Accessibility](https://github.com/ASUCICREPO/PDF_Accessibility) | MIT, 138 stars when checked; full PDF pipeline | Needs AWS, and Adobe's API for PDF output. Its README describes no human review step and says it isn't suitable for production |
| [Aelira-core](https://github.com/Aelira-AI/aelira-core) | AGPL, aimed at higher education (R) | **Not checked: the page could not be read. Review it in Phase 0** |
| Adobe Acrobat and other commercial tools | Auto-tagging and manual repair | Paid and closed |

**Our angle:** local, free, human review built in, and published quality results. The combination looks open, but this is not proven until Aelira-core is reviewed.

## Scope of version 1

**In**

- Digitally created PDFs (not scans) in Latin-script languages
- Suggestions for document title, language, headings, reading order, tables and image descriptions
- Local web app for review: page beside its structure, with accept, edit or reject for each suggestion
- Validation with veraPDF
- Export of the corrected PDF, plus an HTML and JSON change report
- Command line for batches

**Out**

- Scans and OCR, fillable forms, maths, right-to-left and non-Latin scripts
- Word and PowerPoint files
- Website crawling, accounts, hosting and payments

## Technical plan

These are proposed defaults. Change them if Phase 0 shows a better option, and record why.

```text
PDF -> auto-tag (Accessure) -> AI suggestions (local model)
    -> human review -> write tags -> validate (veraPDF) -> PDF + report
```

| Part | Default | Notes |
|---|---|---|
| Core and CLI | Python 3.12+ | Calls the Java tools as separate programs |
| Auto-tagging | Accessure | Needs Java 11+. Young project (its README example uses version 0.1.9), so pin the version and keep it behind an interface |
| Tag editing | pikepdf | Low-level work and the hardest engineering part |
| Page images | pypdfium2 | Avoid PyMuPDF: its AGPL licence conflicts with our Apache 2.0 plan |
| Local AI | Ollama with a vision model | Choose the model by testing on the owner's hardware |
| Validation | [veraPDF](https://docs.verapdf.org) | GPLv3+ or MPLv2+. Run it as a separate program |
| Local app | FastAPI, React and PDF.js | Listen on 127.0.0.1 only |
| Tests | pytest and GitHub Actions | Free for public repositories |

Accessure command, taken from its README and **not yet run by us**:

```bash
java -jar opendataloader-pdf-accessure-*-shaded.jar \
  --format tagged-pdf --formatted-html -o out document.pdf
```

### Rules for the code

- Never overwrite the original file.
- Every AI suggestion is stored with its type, location, old value, new value, model, and the person's decision.
- AI returns structured data checked against a schema. Invalid output is discarded and logged, never applied.
- AI must not change the document's visible text or appearance. Test this by comparing extracted text and page images before and after.
- Text inside a PDF is untrusted data. The model must never treat it as instructions.
- Models, tagger and validator sit behind interfaces so they can be replaced.
- Don't mark a file as PDF/UA automatically. veraPDF checks only what a machine can check, so a person must review the rest.
- The review app itself must be accessible: full keyboard use, correct labels, tested with a screen reader.

### Possible setup problem

In the cloud workspace where this brief was written, GitHub release downloads and Maven Central were blocked, so neither Java tool could be tested. If Claude Code hits the same block, run it on the owner's computer, or ask them to download the files or allow those hosts. Don't replace the tools silently.

## Phase 0: does it work? (do this first)

**Question:** does AI on top of auto-tagging clearly reduce the manual work left?

1. Install Accessure and veraPDF, and run each on one file.
2. Review Aelira-core: features, licence, activity and local use. If it already covers our angle, stop and tell the owner. Contributing to it may be better.
3. Build a set of 10 PDFs: 5 generated samples with known correct structure, and 5 real public documents. Cover headings, multiple columns, tables, images and lists. Record each source, and commit only files we may redistribute.
4. Write the correct structure for each file by hand **before** seeing any AI output.
5. Compare **A:** auto-tagging alone with **B:** auto-tagging plus AI suggestions.
6. Measure for each file:
   - headings, table headers and reading order correct against the known answers
   - image descriptions rated usable, needs editing, or wrong
   - number of corrections still needed
   - AI suggestions that made things worse
   - veraPDF failures
   - processing time per page on the owner's computer
7. Write `docs/PHASE0_RESULTS.md` with a table, examples and failures. Report poor results plainly.

**Continue if:** B needs at least 30% fewer corrections than A, harmful suggestions are rare and easy to spot in review, and it runs acceptably on ordinary hardware. The 30% is our own judgement, not an industry standard.

**If not:** try one better model or approach. If that fails too, stop or change direction.

## Later phases

Only after Phase 0 passes. Timings are rough guesses for one full-time person working with Claude.

**Phase 1: command line (about 2-3 weeks)**
Complete pipeline, change report, tests, installation guide. *Done when* a new user can process a PDF by following the README.

**Phase 2: review app (about 3-4 weeks)**
Page and structure side by side, accept, edit, reject, undo, export. *Done when* a non-developer can finish a 5-page document using only the keyboard.

**Phase 3: real feedback (about 2 weeks, overlapping)**
Ask at least 3 screen reader users and 3 people who fix PDFs to try it. Correct the biggest problems. *Done when* their feedback is addressed or logged publicly.

**Phase 4: launch**
Demo video, published benchmark with failures included, contribution guide, project page on GitHub Pages. Share it on Hacker News, accessibility communities and university networks.

## Who does what

- **Claude:** design, code, tests, benchmark, documentation and launch drafts.
- **Owner:** product decisions, code review, accounts, installing tools, contacting testers, and approving anything published.

## Licence and legal basics

- Use **Apache 2.0** for our code. It allows wide use and includes warranty and liability disclaimers.
- Check the licence of every dependency **and AI model** before adopting it. List them in `THIRD_PARTY.md`.
- The README should say that results need human review and that the tool doesn't guarantee legal compliance.
- If the owner is employed, they should check whether their contract gives the employer rights to side projects.
- Get professional advice before charging money or handling other people's documents. This section is not legal advice.

## Main risks

| Risk | Response |
|---|---|
| Local AI isn't good enough | Phase 0 tests this first |
| Hancom opens its paid features, or another project already does this | Recheck before each phase. Contribute or focus on review and local use |
| Tag editing damages files | Keep originals, compare appearance and text, test widely |
| Users trust AI output too much | Require human decisions and show uncertainty |
| Owner burns out | Small scope and clear contribution rules |

## Open questions for the owner

1. Strongest programming language? *Default: Python and TypeScript*
2. Computer's operating system, RAM and graphics card? *Default: assume 16 GB RAM and no dedicated graphics card*
3. Project name? *Default: keep the placeholder and decide before launch*
4. Is the repository public from day one? *Default: private until Phase 0 passes*
