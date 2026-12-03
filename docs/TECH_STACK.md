# Technology decisions

This page explains the repository's selected tools and their responsibilities. Dependency choices and upstream references were reviewed on **14 October 2026**; documentation was organized on **24 October 2026** without a fresh upstream-version or vulnerability audit. These choices fit the existing IAM provider, separate relying-party website and reproducible Python experiments. Upstream capabilities do not measure this project's speed or establish production readiness.

## How the pieces fit

```mermaid
flowchart LR
    browser["React console in browser"] --> api["FastAPI policy and identity authority"]
    api --> sqlite["SQLite identities, reviews, grants and audit"]
    api --> models["Python risk and text recommendations"]
    api --> chain["Optional EVM checkpoint and grant confirmation"]
    website["Node or Python website server"] --> oidc["OIDC identity and live permission checks"]
    oidc --> api
    experiments["Offline research scripts"] --> reports["Frozen JSON, figures and report"]
    reports --> browser
```

React displays state and collects user actions. FastAPI decides which actions are permitted. SQLite stores the prototype's durable state; optional chain checks add an external confirmation requirement. A relying-party website is another server that asks IAM about identity and resource permission. Offline experiments generate evidence; their reports do not alter live approval policy or load fitted weights through the console.

## Selected implementation

| Layer | Repository choice | Reason |
| --- | --- | --- |
| IAM console | React / React DOM **19.3.0**, TypeScript **7.0.2** | Typed components and API contracts for identity, reviews and evidence views. |
| Console build | Vite **8.3.4**, React plugin **6.1.2** | Local development and static console delivery with the existing Python API. Vendor benchmark figures are not application measurements. |
| Console navigation | React Router DOM **7.18.4** | URL-based navigation, browser history and stable page entry points without introducing a second policy server. Route and browser verification are part of this upgrade. |
| JavaScript runtime | **Node.js 24 LTS** in Docker builds/website and CI | A supported LTS line shared by UI tooling and the Node relying party. Its stricter OpenSSL defaults make integration checks important. |
| Provider / experiments | **Python 3.13**, FastAPI **0.141.1**, Pydantic **2.13.5**, Uvicorn **0.53.0** | Keep policy, identity and Python model execution together. API/analysis Docker images and CI share a Python minor line; requirement files hold exact pins. |
| Business website | Separate Node server and reusable OIDC SDK | Orbit's server owns PKCE, code exchange and tokens, and checks current provider permissions before each protected response. Business records are sample data. |
| Local persistence | SQLite policy store and audit chain | Suitable for a single-host research prototype. Hash chaining is local tamper evidence, not distributed trust or a horizontally scaled database. |
| Web3 | Solidity registry, local EVM mode and optional Besu QBFT | Preserve explicit chain/client configuration and fail-closed grant checks. See [Web3 upgrades](WEB3_UPGRADES.md) and [operations](WEB3_NETWORK.md) for topology, signer restrictions, readings and trust limitations. |

The pins are in [frontend/package.json](../frontend/package.json) and [backend/requirements.txt](../backend/requirements.txt). Docker base tags select runtime lines; they are not immutable image digests. An independent deployment should lock reviewed image digests and maintain a patching process.

Additional authoritative repository inputs are [Node SDK dependencies](../integrations/node/package.json), [development-chain dependencies](../blockchain/package.json), [isolated signer dependencies](../blockchain/qbft/package.json), [analysis requirements](../experiments/requirements-analysis.txt) and [Compose](../compose.yaml). Read manifests for intended versions and lockfiles for exact transitive resolution; retain both in source control.

The local interpreter is Python 3.11 while Docker/CI target 3.13. Node 24 also supplies the SQLite runtime used by persistent website sessions. Host development, default Docker, optional website and QBFT have different state/port boundaries; [deployment operations](../deployment/README.md#choose-one-mode) is the canonical map, and [Development](DEVELOPMENT.md) owns setup and verification commands.

| Storage or key | Owner | Recovery implication |
| --- | --- | --- |
| IAM SQLite, signing key and factor key | Python provider | Back up together using the [offline procedure](BACKUP.md) |
| Website session SQLite and encryption key | Node relying party | Keep together; supported on the same host, not a multi-host session service |
| Local chain ledger and registry metadata | Ganache deployment | Must match the associated IAM audit/grant state |
| Validator keys/ledgers, signer keystore/token | Optional QBFT deployment | Preserve a coordinated set with the same genesis and administrative boundary |
| Measured JSON and generated figures | Offline research | Preserve provenance; regenerate only through the stated experiment protocol |

Primary references: [React 19.3](https://react.dev/blog/2026/09/09/react-19-3), [TypeScript 7.0](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/), [Vite 8 and React plugin 6](https://vite.dev/blog/announcing-vite8), [React Router modes](https://reactrouter.com/start/modes), [Node 22 to 24 migration](https://nodejs.org/en/blog/migrations/v22-to-v24), and [FastAPI container deployment](https://fastapi.tiangolo.com/deployment/docker/).

## Alternatives and next deployment boundary

**Next.js 16.2 was reviewed.** It supplies server-rendered React and updated Turbopack tooling. The authenticated console already has a Python authority, and Orbit demonstrates a server-side relying party. Migration would introduce another runtime and authentication integration to validate; it would not resolve layout/navigation problems by itself. Next.js is not installed. Revisit it for server-rendered public content or a larger full-stack React product. This is a project-specific decision. [Next.js 16.2 release](https://nextjs.org/blog/next-16-2).

**PostgreSQL 18 is a future multi-instance option.** The official project identifies this database release; it is not installed or configured here. Migration needs a portable storage layer with SQLAlchemy/Alembic, verified constraints and data, concurrent grant/token transition tests, backup/restore procedures, and durable shared website sessions. A connection-string change would leave current SQLite SQL and transaction assumptions unresolved. [PostgreSQL project FAQ](https://www.postgresql.org/about/press/faq/).

Redis, external observability backends, managed key custody and public-chain deployments remain deployment choices, not implemented services. Add them for a measured operational requirement and validate failures before claiming support. LLMs and Web3 remain subordinate to verified identity and server policy; neither may create an authorization bypass.

## Verification and evidence

The readings below are **14 October historical evidence**. The later [24 October code review](CODE_REVIEW.md) records the expanded suites; the [verification tiers](DEVELOPMENT.md#verification-tiers-and-evidence) explain what to run now. Fixture tests, a browser inspection, dependency advisories and live consensus readings establish different things and should retain their own dates and limitations.

Verified on 14 October: Python 3.13 backend **112 discovered tests including six skips**, all **23 Node SDK/SaaS HTTP tests**, all **15 Node 24 contract/RPC fixture checks**, and the final TypeScript 7 / Vite 8 / React Router build passed. All console routes were reviewed at **1440px and 390px**, in both themes, including menu focus/Escape behavior and horizontal-overflow checks. A live risk assessment also completed; its displayed score is an individual diagnostic, not a benchmark improvement.

Orbit home/plans and login redirect passed browser checks. After the user's explicit authorization, browser consent, Aisha's dashboard and the protected report with an actual live read grant returned successfully (HTTP 200). Project search returned one Usage result; the On track filter returned two projects. Account settings and all authenticated website routes were also checked at 390px without document overflow; light and dark views were reviewed. The live Docker OIDC smoke and all 11 isolated live Ganache checks passed. [Browser captures](images/README.md) record the inspected views.

All five phases in the [live Besu artifact](../experiments/qbft-failover-results.json) passed: baseline, primary-reader outage with failover and a newly confirmed anchor, another single-validator outage, two-validator outage denying access/new anchors, and recovery with on-chain revocation. These are crash tests on one administrative host, not independent production consensus validation. [Web3 upgrades](WEB3_UPGRADES.md) explains the findings; [SAAS_WEBSITE.md](SAAS_WEBSITE.md) explains the business journey.

No new model accuracy, performance multiplier or production scale is implied. Experiment JSON files and the research report remain the model evidence. Original research assets remain preserved.
