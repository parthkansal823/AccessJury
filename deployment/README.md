# Docker research environment

Use this guide for container startup, persisted state and recovery. For host Python/Node installation use [Development](../docs/DEVELOPMENT.md); for the complete walkthrough use [the project guide](../docs/PROJECT_GUIDE.md). Docker Desktop must use Linux containers, and the `docker compose` v2 command must be available. Builds need access to package/image registries; runtime analysis containers deliberately have no network.

## Choose one mode

| Mode | Startup source | Browser endpoints | State and purpose |
| --- | --- | --- | --- |
| Host development | `npm run dev` | Console `127.0.0.1:5173`, API `127.0.0.1:8000` | Local `backend/data`; SQLite by default, fast source iteration |
| Default Docker | `compose.yaml` | Same console/API ports | Persisted Ganache chain and separate IAM/model volumes |
| Docker with Orbit | Base plus `compose.website.yaml`, profile `website` | Adds website `127.0.0.1:3001` | Adds dedicated website client configuration and session volumes |
| Optional QBFT | Standalone `compose.qbft.yaml`, profile `console` | Console `127.0.0.1:15173`, API `127.0.0.1:18000` | Four Besu validators and constrained signer, separate retained state |
| Scientific analysis | Base plus `compose.analysis.yaml`, profile `analysis` | No browser service | One-shot offline evaluation/plotting; writable experiment outputs |
| Disposable Web3 tests | `compose.web3-tests.yaml` | No published ports | Independent test project and temporary chain |

All browser endpoints use `http://`. Host and default Docker modes bind the same ports, so stop one before starting the other. Node and Python website examples both use 3001; run one at a time. RPC 8545, Besu peer ports and signer 9100 are internal, with no host publication. Keep exact issuer/origin/host values consistent; `localhost` differs from `127.0.0.1`.

## Start the default stack

From the project root, start Docker Desktop, then run:

```powershell
docker compose up --build -d
docker compose ps
```

Open http://127.0.0.1:5173. API discovery is at http://127.0.0.1:8000/.well-known/openid-configuration. These are deliberately HTTP loopback research endpoints, with public demo users/passwords. The stack is not an Internet identity provider and must not be exposed through a public tunnel.

The startup sequence is a persisted Ganache Ethereum chain (31337), a one-shot Solidity registry deployment, the API, then the frontend. The deployment metadata shares the API data volume. It reuses the existing registry on subsequent starts. A new chain requires matching new IAM state; independently deleting only one volume can produce a checkpoint mismatch that denies protected access.

```mermaid
flowchart LR
    browser["Browser on loopback"] --> console["Console on port 5173"]
    browser --> api["Python API on port 8000"]
    console --> api
    chain["Persisted Ganache chain 31337"] --> deploy["One-shot registry deployment"]
    deploy --> api
    api --> chain
    api --> iamData["IAM SQLite, keys and deployment metadata"]
    api --> modelCache["Local model cache"]
    browser --> website["Optional Orbit on port 3001"]
    website --> api
    website --> siteState["Separate client configuration and encrypted sessions"]
```

The arrows show communication and startup dependencies, not delegated authority: the API still checks identity, review policy, expiry and revocation. A running frontend alone cannot approve access. A healthy RPC can precede registry readiness; wait for the API healthcheck and completed deployment service rather than retrying a protected action during startup.

Containers run without root, use a read-only root filesystem, drop Linux capabilities, disallow privilege escalation, and have memory/process limits. Temporary writable mounts and three named volumes hold chain data, IAM state/signing key, and model cache. The chain/deployer bridge is internal; RPC port 8545 is not published. API/frontend also join an edge bridge so Docker Desktop can publish their ports; only API 8000 and console 5173 are published to 127.0.0.1. That edge bridge permits outbound networking from the web services, so this configuration is not a complete outbound firewall. Docker isolation does not replace HTTPS, independent MFA, telemetry, key management, backups or a production security review.

## Real local Web3 behavior

`blockchain/contracts/AccessGrantRegistry.sol` is compiled with the repository's pinned solc 0.8.37 for the Shanghai EVM. An unlocked, publicly known development writer anchors SHA-256 audit hashes and records hashed identity/resource grants with expiry. The contract enforces writer identity, monotonic hash-head linking, non-duplicate grants, bound identities/resources, revocation, and expiry on each read. No password, OTP, token, raw justification or wallet private key is written into the registry.

The backend's retryable outbox mirrors approved grants only after audit anchoring and a valid human owner/quorum decision. A security reviewer can invoke `POST /api/blockchain/sync`. Votes attempt an immediate sync after approval. Every protected console or website permission check requires both an active local grant and a live contract grant when Web3 is enabled. RPC outage, incompatible registry, wrong chain, revoked/expired grant or a changed checkpoint denies access. The UI should distinguish an approved local request from an on-chain confirmed grant.

This is one local Ethereum validator with a trusted writer, not decentralized production consensus. A privileged Docker/chain administrator can reset or manipulate that local chain. Identity hashes can be guessed from known demo names; hashes are not anonymization. Blockchain improves retained external checkpoint checking within this prototype, not the quality of attack labels or authentication telemetry.

## Operations

Inspect service health with `docker compose ps`. The completed `registry-deploy` one-shot service should exit successfully; it does not need to stay running. API health is `http://127.0.0.1:8000/api/health`; OIDC discovery is a distinct protocol endpoint. Health means the process can answer, not that a particular user has a live grant.

```powershell
docker compose logs --tail 60 api
docker compose stop
docker compose up -d
docker compose down
```

`down` preserves data volumes. Deleting named volumes permanently deletes research state and signing keys; do that only for an intentional reset. Do not add public RPC endpoints, fund the development wallet, or mount the Docker socket into a container.

| State | Default named volume | Preserve together |
| --- | --- | --- |
| IAM database, OIDC signing key, factor key, deployment metadata | `iam_data` | Database plus both keys; chain metadata must match the retained chain |
| Ganache ledger | `chain_data` | Matching IAM state and registry deployment |
| Optional cached model artifacts | `model_cache` | Record generation procedure before treating an artifact as reproducible |
| Orbit confidential-client configuration | `website_config` | Active registration and its current client secret |
| Orbit SQLite sessions and encryption key | `website_sessions` | Database plus its key and unchanged namespace/client configuration |

Compose prefixes actual volume names with the project name. A custom `-p` value creates another set of state; it is not a rename or migration of an existing installation. Use the same Compose files, profile and project name for subsequent stop/start commands. Inspect local logs without sharing token-bearing diagnostics or private configuration. [Troubleshooting](../docs/TROUBLESHOOTING.md) provides symptom-based recovery.

### Add or stop the optional website

```powershell
docker compose -f compose.yaml -f deployment/compose.website.yaml --profile website up --build -d --wait
```

Open `http://127.0.0.1:3001`; follow the [OIDC integration walkthrough](../docs/INTEGRATION.md). Use the same file/profile arguments with `stop`, `up -d` or `down` when operating this installation. Website and console sessions are separate. Restarting the Node website preserves valid sessions only when its persistent store, key and client configuration remain compatible; expiry and provider revocation still deny authority.

### Updates and maintenance

1. Record the current commit, Compose project/mode and public configuration; keep private configuration in protected storage.
2. Plan a maintenance window and stop writers before taking the [coordinated backup](../docs/BACKUP.md). The IAM backup tool does not capture Docker volumes, chain data or website sessions automatically.
3. Review changes to requirements, lockfiles, contract compilation and schema expectations. Run the [appropriate verification tier](../docs/DEVELOPMENT.md#verification-tiers-and-evidence).
4. Rebuild/recreate with the original mode/project and preserved volumes. Check service health, one login, allowed/denied resources and audit verification.
5. If state is incompatible, stop services and recover a matching backup set. Do not clear keys or chain volumes to hide an inconsistency.

This documentation update did not perform a fresh Docker build, dependency/image audit or Besu outage measurement. Existing test and outage readings retain their original dates. Tags select runtime lines; independent packaging needs reviewed digests and a patching process.

Tests use isolated temporary IAM databases and ephemeral Ganache instances:

```powershell
npm --prefix blockchain test
python scripts/run_tests.py -s backend/tests
```

For the opt-in real RPC/API test, first build the analysis image (`docker build -f deployment/Dockerfile.analysis -t adaptive-iam-analysis:local .`), then:

```powershell
docker compose -f deployment/compose.web3-tests.yaml run --rm contract-tests
docker compose -f deployment/compose.web3-tests.yaml run --rm tests
docker compose -f deployment/compose.web3-tests.yaml down --volumes
```

That separate project has no published ports, uses an ephemeral chain, and stores public deployment metadata in its own test volume. The final command removes only the isolated test project's state. The ordinary backend suite skips its real RPC case unless `IAM_TEST_WEB3_RPC_URL` is explicitly supplied.

Image tags select supported runtime families; they are not immutable digest pins. For reproducible production packaging, review and record image digests and perform dependency/image vulnerability scans.

## Demo website credential recovery

The website uses `website_config` read-only for client credentials and a separate writable `website_sessions` volume for encrypted SQLite sessions and its key (`/var/lib/site-sessions/session.sqlite3` and `.key`). Normal restarts preserve unexpired sessions and callback transactions; current IAM identity and grant checks still run for every protected response. Keep the database and key together, restrict host/volume access and use the same client configuration for same-host workers. Missing/wrong keys or corrupt records fail closed. This does not provide multi-host availability or detect an administrator restoring an older valid snapshot. See [durable session configuration](../docs/INTEGRATION.md#durable-node-website-sessions).

IAM database/key backup and restore is documented in [BACKUP.md](../docs/BACKUP.md). That tool does not capture website sessions or chain databases. Retain coordinated, separately protected copies of these volumes/configuration when operational recovery requires them.

The website setup service verifies a stored confidential client ID/secret using an unknown-token revocation request. The provider authenticates the client and returns success for that unknown token; no issued token or app secret is changed. Valid credentials are reused without a demo-password login, including after Kavya enrolls a real factor. Rejected, malformed, unreadable or oversized configurations stop setup and remain intact. Provider outages also stop setup; restore the API and retry instead of changing configuration.

If saving a newly registered configuration fails, setup attempts to disable only that new application and always logs out its setup session. A failed cleanup produces guidance to review that registration in the Developer portal. Existing files and concurrent registrations remain intact.

If you rotate the Orbit client secret, securely update `client.json` in the dedicated `website_config` volume with the current `client_id` and `client_secret`, then recreate the setup and website services. Both values are required; credentials must belong to an active confidential app with the original callback, scopes and resource mapping. Never paste the secret into a shell command, commit it or print the file in logs.

For an intentional fresh public-demo registration when the new secret is unavailable or the app is disabled, preserve the old configuration and recreate only the website services:

```powershell
$siteCompose = @('-f', 'compose.yaml', '-f', 'deployment/compose.website.yaml', '--profile', 'website')
docker compose @siteCompose stop website
docker compose @siteCompose run --rm --no-deps website-register node --input-type=module -e "import fs from 'node:fs'; fs.renameSync('/var/lib/site/client.json', '/var/lib/site/client.json.backup-' + Date.now())"
docker compose @siteCompose up -d --no-deps --force-recreate --wait website-register website
```

This explicitly backs up the credential file inside its existing private volume and creates a new demo application. Keep the provider running. Automatic new registration requires the public demo and an unenrolled Kavya setup identity; if she has enrolled a factor, use the Developer portal and supply the saved credentials instead. Existing website sessions end when the website is recreated. Review and disable the obsolete application through the portal once recovery succeeds. Preserve the IAM and chain volumes; deleting those volumes is unnecessary for website recovery.

The checked-in blockchain npm lockfile explicitly marks Ganache's bundled macOS-only `fsevents` dependency as optional, matching its parent Chokidar declaration. Ganache's generated bundled lock omitted that flag and caused `npm ci` to reject Linux; the correction preserves its version and integrity and does not use `--force`.

## Private identity configuration

`IAM_DEMO_MODE` is explicitly passed through Compose (default `true`). For private research use, set it to `false`, provision private identities offline and keep a separate project/volume set. Stop the default stack before binding the same ports. Do not run this operator workflow while its API is serving requests.

```powershell
$env:IAM_DEMO_MODE = 'false'
docker compose -p adaptive-iam-private up -d chain registry-deploy
docker compose -p adaptive-iam-private run --rm --no-deps -it --volume "${PWD}/scripts/provision_identity.py:/app/scripts/provision_identity.py:ro" api python scripts/provision_identity.py --database /var/lib/iam/iam.sqlite3 --user-id operator --name "Research operator" --department Security --role security_reviewer
docker compose -p adaptive-iam-private up -d --wait api frontend
```

The passphrase prompt never enters a command-line argument. First private sign-in permits only five minutes of factor enrollment. Complete TOTP/passkey enrollment before requesting resources or managing applications. Public seed passwords, previous demo sessions and arbitrary browser context do not authenticate private identities. The automatic `website-register` service uses public demo setup and is not the private onboarding mechanism; register a private website through the Developer portal after verified enrollment, then supply its one-time credentials to its server. See [authentication contracts](../docs/AUTHENTICATION.md).

The optional [QBFT deployment](../docs/WEB3_NETWORK.md) runs four Besu validators and an isolated constrained signer in a different project on ports 15173/18000. Its outage readings are real local consensus observations, with shared-host administration and a small sample explicitly disclosed.
