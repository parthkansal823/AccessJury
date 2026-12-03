# Security boundaries

This is a local research prototype with synthetic runtime scenarios and demo identities. Separate offline studies also use bounded real authentication logs with explicit evidence limits. The current controls and trust boundaries below do not establish that the system is ready to protect sensitive enterprise resources or support a public identity service.

## Threat model in plain language

The protected assets are verified identity/session authority, human review decisions, timed grants, private factor/signing material and retained audit evidence. The implementation assumes the host operating system, application source/configuration and operator-owned keys are trusted. A user may submit malicious forms, reasons, callbacks and protocol messages; those inputs must not become authority.

```mermaid
flowchart LR
  browser["Untrusted browser input"] --> api["Authenticated API and policy guards"]
  website["Registered website server"] --> oauth["Separate app-token and permission guards"]
  oauth --> api
  api --> local["SQLite state and protected runtime keys"]
  api --> advisory["Bounded models and optional local recommender"]
  api --> external["Optional live registry verification"]
  operator["Trusted host administrator"] --> local
  operator --> external
```

Models are inside the trusted application's execution environment, but their predicted labels/reviewer suggestions are not proof of identity, eligibility or attack intent. The host administrator can access local files, replace code and reconfigure the chain. Local hashing, encryption at rest and four same-host validators cannot remove that administrator trust.

| Threat | Implemented control | Remaining boundary |
| --- | --- | --- |
| Guessed or stolen password | Costly salted password hashing, attempt limits, real factors after enrollment, risk gating | Public demo credentials are intentionally known; private first factor starts from operator password trust |
| Stolen console bearer | Expiry, revocation, bound observed context and failure-driven step-up | Same-context bearer replay can evade contextual signals; console XSS can read tab storage |
| Replayed MFA/authorization response | Single-use challenges/codes, atomic TOTP/recovery consumption, PKCE | Host/key compromise can invalidate the assumed verifier boundary |
| Client claims another actor/weight | Actor from authenticated session; reviewer selection and vote weights from server | Operator can directly rewrite trusted identity/policy state |
| Prompt or reason manipulates model | Justification is excluded from reviewer LLM prompts; output constrained to eligible IDs and mandatory owner | NLP labels remain uncertain and require human judgment |
| Stale grant or source session | Live expiry/revocation checks, app/source-session linkage and post-provider rechecks | No promise of zero latency between independent in-flight systems; authority is checked at documented response gates |
| Malicious callback or token substitution | Exact registered callbacks, S256 PKCE, state, issuer, nonce, audience, RS256 and subject checks | Independent OIDC interoperability/security review remains necessary |
| Rewritten retained audit row | Canonical SHA-256 chain, bounded Merkle batches, optional live external commitments | Full local recomputation/tail removal needs separately trusted external evidence to detect |
| Missing or misleading chain verification | Exact local chain/registry policy, required live contract state, fail-closed access | Same-host writer/validator administration is not independent Byzantine trust |
| Untrusted runtime artifact/backup | Protected state directory, explicit restore verification, supported input bounds | `joblib` model loading requires trusted files; hash validation alone does not authenticate an artifact's author |

There is no attacker-independent production accuracy claim for contextual risk. Authentication failures, human approval votes, diagnostic scenarios and sparse public exercise labels have different meanings and must not be combined into invented attack ground truth.

## Authority and role matrix

Global identity roles, selected reviewer status and per-organization roles are distinct. A resource owner is identified by the resource's stored `owner_id`; being assigned the global `resource_owner` role does not own every resource.

| Action | Required server authority | Additional restriction |
| --- | --- | --- |
| Create an access request | Current ordinary console session | Cannot self-request a resource the actor owns; duration/pending limits apply |
| Vote | Current session and identity selected on that request | Not requester; one vote; request still pending |
| Approve a request | Server resolves stored votes | Owner approved, at least two votes, strict majority of all selected weight |
| Read a resource | Current actor's live read grant | Optional required chain confirmation; reviewer/owner role alone grants no read |
| Revoke a grant | Actual resource owner or global security reviewer | Local revocation is immediate; external synchronization is separate |
| Read request/audit views | Actor visibility rules | Security reviewer sees shared global history; others see own/related activity |
| Export/seal/anchor global audit proofs | Global security reviewer with current session | Local integrity and route-specific external prerequisites |
| Synchronize chain outbox | Global security reviewer | Live configured chain policy still applies |
| Create an organization | Current session and recent enrolled-factor verification | Creator becomes admin; per-creator bound applies |
| Add/change/remove membership | Organization admin and recent factor | Existing identities only; preserve a final admin |
| Register/manage an organization app | Its organization admin/developer and recent factor | Owner membership controls resource mapping; subject membership controls sign-in |
| Manage legacy demo app | Global security reviewer in supported demo path | Explicit compatibility exception; it does not make every organization app globally manageable |
| Change security factors | Current actor and required fresh verification | First factor can start from password confirmation; later changes require a factor |

Every protected route also applies session enrollment/step-up guards. A role printed in a JWT, submitted JSON body, hidden form field or UI component is not a replacement for the current server-owned role and live session.

## Controls the implementation must preserve

- Authenticate identities server-side; never trust a submitted `user_id`, role, risk score or reviewer weight as proof of identity or authority.
- Challenge elevated-risk logins, limit challenge reuse, and deny high-risk attempts according to explicit policy.
- Recompute authorization and expiry for every protected access. UI state is advisory.
- Restrict voting to selected eligible reviewers; exclude self-review, duplicate votes and arbitrary client weights.
- Resolve voting using the selected reviewers' total possible weight, at least two votes and owner approval. Deny on owner veto, final ties and expired unresolved requests.
- Validate optional model output against an allowlist. Fail back to deterministic selection when a model times out, returns invalid data or proposes an ineligible reviewer.
- Avoid secrets in events and prompt logs. An access reason may contain sensitive business data; set retention and access policies before real use.
- Verify audit links and canonical hashes. Local integrity detection does not prevent authorized database replacement, truncation or recomputation.
- When Web3 is configured, require a live identity/resource-bound contract grant and a matching audit checkpoint. Deny access on chain outage, wrong chain/registry, mismatch, pending grant, expiry or revocation.

## Known prototype limitations

Demo context signals can be chosen by the tester; secure mode instead observes partial request context and ignores client scenario claims. Neither supplies comprehensive trusted device telemetry. Public bootstrap passwords/displayed demo challenges are not production factors. Enrolled passkeys/TOTP and recovery codes are verified server-side. Local process memory and SQLite are not a high-availability identity provider. Requests/audit views are scoped to requester/reviewers; grants to grantee/owner. Organizations scope application management and membership, but shared research identities/resources are not fully isolated tenants.

LLM justification text is untrusted input. Reviewer recommendations must remain recommendations. A generic pretrained transformer does not supply calibrated suspicious-request probabilities without task-specific training.

## Website identity and permission

Registered clients use exact callback matching, S256 PKCE, consent, one-use codes and client-bound scopes/resources. App access tokens have no console-session authority. Relying-party SDKs validate RS256 signing keys, issuer, audience, nonce, expiry and UserInfo subject before creating their server-side website session. Every protected response checks a subject/client/resource-bound live read grant. Identity consent alone grants no resource access. Website cookies contain random session keys; access tokens and confidential client secrets stay on the server. Timeout, malformed data or unavailable permission checks deny protected content.

The Node website supports encrypted SQLite login/session persistence on a shared local filesystem; Docker enables it in a separate private volume. Memory mode and the Python example remain available. Cookie IDs are hashed in storage; AES-GCM binds encrypted tokens and PKCE state to their scope, kind, ID and expiry. Login state is consumed atomically, and protected responses recheck local session authority after provider calls. The database, encryption key and parent directory require trusted OS control. Encryption does not detect restoration of an older valid snapshot or protect against an administrator who can read both database and key. This is same-host persistence, not multi-host availability.

Codes/app tokens also depend on their originating console session: logout, expiry, revocation, enrollment restrictions and detected step-up deny authority. Loopback HTTP remains an explicit development opt-in. Production needs HTTPS, managed key custody/rotation, multi-host session infrastructure, operational factor recovery and an independent protocol/security review. This implementation does not claim OIDC certification. See [INTEGRATION.md](INTEGRATION.md), [verified authentication](AUTHENTICATION.md), and [offline backup/restore](BACKUP.md). Backups contain plaintext private credentials and must stay in protected storage; SQLite/hash validation does not authenticate their provenance.

## Docker and local Web3

The Docker stack uses non-root users, read-only root filesystems, dropped capabilities, no privilege escalation and bounded resources. The chain/deployer use an internal bridge; API/UI and the optional website also join an edge bridge that permits their outbound traffic. Ethereum RPC is unpublished; exposed web ports bind to host loopback. Persistent volumes hold chain state, IAM state/signing key and model cache. Avoid independently resetting one state volume: mismatched retained checkpoints deliberately deny access. [Deployment operations](../deployment/README.md) document shutdown and persistence.

The local Ethereum writer uses an unlocked development account on chain 31337. The adapter rejects external RPC hosts and other chain IDs. Do not fund or use this wallet on a public network. Solidity only accepts the trusted writer; human eligibility/quorum is enforced by the API before mirroring, not independently by the contract. A host/chain administrator can reset the single local chain. Hashes of demo identities remain guessable and linkable; credentials, tokens, OTPs and raw justification text are excluded from on-chain data. This is real EVM execution with a local trust boundary, not production decentralization or anonymization.

On 21 October 2026, `npm audit --omit=dev` reported seven vulnerable packages in the [Ganache dependency tree](WEB3_UPGRADES.md#dependency-findings-and-next-development-chain): one critical, five high and one moderate, including the [elliptic signing advisory](https://github.com/advisories/GHSA-vjh7-7g9h-fjfh). These remain a limitation of the local development chain. At that measurement, the npm registry listed the pinned Ganache 7.9.2 as latest; npm's proposed downgrade to 6.4.5 was not applied. The separately packaged QBFT signer uses its own ethers/solc manifest; its read-only lockfile audit reported zero findings in that run. These are dated dependency observations, not a fresh registry audit or a claim that the service, operating system or JVM is vulnerability-free.

## Sensitive data handling

| Data | Intended location | Excluded locations |
| --- | --- | --- |
| Console bearer | Current console tab, provider token hash | Audit event payloads and checked-in examples |
| Website access token/client secret/PKCE verifier | Website server memory or encrypted optional Node store | Browser JavaScript, localStorage, cookie payload, HTML and diagnostics |
| TOTP shared secret | Encrypted factor row; returned once during setup | Audit events and ordinary security-status responses |
| Recovery code | User's private recovery storage; provider hash | Repeated reads and audit logs |
| OIDC signing private key/factor encryption key | Ignored protected runtime files and protected offline backup | Source tree commits, public images and proof exports |
| Justification/vote comment | Role-scoped application rows | Audit/on-chain event payloads and reviewer LLM prompts |
| Proof bundle | Authorized hash/sequence export | Raw actors, reasons, event payloads and tokens |

The React console uses tab-scoped `sessionStorage` for its bearer; it is not an HttpOnly-cookie design. Protecting the console origin against script injection therefore matters. The supplied website servers use separate random HttpOnly session cookies and keep app credentials server-side. Browser visibility rules are convenience; API and website response gates supply the authorization boundary.

Input validation and secret filtering do not make private research input safe to publish. Raw justifications and comments remain in the provider database, and the unencrypted backup archive includes runtime keys/private state. Restrict the database, parent directory, backup storage and diagnostic transcripts according to the data actually supplied. See the [data dictionary](DATA_MODEL.md) for storage/retention details.

Runtime risk caches use `joblib`, which can execute code while loading serialized objects. Only use locally generated/trusted artifacts in `backend/artifacts`; do not substitute a downloaded or contributor-supplied binary as a way to reproduce a report. Frozen public research JSON is validated and does not load fitted estimators into live authorization.

## Security verification and incident handling

Relevant tests are in [backend/tests](../backend/tests/), [integration SDK tests](../integrations/) and [blockchain tests](../blockchain/). They check negative paths such as wrong signatures, replay, scope/subject mismatch, duplicate votes, stale sessions, resource expiry, altered audit history and unavailable/forged chain evidence. A passing fixture proves the exercised implementation property under that fixture; it does not establish production threat coverage or an independent penetration test.

For suspected credential/session compromise, revoke affected console sessions and app tokens, disable the affected client or rotate its secret as appropriate, and preserve nonsecret evidence before trusted offline recovery. Client rotation removes current app tokens and pending codes; changing a website environment variable alone does not revoke the provider's earlier authority. For lost or suspect runtime keys/state, stop writers and use the documented [backup/restore](BACKUP.md) and deployment procedures before restarting.

For suspected audit corruption or a registry mismatch, preserve the retained database and external state, compare independently retained checkpoints, and diagnose before retrying sync. A reset, manual row edit or silently replaced registry can destroy the evidence needed to understand the inconsistency. The supported tooling deliberately denies access rather than reconstructing authority from an unverified receipt or local status flag.

## Production work

Validate OIDC interoperability and physical passkey/authenticator usability; strengthen trusted device telemetry, abuse controls, cookie/TLS settings, managed key rotation, backup/retention, database migrations and threat-model review. Test independent data and business approvals before automated decisions. The optional [four-validator QBFT network](WEB3_NETWORK.md) has real measured crash behavior but shares one administrative host; independent operators, Byzantine testing, signer HSM and resilient submission endpoints remain operational work.

For a suspected issue, record reproducible steps, affected module, impact and a proposed fix in a private channel. Never include credentials or sensitive request content in a public issue.
