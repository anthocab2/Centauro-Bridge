# Development Execution

This is a reconstruction from Git history, source and dated reports. Dates
identify commits/reports, not sprint boundaries or verified hours worked.
Anthony is responsible for every human project role; AI tools assisted the work.

| Evidence milestone | Supported work | Evidence boundary |
| --- | --- | --- |
| 22 October, `c046f7b` | Independent application core, extraction adapter, persistent coordination and worker lifecycle. | Commit and [application source](../../src/centauro_atlas_bridge/application/). |
| 22 October, `a409fa0` | Canonical reader and local Streamlit dashboard. | Commit and [reading source](../../src/centauro_atlas_bridge/reading/). |
| 23 October, `4909630` and `fd8dc5a` | Project Charter and original Stage 3 blueprint/mockups. | Preserved [Charter](../stage_2/PROJECT_CHARTER.md) and [Stage 3 history](../stage_3/README.md). |
| 25 October integration report | Real AAPL extraction/read/reuse with Atlas evidence. | [Historical real validation — local reference](../holberton-local-references.md#l016); not a new network run. |
| 26 October, `58dfb964` | Persistent cases and descriptive laboratory in the committed Streamlit product. | [Cases](../expedientes.md), [laboratory](../laboratorio.md), and commit. |
| Later local web increments | React/TypeScript, FastAPI, private accounts and resource authorization, activity and research. | [Current source reconciliation](../stage_3/CURRENT_LOCAL_BASELINE.md). These are uncommitted relative to the inspected HEAD. |
| 2 November local / 3 November UTC | Managed private extraction, canonical incorporation, real AAPL case/analysis, and server-restart checks. | [Dated extraction report — local reference](../holberton-local-references.md#l004), with limits and original incidents preserved. |
| 3 November | Language/motion and research usability changes, remembered sessions. | [Settings report — local reference](../holberton-local-references.md#l008), [research workflow — local reference](../holberton-local-references.md#l009), [session report — local reference](../holberton-local-references.md#l006). |
| 8 November, HBT-FINAL-001 | Academic reconciliation, isolated offline verification, closure documents and presentation. | [Current QA](final_integration_qa.md). Documentation-only task, no new commit. |

## Engineering progression

The product first established extraction and evidence contracts, then added a
coordinator so UI/CLI requests could share persistent state, locking and recovery.
The canonical reader separated a successful execution from trustworthy current
viewing. Research cases and descriptive analyses reused verified references.
The later web interface introduced session and resource boundaries while
delegating ingestion to the existing engine.

SQLite provides local coordination/account/research state. Atlas retains raw
captures and extraction evidence. Synthetic fixtures support offline development
and demonstrations; they do not replace real provider evidence. UI and session
improvements are supported by dated reports and current tests, with native
Windows and volunteer acceptance limits retained.

No team meetings, PR approvals, historical sprint velocity or development hours
are inferred from this reconstruction. Historical test counts are versioned
evidence and are never added together to claim a larger current suite.

## Current implementation map

The following paths were re-inspected for this consolidation. “Test evidence”
refers to the retained HBT-FINAL-001 run, not a new execution. Local-only files
are not represented as published commits. No row implies complete human acceptance.

| Requested module | Implementation evidence | Test evidence / status boundary |
| --- | --- | --- |
| Extraction engine | [Massive source adapter](../../src/centauro_atlas_bridge/sources/massive.py), [application core](../../src/centauro_atlas_bridge/application/) | [Recovery/reuse tests](../../tests/unit/test_massive_completion_recovery.py); implemented, offline checked; no extraction now. |
| Massive / Atlas integration | [Historical integration report — local reference](../holberton-local-references.md#l016), core `c046f7b` | Real AAPL evidence is historical; six opt-in Atlas tests were skipped in the retained suite. |
| Integrity verification | [Canonical reader](../../src/centauro_atlas_bridge/reading/) | [Canonical tests — local reference](../holberton-local-references.md#l056); implemented and offline checked. |
| Recovery and reuse | [Coordinator](../../src/centauro_atlas_bridge/application/) | [Coordination tests — local reference](../holberton-local-references.md#l055); historical reuse plus synthetic failure scenarios. |
| FastAPI | [Private beta — local reference](../holberton-local-references.md#l044) | [Beta tests — local reference](../holberton-local-references.md#l059); implemented locally, not in published HEAD. |
| React / TypeScript | [BetaApp — local reference](../holberton-local-references.md#l023), [manifest — local reference](../holberton-local-references.md#l020) | [Frontend tests — local reference](../holberton-local-references.md#l030); 162 historical passes, typecheck/build pass. |
| Authentication / private accounts | [Accounts — local reference](../holberton-local-references.md#l040) | Beta and [remembered-session tests — local reference](../holberton-local-references.md#l067); A/B/CSRF/revocation coverage, no security certification. |
| My data / Mis datos | [PrivateData — local reference](../holberton-local-references.md#l027), [private datasets — local reference](../holberton-local-references.md#l052) | [Dataset tests — local reference](../holberton-local-references.md#l063); resource grants and canonical read. |
| My research / Mis investigaciones | BetaApp and [private cases — local reference](../holberton-local-references.md#l051) | [Research workflow tests — local reference](../holberton-local-references.md#l068); notes/references/revisions; human usability pending. |
| Laboratory | [PrivateLaboratory — local reference](../holberton-local-references.md#l028), [analysis — local reference](../holberton-local-references.md#l038) | [Private lab tests — local reference](../holberton-local-references.md#l065); descriptive analysis and insufficient observations, no predictions. |
| Activity | [PrivateActivity — local reference](../holberton-local-references.md#l026), [private activity — local reference](../holberton-local-references.md#l050) | [Activity tests — local reference](../holberton-local-references.md#l062); private scopes and cursor denial. |
| Settings | [AccountSettings — local reference](../holberton-local-references.md#l022), [MotionSettings — local reference](../holberton-local-references.md#l025) | [Preference tests — local reference](../holberton-local-references.md#l061), [UI settings tests — local reference](../holberton-local-references.md#l032); full native accessibility pending. |
| Educational help | [EducationHelp — local reference](../holberton-local-references.md#l024) | [UI tests — local reference](../holberton-local-references.md#l033); guidance exists, independent learning/usability effect unmeasured. |
| Windows local app / PWA | [Beta launcher — local reference](../holberton-local-references.md#l045), [PWA static support — local reference](../holberton-local-references.md#l054) | [Launcher tests — local reference](../holberton-local-references.md#l060), [PWA tests — local reference](../holberton-local-references.md#l066); local install/shortcut support, not offline data support or a completed full Windows acceptance audit. |

The preserved [development log — local reference](../holberton-local-references.md#l015) and [validation history — local reference](../holberton-local-references.md#l019)
provide dated decisions, including the original research implementation and
runtime/UI limitations. Proposed providers, trading, public hosting, distributed
workers and performance/scalability claims remain outside the delivered MVP.
