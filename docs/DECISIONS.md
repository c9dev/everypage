# Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-23 | Name: everypage. Repository public now | Owner's answers. `pdf-a11y` is taken on PyPI; `everypage` was free there |
| 2026-12-23 | Target hardware: NVIDIA card with 8 GB or more | Owner's answer |
| 2026-12-23 | Phase 0 scripts in Python; Rust not decided | Owner asked about Rust. It is workable: lopdf (tag editing), pdfium-render (page images) and llama-cpp-2 are maintained, and it gives a single-file install. But the tagger and veraPDF are Java either way, and we did not test Rust tag editing. Pointless to settle before the direction is chosen |
| 2026-12-23 | Accessure 1.0.2 run with the core classes from the opendataloader-pdf 2.6.0 wheel | Its veraPDF libraries are on a host this workspace blocks. 2.6.0 is the exact core version Accessure asks for |
| 2026-12-23 | Model: Qwen3-VL 8B, 4-bit, through llama.cpp instead of Ollama | Fits the 8 GB target on paper (6.3 GB of files). Ollama's servers were blocked; Docker Hub has the same kind of model file |
| 2026-12-23 | AI may split, merge and relabel blocks, but never touches text | Merged blocks were a main auto-tagging error, and page content must not change |
| 2026-12-23 | Added 3 holdout files | The prompt had been written with the first 10 files in view |
| 2026-12-23 | r4, r5 and h1 to h3 are not committed | Their licences were not confirmed. Sources are in `phase0/README.md` |
