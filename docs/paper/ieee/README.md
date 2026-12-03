# IEEE conference version

IEEE two-column version of [MANUSCRIPT.md](../MANUSCRIPT.md) (updated 3 December 2026), prepared for **IEEE IATMSI-2027**. That is the 5th IEEE International Conference on Interdisciplinary Approaches in Technology and Management for Social Innovation (ABV-IIITM Gwalior with the IEEE MP and Nepal Sections; Conference Record #73195). It takes place in Kathmandu on 20–22 May 2027 and is a hybrid event. The manuscript remains the full-length source. Every number here is copied from it and from the frozen `experiments/*.json` reports.

There is **one final paper**, `main.tex`, written for the strict 6-page limit. A character-count estimate puts it at about 5.6 pages (5.9 on pessimistic assumptions) before float placement, so check the count in Overleaf. It contains:
- an architecture figure (black and white) that traces one request in seven numbered steps (Fig. 1);
- Algorithm 1, the server-enforced login and owner-and-quorum authorization rules;
- Table I (single-fit results), Table II (real-log recall and alert burden) and the uncertainty figure (Fig. 2).

An earlier eight-page full version (security table, dataset table, Algorithms 2–3, calibration figure, discussion) was dropped so that only one paper exists. The long manuscript still holds that material.

| File | Purpose |
| --- | --- |
| `main.tex` | Paper source (`IEEEtran`, conference mode) |
| `references.bib` | The 17 manuscript references, formatted for `IEEEtran.bst`; all are cited |
| `figures/*.pdf` | Vector figures (`architecture`, `uncertainty-study`), regenerated with `python experiments/plot_ieee_figures.py`. Text uses a Times-style serif font to match the paper |

## Overleaf

1. Upload `adaptive-iam-ieee-overleaf.zip` (one folder up) through **New Project → Upload Project**.
2. Compile with pdfLaTeX (Overleaf's default). `IEEEtran.cls` and `IEEEtran.bst` come with Overleaf.
3. Check the page count: it must be 6 pages or fewer, references included. If it runs over, apply these cuts in order and recompile after each:
   - Lower the uncertainty figure's `figsize` height in `plot_ieee_figures.py` (2.05 to 1.85), then regenerate the figures.
   - Delete the sentence about the 18 translated diagnostics in Section V.
   - Merge the "Synthetic evidence" and "Real and external data" paragraphs of the Limitations.

Algorithm 1 matches `backend/app/main.py` (login, requests, votes, access), `backend/app/reviewers.py` and `backend/app/store.py`. The failure-state results cite tests in `backend/tests/` and the dated reports in `docs/`. If that code changes, update the paper.

## IATMSI-2027 requirements

These rules come from the conference site (iatmsi.iiitm.ac.in), read on 3 December 2026. Recheck them before submitting.

| Item | Requirement |
| --- | --- |
| Deadline | Full paper due 20 December 2026; notification 30 January 2027; camera-ready 20 March 2027 |
| Submission | Microsoft CMT: https://cmt3.research.microsoft.com/IATMSI2027/Submission/Index |
| Track | "AI, Data Science, IoT, and Computer Vision-Enabled Technologies" (topic: Data Privacy and Protection, Cyber Security, Surveillance and Fraud Detection) |
| Format | Standard IEEE two-column template. "The page limit is six pages and is strict", including figures, tables and references; also at camera-ready. PDF only, 10 MB or less |
| Review | Single-blind, so author names stay in the PDF (`\blindfalse`) |
| Similarity | Below 25% (Turnitin or similar) before the camera-ready upload; above 25%, the paper is left out of the proceedings |
| Registration (Indian student author) | ₹6,400 (IEEE member) / ₹7,500 (non-member) until 15 February 2027; ₹7,400 / ₹8,500 afterwards; GST not stated |
| Presentation | At least one author registers and presents, in person or online. Papers that are not presented are not published |
| Camera-ready | IEEE PDF eXpress (conference ID 68868X) and the IEEE copyright form |

## Before submission

- The authors, their order and e-mail addresses match the authors' Overleaf paper. There is no Acknowledgment section; it was removed at the authors' request.
- This paper replaces the earlier conceptual Overleaf paper ("Adaptive Identity and Access Management for Zero Trust Systems Using Blockchain"). That paper's projected accuracy figures, honeypot, voting-feedback training and "tamper-proof" claims don't match the implemented system, so this one doesn't reuse them.
- `\artifactlink` points to the public repository, https://github.com/parthkansal823/AccessJury. Single-blind review allows it. Push the paper sources and `experiments/plot_ieee_figures.py` so the repository matches what the paper claims. The long manuscript is public there, so a similarity checker may match it. Run a check first and keep the result below 25%.
- Submit to one venue at a time. If IATMSI rejects the paper (30 January), the next option is ICCCA 2027 (deadline 15 February 2027), which also uses a 6-page IEEE format.
- Submit the paper for review without a copyright notice. For camera-ready only, uncomment `\newcommand{\cameraready}{}` near the top of `main.tex`. It prints the IATMSI notice `979-8-3315-4677-9/27/$31.00 ©2027 IEEE`, the line for papers whose authors are not government employees. Then check the PDF with IEEE PDF eXpress.
