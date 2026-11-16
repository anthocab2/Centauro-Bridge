# Centauro Bridge

## Project overview

**Centauro Bridge is a Python application for traceable market-data ingestion and reproducible research.**

**The problem:** Research data needs more than collection. It must remain identifiable, verifiable, and connected to the exact datasets and methods used in an analysis.

**The approach:** The project adapts selected components from a private Python ingestion engine, Centauro Atlas Bridge. Its documented workflow covers ingestion from Massive, persistence in MongoDB Atlas, data provenance, research cases, and descriptive analysis with saved methodology and references.

**What you can inspect:** [Architecture](docs/architecture.md) · [Engine provenance](docs/project-story.md) · [Research validation and limits](docs/cb-research-ese-001.md) · [Quick start](docs/quickstart.md)

**Scope:** This is a research application, not a trading system. The public repository includes source code and validation documentation, but not credentials, private research data, or every component of the latest locally tested beta. The dated implementation notes below retain their original scope.

## Local ESE research test — November 8, 2026

The local installation completed an end-to-end workflow using a private test account and two real ESCO Technologies (ESE) dataset references: **464 verified observations** and **six saved analyses**. Validation included 18 metrics, 488 derived points, 19 HTTP account-isolation checks, and successful recovery of saved analyses after a server restart. The [CB-RESEARCH-ESE-001 report](docs/cb-research-ese-001.md) documents access, persistence, evidence, and limitations. Its [publishable summary](evidence/cb-research-ese-001/summary.json) excludes credentials and private market data.

This is evidence from the owner's **local PC installation**, not a public deployment or a downloadable copy of all locally developed beta features. Cloning the repository cannot restore private research state or data. Later paragraphs retain their original dates and evidence scopes.

The local application extracts data from Massive, stores it in MongoDB Atlas, verifies its provenance, displays market bars, and supports reproducible research cases.

## Research Laboratory — CB-RP-002

The Laboratory uses existing research cases to analyze one to four verified datasets. It calculates observed returns, cumulative return, annualized sample volatility, drawdown, and normalized base-100 curves. Each analysis retains its data references, methodology, fingerprint, and distinct execution identity. Saved analyses survive restarts and are treated as historical until revalidated.

The two-series demonstration is clearly labeled **SYNTHETIC DATA** and is never saved as real-case data. The original real AAPL MVP example contains only one bar; trend-based metrics are displayed as **Not calculable**, not as zero.

## Opening the local application

Use the existing **Centauro Bridge** desktop shortcut or `Iniciar-Centauro-Bridge.cmd`. The Windows → Ubuntu 24.04/WSL launcher keeps the Linux `.venv` and opens http://127.0.0.1:8504/. Do not run `uv sync` from Windows against that Linux environment.

The owner must privately activate the existing profile in the Connections screen to access Atlas. Secrets are not stored through the UI. After a restart, cases, notes, and saved analyses remain accessible; a new read requires reactivating the profile. Local state is stored under `%LOCALAPPDATA%/CentauroBridge`, with `research.sqlite3` separated from `jobs.sqlite3`. Do not overwrite those files with files from a source ZIP.

## Research workflow

1. **My Data:** verify records, inspect source bars, and review provenance.
2. **Research Cases:** formulate a question, save notes, and link up to four verified datasets.
3. **Laboratory:** choose references and dates; calculating an analysis performs fresh canonical reads.
4. Review metrics, observation counts, charts, tables, and methodology; export JSON/CSV.
5. **Save Analysis:** preserve a specific run. History can be reopened without an active data profile, but needs revalidation before claiming current integrity.

## Recorded validation

The CB-RP-002 public baseline recorded **319 passed and 6 skipped** Python tests under WSL/CPython 3.11.16. Ruff and formatting checks passed for the ten Python files in that delivery. The global lint/format checks retained earlier issues; see the [validation reference](docs/holberton-local-references.md#l019). These are dated test records, not fresh checks made for this README change.

An authenticated real AAPL read and saved analysis were recovered exactly after restarting the local service; cases, references, annotations, and two jobs were preserved without creating another extraction. Final visual browser validation and new desktop/mobile screenshots of that Laboratory release were pending and are **not claimed as passed**.

## Documentation

- [User guide](docs/user-guide.md), [quick start](docs/quickstart.md), and [Demo Day guide](docs/demo-day.md).
- [Laboratory methodology](docs/laboratorio.md), [research cases](docs/expedientes.md), and [architecture](docs/architecture.md).
- [Validation — local reference](docs/holberton-local-references.md#l019) and [development record — local reference](docs/holberton-local-references.md#l015).
- Complete earlier versions are retained in `docs/history/` with their original historical context.

## Scope and safety

No trading, brokerage operations, paid service, or runtime dependency on PEGazu. The original extraction engine, canonical reader, and configuration remain separate. Source distributions exclude credentials, private SQLite files, `.git`, `.venv`, and caches. The owner later authorized publication to this repository; that authorization superseded earlier no-push restrictions for the specific published materials.

## Holberton School — Final Portfolio Project

All academic deliverables for the solo **Centauro Bridge** project live in this
repository. Anthony is the sole human member and holds ownership, PM,
development, SCM, QA, documentation and presentation responsibilities.
ChatGPT and Codex are AI tools, not teammates or independent reviewers.

```text
Centauro-Bridge/
├── README.md
├── docs/
│   ├── holberton-stage-status.md
│   ├── holberton-consolidation-review.md
│   ├── holberton-publication.md
│   ├── holberton-local-references.md
│   ├── history/
│   ├── stage_1/
│   ├── stage_2/
│   ├── stage_3/
│   ├── stage_4/
│   └── stage_5/
├── src/
└── tests/
```

| Stage | Deliverable |
| --- | --- |
| [Stage 1](docs/stage_1/README.md) | Five research/selection tasks and a transparent retrospective project change. |
| [Stage 2](docs/stage_2/README.md) | Original Charter preserved, scope evolution recorded, and objectives compared with evidence. |
| [Stage 3](docs/stage_3/README.md) | Historical blueprint retained with a current local React/FastAPI reconciliation and actual API/data reference. |
| [Stage 4](docs/stage_4/README.md) | Proposed sprint plan, supported development history, progress, solo reviews and current QA evidence. |
| [Stage 5](docs/stage_5/README.md) | Final report, lessons, retrospective, editable PowerPoint, speaker notes, script and demo checklist. |

Start with the [stage status and open gates](docs/holberton-stage-status.md),
[final report](docs/stage_5/FINAL_REPORT.md), or
[presentation](docs/stage_5/presentation/Centauro_Bridge_Final_Presentation.pptx).
The historical **Frost & Scoop Stock Flow** files and Git history are retained
in an independent backup. Its remote repository was already deleted under a
separate owner authorization; see the [preservation record](docs/history/holberton-stage-1-retirement.md).

HBT-CENTAUR-ALL-STAGES-001 is prepared for owner audit, not formal academic
approval. The [14-task index](docs/holberton-stage-status.md) and
[scope/evidence reconciliation](docs/holberton-consolidation-review.md) distinguish
published `58dfb964`, newer uncommitted local features, historical reports and
retained HBT-FINAL-001 tests. No application tests are rerun by this consolidation. Original charter
targets are not all achieved. The live presentation remains pending Anthony.
The owner subsequently authorized publication of the academic documentation.
See the [publication scope](docs/holberton-publication.md). The beta application
code remains local, and Stage 5 Task 3 remains PENDING.


## Private local beta — CB-WEB-002B

The beta includes a read-only Activity screen with permissions for jobs that are separate from dataset permissions. Logging in does not reassign job history or control extractions. It was implemented and tested with synthetic accounts; historical ownership authorization and gate G6 remained pending.

Local-only documentation: [report](docs/holberton-local-references.md#l011), [API](docs/holberton-local-references.md#l010), [usage and migration](docs/holberton-local-references.md#l013), [privacy and persistence](docs/holberton-local-references.md#l012), and [validation](docs/holberton-local-references.md#l014).

## CB-PLAN-001 + CB-AI-001

The Subscriptions screen says **Coming Soon** and does not process payments. A saved research case includes a contextual assistant panel and a local preview backed by Python evidence and calculations. External AI remains **disabled by default**, pending a separate budget, credentials, and evaluation; the product does not simulate a live external AI response.

Local-only documentation: [usage and architecture](docs/holberton-local-references.md#l001), [privacy and limitations](docs/holberton-local-references.md#l002), [validation](docs/holberton-local-references.md#l003), and [subscriptions](docs/holberton-local-references.md#l018). The existing Windows launcher serves the local beta on port 8530. No historical job reassignment was introduced.
