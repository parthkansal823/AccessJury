# Adaptive IAM documentation

Start with the [complete project guide](PROJECT_GUIDE.md). It explains the system in simple technical English, follows one user from sign-in to protected content, and connects the implementation to its research evidence. This index links the detailed reference for each topic; it is also the documentation table of contents.

## Choose a reading path

| You want to… | Read in this order |
| --- | --- |
| Understand the whole project | [Project guide](PROJECT_GUIDE.md), [architecture](ARCHITECTURE.md), [current status](STATUS.md) |
| Run it for the first time | [Root quick start](../README.md#start-in-docker) or [Windows quick start](../README.md#start-on-windows), [development guide](DEVELOPMENT.md), [troubleshooting](TROUBLESHOOTING.md) |
| Prepare a demonstration or viva | [Project walkthrough and explanations](PROJECT_GUIDE.md#8-demonstration-walkthrough), [Orbit website](SAAS_WEBSITE.md), [questions and answers](PROJECT_GUIDE.md#12-questions-for-a-project-presentation) |
| Understand or extend backend behavior | [Architecture](ARCHITECTURE.md), [data model](DATA_MODEL.md), [authentication](AUTHENTICATION.md), [API reference](API.md) |
| Connect a separate website | [Integration guide](INTEGRATION.md), [Orbit example](SAAS_WEBSITE.md), [authentication limits](AUTHENTICATION.md) |
| Evaluate the scientific evidence | [Research map](RESEARCH.md), [experiment instructions](../experiments/README.md), [manuscript](paper/MANUSCRIPT.md), relevant study below |
| Operate, preserve or recover state | [Deployment](../deployment/README.md), [backup and restore](BACKUP.md), [private network](WEB3_NETWORK.md), [troubleshooting](TROUBLESHOOTING.md) |
| Assess completion and remaining limits | [Code review](CODE_REVIEW.md), [security](SECURITY.md), [handoff](PROJECT_GUIDE.md#13-final-handoff-and-completion-boundary), [roadmap](ROADMAP.md) |

## System and implementation references

| Document | What it owns |
| --- | --- |
| [PROJECT_GUIDE.md](PROJECT_GUIDE.md) | Problem, scope, simple explanations, end-to-end examples, component map, glossary and presentation/handoff guidance |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Components, trust boundaries, data/control flows and implementation decisions |
| [DATA_MODEL.md](DATA_MODEL.md) | SQLite entities, relationships, storage ownership, sensitive values and lifecycle rules |
| [AUTHENTICATION.md](AUTHENTICATION.md) | Passwords, passkeys, TOTP, recovery codes, session context, step-up and private provisioning |
| [API.md](API.md) | HTTP contracts, route groups, authorization, schemas, examples and errors |
| [INTEGRATION.md](INTEGRATION.md) | OAuth/OIDC, PKCE, relying-party SDKs, website sessions and live permission checks |
| [SAAS_WEBSITE.md](SAAS_WEBSITE.md) | Orbit routes, sample business data, sign-in, report permissions and website behavior |
| [AUDIT_PROOFS.md](AUDIT_PROOFS.md) | Local batch commitments, inclusion bundles, trusted roots and optional EVM confirmation |
| [SECURITY.md](SECURITY.md) | Threat boundaries, supported controls, operational risks and unestablished guarantees |
| [Frontend guide](../frontend/README.md) | Routes, interface behavior, browser state and fixture testing |
| [Frontend design](../frontend/DESIGN.md) | Visual tokens, responsive layout, themes and accessibility decisions |

## Running and maintaining the project

| Document | What it owns |
| --- | --- |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Local setup, commands, verification tiers, hooks and contribution workflow |
| [Deployment guide](../deployment/README.md) | Docker services, volumes, environment, ports, startup and shutdown |
| [BACKUP.md](BACKUP.md) | Offline snapshot/restore commands, validation, keys and recovery boundaries |
| [WEB3_NETWORK.md](WEB3_NETWORK.md) | Optional four-validator Besu QBFT installation, signer, failure behavior and operator packages |
| [WEB3_UPGRADES.md](WEB3_UPGRADES.md) | Chain/tooling decisions, historical dependency findings and failover evidence |
| [TECH_STACK.md](TECH_STACK.md) | Selected versions, responsibilities, alternatives and dated upstream review |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Symptoms, diagnosis, safe fixes and relevant source/reference links |
| [STATUS.md](STATUS.md) | Short current implementation and verification snapshot |
| [CODE_REVIEW.md](CODE_REVIEW.md) | Corrected defects, regression evidence and review coverage limits |

## Research, evidence and academic material

| Document | Research question or purpose |
| --- | --- |
| [RESEARCH.md](RESEARCH.md) | Questions, evidence map, interpretation and deviations from the supplied proposal |
| [Experiment guide](../experiments/README.md) | Reproduction commands, artifacts, protocols and dataset handling |
| [UNCERTAINTY_STUDY.md](UNCERTAINTY_STUDY.md) | Retraining, prediction sets, stress conditions, coverage and friction |
| [LANL_STUDY.md](LANL_STUDY.md) | 2015 enterprise authentication prefix, exercise-tuple recall and unlabeled burden |
| [LANL2014_STUDY.md](LANL2014_STUDY.md) | Separate 2014 release, same-institution limits and unlabeled workload |
| [LANL_MONTH01.md](LANL_MONTH01.md) | Additional nonoverlapping 2014 monthly slice and acquisition provenance |
| [REAL_AUTH_MODELS.md](REAL_AUTH_MODELS.md) | Lifetime, backoff and decay count controls and cold-start regressions |
| [REAL_AUTH_TRAINING.md](REAL_AUTH_TRAINING.md) | Warmup-only Isolation Forest fitting and chronological validation search |
| [ANNOTATION.md](ANNOTATION.md) | Independent human language labeling, agreement and adjudication |
| [Manuscript](paper/MANUSCRIPT.md) and [bibliography](paper/references.bib) | Academic narrative and source references |
| [Earlier evidence report](../reports/Adaptive%20IAM%20evidence%20study.md) | Historical experiment and implementation snapshot |
| [Validation-controls report](../reports/Adaptive%20IAM%20validation%20controls.md) | Additional attribution, eligibility and validation controls |
| [Verified readings](../research_notes/Adaptive%20IAM%20evidence%20study/readings.md), [claim map](../research_notes/Adaptive%20IAM%20evidence%20study/gap-analysis.md), [validation notes](../research_notes/Adaptive%20IAM%20validation%20controls/notes.md) | Primary-source reading and claim-to-evidence reasoning |
| [RESEARCH_INDEX.md](RESEARCH_INDEX.md) and [original assets](../research/README.md) | Preserved proposal, papers, reports, slides and original diagrams |
| [ROADMAP.md](ROADMAP.md) | Completed research scope and work requiring independent evidence |

## Diagrams and document conventions

Flowcharts, sequence diagrams, state machines and entity relationships are stored as `mermaid` code blocks beside their explanations. GitHub and Mermaid-enabled Markdown viewers render them. In a plain-text viewer, the diagram source and surrounding tables remain readable. These diagrams describe the code; they do not add policy or replace API checks.

Screen captures are cataloged in [images/README.md](images/README.md). They are dated observations, not current session authority or production-security measurements. Original research diagrams remain in the preserved asset index.

Commands assume the repository root unless a document explicitly says otherwise. Public demo values are labeled; private credentials, tokens, OTPs, recovery codes and raw secret-bearing prompts must never be copied into documentation. Study dates and denominators distinguish measured evidence from future work. A successful local prototype and test run do not establish production readiness.
