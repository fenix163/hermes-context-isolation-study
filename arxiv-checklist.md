# arXiv Submission Checklist

## Paper: "Context Isolation in Multi-Agent LLM Systems: A Comparative Study of Terminal User Interface Sessions versus Kanban Orchestrator Subagents"

**Author:** David Scott (NovaFuse Inc., Ottawa, Canada)
**Date:** May 24, 2026

---

## Pre-Submission Verification

### Format Requirements
- [x] PDF compiled successfully (15 pages, 455 KB)
- [x] Uses standard article class (no custom document class needed by arXiv)
- [x] All fonts embedded (TeX Live 2026 standard fonts)
- [x] References compiled via BibTeX with natbib (plainnat style)
- [x] Hyperlinks functional via hyperref package
- [x] No page numbers exceeding arXiv limits
- [x] Single-column format (arXiv standard)

### Content Requirements
- [x] Title and author information complete
- [x] Abstract present (150-250 words)
- [x] Keywords included
- [x] Author affiliation includes NovaFuse Inc.
- [x] All sections numbered and referenced
- [x] All citations have corresponding bibliography entries
- [x] All bibliography entries are cited in text
- [x] Figures/tables have captions
- [x] Equations numbered
- [x] Acknowledgments section present
- [x] Appendix with supplementary material (challenge prompts, decomposition examples, statistics)

### Bibliography Audit
- [x] 14 references total
- [x] Mix of peer-reviewed papers (NeurIPS, TACL) and preprints (arXiv)
- [x] Key citations: Vaswani et al. 2017, Liu et al. 2023, Wu et al. 2023 (AutoGen), Qian et al. 2023 (ChatDev), Lewis et al. 2020 (RAG)
- [x] Framework citations: Hermes Agent, LangChain, CrewAI
- [x] Model citation: OpenRouter owl-alpha

---

## arXiv Submission Steps

### Step 1: Create arXiv Account
1. Go to https://arxiv.org/user/register
2. Register with professional email (david@novafuse.ca)
3. Verify email

### Step 2: Choose Categories
- **Primary:** cs.AI (Artificial Intelligence)
- **Cross-list:** cs.CL (Computation and Language) — if work involves LLM text processing
- **Cross-list:** cs.LG (Machine Learning) — if work involves ML methodology

### Step 3: Prepare Submission Package
Required files:
- `main.pdf` — compiled PDF
- `main.tex` — LaTeX source
- `references.bib` — bibliography
- Any figures (embedded in this case via TikZ)

For arXiv, you typically upload:
1. The PDF directly (quickest), OR
2. A .tar.gz or .zip of the LaTeX source (preferred for accessibility)

Recommended: Upload the source package so arXiv can recompile.

### Step 4: Submit
1. Go to https://arxiv.org/submit
2. Start new submission
3. Upload source files
4. Select primary category: cs.AI
5. Add cross-list categories if applicable
6. Enter title, abstract, authors
7. Add comments: 15 pages, 14 references. Code and evaluation artifacts: https://github.com/novafuse/hermes-context-isolation-study
8. Preview and submit

### Step 5: Wait for Moderation
- arXiv moderators review submissions (typically 1-3 business days for cs.AI)
- If flagged as potentially off-topic, respond with justification
- The paper fits squarely in cs.AI (agent architecture, LLM evaluation)

---

## arXiv Formatting Notes

### What arXiv Accepts
- Standard LaTeX classes (article, report, amsart)
- Standard packages (all used here are in TeX Live)
- Embedded figures via TikZ/PGF (no external image files needed)
- BibTeX bibliography

### Common Rejection Reasons to Avoid
- Non-standard document class (not applicable here)
- Missing bibliography entries (all entries verified)
- Font embedding issues (using standard Computer Modern)
- Overfull/underfull hboxes (compile log checked — no errors)
- Figures requiring external files (all TikZ inline)

### License Selection on arXiv
- Select "arXiv.org perpetual, non-exclusive license" (default)
- This allows arXiv to distribute while retaining author rights

---

## Post-Submission
- Share on social media, blog, and NovaFuse website
- Submit to relevant workshops: NeurIPS Workshop on Foundation Models, AAAI Workshop on AI Agents
- Consider submitting to ACL/EMNLP if emphasizing NLP agent aspects
- Update arXiv version with any corrections or additional experiments

---

## NovaFuse Branding Notes
- Author affiliation: "NovaFuse Inc., Ottawa, Canada" — professional, clear
- Acknowledgments mention NovaFuse Inc. as supporting organization — appropriate
- No excessive branding; affiliation is standard academic formatting
- Contact email: david@novafuse.ca — professional domain
- Paper's open-source artifacts serve as portfolio piece for consulting inbound
