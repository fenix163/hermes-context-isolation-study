# Context Isolation in Multi-Agent LLM Systems

## A Comparative Study of Terminal User Interface Sessions, Kanban Orchestrators, and Self-Tuned Decomposition

**Author:** David Scott (NovaFuse Inc., Ottawa, Canada)  
**Repository:** https://github.com/fenix163/hermes-context-isolation-study

## Overview

This repository contains the LaTeX source, compiled PDF, experimental data, and
scoring tools for a research paper comparing three execution paradigms in the
Hermes Agent framework:

1. **TUI Session Execution** — Single-session terminal interface where all task
   steps share one context window
2. **Vanilla Kanban Orchestrator** — Multi-agent decomposition with generic
   task descriptions and no explicit interface contracts
3. **Self-Tuned Kanban (STK)** — Multi-agent decomposition with explicit
   interface contracts specifying exact function signatures between workers

The paper introduces the **Context Isolation Rubric (CIR)**, a quantitative
framework for measuring the impact of context isolation on agent task quality
across five dimensions.

## Key Results (23 experimental runs)

| Challenge | TUI Mean CIS | Kanban Mean CIS | STK Mean CIS |
|-----------|-------------|-----------------|--------------|
| C1: Code Refactoring   | 8.87 ± 0.86 | 7.09 ± 1.84 | 5.35 |
| C2: Research Synthesis | 8.40 ± 0.00 | 8.40 | 8.40 |
| C3: Bug Diagnosis      | 8.52 ± 0.15 | 8.60 | 8.60 |

**Key finding:** The hypothesis that context isolation through subagent
decomposition uniformly improves task quality is **not supported** by the data.
TUI outperforms vanilla Kanban on tightly-coupled multi-file tasks. STK prevents
catastrophic integration failures but does not fully eliminate integration
mismatches. The optimal paradigm depends on task structure.

## Repository Structure

```
main.tex              Full LaTeX source (1005 lines)
references.bib        Bibliography (14 references)
main.pdf              Compiled PDF (18 pages)
compile.sh            Build script
README.md             This file
arxiv-checklist.md    arXiv submission checklist
score_run.py          Automated CIR scoring script
run_experiments.py    Experiment runner
experiments/          Raw data for all 23 runs (scores.json each)
```

## Building the PDF

```bash
./compile.sh
```

Requires: TeX Live 2026 (pdflatex, bibtex)

## Reproducibility

All 23 experimental runs include raw scores.json files with complete CIR
scores, test counts, and metadata. Challenge task prompts are included in
Appendix A of the paper.

## arXiv Submission

The paper is formatted for arXiv submission. See `arxiv-checklist.md` for
the submission checklist.

### Suggested arXiv Categories

- **Primary:** cs.AI (Artificial Intelligence)
- **Secondary:** cs.CL (Computation and Language), cs.LG (Machine Learning)

## License

MIT License. Copyright 2026 David Scott / NovaFuse Inc.

## Contact

David Scott — info@novafuse.ca — NovaFuse Inc., Ottawa, Canada  
Website: https://novafuse.ca
