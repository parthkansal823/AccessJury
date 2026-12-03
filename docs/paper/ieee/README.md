# IEEE conference version

Six-page IEEE two-column version of [MANUSCRIPT.md](../MANUSCRIPT.md) (updated 3 December 2026), prepared for IEEE SANKALP 2027, Track 6: Security and IoT. The venue limits papers to 6 pages including references; up to 2 more pages cost an extra fee. The manuscript remains the full-length source. Every number here is copied from it and from the frozen `experiments/*.json` reports.

| File | Purpose |
| --- | --- |
| `main.tex` | Paper (`IEEEtran`, conference mode) |
| `references.bib` | All 17 manuscript references, formatted for `IEEEtran.bst` |
| `figures/uncertainty-study.pdf` | Vector figure, regenerate with `python experiments/plot_ieee_figures.py` |

## Overleaf

1. Upload `adaptive-iam-ieee-overleaf.zip` (one folder up) through **New Project → Upload Project**, or upload the three items above, keeping `figures/`.
2. Compile with pdfLaTeX (Overleaf's default). `IEEEtran.cls` and `IEEEtran.bst` come with Overleaf.
3. Check the page count is 6 or fewer. Without a local TeX install, the estimate from character counts is about 5.5–6 pages. If the paper runs over, first shrink the figure (`plot_ieee_figures.py`, `figsize` height), then fold Table II into the text.

Algorithm 1 matches `backend/app/main.py` (login, requests, votes, access), `backend/app/reviewers.py` and `backend/app/store.py`. If that policy code changes, update the algorithm.

## Before submission

- The authors, their order and e-mail addresses match the authors' Overleaf paper. The supervisor is thanked in an Acknowledgment section, which is hidden in blind mode. Delete that section if you don't want it.
- This paper replaces the earlier conceptual Overleaf paper ("Adaptive Identity and Access Management for Zero Trust Systems Using Blockchain"). That paper's projected accuracy figures, honeypot, voting-feedback training and "tamper-proof" claims don't match the implemented system, so this one doesn't reuse them.
- The venue does not say whether review is double-blind. If it is, set `\blindtrue` near the top of `main.tex`.
- `\artifactlink` points to the public repository, https://github.com/parthkansal823/AccessJury. Because the URL contains an author's username, blind mode replaces the link with "will be released after review". Before submitting, push the paper sources and `experiments/plot_ieee_figures.py` so the repository matches what the paper claims.
- Run the venue's similarity check (limit below 20–25%) and IEEE PDF eXpress checks if the venue requires them.
- Add the IEEE copyright notice only at camera-ready, using the text the venue provides.
