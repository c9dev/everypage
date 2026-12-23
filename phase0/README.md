# Phase 0 test

`samples/` test PDFs, `truth/` known answers, `scripts/` code, `runs/` saved scores and AI answers.

| File | Source | Pages | In repository |
|---|---|---|---|
| g1 to g5 | `scripts/make_samples.py` | all | yes |
| r1 | Federal Register 2024-07758, US Department of Justice | 7, 11, 36 | yes, US government work |
| r2 | Federal Register 2024-07744, NOAA | 4, 5 | yes, US government work |
| r3 | Federal Register 2024-07742, OSHA | 1, 2 | yes, US government work |
| r4 | arXiv 2301.00200v1 | 1, 5 | no |
| r5 | arXiv 2301.00122v1 | 3, 5 | no |
| h1 | arXiv 2301.00153v1 | 5, 8 | no |
| h2 | arXiv 2301.00189v1 | 1, 2 | no |
| h3 | arXiv 2301.00170v1 | 1, 9 | no |

Federal Register files: `https://s3.amazonaws.com/public-inspection.federalregister.gov/<number>.pdf`.
arXiv files: `https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2301/<id>.pdf`.

## Run it

```bash
pip install -r requirements.txt
python scripts/make_excerpts.py DOWNLOADS IN            # real files; copy samples/g*.pdf to IN as well
ACC_CP=accessure-1.0.2.jar:opendataloader-pdf-cli-2.6.0.jar sh scripts/baseline.sh IN A
python scripts/suggest.py MODEL.gguf MMPROJ.gguf B A/*_tagged.pdf
python scripts/suggest.py --replay runs/B_qwen3vl8b B A/*_tagged.pdf   # or: rebuild from the saved answers
python scripts/score_all.py B out.json truth/alt_ratings.json
sh scripts/vera.sh verapdf-cli.jar B vera.json
python scripts/same.py IN B                             # page images and text unchanged?
```

To measure real speed, install a GPU build of llama-cpp-python before running `suggest.py`; seconds per call are saved in the suggestions files.
