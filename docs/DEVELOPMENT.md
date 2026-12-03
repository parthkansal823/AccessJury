# Developer guide

Run commands from the repository root. See [README](../README.md) for installation and two-terminal startup.

Start with the [project guide](PROJECT_GUIDE.md) for a plain-language tour and the [documentation map](README.md) for topic guides. [Troubleshooting](TROUBLESHOOTING.md) collects failure symptoms and safe recovery steps.

## Prerequisites and runtime boundaries

| Requirement | Needed for | Check |
| --- | --- | --- |
| Python 3.13 | Match API/analysis Docker images and CI | `python --version` |
| Node.js 24 LTS and its npm | Console, Node website, contracts and launchers | `node --version` and `npm --version` |
| Git | Source history and optional repository hooks | `git --version` |
| Chrome or Chromium | Optional browser regression fixtures | [Browser prerequisites](../frontend/README.md#browser-regression-checks) |
| Docker with Linux containers and Compose v2 | Optional packaged stack, figures and Besu study | `docker version` and `docker compose version` |

The local interpreter used for the recorded 24 October checks is Python 3.11. Docker and CI target Python 3.13; local success alone does not establish that target runtime's behavior. The [deployment guide](../deployment/README.md) owns the mode/port table and Docker startup/shutdown commands. Local startup uses SQLite without an external chain unless Web3 is explicitly configured.

Use **Node.js 24 LTS** and **Python 3.13** to match Docker/CI. The console pins React 19.3.0, TypeScript 7.0.2, Vite 8.3.4 and React Router DOM 7.18.4. Install through `npm ci` after a lockfile update; do not reuse old `node_modules` across runtime/platform changes. [TECH_STACK.md](TECH_STACK.md) links upstream migration guides and explains the choices.

If Windows application control blocks a native dependency, use the Linux Docker build/test workflow and keep the operating-system policy in place. A successful dependency install alone does not validate the authentication flow.

### Linux or macOS application setup

The PowerShell setup wrapper is Windows-specific. Install the same dependency groups directly:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements-dev.txt
npm --prefix frontend ci
npm --prefix integrations/node ci
npm --prefix blockchain ci
npm run doctor
npm run dev
```

For separate terminals, run `.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload` and `npm --prefix frontend run dev`. `Ctrl+C` stops the combined launcher; it does not delete SQLite/key state. The combined launcher has no API auto-reload. Offline backup/restore supports Windows and Linux only; macOS application development does not imply backup-tool support.

### Demonstration and private research mode

Default demo identities and their password are public for the local walkthrough. Private research mode requires `IAM_DEMO_MODE=false`, a separate data directory or Compose project and offline identity provisioning. Follow [authentication setup](AUTHENTICATION.md#secure-mode-and-operator-setup) or the [Docker variant](../deployment/README.md#private-identity-configuration). Stop the API before provisioning; reprovisioning an existing identity resets its factors and revokes its sessions.

The first private login permits five minutes of factor enrollment. Enroll and verify TOTP or a passkey before requesting resources, consenting to an application or managing registrations. A password alone does not satisfy recent-factor checks. Keep recovery codes in private storage outside the checkout.

## Everyday commands

| Task | Command on Windows |
| --- | --- |
| Install | `.\scripts\setup.ps1` |
| API + UI together | `npm run dev` |
| API | `.\scripts\dev.ps1 -Service backend` |
| UI | `.\scripts\dev.ps1 -Service frontend` |
| Full checks | `.\scripts\verify.ps1` |
| Standalone research checksums | `python scripts/verify_research.py` |
| Changed-file checks | `.\scripts\verify.ps1 -Changed` |
| Reproduce evaluation | `.venv\Scripts\python.exe experiments/evaluate.py` |
| Small project map | `python scripts/context.py` |
| Prerequisite diagnostics | `npm run doctor` |
| Portable full checks | `npm run check` |
| Checks with browser and isolated live EVM | `npm run check:complete` |
| Reproduce uncertainty stress study | `npm run research:uncertainty` |
| Real enterprise acquisition/evaluation help | `npm run research:lanl -- --help` |
| Additional real authentication release | `npm run research:lanl2014 -- --help` |
| Fixed multi-dataset model comparison | `npm run research:real-auth-models -- --help` |
| Train and tune on real authentication | `npm run research:train-real-auth -- --help` |

`npm run doctor` uses the repository's virtual environment when present, checks Python/Node and direct dependency versions, and reports missing tools without installing anything or reading runtime credentials. A Python version differing from CI is reported explicitly. `npm run check` uses the same interpreter selection and forwards verification arguments, for example `npm run check -- --changed`. Optional browser fixture regressions and browser prerequisites are documented in [frontend/README.md](../frontend/README.md#browser-regression-checks).

The portable runner is `python scripts/verify.py`, using your active interpreter. It always checks source syntax/secrets and preserved research-asset integrity, including changed-file runs, then runs relevant Python state-transition/security tests, experiment adapter tests, Node/Python OIDC relying-party tests, contract/RPC tests and the frontend typecheck/build. It never installs dependencies. Research evaluation is explicit because it trains models and rewrites measured artifacts. The PowerShell `-Research` switch remains compatible but repeats the already mandatory integrity check. Website setup is in [INTEGRATION.md](INTEGRATION.md).

Direct Python verification and Git hooks discover Node/npm on PATH, then a complete trusted official distribution extracted under `.cache/runtime/node-v<VERSION>-<PLATFORM>-<ARCH>` (for example `node-v24.22.0-win-x64`). They run npm through the resolved Node executable and add its directory only to child-process PATH. This supports editor Git processes that lack Node in their inherited PATH without changing global settings or bypassing checks. No runtime is downloaded automatically. Diagnose with `.venv/Scripts/python.exe scripts/doctor.py`; run `.venv/Scripts/python.exe scripts/verify.py --browser --live-web3` when npm itself is unavailable in your terminal. On Unix, use `.venv/bin/python`.

`npm run check:complete` additionally runs the installed Chromium browser against isolated API fixtures and creates a fresh ephemeral loopback Ganache chain for the real API checkpoint/grant tests. The live-chain runner never uses configured IAM RPC, wallet, database or deployment metadata. Its temporary chain and files are closed/removed after the run. It needs the existing blockchain dependencies and Python backend dependencies; no Docker service is required. The separate Besu consensus experiment remains opt-in.

CI runs both browser fixtures and the isolated API/EVM tests. The browser job uses Chrome/Chromium supplied by the [GitHub Ubuntu runner image](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md); local overrides are documented in the frontend README. Full fresh-model research generation is explicit: `npm run research:uncertainty`. Export its measured figure with `.venv/Scripts/python.exe experiments/plot_uncertainty.py` using the analysis requirements. See [the study](UNCERTAINTY_STUDY.md) and [backup operations](BACKUP.md).

## Verification tiers and evidence

```mermaid
flowchart TD
    change["Review changed files"] --> source["Syntax and secret-pattern checks"]
    source --> assets["Verify 31 preserved research assets"]
    assets --> scope{"Which behavior changed?"}
    scope --> docsOnly["Documentation: links and consistency"]
    scope --> runtime["Application: affected security suites and build"]
    scope --> model["Research: protocol tests and fresh evaluation"]
    runtime --> optional["Optional browser and isolated live chain"]
    model --> evidence["Review generated metrics and limitations"]
    docsOnly --> record["Record date, commands, skips and limits"]
    optional --> record
    evidence --> record
```

| Tier | Entry point | Practical meaning |
| --- | --- | --- |
| Diagnose | `npm run doctor` | Reports installed tools/versions; installs nothing |
| Source | `python scripts/check.py --all` | Supported syntax and common secret patterns; not an independent security audit |
| Preserve | `python scripts/verify_research.py` | Original research assets match the manifest |
| Application | `npm run check` | Source/assets, backend, script/research invariants, both SDKs, contract/RPC fixtures and frontend build |
| Changed areas | `npm run check -- --changed` | Source/assets plus suites selected by changed paths; uncertain scope falls back to full checks |
| Extended boundary | `npm run check:complete` | Application checks plus browser fixtures and isolated live-chain API tests |
| Fresh research | `npm run research:uncertainty` | Trains/evaluates and rewrites measured output; review the resulting evidence |

The [24 October review](CODE_REVIEW.md) records 159 backend cases with eight opt-in skips, 119 script cases with one Windows privilege skip, 63 research cases, 18 Python SDK cases, 50 Node integration cases, 25 contract/RPC cases, 31 isolated live-chain API cases and 30 browser fixtures, plus a successful frontend build. These readings belong to that review; test counts can change. Earlier 14 October readings in [technology decisions](TECH_STACK.md) and Web3 guides remain historical. Documentation maintenance does not establish fresh Docker builds, Besu outage readings or dependency audits.

Skipped cases identify unexercised boundaries. API/schema changes need backend checks and a frontend build. Prose-only changes normally need link/content checks rather than every runtime suite. Tests use isolated fixtures and do not prove physical-authenticator usability, independent operator consensus or production scale.

## Git hooks

Enable the reviewable repo-local hooks with `git config --local core.hooksPath .githooks`. On Unix, also run `chmod +x .githooks/pre-commit .githooks/pre-push`. Git for Windows uses its bundled shell.

Pre-commit reads index bytes, so it evaluates the actual staged Python/JSON/TOML syntax and common key patterns without printing detected values. Pre-push requires relevant source/test files to match the actual pushed commit; it fails if uncommitted or untracked source would make tests check different code. Review and commit the complete intended changes before pushing. It then checks the pushed diff when its remote base resolves, otherwise it runs full checks. New branches run full checks. These lightweight secret checks are a guardrail, not exhaustive secret discovery.

`scripts/run_tests.py` fails when discovery produces zero tests, the directory is missing, discovery fails or any test fails. CI and local verification use this runner so an incomplete test suite cannot produce a green result.

Hooks do not stage, commit or push anything. Local `.env`, SQLite databases, model artifacts, dependency folders and logs are ignored.

## Codex agents and token economy

The project has compact root/scoped `AGENTS.md`, a bounded `scripts/context.py`, and focused `.codex/agents/` profiles. Agents inherit your selected model and reasoning setting. The concurrency limit is three spawned agents excluding the main thread; use narrower delegation when work overlaps. Subagents themselves consume tokens, so summaries and targeted reads matter.

`SessionStart` matches `startup|resume|clear|compact` and supplies at most 4,000 characters of curated file map plus `docs/STATUS.md`. It does not read transcripts, environment files, source datasets, or full papers. Compaction restoration uses the documented `SessionStart` context contract; `PostCompact` has no documented additional-context contract.

Project `.codex/` config and non-managed hooks must be reviewed and trusted using `/hooks`. Changed definitions need review again. No trust-bypass flag is used. Templates remain under `config/codex/` for review and recovery. Consult the [official hooks](https://learn.chatgpt.com/docs/hooks) and [custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents) documentation for current behavior.

## Scientific figures in Linux Docker

The analysis image supplies pinned scientific dependencies independently of the Windows Python installation. This also supports machines whose application-control policy blocks a native plotting extension; the workflow does not require changing that policy.

```powershell
docker compose -f compose.yaml -f deployment/compose.analysis.yaml --profile analysis run --rm --build analysis python experiments/evaluate.py
docker compose -f compose.yaml -f deployment/compose.analysis.yaml --profile analysis run --rm analysis python experiments/robustness.py
docker compose -f compose.yaml -f deployment/compose.analysis.yaml --profile analysis run --rm analysis python experiments/candidate_study.py
docker compose -f compose.yaml -f deployment/compose.analysis.yaml --profile analysis run --rm analysis python experiments/cases.py
docker compose -f compose.yaml -f deployment/compose.analysis.yaml --profile analysis run --rm analysis python experiments/plot_results.py
```

Run from the repository root. The container has no network and writes only the mounted experiment outputs plus temporary files. Figures in `experiments/figures/` derive from the checked-in JSON evidence; PNGs support preview and SVGs support publication. A new scientific dataset or training change requires regenerating the underlying experiment first, rather than redrawing old results as new evidence.

## Optional external dataset

The [RBA dataset](https://github.com/das-group/rba-dataset) is a creator-synthesized public dataset, not raw organizational login telemetry; the creator cautions against production use. Download its plain CSV separately and review its license/provenance. Keep it under ignored `data/`.

```powershell
.venv\Scripts\python.exe scripts/evaluate_rba.py --csv data/rba.csv --max-rows 200000 --output experiments/results/rba.json
```

The adapter follows input row chronology, uses only past history, excludes target-derived features, and separates training, calibration, threshold selection and test intervals (60/10/10/20). File rows must already be chronological. The corrected `rba-evaluation-v2` protocol preserves equal-timestamp groups; earlier published numbers remain historical until a fresh measured run. See the generated report for schema, accepted rows, metrics and limitations. This supplements synthetic experiments without claiming production validation.

## Optional local model configuration

The default application needs no external model service. Set environment variables before launching the API; it does not automatically load a `.env` file.

| Variable | Purpose / default |
| --- | --- |
| `IAM_DATA_DIR` | SQLite directory; default `backend/data` |
| `IAM_OLLAMA_MODEL` | Installed local Ollama model name; empty means deterministic reviewers |
| `IAM_OLLAMA_URL` | Loopback HTTP endpoint; default `http://127.0.0.1:11434` |
| `IAM_LLM_MAX_CALLS` | Per-process cap, default 20, bounded 0–100 |
| `IAM_BERT_MODEL_PATH` | Existing local classifier directory with `legitimate` / `suspicious` labels |

Ollama receives organizational IDs and resource metadata, not the untrusted justification text. Requests have a two-second timeout, bounded generated output, one-hour suggestion cache and policy validation. Failure returns the deterministic selection. BERT requires separately installed Transformers/runtime dependencies and a task-trained local artifact; it uses local-files-only loading and is unmeasured by the default benchmark. A capability field shows which optional engines are available.

Example with your installed Ollama model:

```powershell
$env:IAM_OLLAMA_MODEL = 'your-installed-model'
$env:IAM_LLM_MAX_CALLS = '10'
.\scripts\dev.ps1 -Service backend
```

## Change workflow

Own a narrow module; use bounded searches; update the API guide and frontend contract together for schema changes. Use fresh seeded evaluation when model/data behavior changes. Review generated metrics rather than manually improving reported numbers. Keep `docs/STATUS.md` small enough to be useful after context compaction.

Preserve original research, measured result JSON, publication figures, lockfiles and state needed for recovery. Dependency folders and ignored build caches can be regenerated after their processes stop; generated does not automatically mean disposable. Consult [the research index](RESEARCH_INDEX.md), [backup guide](BACKUP.md) and [project guide](PROJECT_GUIDE.md) before cleanup. Never include a credential archive or runtime key in a handover bundle.
