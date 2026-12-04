# ANNABELL lecture materials

Materials for a 60-minute introduction to the ANNABELL cognitive architecture for computer-science PhD students.

| File | What it is |
|---|---|
| `slides.md` | Marp slide deck (41 slides incl. section dividers, speaker notes in HTML comments) |
| `handout.md` | detailed handout: update rules, circuits, full worked examples, code tour, exercises |
| `figures/` | Mermaid-rendered diagrams (`*.svg`, `*.png`) and figures extracted from the 2015 paper and architecture note |
| `diagrams/` | Mermaid sources (`*.mmd`) and render config |
| `traces/` | real ANNABELL monitor run of `simple_examples/example1.txt` (`log.txt`), condensed views and `condense_trace.py` |
| `toy/toy_examples.py` | hand-checkable numbers for both worked examples, using the rules transcribed from `src/ssm.cc` |
| `build.sh` | renders everything into `dist/` (`--drive` also copies PDF/PPTX to Google Drive) |

Build: `./build.sh` (needs Node via nvm, `@marp-team/marp-cli`, `@mermaid-js/mermaid-cli`, `md-to-pdf`, Google Chrome).
