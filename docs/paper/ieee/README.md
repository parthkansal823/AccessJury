# IEEE conference paper (6 pages)

This is a six-page, two-column IEEE-format version of [MANUSCRIPT.md](../MANUSCRIPT.md), updated 3 December 2026. It is not tied to any specific conference. The manuscript remains the full-length source. Every number in this version comes from the manuscript and from the frozen `experiments/*.json` reports.

The paper is `main.tex`, titled "Models Advise, Humans Decide: Evaluating Adaptive Access Control for Zero Trust". The Overleaf build on 3 December 2026 came to exactly 6 pages, with about half of the last column free. It contains:
- Fig. 1, a black-and-white architecture figure that traces one request in seven numbered steps;
- Algorithm 1, the server-enforced login and owner-and-quorum authorization rules;
- Table I (single-fit results) and Table II (real-log recall and alert burden);
- Fig. 2, the uncertainty figure.

An earlier eight-page full version was dropped so that only one paper exists; it added a security table, a dataset table, Algorithms 2–3, a calibration figure and a discussion. The long manuscript still holds that material.

| File | Purpose |
| --- | --- |
| `main.tex` | Paper source (`IEEEtran`, conference mode) |
| `references.bib` | 20 references, all cited, formatted for `IEEEtran.bst`. Checked on 3 December 2026 against publisher, DOI, RFC Editor, NIST and dataset pages. The Crosby–Wallach and Platt page numbers come from secondary citations. The file header lists how it differs from the manuscript's `../references.bib` |
| `figures/*.pdf` | Vector figures (`architecture`, `uncertainty-study`), regenerated with `python experiments/plot_ieee_figures.py`. Their text uses a Times-style serif font to match the paper |

## Overleaf

1. Upload `adaptive-iam-ieee-overleaf.zip` (one folder up) through **New Project → Upload Project**.
2. Compile with pdfLaTeX (Overleaf's default). `IEEEtran.cls` and `IEEEtran.bst` come with Overleaf.
3. Check the page count. It must be 6 pages or fewer, references included. If it runs over, apply these cuts in order, recompiling after each:
   1. Lower the uncertainty figure's `figsize` height in `plot_ieee_figures.py` from 2.05 to 1.85, then regenerate the figures.
   2. Delete the sentence about the 18 translated diagnostics in Section V.
   3. Merge the "Synthetic evidence" and "Real and external data" paragraphs of the Limitations.

Algorithm 1 matches `backend/app/main.py` (login, requests, votes, access), `backend/app/reviewers.py` and `backend/app/store.py`. The failure-state results cite tests in `backend/tests/` and the dated reports in `docs/`. If that code changes, update the paper.

## Before submitting to a venue

- Read the venue's call for papers. Check its page limit, template, review mode, similarity threshold and camera-ready rules before you upload.
- Review mode: `\blindfalse` (the default) shows the authors, which suits single-blind review. For a double-blind venue, set `\blindtrue`. It hides the authors and the repository link.
- The authors, their order and their e-mail addresses match the authors' Overleaf paper. There is no Acknowledgment section; it was removed at the authors' request.
- This paper replaces the earlier conceptual Overleaf paper, "Adaptive Identity and Access Management for Zero Trust Systems Using Blockchain". That paper's projected accuracy figures, honeypot, voting-feedback training and "tamper-proof" claims don't match the implemented system, so this one doesn't reuse them.
- `\artifactlink` points to the public repository, https://github.com/parthkansal823/AccessJury. Push the paper sources and `experiments/plot_ieee_figures.py`, so the repository matches what the paper claims. The long manuscript is public there, so a similarity checker may match it. Run a check before submitting.
- Submit to one venue at a time.
- Submit the review copy without a copyright notice. For camera-ready, add the copyright line the venue supplies with `\IEEEpubid{...}` just before `\maketitle`, then check the PDF with IEEE PDF eXpress if the venue asks for it.
