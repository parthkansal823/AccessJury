# API contract

Base URL: `http://127.0.0.1:8000`. Interactive OpenAPI documentation: `/docs`. Source inputs: `backend/app/models.py`; routes: `backend/app/main.py`.

Protected console routes require `Authorization: Bearer <console-session-token>`. Normal console sessions expire after 30 minutes; private first-factor enrollment sessions are limited to five minutes. Tokens are stored as hashes server-side. Login credentials, demo OTPs and token values must never appear in audit events. Website application tokens are a separate credential described below.

Console guards reload current session expiry and operator-owned identity fields after token lookup. Website permission checks reload the active app, token, resource mapping, source session and organization membership in the grant-check transaction; token and source-session expiry are checked again after any live chain call. Revoked or elapsed authority returns `401`, and removed scope/resource mappings return `403`.

The table below uses console session tokens. Website application tokens are a separate, client-bound credential with ten-minute lifetime and cannot vote or manage the console.

## Routes

| Method / path | Authentication | Behavior |
| --- | --- | --- |
| `GET /api/health` | Public | Readiness, version and demo marker |
| `GET /api/bootstrap` | Public | Demo identities/credentials only in demo mode; resources, policy and capabilities |
| `POST /api/risk/assess` | Public | Context simulation only; does not create an authenticated session |
| `POST /api/auth/login` | Credentials | Returns `authenticated`, `mfa_required` or `blocked` |
| `POST /api/auth/verify` | Challenge | Consume a context-bound real-factor or unenrolled demo challenge once |
| `GET /api/auth/me` | Bearer | Current server identity, session and login risk |
| `POST /api/auth/logout` | Bearer | Invalidate current session |
| `GET /api/overview` | Bearer | Research dashboard stats and recent activity |
| `GET /api/requests` | Bearer | Actor-visible requests with reviewer policy and `can_vote` |
| `POST /api/requests` | Bearer | Create a pending identity-bound access request |
| `POST /api/requests/{request_id}/votes` | Eligible bearer | One binary vote with optional comment |
| `GET /api/grants` | Bearer | Actor-visible current and expired demo grants |
| `POST /api/grants/{grant_id}/revoke` | Owner/security bearer | Revoke local authority immediately and attempt optional chain synchronization |
| `GET /api/resources/{resource_id}/access` | Bearer | Server checks current actor's unexpired read grant before returning synthetic content |
| `GET /api/audit` | Bearer | Actor-visible recent canonical chained events |
| `GET /api/audit/verify` | Bearer | Recompute local chain integrity and include optional live blockchain status |
| `GET /api/evaluation` | Public | Synthetic baseline/improved model and NLP evaluation |
| `GET /api/blockchain/status` | Bearer | Optional local chain readiness, registry/checkpoint and pending event count |
| `POST /api/blockchain/sync` | Security bearer | Retry audit/grant/revocation outbox and return confirmed receipts/errors |

`bootstrap` deliberately exposes public demo passwords in demo mode. All routes are intended for loopback-only research. Requesters and selected reviewers see their related requests/audit events; grantees and owners see related grants. The global security reviewer sees shared prototype-wide activity; this is not a per-tenant administrative isolation boundary.

### Contract conventions

| Item | Convention |
| --- | --- |
| JSON input | `Content-Type: application/json`; strict Pydantic input models reject extra properties |
| OAuth token/revoke input | `application/x-www-form-urlencoded`, with bounded fields and no duplicate parameters |
| Console authentication | Opaque bearer returned by verified console sign-in |
| Application authentication | Separate client-bound opaque bearer returned by `/oauth/token` |
| Time | UTC ISO 8601 timestamps for application state; ID-token standard claims use epoch seconds |
| List shape | Requests, grants and audit return an `items` array; other endpoints use their documented packet |
| Denial | Inspect both HTTP status and response policy fields; access probes can return HTTP 200 with `allowed:false` |
| Current machine-readable schema | `/openapi.json`; interactive request explorer `/docs` |
| Static guide scope | Stable route intent, examples and security rules; dynamic IDs, scores and timestamps are illustrative |

FastAPI generates the schema from the current route definitions. Several policy-rich responses are assembled dictionaries rather than fully typed response models, so reading OpenAPI alone does not describe the authority rules. Read this guide together with [authentication](AUTHENTICATION.md), [website integration](INTEGRATION.md), [data model](DATA_MODEL.md) and [audit proofs](AUDIT_PROOFS.md).

`/api/health` reports that the API process initialized and supplies version/mode information. Check `/api/blockchain/status` separately for required chain readiness, and the relevant research endpoint for its frozen evidence. An API health response does not establish that every optional dependency or resource grant is ready.

## Login and context

```json
{
  "user_id": "aisha",
  "password": "Demo@123!",
  "context": {
    "known_device": true,
    "known_location": true,
    "vpn": false,
    "failed_attempts": 0,
    "hour": 10,
    "login_velocity": 1,
    "account_age_days": 365,
    "travel_distance_km": 0,
    "sensitivity": 0.5,
    "prior_risk": 0.1
  }
}
```

These context values are simulated by the client. Login merges server-observed recent credential failures so a client cannot reduce that signal. Input fields are bounded, and unknown properties are rejected. Public risk simulation accepts `{ "context": { ... } }` with the same shape.

In secure mode, `/api/auth/login` ignores these submitted scenario values and derives partial observed context. `/api/risk/assess` remains a public simulation and creates no session or other authority. Context bounds are defined in [models.py](../backend/app/models.py):

| Field | Type and accepted range | Meaning in the simulation |
| --- | --- | --- |
| `known_device`, `known_location`, `vpn` | Boolean | Familiarity and VPN scenario flags |
| `failed_attempts` | Integer, 0–20 | Credential failures, with server failure floor during login |
| `hour` | Integer, 0–23 | Login hour |
| `login_velocity` | Integer, 0–30 | Recent-login intensity |
| `account_age_days` | Integer, 0–3,650 | Account-age scenario |
| `travel_distance_km` | Number, 0–20,000 | Travel-distance scenario |
| `sensitivity`, `prior_risk` | Number, 0–1 | Risk inputs; resource requests overwrite sensitivity from the server catalog |

All context fields have defaults, so `{ "user_id":"aisha", "password":"Demo@123!" }` is a valid local demo login body. That password is an intentionally public fixture, never a private deployment credential.

Medium risk for an unenrolled demo identity returns `challenge_id`, `demo_code` and `expires_at`; submit `{ "challenge_id": "...", "code": "123456" }` to verify. Challenges expire after 120 seconds, permit at most five incorrect attempts, and are single use. Demo codes are displayed solely to exercise the prototype flow and stop working after a real factor is enrolled, including codes issued before enrollment. Enrolled identities use their actual factors without a demo code. High risk returns a block without a token.

Login is a stateful decision, not a promise that HTTP 200 means authenticated:

```mermaid
flowchart LR
  credentials["POST login"] --> valid{"Credentials valid and within limits?"}
  valid -->|No| error["401 or 429"]
  valid -->|Yes| policy{"Server risk and factor policy"}
  policy --> blocked["200: status blocked, no token"]
  policy --> challenge["200: status mfa_required, no token"]
  policy --> session["200: status authenticated and token"]
  challenge --> verify["POST verify or passkey sign-in"]
  verify --> session
  session --> scope["Check enrollment_required before protected actions"]
```

The following abbreviated authenticated response shows fields an API consumer must distinguish; actual `risk` includes model explanations and observed/simulated context:

```json
{
  "status": "authenticated",
  "token": "<new-console-bearer-returned-once>",
  "user": {
    "id": "aisha",
    "name": "Aisha Verma",
    "role": "analyst",
    "department": "Engineering"
  },
  "session_id": "<session-id>",
  "expires_at": "2026-10-24T12:30:00.000000+00:00",
  "verification_method": "totp",
  "factor_enrolled": true
}
```

`GET /api/auth/me` returns `{user,session,risk}` rather than returning the bearer again. Store and transmit a token only where the relevant client needs it; never paste private bearer values into documentation, tickets or audit events.

## Request and voting

```json
{
  "resource_id": "research-vault",
  "justification": "I need scoped read access for the approved project evidence review due tomorrow.",
  "duration_hours": 4
}
```

The session supplies the requester; no client identity, reviewer IDs, vote weight or risk score is accepted in this body. Request risk is recomputed using the stored login context and server-owned resource sensitivity (internal 0.3, confidential 0.7, restricted 1.0), rather than accepting a client-selected resource score. Justifications must contain 20–2,000 characters. Requested duration is positive and at most 72 hours, additionally capped by the resource: research vault 24, finance reports 8, production logs 4 hours. Resource owners cannot request self-review. A requester may have at most ten pending requests.

Every request starts pending. Selected reviewers receive weights 1.5 (owner) or 1.0 (peer), calculated server-side. Submit `{ "approve": true, "comment": "Reviewed task scope" }` once as an eligible reviewer. Approval requires owner approval, at least two votes, and `approval_weight > 0.5 * total_selected_weight`; owner denial vetoes. Pending requests expire after 48 hours and deny by default. Approved grants expire from their creation time, and access is rechecked on the server.

`POST /api/requests` returns HTTP 201 and the request packet. A vote returns the updated packet, including `status`, `reviewers`, `votes`, `consensus` and actor-specific `can_vote`. For an owner and two peers, this illustrative consensus means a grant can be created once the two approving votes include the owner:

```json
{
  "approval_weight": 2.5,
  "total_weight": 3.5,
  "cast_weight": 2.5,
  "quorum_required": 2,
  "quorum_reached": true,
  "owner_vote_required": true
}
```

The server checks actual vote ownership and approval; clients must not recompute permission from this display packet. `can_vote` is a convenience for rendering controls, and the vote endpoint repeats eligibility/state checks. With Web3 enabled, an approved response can additionally contain `blockchain_sync`; inspect confirmation and then make a live access call.

### Protected resource response

Request:

```http
GET /api/resources/research-vault/access HTTP/1.1
Authorization: Bearer <console-session-token>
```

Without a live local read grant, the API returns HTTP 200 with a denial packet:

```json
{
  "allowed": false,
  "resource_id": "research-vault",
  "resource_name": "Research vault",
  "scope": null,
  "expires_at": null,
  "reason": "No active read grant for this authenticated identity",
  "blockchain": {
    "required": false,
    "allowed": false,
    "status": "no_local_grant"
  },
  "content": null
}
```

With usable authority, `allowed` is `true`, scope is `read`, a future grant expiry is present and `content` contains synthetic demonstration records. An invalid/expired session fails with 401 before this policy packet. Configured-chain failures can also return `allowed:false`; a successful HTTP transport is not a grant.

## Errors and audit

Errors use FastAPI's `detail` field. `401` means invalid/expired credentials, challenge or session; `403` means ineligible reviewer; `404` means unknown request/resource; `409` means duplicate vote, terminal request or self-owner request; `422` means invalid input/duration; `429` means attempt or request limits. Five credential failures lock an account for 15 minutes; the login route also limits clients to 30 attempts/minute.

| Outcome | Client behavior |
| --- | --- |
| `401` | Discard invalid local authentication state and start a fresh verified sign-in when appropriate |
| `403` with `detail.code=step_up_required` | Keep the gated session only for supported recovery routes; verify an enrolled factor |
| `403` with `detail.code=factor_enrollment_required` | Complete first-factor enrollment before attempting protected actions |
| `403` with `detail.code=recent_verification_required` | Verify an enrolled factor recently, then retry the intended security change |
| Other `403` | Show the authorization/scope/membership denial; changing UI state cannot resolve it |
| `409` | Refresh the record and explain duplicate, terminal or conflicting state |
| `422` | Correct submitted fields; validation errors may contain an array under `detail` |
| `429` | Respect the stated account/window limit; do not automatically loop challenges or votes |
| `503` on evidence/anchor routes | Show unavailable evidence or verification; do not substitute fabricated reports or confirmed state |
| `200` with policy denial | Show `reason` without protected content |

For example, an enrollment-gated request returns:

```json
{
  "detail": {
    "code": "factor_enrollment_required",
    "message": "Complete first-factor enrollment before using protected services."
  }
}
```

Human-readable messages may evolve; branch on HTTP status and supported `detail.code` rather than matching English text. OAuth protocol endpoints use their own `{error,error_description?}` shape, such as `invalid_client`, `invalid_grant`, `invalid_request` or `access_denied`.

Creating requests, voting and consuming codes are not generally safe to retry blindly. After a lost response, reload current state. Duplicate votes conflict; consumed codes cannot be reused, and code replay revokes tokens issued from that code. The explicit sync/anchor operations have their own idempotent verification rules described in [AUDIT_PROOFS.md](AUDIT_PROOFS.md).

Audit verification proves consistency of the retained local chain. It cannot prove that an administrator did not replace/recompute the database or remove its tail. Audit payloads omit raw justifications and vote comments, credentials, tokens and OTPs.

When Web3 is configured, grant responses include pending/confirmed chain state. Protected access requires both local authority and the live Solidity grant. A successful vote quorum creates local approval; on-chain confirmation remains a separate state. RPC failure, registry/checkpoint mismatch, expiry or revocation denies protected access. `POST /api/blockchain/sync` returns `receipts` and `errors`; inspect actual receipt state rather than treating HTTP success as grant confirmation. Configuration and Docker persistence are documented in [deployment operations](../deployment/README.md).

When grants overlap, console access and website permission checks use the longest-lived grant that is active locally and confirmed by the configured chain. A pending replacement does not hide an earlier valid grant. Chain unavailability or an invalid verification response denies access across all candidates.

## Registered website OAuth/OIDC

| Method / path | Authentication | Behavior |
| --- | --- | --- |
| `GET /.well-known/openid-configuration` | Public | Canonical issuer and protocol endpoints |
| `GET /oauth/jwks` | Public | Public RS256 verification keys |
| `GET /api/apps` | Console bearer | Actor-visible organization apps; security reviewers also see legacy registrations |
| `POST /api/apps` | App manager + fresh factor | Optional `organization_id`; exact callbacks/scopes/resources; confidential secret once. Legacy demo-only security registration retains compatibility |
| `DELETE /api/apps/{client_id}` | App manager + fresh factor | Soft-disable client and revoke tokens; legacy demo exception as above |
| `POST /api/apps/{client_id}/rotate-secret` | App manager + fresh factor | `{}`; active confidential client only; secret once, revoke tokens and pending codes |
| `GET /oauth/authorize` | Client request | Validate code flow, scope, state, nonce, exact redirect and S256 PKCE; redirect to console consent |
| `GET /api/oauth/authorization/{request_id}` | Public | Bounded consent packet, app identity, scopes and resources |
| `POST /api/oauth/consent` | Console bearer | `{request_id, approve}` produces validated `redirect_to` with state and issuer |
| `POST /oauth/token` | Client + code + verifier | Form-encoded code exchange; opaque access token, RS256 ID token, scope and ten-minute lifetime |
| `GET /oauth/userinfo` | App bearer | Subject and approved profile fields |
| `GET /oauth/permissions/{resource_id}` | App bearer | Check permission scope, registered resource and subject's current read grant |
| `POST /oauth/revoke` | Registered client | Form-encoded token revocation, client-bound; unknown/revoked tokens return success |

Registration accepts `public` or `confidential` clients and `openid`, `profile`, `iam:permissions` scopes. Confidential exchange/revocation supports secret-post or HTTP Basic. Permission responses bind `{allowed, sub, client_id, resource_id, scope, expires_at, reason}`; a website must validate those bindings and expiry rather than trusting `allowed` alone. Source: `backend/app/oauth.py`. [INTEGRATION.md](INTEGRATION.md) contains registration and complete server examples.

For HTTP Basic exchange and revocation, the Authorization header supplies the client ID and secret; a form `client_id` is optional and must match when present. Form-encode each credential before base64 encoding, as specified by [RFC 6749 section 2.3.1](https://www.rfc-editor.org/rfc/rfc6749.html#section-2.3.1). Supplying a form `client_secret` with Basic authentication, conflicting client identities, or malformed Basic credentials returns `401 invalid_client`. Public clients continue to supply `client_id` in the form.

## Verified identity, onboarding and diagnostics

`GET /api/research/uncertainty` is public and returns the frozen `uncertainty-study-v1` synthetic report with per-seed measurements, aggregate means/SD/ranges, hashes, protocol and limitations. Reading it never trains a model, changes a threshold or grants access. Missing, oversized, malformed or unsupported evidence returns `503` with a reproduction command. The response is packaged in Docker and displayed/exported by the Experiments screen. See [the uncertainty study](UNCERTAINTY_STUDY.md).

`GET /api/research/lanl` returns the frozen `lanl-study-v1` real enterprise authentication report: bounded-prefix provenance, chronological windows, past-history novelty baselines, sparse exercise-label eligibility and exact alert/recall denominators. Unlisted events are unlabeled; the report claims no false-positive rate or production accuracy. Reading this public aggregate creates no runtime state or authority. Missing, nonfinite, oversized or incompatible evidence returns `503`; Docker packages the same report displayed/exported in Experiments. See [the LANL protocol](LANL_STUDY.md).

`GET /api/research/real-auth-models` returns the frozen `real-auth-model-study-v1` multi-dataset comparison of three fixed user/computer novelty models. It includes a common lifetime-count control, global-backoff smoothing and time-decay variants, cold-start strata, validation thresholds and held-out burden. Exercise recall is available only where labels support it; the additional LANL 2014 release has no attack labels. The previously inspected 2015 sample is explicitly retrospective. Missing, unsupported, oversized or nonfinite reports return `503`. This endpoint reads public aggregates and never loads a live model or changes authorization. [Model protocol](REAL_AUTH_MODELS.md), [additional dataset](LANL2014_STUDY.md).

`GET /api/research/real-auth-training` returns measured `real-auth-training-v1` evidence from warmup-trained Isolation Forests, chronological validation-only hyperparameter search and later test windows. The report includes bounded training-reservoir counts, feature/model hashes, candidate validation results, selected parameters, all control methods and label eligibility. Protocol-only or unavailable reports return `503`; malformed, nonfinite or oversized evidence is rejected. This public endpoint reads aggregate JSON, never unpickles fitted estimators or trains a model, and has no authorization side effects. Local fitted weights remain in ignored data storage. [Complete training guide](REAL_AUTH_TRAINING.md).

## Audit inclusion evidence

`GET /api/audit/batches`, `POST /api/audit/batches/seal`, `GET /api/audit/proofs/{sequence}` and `POST /api/audit/batches/{batch_id}/anchor` require a current authenticated security reviewer. Sealing accepts `{"max_events":256}` with a strict 1–256 bound and atomically commits the next contiguous verified audit prefix. Exports contain sequences, hashes and a tree path; they exclude actors and event payloads. Local proof validity and live external-root confirmation are separate results. RPC failure, unsupported old registries, altered history and mismatched commitments cannot establish an anchor. The optional feature does not grant resource access. [Full request/response schema, offline verification, retry and migration guide](AUDIT_PROOFS.md).

See [AUTHENTICATION.md](AUTHENTICATION.md) for complete passkey/TOTP/recovery and session contracts. In secure mode client context is ignored; server-observed request context is partial telemetry. First private password login issues an enrollment-only session, capped at five minutes. Protected actions return `detail.code=factor_enrollment_required` until a real factor is enrolled. Context changes and server password-failure spikes require step-up. Website codes/tokens depend on their source console session and fail after expiry, revocation, enrollment restriction or step-up; RP headers are not compared to browser headers.

| Method / path | Authentication | Behavior |
| --- | --- | --- |
| `GET /api/developer/workspace` | Console bearer | Membership-visible organizations/apps and prototype identity directory |
| `POST /api/developer/organizations` | Console + fresh factor | `{name}`; creator becomes admin, at most 10 created organizations |
| `POST /api/developer/organizations/{id}/members` | Org admin + fresh factor | `{user_id,role}`; existing research identities only; admin/developer/member |
| `DELETE /api/developer/organizations/{id}/members/{user_id}` | Org admin + fresh factor | Remove membership, revoke affected app tokens/codes; last admin cannot be removed |
| `POST /api/developer/callback-check` | Console bearer | `{redirect_uri,client_id?}`; URL and exact-registration checks only, no network fetch |
| `GET /api/lab/catalog` | Console bearer | Twelve bounded diagnostic scenarios |
| `POST /api/lab/run` | Console bearer | `{case_id}`; actual running model/NLP and owned policy observations; no votes/grants/session issued |
| `GET /api/lab/runs` | Console bearer | Latest 20 recorded runs for current actor |

Organization membership permits app administration/sign-in eligibility and resource mapping only when the resource owner is a member. Live permissions recheck current owner membership and the separate subject grant. The seeded identities/resources remain shared prototype infrastructure; this is not private tenant isolation or an invitation-based identity directory. The attack lab persists diagnostic readings, not measured detector correctness or human attack labels.

## API limits and version boundaries

There is no general resource-creation, public password-reset, user invitation, token-refresh, bulk-export or model-training HTTP endpoint. Identity provisioning is an offline operator workflow, resources are seeded, app tokens expire without refresh tokens, and research endpoints read frozen aggregates. Refer to [AUTHENTICATION.md](AUTHENTICATION.md) for the complete factor/session route table rather than assuming a conventional identity-provider feature is present.

Most console list routes return the currently scoped collection rather than cursor pagination; audit routes apply bounded recent-event windows, and lab history retains 20 runs per actor. Do not interpret these views as an unbounded archive or delete rows to make a list shorter. The data/retention boundaries are documented in [DATA_MODEL.md](DATA_MODEL.md).

The public API version is `1.0.0`; research/proof payloads additionally carry schema identifiers such as `real-auth-training-v1` or `audit-inclusion-v1`. These identifiers label payload contracts, not a security certification or production-stability guarantee. Any future contract change needs coordinated backend checks and a frontend build under the repository conventions.
