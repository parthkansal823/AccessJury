# Research implementation and evidence

Source: [final paper](../research/papers/final/FINAL_IEEE_Paper_Humanized_WithFormulas.docx). The [original-asset index](RESEARCH_INDEX.md) maps the preserved proposals, reports and diagrams. The implemented research improves the proposal where its assumptions are weak and records the reason. This guide describes the evidence available on **24 October 2026**; historical reports retain their own measurement dates.

## Start here: what the research asks

Adaptive IAM studies two separate decisions. Authentication asks, "Who is signing in, and is extra verification required?" Authorization asks, "May this authenticated person use this resource now?" A risk model can inform verification. Resource owners, quorum policy and server checks determine permission. The experiments measure parts of this system; they do not establish that a simulated suspicious login was a real attack.

| Research question | Controlled comparison or hypothesis | Observed answer and scope |
| --- | --- | --- |
| Does calibration improve the decisions, or mainly the probability estimates? | Give raw and calibrated scores equal validation threshold tuning | Five complete synthetic fits improve probability loss; matched ranking and decisions remain identical |
| Does an 80% validation detection target transfer to new samples? | Freeze selection, then evaluate fresh held-out events | Five-fit mean test detection is 77%; a validation target is not a guarantee |
| Can uncertainty add useful verification under shift? | Baseline versus marginal/class-conditional gates and always-challenge | Class-conditional sets add detection and substantial friction; masking breaks suspicious coverage |
| Does better cold-user scoring improve observed-log behavior? | Common user/computer fields, same timestamp groups, same validation budget | Backoff removes forced zero scores, with concentrated cold-user alerts and a 2014 workload regression |
| Can an actually fitted anomaly model maintain a future alert budget? | Six Isolation Forest configurations, validation-only selection, fixed forest/count controls | One 2015 diagnostic improves; both 2014 monthly test workloads regress |
| Does the justification model understand requests beyond its templates? | Group-separated synthetic text, frozen author diagnostics, planned independent annotation | Diagnostic language failures are measured; independent human validation is pending |
| Do implemented access rules fail safely? | Functional/security tests and measured local chain outage phases | Local checks support specified failure behavior; tests do not establish deployment attack accuracy |

The research contribution is an executable system with explicit authority boundaries, reproducible comparisons and retained failures. Existing algorithms are applied and evaluated. A claim of a new learning algorithm, first combined IAM system or universal improvement would need separate evidence and related-work review.

## Evidence map and reading order

| Evidence family | Data and labels | What its metrics can support | Detailed guide / frozen artifact |
| --- | --- | --- | --- |
| Main risk and text benchmark | Author simulator and generated text templates | Agreement with the specified generator/template construction | [Experiments](../experiments/README.md), [results](../experiments/results.json) |
| Attribution controls | Five fresh simulator fits | Calibration versus threshold-tuning attribution within one simulator | [Control report](../reports/Adaptive%20IAM%20validation%20controls.md), [protocol](../experiments/risk-protocol.json) |
| External RBA sample | Creator-synthesized public records; sparse takeover and Attack-IP proxy labels | Historical proxy analysis and label-eligibility failure | [Experiments](../experiments/README.md#external-generator-and-eligibility-failure), [historical report](../experiments/external-study.json) |
| Uncertainty stress study | Five independent simulator fits and four fixed test conditions | Detection/friction costs and conditional coverage failures | [Uncertainty](UNCERTAINTY_STUDY.md), [report](../experiments/uncertainty-study.json) |
| LANL 2015 | Real deidentified enterprise records; sparse controlled exercise tuples | Exact selected-tuple recall and unlabeled alert workload | [2015 guide](LANL_STUDY.md), [report](../experiments/lanl-study.json) |
| LANL 2014 files 00 and 01 | Real successful authentications with no attack labels | Unlabeled workload and history coverage | [File 00](LANL2014_STUDY.md), [file 01](LANL_MONTH01.md) |
| Count and trained models | Same observed user/computer projection and chronological rules | Conditional model comparisons; no true-negative accuracy | [Count models](REAL_AUTH_MODELS.md), [trained models](REAL_AUTH_TRAINING.md) |
| Language collection | Author expectations now; blind independent labels still pending | Present diagnostics; future text-intent agreement | [Annotation](ANNOTATION.md), [diagnostics](../experiments/multilingual-results.json) |
| Authentication, grants and audit | Invented security fixtures and specified local chain measurements | Protocol mechanics, failure states and recorded local timings | [Authentication](AUTHENTICATION.md), [QBFT](WEB3_NETWORK.md), [audit proofs](AUDIT_PROOFS.md) |

```mermaid
flowchart TD
    Q["State a question and operational cost"] --> P["Freeze protocol, source identity and outputs"]
    P --> D{"Evidence source"}
    D --> S["Synthetic data: retain generator and seed"]
    D --> R["Observed records: retain provenance and selection limits"]
    S --> L{"Are labels eligible for the requested metric?"}
    R --> L
    L -->|Yes| F["Split before fitting, calibration and selection"]
    L -->|No| U["Report ineligibility or unlabeled workload"]
    F --> C["Compare fixed controls on the same held-out cases"]
    C --> E["Retain counts, uncertainty, failures and regressions"]
    U --> E
    E --> A["Publish aggregates, hashes and reproducibility commands"]
    A --> B["Keep research scores separate from live grant authority"]
```

## Models and features in plain language

The [runtime research model](../backend/app/risk.py) uses ten contextual features: unknown device, unknown location, VPN use, failed attempts, deviation from the reference hour, login velocity, account youth, travel distance, resource sensitivity and prior risk. `features()` converts them to a numeric vector; `dataset()` constructs synthetic vectors and stochastic labels. Several contextual fields are simulator/demo inputs rather than trusted organizational telemetry, so a feature's presence does not establish that it can be securely collected in deployment.

Logistic regression combines weighted feature contributions into a probability-shaped score. A random forest combines many decision trees and can represent interactions. Their fixed blend is `s = 0.4*p_LR + 0.6*p_RF`. A separately fitted sigmoid maps the raw score onto another probability estimate. With a positive slope it preserves ordering: a login ranked above another remains above it. That explains why calibration can improve squared probability error while ROC-AUC, average precision and equally tuned decisions stay unchanged.

There are three different thresholds. `t_C` decides a binary label for classifier evaluation. `t_L` determines whether authentication needs a challenge or block. `t_H` marks the high-risk block boundary. Improving F1 at `t_C` does not establish that decisions at `t_L` or `t_H` are safer. The server's identity verification, review rules and grant checks remain separate from all three experimental thresholds.

Real-log models use a different feature space. Count models ask whether a user/computer association is rare compared with its strictly earlier history. Backoff uses earlier global computer frequency when the user has little history; decay gives older observations less influence. Isolation Forest learns unusual combinations of nine historical frequency, novelty and recency features. Its score means "unusual relative to this reservoir," not "probability that this is an attack." The [feature equations and training sequence](REAL_AUTH_TRAINING.md#nine-strictly-prior-features) document this separate task.

## Metric dictionary and denominators

For a binary labeled task, `y=1` means the study's suspicious label, `N` is the number of evaluated rows, and `TP`, `FP`, `TN`, `FN` refer to decisions at the stated classification threshold. These symbols refer to the available reference labels; they do not turn author expectations or proxy labels into verified attacks.

| Quantity | Definition | How to read it |
| --- | --- | --- |
| Accuracy | `(TP+TN)/N` | Can be high by always predicting the majority class |
| Precision | `TP/(TP+FP)` | Fraction of flagged rows labeled suspicious; requires meaningful positive and negative labels |
| Recall | `TP/(TP+FN)` | Fraction of reference positives detected at the stated threshold |
| F1 | `2*TP/(2*TP+FP+FN)` | Precision/recall tradeoff at one threshold; not an access-policy guarantee |
| ROC-AUC | Probability a positive ranks above a negative, giving ties half credit | Ranking across thresholds; requires both classes |
| Average precision | Sum of recall increments weighted by precision | The protocol's `average_precision_pr_auc` is average precision, not trapezoidal PR integration |
| Brier loss | `sum((p-y)^2)/N` | Squared probability error; lower is better, and it combines calibration and discrimination |
| Fixed-bin ECE | `sum((n_b/N)*abs(mean_probability_b-positive_fraction_b))` | Ten-bin descriptive calibration gap in the retraining control; binning/sample dependent |
| Suspicious challenge/block detection | `suspicious rows with p>=t_L / suspicious rows` | How often the simulated/proxy suspicious class gets extra verification or a block |
| Legitimate friction | `legitimate rows with p>=t_L / legitimate rows` | Extra verification/block burden on labeled legitimate rows; not defined from unlabeled LANL traffic |
| Overall alert fraction | `alerts / evaluated events` | Workload on the specified population, including unlabeled records |
| Unlabeled alert burden | `alerts on unlabeled events / unlabeled events` | Not a false-positive rate: some unlisted events may be malicious |
| Exact exercise-tuple recall | `unique matched exercise tuples alerted / unique selected test exercise tuples` | Uses unique tuples; duplicate authentication rows do not create more reference compromises |
| Conformal coverage | `prediction sets containing the reference label / evaluated rows` | Set coverage, separate from accuracy, detection and per-event safety |
| Advisory coverage | `non-abstaining assessments / all assessments` | Whether the text adviser returns a definite answer, independent of correctness |

Undefined values require reading the protocol. The main synthetic classifier uses scikit-learn's explicit `zero_division=0` for precision/recall/F1; that is a reporting convention when a class or prediction denominator is absent. External binary tasks fail eligibility when required partitions lack both classes. Real-log recall is `null` when there are no eligible selected test reference tuples. A `null` budget threshold disables alerts when a top tied score group alone exceeds the allowance; it does not mean a score of zero. Language class rates and kappa can also be `null` when their denominators are undefined. Never replace a missing metric with an invented success rate.

As a simple example, 80 alerts among 100 reference-suspicious rows gives 80% recall. Fifty challenges among 900 labeled legitimate rows gives 5.56% friction. If those 900 rows are only unlabeled logs, the same ratio is 5.56% unlabeled workload; the experiment cannot call it false-positive rate or legitimate-user friction.

## Why these controls and ablations are retained

| Control or ablation | Question it resolves |
| --- | --- |
| Always-legitimate classifier | Could class imbalance explain a seemingly good accuracy? |
| Conceptual static credential policy | What detection is supplied by contextual verification beyond assumed accepted credentials? This is a policy reference, not a password-cracking experiment |
| Raw/calibrated equal operating points | Does probability calibration change the ranking or are threshold choices responsible for decision changes? |
| Unchanged calibrated 0.3/0.7 cutoffs | What fails when a new score scale is used with old policy thresholds? |
| Always-challenge | What is the trivial detection ceiling and its full legitimate-user challenge cost? |
| Common user/computer count models | Does a learned model improve over transparent models using the same observables? |
| Fixed versus validation-selected forest | Does the bounded parameter search improve the stated future workload objective? |
| Cold-user and new-pair strata | Does aggregate workload conceal concentrated history-coverage failures? |
| Frozen author language diagnostics | Which practical failures appear without selecting a model from those cases? |

Paired bootstrap intervals compare predictions on the same resampled cases conditional on one fitted model. Five fresh fits measure additional variation from fitting and new simulator samples. Neither supplies independence across organizations. Wilson intervals in the uncertainty study describe conditional event rates; repeated-seed means, sample SD and ranges are descriptive. Temporally dependent LANL records and ten related exercise tuples are not treated as millions of independent trials.

## Paper-to-code scope

| Paper concept | Prototype approach | Evidence boundary |
| --- | --- | --- |
| `0.4 * logistic regression + 0.6 * random forest` | Reproducible paper baseline and improved risk candidate | Synthetic held-out evaluation |
| Context and anomaly scoring | Contextual features, explicit policy guards, model explanations | Synthetic signal realism is limited |
| TF-IDF + Naive Bayes, BERT fallback | Baseline text classifier, improved candidate, optional configured BERT | BERT improvement must be separately measured |
| LLM-selected reviewers | Deterministic eligible selection; optional constrained Ollama recommendation | LLM does not establish authority |
| Owner weight 1.5; other weight 1.0 | Weighted human quorum with fixed eligible denominator | Votes express policy approval, not attack truth |
| 48-hour review deadline | Deny expired unresolved requests | Server time is authoritative |
| Smart-contract timed grants | Backend expiry plus optional deployed local Solidity registry | Real local EVM behavior; production resilience unestablished |
| SHA-256 permissioned blockchain | SQLite hash chain with optional Ethereum checkpoints | Single trusted local chain; no independent distributed consensus |

## Evaluation discipline

Paper figures of 85–92% risk accuracy and 83–89% NLP accuracy are projections drawn from related work, not observations from this implementation. Quote actual numbers only from a generated experiment report, with dataset size, seed, split, hardware and conditions.

Compare candidates on the same held-out examples. Tune models and calibration on training/validation data only. Keep the test split untouched by model selection. Report suspicious-class recall, precision, ROC-AUC, PR-AUC, Brier score/calibration, and latency alongside accuracy. For text, group generated templates before splitting so near-identical variants do not inflate the test result.

The risk report separates binary classification metrics from authentication policy. The paper baseline uses 0.3/0.7 boundaries; the candidate chooses a low challenge boundary on validation data to meet an 80% suspicious-detection target, while retaining high cutoff 0.7. Read `suspicious_challenge_or_block_recall`, `suspicious_direct_allow_rate` and `legitimate_friction_rate`: reduced friction can mean more suspicious logins proceed directly. The rejected ablation of calibrated probabilities with unchanged paper cutoffs makes that failure explicit. Calibration gains alone do not establish a stronger security policy. Always-legitimate and static-password baselines expose misleading accuracy under imbalance.

The NLP report preserves the original TF-IDF/Naive Bayes threshold-0.5 baseline (60.25% accuracy, 0.625% suspicious recall) and a validation-tuned threshold-0.16 result (81% accuracy, 52.5% recall, F1 0.688525). This is exploratory reanalysis of already reported template groups, not a new untouched language test. The word/character TF-IDF logistic candidate is rejected for worse validation macro F1 and a 50% legitimate flag rate, despite a perfect result on the tiny held-out template sample. Neither test outcome reverses the validation selection. Runtime lexical flags, support-based abstention and optional BERT are outside these binary classifier scores. No BERT benefit or general language performance is claimed.

`experiments/case-study.json` measures the separately frozen runtime on 32 manually authored cases, including negation, quoted threats, prompt injection and Hindi/Hinglish. It flags 12/16 author-suspicious cases, falsely flags 2/16 author-benign cases and abstains on 7/32. These author expectations are diagnostic labels rather than verified attack truth. No model/threshold was changed from these cases, and every case still requires human owner/quorum approval.

Synthetic labels are produced by a controllable simulation, so high scores demonstrate agreement with that simulation. They do not demonstrate resistance to real attackers or generalization to a company's users. Latency excludes unknown external network delays unless specifically measured.

Access-review votes must never be automatically converted into authentication attack labels. Approval of a legitimate business need does not show whether credentials were stolen; such a feedback loop could poison a risk model. Retraining requires separately verified outcomes and provenance.

## Measured uncertainty and candidate rejection

`experiments/robustness.json` contains 1,000 paired class-stratified bootstrap replicates and five fresh 2,000-event batches with a frozen model. The F1 difference's 95% interval crosses zero. Brier loss and legitimate friction decrease, while suspicious challenge/block recall also decreases. These are conditional simulator comparisons, not retraining stability or real-world significance.

`experiments/candidate-study.json` compares three model families on an independent 12,000-event seeded sample. Validation retains the calibrated original blend. The selected model's new test policy detection is 78.47%, below its 80% validation target. The study does not replace the runtime model or choose a candidate from test results. Rejected candidates and poorer outcomes remain visible.

The [original evidence report](../reports/Adaptive%20IAM%20evidence%20study.md), [validation-control report](../reports/Adaptive%20IAM%20validation%20controls.md) and [manuscript draft](paper/MANUSCRIPT.md) explain the protocols, actual results and research limitations. The bibliography contains verified primary readings rather than all claims copied from the original report.

## Completed validation upgrades

`experiments/risk-protocol.json` fully retrains five prespecified seeds and gives raw/calibrated probability representations equal validation operating-point tuning. Classification, challenge and mapped-block decisions are identical for both controls in every run. Mean Brier loss improves 0.180707→0.113446 and fixed ten-bin ECE 0.248165→0.021704; average precision remains 0.495279 and F1 remains 0.462163 for both tuned controls. Mean matched-policy detection/friction are 86.99%/58.93% for both. Thus calibration does not explain an improved ranking or matched-policy outcome. The separate 80%-validation target achieves only 77.00% mean test detection, range 70.00–81.49%. Per-run values, reliability counts, sample SD and ranges remain visible; no model is selected from these tests or replaces the runtime.

`experiments/external-study.json` completes provenance, eligibility and two fresh-fit studies of 200,000 public creator-synthesized events. Only three takeover-positive rows exist: takeover studies fail class eligibility and report no invented metrics. Attack-IP proxy chronological F1 improves 0.087257→0.140454, while user-disjoint F1 regresses 0.155654→0.154626. This proxy is not takeover truth. Unchanged calibrated 0.3/0.7 policy allows every test event in both proxy studies; that failure remains an explicit ablation, not a deployment recommendation. Prefix sampling, incomplete archive verification, user overlap/time overlap and missing feature defaults limit interpretation.

Those tracked RBA measurements retain the original event-row history/split implementation. The 24 October 2026 code review identified same-timestamp ordering as an additional validity limit: one row could affect its peer's historical features, and nominal chronological cuts could split timestamp ties. The corrected future protocol, `rba-evaluation-v2`, scores whole timestamp groups before updating history, keeps groups intact at partition boundaries and excludes a final group bisected by the row limit. Earlier cache entries are incompatible. New external-study runs write separately under `experiments/output/rba-evaluation-v2/`; no frozen report, fitted artifact or reported score was regenerated during the review. Revised metrics require a separately identified run and cannot be inferred from the historical results.

`experiments/multilingual-results.json` records 18 translated author diagnostics: 5/9 suspicious flagged, 4/9 benign falsely flagged, six abstentions (every Hindi item), and warm case latency around 0.75–0.77 ms in the recorded environment. The blind [annotation workflow](ANNOTATION.md) validates complete labels from at least two distinct named human attestations and third-person disagreement adjudication, with agreement statistics. Independent human labels are still pending; editable attestations do not prove identity/independence. No BERT performance is claimed.

The optional [four-validator QBFT study](WEB3_NETWORK.md) measures real local consensus crash outages with an authenticated isolated signer. It permits access/new checkpoints with one node stopped, denies both with two stopped and confirms recovery/revocation. Six sequential confirmations have median 1010.445 ms (769.14–1415.76 ms). Four containers on one host remain under one administrator; no Byzantine, wide-area or independently administered result is claimed. Authentication now has [cryptographically verified passkey/TOTP APIs](AUTHENTICATION.md), software-authenticator tests and observed-context session step-up. Hardware usability, trusted device telemetry and production assurance remain unestablished.

## Real-log training and audit evidence

The [learned real-authentication extension](REAL_AUTH_TRAINING.md) fits 18 Isolation Forest estimators on three 30,000-row warmup reservoirs, processing 14,275,164 observed events and testing 3,874,417 later events. Six configurations per slice are compared using validation alert-budget stability, with no test-label selection. On the retrospective 2015 sample, the selected forest recalls 7/10 known exercise tuples with 3,507/886,214 unlabeled alerts (0.3957%); the fixed forest recalls 6/10 with 3,533 unlabeled alerts. Selected forests increase unlabeled workload on both 2014 slices, to 1.9808% and 2.3241%. Missing negative labels prevent an accuracy or false-positive-rate claim. The [aggregate](../experiments/real-auth-training.json), actual weight hashes and [figure](../experiments/figures/real-auth-training.svg) preserve these outcomes and execution provenance. None replaces live authentication policy.

[Audit inclusion proofs](AUDIT_PROOFS.md) add bounded append-only Merkle commitments over the canonical local ledger, hash-only portable evidence, a strict offline verifier and optional contract-confirmed batch anchoring. The tree follows RFC 9162 domain separation and shape with custom IAM leaves; it is not a new cryptographic algorithm or full Certificate Transparency implementation. Local roots require an independently trusted comparison root. Per-event anchors remain, so no gas savings are claimed. Single-host validators do not establish independent administration, and proof possession grants no access.

## Improving research validity next

The [fixed real-authentication model comparison](REAL_AUTH_MODELS.md) adds the separate [2014 LANL release](LANL2014_STUDY.md), with 4,909,698 usable events, and global-backoff/time-decay novelty models. On the retrospective 2015 window, the common user/computer lifetime control recalls 6/10 exercise tuples with 0.9492% unlabeled burden; decay recalls 7/10 with 0.6397% burden. This uses different observables from the earlier 8/10 source/destination edge baseline. On the unlabeled 2014 release, decay increases burden from 1.1390% to 1.5243%, and both backoff models alert on 484/492 cold-user events. The extension fixes forced zero scores for these cold users but does not establish better cold-user detection. Both releases originate from the same institution with undisclosed collection dates. [Measured aggregate](../experiments/real-auth-model-study.json) and [figure](../experiments/figures/real-auth-models.svg) preserve every fixed model and regression; no candidate is selected from these test outcomes.

The [LANL study](LANL_STUDY.md) adds real deidentified enterprise authentication from a single historic institution, distinct from the synthesized RBA corpus. A bounded public prefix is evaluated chronologically with past-second history and a label-free validation alert budget. The [artifact](../experiments/lanl-study.json) retains acquisition hashes, complete-time-group handling, separate authentication-row and unique-compromise denominators, and explicit sparse-label eligibility. The time endpoint was chosen after consulting a public exercise example; this feasibility selection is disclosed rather than described as preregistered or representative. Known exercise recall is conditional on that sample. Unlisted events are unlabeled; no false-positive rate, general account-takeover accuracy or deployment improvement follows.

The [uncertainty stress study](UNCERTAINTY_STUDY.md) adds five fresh independent model fits, separate probability/conformal calibration and four fixed test conditions (IID, covariate shift, telemetry masking and label shift). Marginal and class-conditional prediction sets can only add verification to the baseline; always-challenge exposes the trivial detection/friction ceiling. The frozen [artifact](../experiments/uncertainty-study.json), [figure](../experiments/figures/uncertainty-study.svg) and Experiments console show measured costs and coverage failures as well as detection changes. The method applies established conformal prediction; it claims neither algorithmic novelty nor real-deployment accuracy, and changes no live authorization rule.

1. Obtain independently verified organizational outcomes with enough positives for each prespecified partition; the synthesized RBA prefix lacks eligible takeover labels, while LANL provides sparse controlled exercise labels.
2. Combine user separation with a later-time test where feasible, report class imbalance and test distribution shift. Existing user-disjoint cohorts overlap in time.
3. Collect independently labeled human justifications through the completed blind workflow; judgments remain distinct from attack outcomes and authorization votes.
4. Extend the matched calibration controls to independent populations with uncertainty and false-positive burden; current repeated seeds share a simulator.
5. Benchmark optional BERT and LLM components independently before claiming gains.
6. Test privacy-preserving features, fairness across groups, and data retention.

The final Word/PDF research assets remain unchanged. The obsolete remote `ProjectInfo.md` proposed a different unfinished stack; the implemented Python/React architecture supersedes that scaffold. Verified primary readings and a claim-evidence map live in [research notes](../research_notes/Adaptive%20IAM%20evidence%20study/readings.md) and [gap analysis](../research_notes/Adaptive%20IAM%20evidence%20study/gap-analysis.md). A new manuscript must cite measured artifacts, distinguish simulations from external evidence, and avoid unsupported first-system or unified-novelty claims.

## Privacy, ethics and publication boundaries

Public availability does not remove privacy risk. LANL identifiers are deidentified, but their temporal associations can still expose behavior. Raw events, learned history dictionaries and local model weights remain in ignored local directories. Publish aggregate counts and provenance rather than account/computer identifiers, secrets, credentials, token-bearing logs or annotators' actual names. Hashes identify artifacts relative to a trusted comparison; hashing a guessable identifier is not anonymization. The source studies document their rights statements and partial-archive integrity limits.

For new organizational collection, obtain the organization's data-owner authorization and the applicable institutional ethics review before collection. Define purpose, minimum fields, access restrictions, retention/deletion, participant communication where appropriate and incident handling. Keep an identifier mapping separately restricted if one is needed. This repository does not implement a complete research-governance or privacy program and does not establish approval for a new study.

Text annotators need language competence, informed participation and independent collection. Retain actual names privately for supervised verification, publish pseudonyms only where appropriate, and record unresolved intent as uncertain. Reviewer votes answer whether a business request should be approved. They must never be substituted for verified compromise labels or silently fed back into the risk model.

Fairness is unmeasured. Geography, VPN use, shared devices, shift work and accessibility needs may affect challenge burden, but the available corpora do not support demographic fairness claims. A future protocol should justify any sensitive group collection, predefine sufficiently sized subgroup analyses and report coverage, detection and challenge costs together. No current aggregate score establishes equal treatment or usable MFA for real participants.

## Academic handoff and completion criteria

The repository supplies a completed, reviewable **prototype and documented evidence snapshot**. Independent human labels, prospective organizational evaluation and external deployment review remain future studies; they cannot be completed by writing additional documentation or inventing labels. [Roadmap](ROADMAP.md) separates delivered work from those evidence boundaries.

A submission or demonstration snapshot should contain:

1. A revision identifier and date, dependency/runtime versions, the preserved [asset manifest](../research/assets-manifest.json) and the result of `python scripts/verify_research.py`.
2. The exact frozen reports cited in the text, their source/protocol hashes, seed lists, input digests and the guide for each data acquisition. A newer implementation hash must not be presented as the code that produced an older measurement.
3. A clear method-to-artifact mapping, metric denominators, eligible/missing labels, all fixed controls and retained regressions. Keep historical RBA results explicitly separate from unmeasured `rba-evaluation-v2`.
4. Figures generated from the cited frozen reports, with units, population, aggregation and measurement conditions. Environment-dependent timing is not a service-level guarantee.
5. The [manuscript](paper/MANUSCRIPT.md), [verified bibliography](paper/references.bib), original-asset index, limitations and reproduction instructions. Authors, affiliations, ethical approvals and new human collection must be confirmed by the actual researchers.

The [experiment command map](../experiments/README.md#choose-a-reproduction-task) is the entry point for reruns. Prefer new ignored output locations for new measurements and retain the existing reports as dated evidence. A changed protocol needs a new identity and separate interpretation; source checks and invented-fixture tests verify mechanics without creating new real-world results.
