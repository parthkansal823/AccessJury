# Architecture

Adaptive IAM implements two connected decisions: whether a login should proceed, and whether a verified identity may temporarily access a resource. The frontend makes decisions visible; the backend is authoritative.

```mermaid
flowchart LR
  UI[React console] --> API[Python API]
  API --> Auth[Identity and challenge policy]
  Auth --> Risk[Contextual risk model]
  API --> NLP[Justification analysis]
  NLP --> Review[Eligible human reviewers]
  Review --> Policy[Weighted quorum and timeout]
  Policy --> Grants[Time-limited grants]
  API --> Ledger[SQLite SHA-256 audit chain]
  Ledger --> Outbox[Retryable checkpoint and grant outbox]
  Outbox --> EVM[Local Solidity registry]
  Grants --> Gate[Live local and optional EVM permission checks]
  EVM --> Gate
  Website[Relying-party website server] --> OIDC[OIDC identity and permission API]
  OIDC --> API
  Eval[Seeded experiments] --> Risk
  Eval --> NLP
```

## Decisions and boundaries

Risk scores live in `[0, 1]`. The paper baseline uses 0.3/0.7 boundaries. The deployed candidate selects its low challenge boundary using validation data only: the largest threshold meeting an 80% suspicious-detection target; the high boundary remains 0.7. Read the current boundaries from `/api/bootstrap`, rather than hardcoding paper cutoffs. Binary experiment classification uses a separate threshold, so its accuracy/recall is not authentication challenge/block recall. Inference is distinct from policy: a low score does not override mandatory safety checks. Resource requests recompute risk from stored login context plus server-owned resource sensitivity.

TF-IDF/Naive Bayes provides the text baseline with a validation-selected decision threshold. The word/character TF-IDF logistic candidate remains reported but is rejected by its validation gate. Runtime analysis abstains when class support is below 0.65 and can flag explicit bypass language separately; binary experiment scores exclude those abstentions/flags. An optional locally configured BERT classifier must have task-specific labels; a generic sentiment model is not an authorization model.

Review selection is deterministic by default. Optional Ollama suggestions are constrained to eligible reviewer identities, with a deterministic fallback. Reviewer eligibility uses the shared identity directory and reviewer roles; application organization membership is a separate policy. Every request requires human review, regardless of the NLP label. The requester cannot vote on their own request. Owner weight is 1.5, other reviewer weight is 1.0. Approval requires a strict majority of the selected reviewers' total possible weight, at least two votes, and resource owner approval; an owner denial vetoes the request. Uncast votes must not shrink that denominator. The default review timeout is 48 hours. These owner/quorum requirements deliberately strengthen the paper's simple weighted-majority proposal.

Timed grants are checked at access time. Expiry enforcement must not rely only on a UI countdown or a background cleanup process.

Real-log research follows a separate offline path: bounded public acquisition, past-only feature history, warmup-only estimator fitting, chronological validation search, later test and frozen aggregate publication. The API displays those aggregates without loading their fitted artifacts. [The training guide](REAL_AUTH_TRAINING.md) records every candidate and regression. Trained research estimators do not participate in live authorization.

Registered websites use Authorization Code with PKCE. The provider issues RS256 identity tokens and separate opaque, client-bound application access tokens. The relying-party server verifies identity and checks the app's registered resource allowlist plus the subject's live grant before protected content. Console sessions and app tokens have distinct authority. [INTEGRATION.md](INTEGRATION.md) explains the complete flow.

Audit blocks use canonical event serialization and previous hashes. Verification detects retained chain mutation. An administrator able to rewrite the entire database can reconstruct a consistent local chain.

[Audit inclusion proofs](AUDIT_PROOFS.md) supplement that chain with append-only SQLite batch manifests and RFC 9162-style domain-separated Merkle trees over sequence/hash leaves. A security reviewer seals up to 256 contiguous events from one verified snapshot, exports hash-only inclusion bundles, and can explicitly anchor/check the root against the optional EVM registry. Live checks bind roots to the already anchored per-event prefix; portable verification needs an independently trusted expected root. The original event/grant checks remain authoritative. This adds an audit proof index, rather than pruning history or establishing independent administrator trust.

The optional Web3 adapter anchors event hashes and timed, hashed identity/resource grants in `AccessGrantRegistry.sol` on Ganache chain 31337. A retryable SQLite outbox distinguishes pending transactions from confirmed receipts. A grant is mirrored only after its creation event has been anchored and the actual human owner/quorum still validates. Protected console access and website permission responses require a live contract grant alongside the local grant when Web3 is configured. Unavailable RPC, incompatible registry, checkpoint mismatch, expiry and revocation deny access. Owner/security-reviewer revocation removes local authority immediately, with chain synchronization retried separately.

Docker keeps chain/deployer services on an internal bridge with no published RPC, non-root users, read-only root filesystems and restricted privileges. Web services also join an edge bridge for Docker Desktop port publishing; it permits their outbound traffic. The console/API ports bind only to loopback. The chain is a local EVM implementation with a trusted writer and one administrative host; independent-node consensus and resilience are unestablished. See [deployment operations](../deployment/README.md).

## Layout

| Path | Responsibility |
| --- | --- |
| `backend/` | API, models, security policy, storage and tests |
| `frontend/` | Responsive console, accessibility and dark/light themes |
| `integrations/` | OIDC relying-party SDKs, protected website examples and tests |
| `blockchain/` | Solidity registry, Ganache scripts and EVM behavior tests |
| `deployment/` | Docker containers, Nginx and operation notes |
| `experiments/` | Dataset generation, model evaluation and result artifacts |
| `research/` | Original research assets |
| `docs/` | Design decisions, evidence, operations and API guide |
| `scripts/` | Setup, verification and compact agent context |
| `.codex/` | Reviewable project agent and lifecycle hook configuration |

## Identity and application lifecycle

The Security workspace verifies actual passkey signatures, TOTP and recovery codes. Server-observed IP/User-Agent changes and recorded password-failure spikes gate sessions; app tokens depend on their originating console session. Private first login and last-factor removal create an enrollment-only five-minute session. [AUTHENTICATION.md](AUTHENTICATION.md) describes the precise trust limits and secure-mode provisioning.

Organizations scope app managers and eligible app subjects, and current resource-owner membership is rechecked alongside live grants. Prototype identities/resources remain shared infrastructure; organization creation is not a full tenant-isolation boundary. Confidential secret rotation revokes tokens and pending authorizations. Callback diagnostics inspect syntax/exact registration without fetching arbitrary hosts.

The Attack lab executes bounded simulated contexts and observes actual runtime models and existing actor-owned permission state. It records the latest 20 results per actor without creating sessions, requests, votes or grants. It is a diagnostic tool, not attack ground truth.

For consensus experiments, [QBFT](WEB3_NETWORK.md) adds four Besu validators, a constrained isolated signer and three-validator freshness/agreement requirements. Every validator is local to one administrative host; measured crash resilience is distinct from independently operated Byzantine security.

## Read a complete access decision

Consider an analyst who wants four hours of read access to the research vault. Signing in establishes who the analyst is. The access request asks what the analyst wants and for how long. The review decides whether that request should create a grant. A resource read then checks whether that grant is still usable. These are separate server decisions, so a successful sign-in alone cannot return protected records.

```mermaid
flowchart TD
  signIn["Verified console sign-in"] --> submit["Submit resource, reason and duration"]
  submit --> validate["Validate identity, resource and duration"]
  validate --> advisory["Compute risk and text advice"]
  advisory --> reviewers["Select eligible owner and peers"]
  reviewers --> pending["Persist pending request and audit event"]
  pending --> voting["Accept one vote per selected reviewer"]
  voting --> ownerVeto{"Owner denied?"}
  ownerVeto -->|Yes| denied["Deny request"]
  ownerVeto -->|No| quorum{"Owner approved, two votes and majority?"}
  quorum -->|Yes| grant["Create timed read grant atomically"]
  quorum -->|No| finished{"All selected reviewers voted?"}
  finished -->|Yes| denied
  finished -->|No| wait["Remain pending until another vote or timeout"]
  wait --> voting
  wait --> expired["After 48 hours: expire and deny"]
  grant --> chain{"Web3 configured?"}
  chain -->|Yes| confirm["Require live mirrored contract grant"]
  chain -->|No| local["Require live local grant"]
  confirm --> read["Check authority on every resource read"]
  local --> read
```

Risk and text advice are visible evidence for reviewers. Neither is a vote, a grant, a trusted attack label, or a shortcut around the owner/quorum requirement. The current runtime does not reject a resource request solely because its text classifier reports a suspicious or uncertain label; humans still resolve it through the same policy.

### Review and grant states

```mermaid
stateDiagram-v2
  [*] --> pending: Valid request
  pending --> approved: Owner approval, quorum and strict majority
  pending --> denied: Owner veto or all votes without majority
  pending --> expired: Review deadline reached
  approved --> [*]
  denied --> [*]
  expired --> [*]
```

The request remains `approved` when its resulting grant later expires or is revoked. Request status describes the review decision; grant status describes current authority. A grant starts `active`, becomes `expired` when its time runs out, or becomes `revoked` after an authorized owner/security action. Optional chain confirmation is additional metadata, so `active` in SQLite does not by itself mean usable access when Web3 is required.

For three selected reviewers with weights `1.5 + 1 + 1 = 3.5`, approval needs more than `1.75` approval weight. An approving owner plus one approving peer gives `2.5` and satisfies the two-vote quorum. Two approving peers without owner approval cannot grant access. One approving owner alone cannot grant access. An owner denial ends the request even if both peers approved.

## Trust boundaries and failure behavior

| Boundary | Input or dependency | Server responsibility | Failure result |
| --- | --- | --- | --- |
| Browser to API | Forms, route IDs, bearer token, simulated context | Parse strict input, bind actor to session, reload current identity, enforce policy | Reject invalid or unauthorized action |
| API to model | Bounded context and justification | Interpret output as advice, keep thresholds and authority server-owned | Model advice cannot create authority |
| API to optional Ollama | Eligible IDs and bounded nonsecret organizational context | Require owner, unique eligible IDs and 2–3 reviewers; bounded call budget and timeout | Deterministic selection fallback |
| API to SQLite | Identity, challenges, reviews, grants and events | Foreign keys, immediate write transactions, unique votes and request-bound grants | Roll back failed write transaction |
| API to configured EVM | Registry identity, checkpoint and live grant | Check chain/configuration and current contract state | Deny protected access if verification fails |
| Website to IAM | Application token and requested resource | Check active client, scope, organization, source session and live subject grant | Deny or error without protected content |
| Offline report to API | Frozen aggregate research JSON | Validate supported schema, bounds and finite values | Return 503 if evidence cannot be served |

An unavailable optional reviewer recommender has a safe deterministic alternative. An unavailable required permission verifier has no equivalent permission evidence and therefore denies access. This difference is intentional.

The [security guide](SECURITY.md) documents the threat model. [Authentication](AUTHENTICATION.md) explains the console session boundary; [integration](INTEGRATION.md) explains the distinct website session and application token.

## Source map for maintainers

| Behavior | Canonical implementation | Main verification area |
| --- | --- | --- |
| API assembly, login, requests, voting and resource reads | [main.py](../backend/app/main.py) | [backend tests](../backend/tests/) |
| Core schema, immediate transactions, expiry, grant choice and audit hashes | [store.py](../backend/app/store.py) | Security and grant-selection tests |
| Session context, passkeys, TOTP and recovery | [identity.py](../backend/app/identity.py), [security.py](../backend/app/security.py) | Identity tests |
| Runtime synthetic risk and justification models | [risk.py](../backend/app/risk.py), [nlp.py](../backend/app/nlp.py) | NLP and research tests |
| Deterministic reviewer selection and optional Ollama validation | [reviewers.py](../backend/app/reviewers.py) | Security tests |
| OIDC client/code/token policy and organization membership | [oauth.py](../backend/app/oauth.py), [developer.py](../backend/app/developer.py) | OAuth and developer tests |
| Optional EVM mirroring and local-host QBFT reader | [blockchain.py](../backend/app/blockchain.py), [chain_signer.py](../backend/app/chain_signer.py) | Blockchain and QBFT tests |
| Audit batches and portable Merkle proofs | [audit_proofs.py](../backend/app/audit_proofs.py) | Audit-proof tests |
| Read-only aggregate publication and diagnostic scenarios | [research.py](../backend/app/research.py), [lab.py](../backend/app/lab.py) | Research and diagnostic tests |

The complete persistent-table dictionary is in [DATA_MODEL.md](DATA_MODEL.md). Source remains authoritative if a later implementation change differs from a dated explanation. Update the corresponding guide alongside any schema, API or policy change.
