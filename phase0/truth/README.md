# Known answers

Written by reading the rendered pages, before any auto-tagger or AI output was
looked at. One file per document, blocks in correct reading order.

| Line | Meaning |
|---|---|
| `title:` | phrase the document title must contain; `-` = the excerpt shows no title, not scored |
| `lang:` | correct language |
| `@N` | page N of the test PDF starts here |
| `H2 text` | heading level 2. `H1-2` = either level accepted, for excerpts where the level is a judgement call |
| `P text` | body text (run-in headings such as "AGENCY: ..." are body text) |
| `P/H text` | either is accepted |
| `LI text` | list item |
| `CAP text` | caption; Caption or P accepted |
| `ART text` | page furniture that should not be read out |
| `? text` | not scored |
| `TABLE RxC hr=n hc=n \| first cell` | size, header rows, header columns. `hc=0-1` = either accepted; row headers are only required for two-level headers |
| `FIG x,y \| facts` | image centred near x,y (fractions from top left) and what a description must convey |
| `FIGART x,y` | decorative image, should be hidden |
| `FIG? x,y` | image not scored |
| `~` prefix | position in the reading order is not scored (floats, footnotes) |

Text is only the start of the block; matching ignores case, spaces and punctuation.

Files `h1` to `h3` are a holdout set, picked and answered after the AI prompt was frozen.
