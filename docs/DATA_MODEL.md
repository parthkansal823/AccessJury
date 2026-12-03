# Persistent data model

This guide explains what the prototype saves, which module owns each table, and what a record can establish. It describes the schema created by the current source; it is not a database export. Examples contain no live credentials or private records.

The provider uses one SQLite database at `IAM_DATA_DIR/iam.sqlite3` (`backend/data/iam.sqlite3` for the default host setup). The optional Node website uses a separate database and key. Chain state and frozen research reports are separate artifacts. See [backup and restore](BACKUP.md) before moving runtime state.

## Relationships

```mermaid
erDiagram
  users ||--o{ resources : owns
  users ||--o{ sessions : authenticates
  sessions ||--o| session_security : binds
  users ||--o{ requests : submits
  resources ||--o{ requests : receives
  requests ||--o{ votes : collects
  users ||--o{ votes : casts
  requests ||--o| grants : creates
  users ||--o{ grants : receives
  resources ||--o{ grants : protects
  organizations ||--o{ organization_members : includes
  users ||--o{ organization_members : joins
  oauth_apps ||--o{ oauth_authorizations : receives
  oauth_apps ||--o{ oauth_codes : issues
  oauth_apps ||--o{ oauth_tokens : bounds
  oauth_codes ||--o| oauth_session_bindings : binds
  sessions ||--o{ oauth_session_bindings : originates
```

This diagram shows the main declared relationships. Application organization/resource allowlists, reviewer snapshots, outbox references and batch ranges are checked by application code rather than modeled as separate foreign-key join tables. In particular, `oauth_apps.organization_id` is an added text column, and `oauth_tokens.code_hash` is a logical link rather than a declared foreign key. The schema dictionary below makes these distinctions explicit.

## Storage conventions

| Convention | Meaning |
| --- | --- |
| `id` / `user_id` / `resource_id` | Stable local identifier, not a password or proof of authority |
| UTC ISO timestamps | Generated with explicit UTC offset and microsecond precision by `stamp()` in `store.py` |
| JSON text columns | Canonical or bounded structured snapshots stored in SQLite `TEXT`; API DTOs deserialize them |
| `status` | A domain state such as `pending`, `active` or `revoked`; inspect its owning policy |
| Secret hashes | SHA-256 for high-entropy bearer/code values; salted PBKDF2 for user passwords |
| `encrypted_secret` | Recoverable factor material encrypted with the separate runtime factor key |
| `*_hash` in audit/proofs | Evidence commitment; it does not establish that an event's original claim was true |

High-entropy token hashing and password hashing solve different problems. Passwords need salted, deliberately costly hashing; the current implementation uses PBKDF2-HMAC-SHA256 with 310,000 iterations and a random 16-byte salt. Bearer tokens are randomly generated and stored by SHA-256 digest so a database token column is not itself a usable bearer credential. TOTP secrets must be decrypted for verification, so they are encrypted rather than only hashed.

## Core identity, review and audit tables

Owned by [store.py](../backend/app/store.py).

| Table | Primary key and important fields | Purpose and constraint |
| --- | --- | --- |
| `users` | `id`; `name`, `role`, `department`, `password_hash` | Shared prototype identity directory. Password hash is excluded from user API DTOs. Global role differs from per-organization role. |
| `resources` | `id`; `owner_id`, `sensitivity`, `max_duration_hours` | Seeded resource catalog. Owner references `users`; sensitivity and maximum duration are server-owned. |
| `sessions` | `id`; unique `token_hash`, `user_id`, creation/expiry, `risk_json` | Console session authority. Raw token is returned at creation and not persisted here. Ordinary lifetime is 30 minutes; enrollment-only lifetime is five minutes. |
| `session_security` | `session_id`; fingerprint, verification timestamps/method, heartbeat, step-up flag, failure count, authentication mode, enrollment-only flag | One security record per session. Declared session relationship cascades on deletion. Context digest uses the factor key and does not store raw IP/User-Agent. |
| `challenges` | `id`; `user_id`, `code_hash`, times, attempts, consumed flag, `risk_json`, fingerprint, method | Password-login second-step challenge. Method/context/mode are checked before accepting a code; legacy rows cannot authenticate. |
| `auth_failures` | `user_id`; count, window start, lock end | Durable password failure window and account lockout. The primary-key column is not a declared foreign key. |
| `requests` | `id`; requester/resource references, justification, duration, status, times, risk/NLP/reviewer/selection JSON | Review record. Reviewer snapshot fixes the denominator and owner marker used for voting. Justification is retained in this table. |
| `votes` | Composite `(request_id, reviewer_id)`; approve, weight, comment, time | At most one vote per reviewer/request. API checks selection and supplies the stored reviewer weight. Vote comment is retained here. |
| `grants` | `id`; unique `request_id`, user/resource references, scope, times, status | At most one grant per approved request. Current scope is `read`. A stored active row must still be unexpired and pass configured chain checks. |
| `audit` | Integer sequence `id`; timestamp, event type, actor, canonical payload, previous/current hashes | Ordered local SHA-256 chain. Actor is metadata without a declared foreign key. Raw justification/comment, credential/token/OTP values are excluded from event payloads. |
| `audit_batches` | Integer `id`; unique start/end, root, previous root, ending event hash, time | Contiguous committed ranges of 1–256 events. Update/delete triggers reject ordinary mutation. Database administrators can remove triggers, so this is not administrator-proof storage. |
| `blockchain_outbox` | Composite `(kind, local_id)`; status, transaction hash, block number, generic error, update time | Durable external-work tracking for audit, grant, revocation and batch operations. `local_id` is polymorphic text, not a foreign key. Receipt state alone is not live chain verification. |

The core initialization also adds an `audit_actor_event_time` index for actor/event/time lookups. Requests and grants expire through policy calls, including reads; there is no requirement for a continuously running cleanup daemon before expired authority is denied.

## Verified factor tables

Owned by [identity.py](../backend/app/identity.py); encryption and contextual hashing primitives are in [security.py](../backend/app/security.py).

| Table | Primary key and important fields | Purpose and constraint |
| --- | --- | --- |
| `totp_factors` | `user_id`; encrypted secret, last accepted counter, creation time | At most one TOTP factor per identity. Last counter prevents replay, including parallel verification. |
| `recovery_codes` | Composite `(user_id, code_hash)`; `used_at` | Hashed one-use recovery codes. New generation invalidates the old set; raw codes are returned once. |
| `factor_enrollments` | `id`; user/session references, encrypted secret, expiry, attempts | Temporary, session-bound unconfirmed TOTP setup. Session deletion cascades. |
| `passkeys` | Credential `id`; user reference, public key, sign counter, user handle, label, creation/use times, backup flag | Verifier stores the public key, never an authenticator private key. A passkey signature must still satisfy origin/RP/challenge/UV policy. |
| `passkey_challenges` | `id`; user reference, optional session ID, ceremony kind, challenge, context fingerprint, label, expiry, consumed flag | Registration/login/step-up ceremonies are short-lived and consumed once. Session ID is checked by ceremony logic rather than a declared session foreign key. |
| `identity_limits` | `key`; count, window start | Durable bounded counters for identity operations. It is operational throttling state rather than an identity directory. |

Deleting a factor does not erase review history. Last-factor removal in secure mode restricts the remaining current session to enrollment and revokes other sessions. Reprovisioning is an explicit operator operation. Follow [AUTHENTICATION.md](AUTHENTICATION.md) for lifetimes and recovery behavior.

## OAuth/OIDC and organization tables

Owned by [oauth.py](../backend/app/oauth.py) and [developer.py](../backend/app/developer.py).

| Table | Primary key and important fields | Purpose and constraint |
| --- | --- | --- |
| `organizations` | `id`; name, creator reference, time | Application-management workspace. Creation does not create a separately isolated tenant database. |
| `organization_members` | Composite `(organization_id, user_id)`; role | Foreign keys to organization/user. SQL permits `admin`, `developer`, `member`; policy preserves at least one admin. |
| `oauth_apps` | `client_id`; name/type, redirect/scopes/resource JSON, optional secret hash, creator, active flag, optional organization ID | Exact callbacks and resource allowlists are registered here. Confidential secret is returned once. Disable is a soft state change, with token/code revocation. Organization ID is checked by portal code. |
| `oauth_authorizations` | `id`; app reference, redirect, scopes, state, nonce, PKCE challenge, times, consumed flag | Five-minute browser consent transaction; no access authority by itself. |
| `oauth_codes` | `code_hash`; app/user references, redirect/scopes/nonce/PKCE, auth time, times, consumed flag | Ninety-second, client-bound, one-use authorization code. A replay revokes access tokens linked to that code. |
| `oauth_session_bindings` | `code_hash`; `session_id` | Declared code/session foreign keys, both cascading on deletion. Connects browser authentication to backchannel app authority. |
| `oauth_tokens` | `token_hash`; app/user references, scopes, times, optional code hash | Opaque application token with ten-minute maximum lifetime. Code hash is a logical source link. Token checks also require active client, live source session and current membership. |

Organization membership controls app management and sign-in eligibility. Resource mapping requires the resource owner to remain a member. A separate human-approved subject grant is always needed to read the resource. Global `security_reviewer` role does not automatically make its holder an administrator of every organization app.

### Diagnostic table

The lazily created `lab_runs` table in [lab.py](../backend/app/lab.py) stores `id`, `user_id`, `created_at` and a JSON `packet`. It retains the latest 20 runs per actor. These records describe bounded diagnostic scenarios; they are not new sessions, access requests, votes, grants or ground-truth attack labels.

There are 26 application tables across the modules above. SQLite may create internal bookkeeping such as `sqlite_sequence`; that is not a separate project domain table. Lazy `lab_runs` creation means it need not exist before the first diagnostic/table access.

## Transaction and consistency model

```mermaid
sequenceDiagram
  participant client as "Selected reviewer"
  participant api as "Voting API"
  participant db as "SQLite write transaction"
  participant chain as "Optional EVM"
  client->>api: "Submit approve or deny"
  api->>db: "BEGIN IMMEDIATE and expire old requests"
  api->>db: "Validate selection, pending state and uniqueness"
  api->>db: "Insert vote and audit event"
  api->>db: "Resolve policy and optionally insert grant plus outbox"
  db-->>api: "Commit one local decision"
  opt "Approved and Web3 enabled"
    api->>chain: "Retry ordered event and grant synchronization"
    chain-->>api: "Receipt or retryable failure"
  end
  api-->>client: "Review state and separate chain state"
```

`Store.connection(write=True)` sets `BEGIN IMMEDIATE`, enables foreign keys and uses a ten-second SQLite busy timeout. It commits on success, rolls back on exceptions and closes the connection. A vote, its local decision, local grant and related outbox/audit updates share that local write transaction. The EVM is an external system, so its write cannot be part of the same SQLite transaction; durable outbox state handles retry. Web3-enabled reads require current live chain confirmation to bridge that consistency gap safely.

The unique vote key and unique grant request ID are database backstops. They complement API checks; they do not implement the entire owner/quorum policy by themselves.

## Sensitive data, keys and retention

| Asset | Protection | Operator implication |
| --- | --- | --- |
| Identity passwords | Salted PBKDF2 hash | Private provisioning still requires protected terminal and state directory |
| Console/app tokens and authorization/recovery codes | Stored hashes | Raw returned credentials must stay out of logs and source control |
| TOTP secrets and context hashing | Separate Fernet factor key | Database alone cannot recover TOTP; losing the key breaks enrolled factors |
| OAuth ID-token signing | Separate private signing key file | Preserve with state; public JWKS contains verification material only |
| Justifications and vote comments | Plaintext application rows with role-scoped API views | Database and backups contain sensitive business text if real input is used |
| Audit evidence and Merkle paths | Hash links and restricted proof export | Hashes can reveal activity and support low-entropy guessing; no anonymity claim |
| Node website persisted sessions | Separate encrypted SQLite store/key | Back up its pair separately; provider backup does not capture website sessions |
| Runtime model cache | Trusted local serialized artifact | `joblib` loading requires trusted files; do not install an untrusted model cache |

The application does not supply a comprehensive legal retention or erasure workflow. Expiry removes authority; it does not imply immediate deletion of every historical row. Do not manually delete audit rows to implement retention: sequence continuity, batches and configured external checkpoints depend on retained history. Establish an explicitly reviewed archival/migration policy before real data is collected.

## Schema changes and recovery

Startup uses `CREATE TABLE IF NOT EXISTS` plus targeted additive column checks for compatible older local databases. This is not a general versioned migration framework. Never infer that an arbitrary old/new database can safely be swapped into a running provider. Stop writers, use the [validated offline backup workflow](BACKUP.md), preserve signing/factor keys, verify local history and compare configured external state after restore.

Changing identities, reviewers, grant rows or outbox flags directly bypasses API policy and can invalidate evidence. Use supported APIs and explicit operator tools. Restoring a locally valid database does not restore EVM history or establish that a stored `confirmed` outbox row still matches the live registry.
