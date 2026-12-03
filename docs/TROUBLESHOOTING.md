# Troubleshooting and recovery

Start with the symptom, identify the installation you are operating, and preserve its state before attempting recovery. Host development, default Docker and optional QBFT have separate databases/keys and may share some browser hostnames. Use the [mode and port map](../deployment/README.md#choose-one-mode), [developer setup](DEVELOPMENT.md), [authentication contract](AUTHENTICATION.md) and [integration guide](INTEGRATION.md) as the canonical procedures.

## A short diagnosis flow

```mermaid
flowchart TD
    symptom["Something fails"] --> running{"Can the expected service answer?"}
    running -->|"No"| runtime["Check runtime, port and container health"]
    running -->|"Yes"| identity{"Is the current identity verified?"}
    identity -->|"No"| auth["Check session, factor and origin"]
    identity -->|"Yes"| authority{"Does a current resource grant exist?"}
    authority -->|"No"| review["Check request, assigned quorum and expiry"]
    authority -->|"Yes"| chain{"Is external chain confirmation required?"}
    chain -->|"Yes"| live["Check matching registry and fresh chain state"]
    chain -->|"No"| integration["Check application scope and website session"]
    live --> record["Record nonsecret error, date and affected mode"]
    integration --> record
    runtime --> record
    auth --> record
    review --> record
```

An HTTP health response establishes process availability. It does not prove authentication, authorization, audit integrity or external-chain readiness. A denial can be the expected result when a session/grant expires or a required service is unavailable.

## Installation and local launch

| Symptom | Likely cause | Resolution |
| --- | --- | --- |
| `python` or `node` is not recognized | Runtime absent from the terminal/editor PATH | Run prerequisite diagnostics from [Development](DEVELOPMENT.md). Install/select the intended Python 3.13 and Node 24 runtime, then reopen the terminal/editor. |
| `npm run dev` asks for setup | Missing `.venv` interpreter or frontend Vite entry point | Complete the platform-specific setup. Windows uses `scripts/setup.ps1`; Unix uses the explicit commands in Development. |
| Port 5173 or 8000 is occupied | Another host launcher or default Docker installation is running | Stop the other instance using its own terminal or Compose project. The combined launcher uses a strict console port. |
| Port 3001 is occupied | Both Node and Python website examples, or Docker Orbit and a host example, are running | Run one website on that port. Use a different origin only with matching callback/client configuration. |
| A backend change does not reload | The combined launcher starts Uvicorn without `--reload` | Restart it or use the separate backend development command. |
| Python import/dependency failure | Wrong interpreter or incomplete installation | Run the `.venv` interpreter explicitly, check `scripts/doctor.py`, and reinstall the pinned requirements in that environment. |
| Native plotting/passkey module blocked on Windows | Application-control policy rejects a binary dependency | Use the Linux Docker runtime for the affected workflow; preserve the OS policy. |
| Linux `npm ci` rejects bundled `fsevents` | An old or altered Ganache lockfile loses its optional-platform flag | Use the reviewed checked-in lockfile. The repository retains its version/integrity and marks the bundled macOS dependency optional. |
| Node is available in a terminal but not a Git hook | The editor inherited a different PATH | The Python verifier can discover a complete trusted distribution under `.cache/runtime/`; see [runtime discovery](DEVELOPMENT.md#everyday-commands). Restart the editor after a normal PATH update. |

`npm run doctor` reports prerequisites and versions without installing tools or opening runtime credential files. Use `.venv/Scripts/python.exe scripts/doctor.py` on Windows or `.venv/bin/python scripts/doctor.py` on Unix if npm itself is unavailable. An isolated check may still require optional tools listed by that check.

## Container startup and state

| Symptom | Likely cause | Resolution |
| --- | --- | --- |
| Docker cannot connect to its engine | Docker Desktop/daemon is stopped or wrong container mode is selected | Start Docker in Linux-container mode, then check `docker version` and `docker compose version`. |
| `registry-deploy` is exited | It is a one-shot initialization service | Exit code zero is expected; inspect failure information only when it did not complete successfully. |
| API waits behind unhealthy chain/initializer | Chain startup or retained metadata validation failed | Use `docker compose ps` and bounded local logs. Restore the matching complete state/configuration; repeated startup is not a repair for missing retained keys. |
| Existing users/apps seem missing | Different Compose project, host data directory, or QBFT installation selected | Check project/mode and `IAM_DATA_DIR`. A new `-p` name selects new volumes rather than migrating the old installation. |
| Protected access fails after deleting a chain or IAM volume | Remaining state references another registry/checkpoint | Stop the stack and recover a consistent matching state set. Do not bypass the audit/chain check. |
| A build cannot download packages/images | Network/proxy/registry access unavailable | Restore permitted build-time registry access and retry. Runtime analysis networking remains intentionally disabled. |
| QBFT network creation reports subnet overlap | Default `172.29.83.0/24` conflicts with an existing local network | Choose another private subnet and set both `IAM_QBFT_PREFIX` and `IAM_QBFT_SUBNET` consistently before startup. |

Normal `docker compose stop` and `docker compose down` preserve named volumes. Use the same file/profile/project arguments used at startup. `down --volumes` destroys the selected project's retained state and is not a general troubleshooting step. Disposable test cleanup is documented separately in [deployment operations](../deployment/README.md).

## Authentication, factors and console sessions

| Symptom or response | Meaning | Resolution |
| --- | --- | --- |
| Public seed password rejected | Private mode disables public demo authentication | Use the operator-provisioned identity in the intended private database. See [private setup](AUTHENTICATION.md#secure-mode-and-operator-setup). |
| `factor_enrollment_required` | A private first-login session has enrollment-only authority | Enroll/confirm a passkey or TOTP within its five-minute window; sign in again if it expires. |
| `recent_verification_required` | Sensitive action needs fresh possession of an enrolled factor | Use Security to verify the enrolled passkey, TOTP or supported recovery code, then retry. Password reconfirmation alone does not replace an enrolled factor. |
| `step_up_required` | Observed context changed or durable authentication failures crossed the threshold | Complete the offered enrolled-factor flow. An identity without a factor must sign in again. |
| Previously active console/website session now denies | Expiry, logout, revocation or step-up removed its authority | Start a fresh verified sign-in. Check the source console session because app tokens remain bound to it. |
| TOTP fails repeatedly | Clock skew, wrong enrollment, consumed time step or missing/wrong factor key | Check authenticator/device time and the intended account. Do not reuse an already accepted code. Restore the matching factor key when recovering state. |
| Passkey verification rejects origin/RP | Browser origin differs in scheme, host or port | Match `IAM_WEBAUTHN_ORIGIN` exactly and configure its RP host. `localhost` and `127.0.0.1` are distinct. Remote origins require HTTPS. |
| All factors/recovery codes lost | No unauthenticated password-reset shortcut exists | Stop the API and perform explicit offline operator reprovisioning. It resets factors and revokes sessions for the selected identity. |
| HTTP 429 | Bounded attempts or capacity reached | Stop repeated requests and respect the bounded flow. Inspect the nonsecret error context rather than removing rate limits. |

Use separate browser profiles/private windows for requester and reviewers during demonstrations. Changing console identity does not change an already established website identity. Do not paste passwords, OTPs, recovery codes, bearer tokens or passkey credential responses into an issue report.

## Requests, review and resource access

| Symptom | Likely cause | Resolution |
| --- | --- | --- |
| A request remains pending after a vote | Assigned owner/peer quorum is incomplete, or the vote did not satisfy current policy | Inspect assigned reviewers and existing votes; complete the required eligible distinct reviews. |
| A reviewer cannot vote | Wrong identity, stale session, insufficient fresh verification, or ineligible assignment | Confirm the assigned reviewer and complete factor verification where required. Model recommendations cannot confer eligibility. |
| The UI shows approval but a website denies | Local approval, external confirmation and application permission are separate conditions | Check current grant expiry/revocation, chain confirmation if enabled, application mapping and website subject. |
| Access disappears while a page is open | Timed grant or site token expired, or authority was revoked | Refresh current state and create a new legitimate request/sign-in when needed. A previously displayed approval is not permanent authority. |
| An LLM/model service is unavailable | Optional advisor cannot respond or has exhausted its budget | Deterministic eligible-reviewer selection remains available; inspect capabilities. No model service is required for basic startup. |

The root policy remains server enforced. UI buttons, successful OIDC login, organization membership, wallet ownership and a model score are each insufficient to grant a resource.

## Website/OIDC integration

| Symptom | Likely cause | Resolution |
| --- | --- | --- |
| Redirect URI or issuer mismatch | Different hostname/port/scheme or wrong installation | Match registered callback, public issuer and website origin exactly; follow [Integration](INTEGRATION.md). |
| Consent succeeds but protected content denies | Identity login succeeded but current app/resource authority is missing | Confirm membership, registered resource/scopes, live grant and still-active originating console session. |
| Callback state/nonce/PKCE is rejected | Expired, replayed or mismatched one-use login transaction | Restart sign-in from the website; do not edit callback parameters or reuse a previous URL. |
| Node website loses sessions at restart | Default in-memory mode is being used | Opt into `IAM_SITE_SESSION_DB` and retain its matching key; Docker Orbit already mounts a persistent pair. |
| `session_store_unavailable` | Missing/malformed key, corrupt/incompatible SQLite, invalid key configuration or filesystem protection failure | Preserve the pair and restore a known compatible copy. Use Node 24 and a supported local filesystem; never silently reset the store. |
| A website worker still sees a logout | Expected shared revocation behavior | The same-host SQLite store is authoritative across workers; a cached cookie cannot restore a deleted session. |
| Website setup stops on stored credentials | Disabled/rotated app, unreadable/malformed configuration, or provider outage | Restore API availability first. Follow [credential recovery](../deployment/README.md#demo-website-credential-recovery) for rotation/re-registration while preserving IAM/chain volumes. |

The Python example uses memory sessions. The Node durable store supports one host and a trustworthy local filesystem/clock; do not move it to a network filesystem and assume multi-host coordination. Restart persistence preserves unexpired credentials, while every private response still checks current provider authority and final grant expiry.

## Blockchain and QBFT

| Symptom | Meaning | Resolution |
| --- | --- | --- |
| RPC failure denies access | Web3 mode requires a live matching registry check | Restore the configured chain. Do not disable Web3 solely to make an already protected request succeed. |
| Local approval has no confirmed grant yet | Synchronization outbox/anchor has not completed | Restore chain readiness; an authorized security reviewer can use the documented sync action. Confirm successful anchoring and the grant transaction. |
| QBFT has only two responsive validators | Fresh three-validator agreement cannot be established | Restore the missing validators and wait for real finality. Nominal one-second block time is not a recovery-time guarantee. |
| Validator 1 is stopped | Other fixed aliases can supply a fresh agreeing majority | Check the other three validators. The provider supports failover; do not substitute an arbitrary RPC URL. |
| Healthy chain ID but signer not ready | Initial finality/common-block or retained metadata checks are incomplete | Wait for bounded readiness and inspect nonsecret health/log details. The disposable study allows up to 180 seconds at startup. |
| Missing registry metadata for an already used writer | Interrupted/damaged retained installation | Restore a matching complete backup. The signer refuses automatic redeployment with a used writer. |
| Incomplete validator-key/genesis state | Interrupted bootstrap or partial state loss | Recover the matching complete state; the initializer intentionally fails rather than regenerating identities over retained data. |

See [network operations](WEB3_NETWORK.md) for exact aliases, ports, signer restrictions and dated crash-outage results. Fixture tests are distinct from a fresh live Besu study. Four containers on one administrator's machine are not independently administered operators.

## Backup and recovery

| Rejection or symptom | Cause | Resolution |
| --- | --- | --- |
| `--offline` required or state changed | Writers were not acknowledged as stopped, or files changed during capture | Stop every writer sharing the state and retry with the documented acknowledgement. The flag cannot stop processes itself. |
| Backup output or restore destination exists | Publication refuses to overwrite any path | Choose a new archive or nonexistent destination with an existing protected parent. Preserve the previous copy. |
| Unsupported filesystem/ACL/hard-link operation | Required private creation or atomic publication guarantee unavailable | Use Windows NTFS or a suitable Linux filesystem with the documented capabilities. Keep restrictive permissions. |
| Linux `renameat2` unsupported | Atomic no-replace restore cannot be guaranteed | Use a supported Linux libc/kernel/filesystem or Windows recovery environment; there is no unsafe fallback. |
| Checksum, manifest, SQLite or key validation fails | Corrupt, incompatible, modified or mismatched archive/state | Keep the rejected archive for private diagnosis and recover another verified generation. Do not manually skip validation. |
| TOTP fails after restore | Factor-key override still points at another installation | Unset `IAM_FACTOR_KEY_FILE` or point it at the matching restored key, then restart one API. |
| IAM restored but website/chain still fails | The IAM archive omits those independent persistence layers | Recover compatible website/chain state and configuration as described in [Backup](BACKUP.md). |
| Private `.iam-backup-*` or `.iam-restore-*` staging remains | Process/power failure interrupted cleanup | While writers are stopped, verify the exact leftover path belongs to that operation, then remove only that orphaned temporary artifact. |

The backup archive contains plaintext credentials/keys and must remain private and encrypted at rest. SHA-256 checksums detect accidental corruption; a manifest stored beside the data does not authenticate an attacker-controlled archive. The tool supports Windows/Linux and cannot establish a production disaster-recovery objective without a real recovery exercise.

## Verification and research reports

| Symptom | Explanation | Resolution |
| --- | --- | --- |
| Zero tests discovered | Wrong directory/pattern or incomplete checkout | Use an existing test module and the repository test runner; zero discovery is an error. |
| Full verifier fails on Node/browser tools | Missing optional boundary prerequisites | Run doctor and the browser prerequisite guide. Record unrun boundaries rather than presenting them as passed. |
| Pre-push says pushed source differs | Uncommitted/untracked source means tests would check different code | Review and commit the full intended change, then rerun. Hooks do not stage or commit it for you. |
| Research checksums fail | An original research asset changed or is missing | Restore the original file from a trusted source; do not rewrite the manifest to hide damage. |
| A new report differs from historical scores | Seed/protocol/data/runtime changed, or a prior result used another methodology | Compare report parameters, hashes and split policy; preserve regressions and rerun through the documented protocol. |
| Looking for corrected RBA scores | `rba-evaluation-v2` fixes timestamp-group protocol behavior | Earlier scores remain historical; generate a fresh measured result before making a corrected numerical claim. |

Use [verification tiers](DEVELOPMENT.md#verification-tiers-and-evidence), [research methods](RESEARCH.md), the [evidence report](../reports/RESEARCH_EVIDENCE.md) and [code review](CODE_REVIEW.md) to distinguish completed checks from planned work. Human access votes are not attack labels; unlabeled real traffic is not a measured false-positive set.

## Report a useful issue

Include the source commit, date, host OS, selected mode/project, public endpoint/port, installed runtime versions, exact command without secret values, short nonsecret error and expected/actual behavior. Mention which checks failed or skipped and whether state changed before the failure. Keep logs bounded and review them locally first. Never attach `.env`, runtime databases, backup archives, session keys, tokens, OTPs, private validator/writer keys or raw secret-bearing prompts.
