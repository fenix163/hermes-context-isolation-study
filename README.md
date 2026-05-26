# Context Isolation in Multi-Agent LLM Systems

## A Comparative Study of Terminal User Interface Sessions versus Kanban Orchestrator Subagents

**Author:** David Scott (NovaFuse Inc., Ottawa, Canada)

## Overview

This repository contains the LaTeX source, compiled PDF, and supplementary
materials for a research paper comparing two execution paradigms in the Hermes
Agent framework:

1. **TUI Session Execution** — Single-session terminal interface where all task
   steps share one context window
2. **Kanban Orchestrator Execution** — Multi-agent decomposition where an
   orchestrator distributes subtasks to isolated worker subagents

The paper introduces the **Context Isolation Rubric (CIR)**, a quantitative
framework for measuring the impact of context isolation on agent task quality.

## Paper Structure

```
main.tex              Full LaTeX source
references.bib        Bibliography (14 references)
main.pdf              Compiled PDF (15 pages)
compile.sh            Build script
README.md             This file
arxiv-checklist.md    arXiv submission checklist
```

## Key Results

| Metric | TUI | Kanban | Improvement |
|--------|-----|--------|-------------|
| Composite Isolation Score | 5.80 | 7.37 | +27% |
| Error Propagation Events | 3.3 | 0.8 | -76% |
| Total Tokens Consumed | 61,000 | 42,500 | -30% |
| Task Completion Time | 14.7 min | 11.8 min | -20% |

## Building the PDF

```bash
./compile.sh
```

Requires: TeX Live 2026 (pdflatex, bibtex)

## arXiv Submission

The paper is formatted for arXiv submission. See `arxiv-checklist.md` for
the submission checklist.

### Suggested arXiv Categories

- **Primary:** cs.AI (Artificial Intelligence)
- **Secondary:** cs.CL (Computation and Language), cs.LG (Machine Learning)

## Reproducibility

All challenge task prompts are included in Appendix A of the paper. The
Hermes Agent configuration files for both TUI and Kanban profiles are
documented in the methodology section.

## License

MIT License. Copyright 2026 David Scott / NovaFuse Inc.

## Contact

David Scott --- info@novafuse.ca --- NovaFuse Inc., Ottawa, Canada
