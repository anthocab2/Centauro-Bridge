# Stage 3 — Current Local Technical Baseline

**HBT-FINAL-001 · Version 2.0 reconciliation · 8 November 2026**

## 1 Version and evidence boundaries

The historical blueprint names `4909630a`. Current local HEAD remains
`58dfb964c62e759d92f6d78fb9deeb93b6fb8ca3`, the published baseline inspected
on 8 November. This committed version includes Python, Streamlit, Massive,
Atlas, canonical reading, research cases, and a descriptive laboratory.
The working tree additionally contains uncommitted React/TypeScript, FastAPI,
private-account services, preferences, and remembered sessions. Source presence,
fresh offline test results, historical integration reports, and proposed work
are separate forms of evidence. See [final QA](../stage_4/final_integration_qa.md).

Anthony is the sole human owner/developer/PM/SCM/QA/documentation/presentation
responsible. AI assistance does not constitute independent review.

## 2 Architecture and responsibilities

```mermaid
flowchart LR
    UI[React and TypeScript browser] --> API[FastAPI local beta]
    API --> AUTH[Session and workspace authorization]
    AUTH --> PRIVATE[Private data and research services]
    PRIVATE --> DB[(Local account and research SQLite)]
    PRIVATE --> READER[Canonical reader]
    PRIVATE --> EXEC[Managed extraction connection]
    EXEC --> CORE[Coordinator and detached worker]
    CLI[CLI and Streamlit] --> CORE
    CORE --> JOBS[(Local jobs SQLite and OS lock)]
    CORE --> ENGINE[Python ingestion engine]
    ENGINE --> MASSIVE[Massive]
    ENGINE --> ATLAS[(Atlas captures and evidence)]
    READER --> ATLAS
    DEMO[Isolated synthetic demo] --> API
```

[Editable diagram](diagrams/current-local-architecture.mmd).
The diagram describes components, not successful current external connections.
The synthetic demo uses isolated fixtures/state with the same product services;
its runs are not real Massive/Atlas acceptance evidence.

| Component | Verified source and responsibility |
| --- | --- |
| React/TypeScript | [frontend — local reference](../holberton-local-references.md#l021) and [package manifest — local reference](../holberton-local-references.md#l020): browser UI, data views, cases, activity, preferences, and request confirmation. |
| FastAPI local boundary | [beta.py — local reference](../holberton-local-references.md#l044): exact loopback Host/Origin checks, request validation, session/CSRF handling, bounded services and safe error responses. OpenAPI/Swagger endpoints are disabled in the private beta. |
| Accounts and workspace ownership | [accounts.py — local reference](../holberton-local-references.md#l040): Argon2id password verification, hashed opaque session tokens, personal workspaces and revocation. |
| Private services | [webapi — local reference](../holberton-local-references.md#l039): dataset/activity grants, owned cases, laboratory records, authorized extraction connections, and bounded assistant support. |
| Coordinator and worker | [application](../../src/centauro_atlas_bridge/application/): persistent job state, detached worker, recovery and a local OS lock. The web extension delegates to the existing ingestion path. |
| Canonical reader | [reading](../../src/centauro_atlas_bridge/reading/): reconstruct and verify records using retained extraction evidence before normal viewing. |
| Research | [research — local reference](../holberton-local-references.md#l037): persistent cases and descriptive calculations, including insufficient-observation handling and session/calendar assumptions. |

The historical [component/data design](data-design.md) remains useful for the
core, job/extraction distinction, Atlas ledger and checkpoints. The local
account/research schema supplements it. It does not replace Atlas with SQLite.

## 3 Interfaces, data and errors

The [generated static API/data reference](local-api-and-data-reference.md)
lists actual route decorators, request models and CREATE TABLE declarations
from inspected source. It does not import the application or open a database.
The original statement “no custom REST API” applies only to `4909630a`.
The separate [read-only API app — local reference](../holberton-local-references.md#l043)
and private `beta.py` app must not be treated as interchangeable deployments.

Persistent layers are: jobs SQLite and OS locking for extraction coordination;
Atlas captures/ledger/checkpoints/runs for raw-data evidence; historical research
SQLite for the original UI; and the beta account/workspace database with explicit
grants and private cases/analyses. [Schema declarations](local-api-and-data-reference.md#sqlite-declarations)
identify actual keys and relationships. No live schema inspection or migration
was performed in this assignment.

The private API returns safe errors with `code`, `safe_message`, and
`correlation_id`. Boundary failures deny access, invalid bodies are rejected,
stale case revisions produce conflict responses, absent/foreign resources do
not disclose other workspaces, and rate-limited responses use Retry-After.
See route handlers and [accounts — local reference](../holberton-local-references.md#l040)
for exact status-specific behavior. A failed verification must never be rendered
as a verified result merely because an extraction finished.

```mermaid
sequenceDiagram
    actor User
    participant UI as React UI
    participant API as Local FastAPI
    participant Auth as Session and grants
    participant Core as Coordinator and worker
    participant Atlas as Atlas evidence
    User->>UI: Review request and confirm
    UI->>API: Preview, then start operation
    API->>Auth: Check session, origin, CSRF and connection policy
    Auth-->>API: Authorized scope or deny
    API->>Core: Start accepted request using existing engine
    Core->>Atlas: Store captures, ledger and verification evidence
    Core-->>API: Separate job and verification states
    UI->>API: Explicitly publish verified operation
    API->>Atlas: Canonical read and verification
    API->>Auth: Record dataset and activity grants for this workspace
    UI->>API: Open data and link to owned research case
    API->>Auth: Recheck resource permission
    API-->>UI: Verified records or safe error
```

[Editable sequence](diagrams/current-private-workflow.mmd). The endpoint named
`publish` incorporates verified results into private dataset/activity grants;
it does not publish the app, a Git commit, or data to a public website.

## 4 Deployment, configuration and trust limits

The Windows launcher selects an Ubuntu/WSL Python runtime using the hash of
`uv.lock` through [python_runtime.sh — local reference](../holberton-local-references.md#l035).
The prepared native Linux environment takes precedence when its marker matches;
the older project `.venv` is a fallback and may not contain current dependencies.
Python supports 3.11, with the declared web extras. No dependency install or
service startup is required to read this documentation.

The beta defaults to loopback port 8530. The separate [graduation demo — local reference](../holberton-local-references.md#l034)
uses synthetic fixtures on 8538. It does not share real data as a substitute
for a provider extraction. The same browser profile may retain a remembered
session for 30 days; ordinary sessions use the source's 8-hour/30-minute limits.
Logout, password reset and account disablement revoke or deny access as defined
in the source. [Session evolution — local reference](../holberton-local-references.md#l006) records historical
testing; a full Windows reboot is not established by that report.

Locale is stored through preferences. Motion controls supplement the operating
system's reduced-motion preference and do not override it. Current source:
[MotionSettings — local reference](../holberton-local-references.md#l025) and [beta CSS — local reference](../holberton-local-references.md#l029).
The local model does not establish multi-machine isolation, public hosting,
distributed locks, a shared-account team system, or a security certification.
External AI, subscriptions, real-time feeds and trading are not delivered
service commitments. Source-defined optional assistant routes do not establish
an enabled paid external model.

## 5 Stories, priorities and acceptance

The original US-01–US-14 priorities remain in [Task 0](0-user_stories_and_mockups.md).
They describe the original MVP. Private accounts extend that scope without
accepting US-14's combined shared-account/queue/distributed-worker request.
The following local-extension stories are a retrospective traceability model
for this audit. Their priorities are present-day planning decisions, not a
reconstructed historical vote. Passing tests does not establish human usability.

| ID | Priority | Story and observable acceptance |
| --- | --- | --- |
| US-15 | Must Have for private beta | A permitted account signs in; CSRF/origin checks apply; logout/revocation prevents further access; A cannot read B's resources. |
| US-16 | Must Have for private beta | A researcher lists only granted datasets and activity; canonical reads and cursor access preserve workspace boundaries. |
| US-17 | Should Have | A researcher creates/reopens an owned case, links an authorized dataset, edits notes with revision checks, and exports permitted evidence. |
| US-18 | Should Have | A researcher calculates and saves a descriptive analysis from authorized case datasets; one observation shows unavailable metrics rather than invented trends. |
| US-19 | Should Have | An authorized operator previews, confirms, monitors and explicitly incorporates an allowed extraction through the existing coordinator; denied connections cannot start work. |
| US-20 | Could Have | A user chooses English/Spanish and motion settings; rejected saves preserve confirmed state and system reduced motion remains respected. |
| US-21 | Could Have | A user selects remembered or ordinary session lifetime; policy changes rotate session/CSRF; expiry and revocation still apply. |
| US-22 | Could Have | A user requests a case-context assistant preview constrained to authorized evidence; optional external-model execution requires separate configuration and approval. |

[Stage 4 sprint plan](../stage_4/0-sprint_plan.md) maps all stories to current
status, dependencies, owner responsibilities, milestones, and evidence.

## 6 Audit of every existing Stage 3 document

| Existing document | Retained value and reconciliation |
| --- | --- |
| [README](README.md) | Original deliverable index preserved; current-baseline navigation added. |
| [Technical documentation](TECHNICAL_DOCUMENTATION.md) | Original architecture/decisions retained as history; this document adds React/FastAPI, account boundaries and current evidence. |
| [Stories/mockups](0-user_stories_and_mockups.md) | Original 14 stories and criteria retained; US-15–US-22 added above. Three synthetic HTML/PNG mockups represent the earlier UI, not screenshots of the private beta. |
| [Data design](data-design.md) | Original core contracts retained; actual local web schema and research persistence linked separately. |
| [Sequences](sequence-diagrams.md) | Original core submission/recovery/read sequences retained; current web authentication/grant workflow added above. |
| [API specifications](api-specifications.md) | Massive/Atlas and Python/CLI context retained; source-extracted local routes supersede the historical no-REST statement for the beta only. |
| [SCM and QA](scm-and-qa.md) | Proposed branch/review controls remain proposals. Solo ownership, current commands, failures and exclusions are recorded in Stage 4. |
| [Validation](validation.md) | 23 October document checks remain historical. New file/link/schema/deck checks are recorded with this task's evidence. |

The six legacy Mermaid/SVG pairs and three HTML/PNG mockups remain unchanged.
Their existence is not proof of a currently matching UI. No new screenshot is
fabricated. The presentation uses labeled editable diagrams and a planned demo.

## 7 Testing and unresolved verification

Current tests and lint/build outcomes are in [final QA](../stage_4/final_integration_qa.md).
The strategy combines deterministic unit tests, subprocess coordination tests,
mongomock and temporary SQLite state, Streamlit AppTest, FastAPI test clients,
and frontend DOM tests. Real Atlas tests require an explicit opt-in and were
not enabled. Offline code checks cannot establish current provider access,
full native accessibility, or charter volunteer acceptance.

The [objective evidence review](../stage_2/OBJECTIVE_STATUS.md) is the authoritative
comparison with the original charter. No architecture was changed to fit this
documentation, and no academic approval is implied.
