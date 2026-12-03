# Adaptive IAM: complete project guide

This guide explains the project from the problem it solves to the code that enforces it. Read it first, then follow the [documentation index](README.md) for exact API, schema, deployment and research details. The delivered system is a local research prototype with reproducible evidence and documented limitations.

## Contents

1. [Problem, objective and scope](#1-problem-objective-and-scope)
2. [The whole system at a glance](#2-the-whole-system-at-a-glance)
3. [Authentication in simple terms](#3-authentication-in-simple-terms)
4. [Authorization and human review](#4-authorization-and-human-review)
5. [Connecting another website](#5-connecting-another-website)
6. [Audit history and optional blockchain](#6-audit-history-and-optional-blockchain)
7. [Models, experiments and evidence](#7-models-experiments-and-evidence)
8. [Demonstration walkthrough](#8-demonstration-walkthrough)
9. [Code and document navigation](#9-code-and-document-navigation)
10. [Setup, operation and verification](#10-setup-operation-and-verification)
11. [Technical glossary](#11-technical-glossary)
12. [Questions for a project presentation](#12-questions-for-a-project-presentation)
13. [Final handoff and completion boundary](#13-final-handoff-and-completion-boundary)

## 1. Problem, objective and scope

A password answers only part of an access question. An account may sign in from an unusual context, and a correctly authenticated employee may still have no permission to read a particular resource. Adaptive IAM separates these decisions:

| Decision | Simple question | Example |
| --- | --- | --- |
| Authentication | Who is signing in, and what verification is required? | Aisha proves account possession with a password and an enrolled factor. |
| Authorization | What may this verified person do now? | Aisha may read `research-vault` only while a valid human-approved grant exists. |
| Audit | What happened, and can retained records be checked? | The system records the request, reviewer votes, grant and permission check. |
| Evaluation | How well did a model behave under a stated protocol? | An offline experiment reports both suspicious-event detection and legitimate-user friction. |

The project implements contextual sign-in, passkeys/TOTP/recovery, natural-language request analysis, eligible human reviewers, weighted owner/quorum policy, timed grants, an audit ledger and a separate OAuth/OIDC website. It also includes isolated tests, Docker modes, backup tooling and offline scientific studies.

The research contribution is an executable system and a measured analysis of tradeoffs, failures and boundaries. The supplied paper motivates the idea; its projected performance is not treated as a measured result. See [research questions and evidence](RESEARCH.md) and the [manuscript](paper/MANUSCRIPT.md).

## 2. The whole system at a glance

```mermaid
flowchart LR
    consoleBrowser["React IAM console"] --> policyApi["Python policy and identity API"]
    policyApi --> policyStore[("SQLite policy and audit state")]
    websiteBrowser["Orbit visitor"] --> websiteServer["Separate website server"]
    websiteServer -->|"OIDC and live permission checks"| policyApi
    policyApi -.->|"Optional configured checks"| localRegistry["Local EVM registry"]
    experiments["Offline evaluation scripts"] --> frozenReports["Measured aggregate reports"]
    frozenReports --> policyApi
```

The Python API is the authority. The React console displays data and sends requests; changing browser controls cannot create a valid grant. Orbit is a separate demonstration website: its business records are examples, but its identity and report-access decisions use the actual provider.

The default local API uses SQLite without requiring a chain. The default Docker stack configures a Ganache registry. A separate optional installation uses four Besu QBFT validators and an isolated signer. These are different operating modes; the [deployment guide](../deployment/README.md) and [private-network guide](WEB3_NETWORK.md) define their exact configuration.

| Layer | Responsibility | Main implementation |
| --- | --- | --- |
| Console | Sign-in, security, requests, votes, studies and diagnostics | `frontend/src/` |
| API and policy | Validate identity, enforce eligibility/quorum and recheck access | `backend/app/main.py`, `identity.py`, `oauth.py`, `developer.py` |
| Store | Atomic state changes, expiry, grants and audit chain | `backend/app/store.py` |
| Advisory models | Contextual risk, request-text analysis and optional reviewer suggestions | `risk.py`, `nlp.py`, `reviewers.py` |
| Relying-party SDKs | Code exchange, signed identity verification and live resource checks | `integrations/node/`, `integrations/python/` |
| Website | Server-held sessions and protected example content | `integrations/examples/` |
| Chain extension | Hash checkpoints, timed grants and proof commitments | `blockchain/`, `backend/app/blockchain.py`, `audit_proofs.py` |
| Research | Data acquisition, chronological studies and frozen results | `experiments/`, `scripts/evaluate_*.py`, `scripts/train_real_auth.py` |

See [architecture](ARCHITECTURE.md) for detailed boundaries and the [data model](DATA_MODEL.md) for table relationships.

## 3. Authentication in simple terms

Think of authentication as entering a building. A password is one proof; an authenticator or passkey is another. Context can make the same account require additional verification. Context is a signal, not proof that a person is an attacker.

```mermaid
flowchart TD
    signIn["Submit account and password"] --> passwordCheck{"Password accepted?"}
    passwordCheck -->|"No"| rejectLogin["Deny and record bounded failure state"]
    passwordCheck -->|"Yes"| safetyPolicy["Evaluate context, enrolled factors and mandatory policy"]
    safetyPolicy --> outcome{"Required sign-in action"}
    outcome -->|"Block"| rejectLogin
    outcome -->|"Verify"| verifyFactor["Verify the required eligible factor"]
    verifyFactor --> verified{"Valid, unexpired, unused proof?"}
    verified -->|"No"| denyFactor["Deny without issuing session authority"]
    verified -->|"Yes"| issueSession["Issue the permitted session"]
    outcome -->|"Allow"| issueSession
    issueSession --> sessionKind{"Private first-factor setup required?"}
    sessionKind -->|"Yes"| setupOnly["Enrollment-only session"]
    sessionKind -->|"No"| normalSession["Normal authenticated session"]
```

Important details behind the diagram:

- **Passkey:** the server verifies a cryptographic response bound to the configured relying-party identity and origin. A saved browser flag is insufficient.
- **TOTP:** an authenticator computes a short-lived code from a shared secret and time. Accepted counters cannot be reused.
- **Recovery code:** a preissued backup proof is usable once. Audit records must not contain its value.
- **Step-up:** a live session may require another factor when observed context changes or durable password-failure signals rise. It loses protected authority until the required verification succeeds.
- **Private first sign-in:** an identity without a factor gets a five-minute setup-only session. It must enroll a factor before protected APIs become available.

Demo mode deliberately exposes public seeded credentials and, before real enrollment, a displayed demo challenge. Once a real factor is enrolled, a stale demo challenge cannot bypass it. `IAM_DEMO_MODE=false` disables public demo authentication, but does not turn a synthetic risk model into a validated production detector.

Console sessions use `sessionStorage`; the theme uses `localStorage`. Website access tokens stay on the website server. Read [authentication](AUTHENTICATION.md) for exact factor, password, proxy and provisioning rules.

## 4. Authorization and human review

Signing in does not create resource permission. A person must request a known resource, give a scoped justification and request a duration. The server recalculates relevant risk and chooses eligible reviewers. Text labels and optional LLM suggestions remain advice.

```mermaid
flowchart TD
    requestAccess["Verified person requests a resource"] --> validateRequest["Validate resource, duration and actor"]
    validateRequest --> advisoryAnalysis["Analyze justification and select eligible reviewers"]
    advisoryAnalysis --> pendingReview["Create pending request"]
    pendingReview --> reviewEvent{"Review outcome"}
    reviewEvent -->|"Owner denies"| deniedRequest["Request denied"]
    reviewEvent -->|"Deadline elapsed"| expiredRequest["Request expired"]
    reviewEvent -->|"Votes arrive"| quorumCheck{"Owner approves, two votes and strict weighted majority?"}
    quorumCheck -->|"No decision yet"| pendingReview
    quorumCheck -->|"Approval policy satisfied"| timedGrant["Create timed local grant"]
    timedGrant --> chainRequired{"Chain extension configured?"}
    chainRequired -->|"No"| liveRead["Recheck live policy before content"]
    chainRequired -->|"Yes"| mirrorGrant["Confirm required event and grant on configured chain"]
    mirrorGrant --> liveRead
```

The diagram focuses on approval and owner veto. Other terminal denial rules and eligibility checks are specified by the [API](API.md) and [server policy](../backend/app/main.py).

### A worked voting example

Suppose the selected panel contains one owner with weight 1.5 and two peer reviewers with weight 1.0 each. Total possible weight is 3.5, so approval needs more than 1.75 approved weight, at least two eligible votes and owner approval.

| Votes received | Approved weight | Result |
| --- | --- | --- |
| Owner approves | 1.5 | Pending: only one vote and no strict majority |
| Both peers approve | 2.0 | Pending: owner approval is still absent |
| Owner and one peer approve | 2.5 | Approval policy satisfied |
| Owner denies | Any | Denied by owner veto |

Uncast votes do not reduce the denominator. The requester cannot vote on their own request. The policy uses server identities and weights, so a client cannot supply a different reviewer ID or weight to change the outcome.

### Permission must remain valid at the read

```mermaid
flowchart LR
    readAttempt["Request protected content"] --> actorCheck["Reload live session or app-token authority"]
    actorCheck --> grantCheck["Check subject, resource, read scope, expiry and revocation"]
    grantCheck --> externalCheck["Check configured chain authority if required"]
    externalCheck --> finalCheck["Recheck deadlines after slow operations"]
    finalCheck --> readDecision{"All required checks pass?"}
    readDecision -->|"Yes"| content["Return protected content"]
    readDecision -->|"No"| denyContent["Deny or report unavailable confirmation"]
```

A UI countdown improves clarity; it does not enforce authorization. A local grant that expires during a slow chain call must not authorize the final response. Revoking the grant or app removes authority independently of what an earlier screen displayed.

## 5. Connecting another website

OAuth/OIDC lets a separate website use IAM for identity. PKCE binds the authorization code to a verifier held by that website server. OIDC adds a signed identity token, which the SDK verifies before trusting the visitor's subject.

```mermaid
sequenceDiagram
    participant Browser
    participant Website
    participant IamProvider
    Browser->>Website: Start sign-in
    Website->>Website: Store state, nonce and PKCE verifier
    Website-->>Browser: Redirect to provider authorization
    Browser->>IamProvider: Authenticate and review consent
    IamProvider-->>Browser: Return registered callback with one-use code
    Browser->>Website: Deliver bound callback
    Website->>IamProvider: Exchange code with PKCE verifier
    IamProvider-->>Website: Access token and signed identity token
    Website->>IamProvider: Obtain keys and matching UserInfo
    Website-->>Browser: Set opaque HttpOnly session cookie
    Browser->>Website: Request protected report
    Website->>IamProvider: Check live subject and resource permission
    IamProvider-->>Website: Bound allow or denial response
    Website-->>Browser: Return content only while checks remain valid
```

State protects the callback transaction; nonce binds the ID token to this login; PKCE binds code redemption. Issuer, audience, authorized party, signature, timestamps and UserInfo subject are checked. A signed identity is still separate from a resource grant.

The website session depends on its originating console session. Logging out or revoking that source session can therefore remove website authority too. Signing into a different console account does not rename the subject inside an existing website session.

Node website sessions can use encrypted same-host SQLite persistence. Python's supplied website remains memory-only. Neither mode is a multi-host session service. Exact SDK setup, cookies, resource mappings and errors are in [integration](INTEGRATION.md) and [Orbit](SAAS_WEBSITE.md).

## 6. Audit history and optional blockchain

An audit event records a relevant action using a canonical representation. The local chain links each record to the previous hash. If someone edits retained history without rebuilding everything consistently, verification detects the mismatch.

```mermaid
flowchart LR
    policyAction["Policy action"] --> localAudit["Append local audit event and previous hash"]
    localAudit --> chainOutbox["Queue optional external checkpoint work"]
    chainOutbox -.-> chainReceipt["Confirm registry receipt when configured"]
    localAudit --> sealedBatch["Seal bounded local Merkle batch"]
    sealedBatch --> proofExport["Export hash-only inclusion proof"]
    proofExport --> trustedRoot["Verify against independently trusted expected root"]
```

There are three different guarantees:

| Mechanism | What it establishes | Important limit |
| --- | --- | --- |
| SQLite hash chain | Retained records form a consistent linked history | An administrator can rewrite a whole local database and reconstruct it. |
| Merkle inclusion proof | A particular sequence/hash leaf belongs to a committed batch root | A root supplied only by the same untrusted bundle is not independent trust. |
| Optional EVM registry | The configured chain stores the expected checkpoint/grant or batch commitment | A local chain and a trusted writer do not establish independent administration. |

When chain enforcement is configured, unavailable RPC or inconsistent registry state denies protected access. A queued transaction is not a confirmed grant. The four-validator QBFT experiment tests actual consensus crash behavior, but all validators still share one administrative host.

Credentials, bearer tokens, OTPs, recovery values and raw secret-bearing prompts must not enter audit events or on-chain payloads. See [proof details](AUDIT_PROOFS.md), [security](SECURITY.md) and [Web3 operations](WEB3_NETWORK.md).

## 7. Models, experiments and evidence

The live risk model combines contextual features with a validation-selected policy. Request-text analysis can classify or abstain. Neither predicts human authorization truth. Optional local language-model reviewer suggestions must pass deterministic eligibility/owner checks; invalid suggestions fall back to policy.

The real-log training studies are a separate offline path:

```mermaid
flowchart LR
    sourceData["Identify source and bounded sample"] --> pastFeatures["Build features from permitted past history"]
    pastFeatures --> warmupFit["Fit using warmup or training data"]
    warmupFit --> validationChoice["Choose thresholds and parameters using validation"]
    validationChoice --> frozenChoice["Freeze the selected method"]
    frozenChoice --> laterTest["Evaluate later held-out events"]
    laterTest --> frozenEvidence["Publish hashes, denominators, regressions and limits"]
    frozenEvidence --> reportOnly["Display and export report without promoting weights"]
```

### Which evidence means what?

| Evidence | What it can support | What it cannot establish |
| --- | --- | --- |
| Seeded synthetic login/request studies | Reproducible comparisons under the stated generator | Production detection accuracy or real attacker prevalence |
| Creator-synthesized public RBA prefix | External-generator proxy/eligibility analysis | Raw enterprise telemetry or takeover accuracy from three positive rows |
| Real LANL enterprise slices | Chronological unlabeled alert burden and eligible sparse exercise-tuple recall | Precision, false-positive rate or independent organizational replication |
| Human access votes | Whether selected reviewers approved a scoped request | Whether an event was a genuine attack |
| Browser/SDK/contract tests | Functional behavior and failure-boundary regression checks | Certified interoperability, hardware usability or production resistance |

The 21 October trained-model study processes 14,275,164 real events across three slices from the same institution and tests 3,874,417 later events. Eighteen Isolation Forests are fit using three 30,000-row warmup reservoirs. Its selected 2015 result finds 7 of 10 eligible exercise tuples with 3,507 alerts among 886,214 unlabeled events; both unlabeled 2014 slices regress in workload. Those denominators and regressions matter more than a single attractive score. See [the training/model card](REAL_AUTH_TRAINING.md).

The historical RBA run has an additional same-timestamp ordering limitation. Corrected `rba-evaluation-v2` code keeps time groups intact and prevents peer-history leakage, but this handoff includes no newly measured version-2 scores. Earlier results must not be relabeled as corrected evidence.

Use the [research guide](RESEARCH.md) for hypotheses, metric equations and artifact interpretation, and the [experiment instructions](../experiments/README.md) before any reproduction that writes results.

## 8. Demonstration walkthrough

Use the documented public demo on loopback with sample data. A private installation requires operator provisioning and factor enrollment instead of seeded credentials.

1. **Start one intended mode.** Follow the root quick start. Check the console and API health; do not start host development and Docker services on the same ports.
2. **Explain Overview.** Point out that session state, human grants and measured studies are different kinds of information.
3. **Sign in as a requester.** In public demo mode, choose a listed account such as Aisha and use the documented seeded password. Complete the factor required by its actual enrollment state.
4. **Open Risk lab.** Submit a context and explain the model score and policy response. State that this assessment creates neither a session nor a grant.
5. **Create an access request.** Request `research-vault` with a clear purpose and duration, such as a one-hour scoped evidence review. Read the server-selected owner and reviewers from the returned request.
6. **Review in separate sessions.** Use the selected eligible reviewers. Show why one owner vote is insufficient and why owner plus peer can satisfy the example quorum. Keep the requester/source session active when demonstrating website access.
7. **Inspect the timed grant.** If Web3 is configured, confirm required synchronization before expecting protected access. A pending receipt is not sufficient.
8. **Open the protected content.** A fresh server permission check must succeed. Demonstrate revocation or expiry using disposable demo state, then repeat the check to show denial.
9. **Show the audit ledger.** Verify the local chain. A security reviewer may demonstrate batch proof export and distinguish local commitments from live chain checks.
10. **Show Experiments.** Select synthetic, count, trained, LANL and uncertainty reports. Identify source, split, denominator, regression and evidence limit before discussing a score.
11. **Optional Orbit journey.** Use the website profile to show identity consent, a sample dashboard and separately protected reports. Sample business records are not real customer data.

Do not project private enrollment secrets, QR payloads, recovery codes, tokens or confidential app secrets during a presentation. The existing [screen captures](images/README.md) are dated examples; no expired screenshot proves current access.

## 9. Code and document navigation

| Change you want to make | Start here | Keep this invariant |
| --- | --- | --- |
| Sign-in or factor behavior | `backend/app/main.py`, `identity.py`, `security.py` | Expiring single-use proof and server-owned identity |
| Review policy or grants | `main.py`, `store.py`, `reviewers.py` | Owner approval, fixed denominator, two-vote quorum and expiry |
| App onboarding or OAuth | `developer.py`, `oauth.py` | Exact callbacks, PKCE, client/source-session/resource binding |
| Schema or retention | `store.py` and module table initialization | Atomic changes, referential intent and no secret-bearing audit payloads |
| Console behavior | `frontend/src/App.tsx`, relevant view and `api.ts` | Stale results cannot replace another identity's state |
| Connected website | SDK plus `integrations/examples/node-site.mjs` or `fastapi_site.py` | Tokens on server; final live permission and local session checks |
| Audit proofs or chain | `audit_proofs.py`, `blockchain.py`, registry and signer scripts | Local and configured external authority must agree |
| Offline real-log models | `experiments/real_auth_models.py`, `real_auth_training.py`, relevant adapter | Past-only history, chronological windows and honest label eligibility |
| Launch or verification | `scripts/`, `.github/workflows/ci.yml` | Temporary test state and preserved assets |

The [data model](DATA_MODEL.md), [API reference](API.md), [frontend guide](../frontend/README.md) and [developer guide](DEVELOPMENT.md) provide exact contracts and commands. The original proposal/paper/report/diagram files are indexed in [RESEARCH_INDEX.md](RESEARCH_INDEX.md).

## 10. Setup, operation and verification

| Need | Canonical instructions |
| --- | --- |
| Local Windows or Unix development | [Root startup](../README.md), [development](DEVELOPMENT.md) |
| Default Docker with registry | [Deployment](../deployment/README.md) |
| Separate demonstration website | [Orbit setup](SAAS_WEBSITE.md), [integration](INTEGRATION.md) |
| Private operator/factors | [Authentication](AUTHENTICATION.md) |
| Optional QBFT installation | [Private network](WEB3_NETWORK.md) |
| Preserve or recover state | [Offline backup/restore](BACKUP.md) |
| Symptoms and safe diagnosis | [Troubleshooting](TROUBLESHOOTING.md) |

`npm run check:complete` runs the installed project checks, including browser fixtures and an ephemeral live-chain API suite. `python scripts/verify_research.py` independently checks the preserved original-asset manifest. Tests must use temporary state; the workspace IAM database and retained chain are not test fixtures.

The 24 October code-review verification is recorded in [CODE_REVIEW.md](CODE_REVIEW.md). Documentation finalization separately checks links, diagrams and asset preservation; it does not invent a new model benchmark or new Docker/Besu measurement. Linux/Python 3.13 remains the Docker/CI target, while the local reviewed interpreter is Python 3.11.

## 11. Technical glossary

| Term | Simple technical meaning |
| --- | --- |
| IAM | Identity and access management: establish who a subject is and control permitted actions. |
| Subject | The verified account to which a token, vote or grant belongs. |
| Resource | A server-known protected object, such as `research-vault`. |
| Scope | The permitted operation; the example protected grant is for reading. |
| MFA | Verification using an additional eligible factor beyond a password. |
| Passkey / WebAuthn | A public-key ceremony verified against the expected origin and relying-party identity. |
| TOTP | A time-based one-time code generated from an enrolled shared secret. |
| Step-up | Reverification required before an existing session can continue protected actions. |
| Bearer token | A credential whose possession can authorize requests while its live conditions hold. |
| OAuth | A protocol for a client to obtain scoped delegated access. |
| OIDC | Identity semantics and signed ID tokens layered on OAuth. |
| PKCE | A challenge/verifier binding that protects authorization-code redemption. |
| State / nonce | Random transaction bindings for callback handling and identity-token verification. |
| Quorum | The minimum eligible participation and owner condition needed for a decision. |
| Strict majority | Approved weight must be greater than half of total selected weight. |
| Timed grant | Permission that becomes invalid when its deadline, revocation or other live condition fails. |
| Risk score | A model estimate under its feature/training assumptions, separate from authorization. |
| Calibration | Adjusting probability estimates so their scale better matches outcomes under the evaluation setting. |
| Abstention | Reporting uncertainty instead of forcing a model label. |
| Train / validation / test | Fit parameters / choose settings / evaluate a frozen choice. |
| Prequential history | Score the next eligible event or time group using only permitted earlier observations. |
| Cold start | Little or no prior history for the user or user/resource pair. |
| Alert burden | The fraction/count of events generating alerts; unlabeled burden is not a false-positive rate. |
| Merkle proof | A short set of sibling hashes linking one leaf to an expected root. |
| Outbox | Durable queued work whose delivery/confirmation can be retried separately. |
| EVM / RPC | Contract execution environment / request interface used to read or submit chain work. |
| QBFT | Byzantine-fault-tolerant consensus configured here with four local Besu validators. |

## 12. Questions for a project presentation

**Why are authentication and authorization separate?** A valid identity does not automatically have a reason or permission to read every resource. The system verifies the person first and checks a live scoped grant at access time.

**Can the LLM approve access?** No. It can suggest eligible reviewers. Deterministic checks, actual human votes and server policy establish authority.

**Why is accuracy alone misleading?** With rare attacks, always predicting legitimate can have high accuracy and detect no suspicious events. Report detection, friction, probability error, eligibility and denominators together.

**Why keep regressions?** A research comparison is useful only if it exposes the costs and settings where a candidate fails. Improved probability error need not improve equally tuned decisions.

**Why is the SQLite chain not a blockchain?** It is a local linked record structure. A database administrator can reconstruct it. The optional EVM path adds separate commitments, but one-host operation still has a shared administrative trust boundary.

**What happens when the chain is unavailable?** With chain enforcement configured, confirmation failure denies protected access. Local policy remains necessary even when a contract says a grant exists.

**Can the UI grant permission by changing its state?** No. The server reloads identity, eligibility, resource mapping, grant deadlines and configured chain authority before protected actions.

**Did the real-log model prove production accuracy?** No. The institution/sampling limits, sparse exercise labels, unlabeled events and workload regressions prevent that claim.

**Why are corrected RBA scores not reported?** Fixing a methodological defect changes the protocol. A new run with its own hashes and results is required; old numbers cannot be renamed as new evidence.

**What does project completion mean here?** A documented, runnable, tested research prototype with preserved evidence and an academic handoff. Independent data collection, interoperability certification and production operations are separate validation projects.

## 13. Final handoff and completion boundary

The project handoff consists of the implementation, setup and recovery instructions, API/schema references, diagrams, reproducible research protocols, measured artifacts, manuscript/bibliography, validation records and preserved original assets. [STATUS.md](STATUS.md) is the short current snapshot; [ROADMAP.md](ROADMAP.md) identifies independent follow-up work.

The documentation cleanup removes six redundant derived text extracts from `docs/research/` and one unreferenced superseded `console-before-repair.jpg` capture. References point to the preserved original documents and their asset index. Useful dated screenshots, scientific figures, measured JSON, original papers/slides/diagrams, reproducibility lockfiles, tests and reviewable configuration templates remain part of the project.

No raw datasets, fitted weights, credentials or local session databases should be added to a submission just to make it look complete. Preserve a reviewed source revision together with measured report hashes and the documented software environment. Run the documented checks in the target environment before a demonstration; submit only authorized research material under the existing license.

The remaining limits are scientific and operational: representative independently labeled organizational data, trusted telemetry, independent language annotation, physical-factor usability, protocol conformance, complete tenant isolation, multi-host sessions and independently administered validators. They are disclosed boundaries, not results supplied by code completion.
