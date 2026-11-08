# Task 0 — Sprint Plan

**Proposed verification sprints, not historical sprint records**

The source backlog is [original US-01–US-14](../stage_3/0-user_stories_and_mockups.md)
and the [local extension US-15–US-22](../stage_3/CURRENT_LOCAL_BASELINE.md#5-stories-priorities-and-acceptance).
Each proposed sprint lasts **one week**, beginning only on a start date agreed
by Anthony and the academic reviewer. No actual sprint dates or velocity are
reconstructed. Existing implementation is reviewed rather than presumed to need
rebuilding. Any defect fix or new feature requires separate authorization.

S1 verifies the core and evidence prerequisites. S2 reviews exploration and
usability. S3 reviews private research integration. S4 reviews handover and demo
readiness. These are proposed work packages, not proof that four weeks occurred.
Live-service acceptance and volunteer sessions remain dependent on explicit
authorization/availability. The original charter schedule is unchanged.

All responsible roles below are held by **Anthony**, the sole human member.
“Offline checked” means relevant existing tests passed in the recorded HBT-FINAL-001 run; it does
not imply the full human or real-service acceptance criterion passed.

| Story | Feature | MoSCoW | Sprint | Dependencies | Anthony's role | Acceptance criterion | Target milestone | Actual status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US-01 | Protected profile | Must | S1 | Authorized configuration | Developer / QA | Reject invalid profile; no secrets in public job state | Core ready | Implemented; offline checked | [Source/evidence](../../tests/application/test_models.py) |
| US-02 | Daily data request | Must | S1 | US-01; provider access | Developer / QA | Valid receipt; two small distinct real symbols for charter acceptance | Data evidence | Partial charter evidence: real AAPL only | [Source/evidence — local reference](../holberton-local-references.md#l004) |
| US-03 | Job and verification states | Must | S1 | US-02 | Developer / QA | Persist separate execution and verification outcomes | Core ready | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l055) |
| US-04 | Reject overlap | Must | S1 | Shared state and worker lock | Developer / QA | Second request returns busy while lock is held | Reliability evidence | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l055) |
| US-05 | Resume interrupted work | Must | S1 | US-03; original destination | Developer / QA | New attempt links original request; recovery rejects mismatch | Reliability evidence | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l055) |
| US-06 | Reuse completed work | Must | S1 | Valid retained evidence | Developer / QA | Verified reuse preserves raw identity/counts | Reliability evidence | Offline checks and historical real reuse | [Source/evidence — local reference](../holberton-local-references.md#l016) |
| US-07 | Canonical verification | Must | S2 | Atlas evidence contract | Developer / QA | Altered/missing/conflicting records block read | Reader ready | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l056) |
| US-08 | Consistent filter/chart/table | Must | S2 | US-07; two volunteers | Frontend / QA | Same filtered records; two timed independent sessions | Usability evidence | Automated support; volunteer acceptance not verified | [Source/evidence](../../tests/dashboard/test_presentation.py) |
| US-09 | Explicit probes | Should | S2 | Authorized service access | Developer / QA | Ping is bounded and does not imply extraction success | Operator readiness | Offline behavior checked; no live probe now | [Source/evidence](../../tests/dashboard/test_connections.py) |
| US-10 | CLI parity | Should | S1 | Coordinator and state | Developer / SCM | CLI start/status/jobs/resume keep shared semantics | Core ready | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l055) |
| US-11 | Synthetic demonstration | Could | S2 | Isolated fixtures | Frontend / Presenter | Label synthetic data and avoid external services | Demo rehearsal | Implemented/tested; live delivery pending | [Source/evidence — local reference](../holberton-local-references.md#l034) |
| US-12 | Streaming / more providers | Won't | None | Separate scope authorization | Owner | Excluded from current MVP | Future scope review | Out of scope | [Source/evidence](../../docs/stage_2/PROJECT_CHARTER.md) |
| US-13 | Predictions / broker execution | Won't | None | Outside product purpose | Owner | No trading or return guarantees | Scope boundary | Out of scope | [Source/evidence](../../docs/stage_2/PROJECT_CHARTER.md) |
| US-14 | Shared accounts / queues / distributed workers | Won't | None | Separate architecture decision | Owner | Private personal accounts do not imply distributed support | Scope boundary | Combined original request remains excluded | [Source/evidence](../../docs/stage_3/CURRENT_LOCAL_BASELINE.md) |
| US-15 | Private authentication | Must | S3 | Local boundary; accounts | Backend / QA | Session/CSRF/revocation and A/B denial behave as specified | Private beta review | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l059) |
| US-16 | Private datasets and activity | Must | S3 | US-15; resource grants | Backend / QA | Grant-scoped lists, read and cursor denial across accounts | Private data review | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l063) |
| US-17 | Persistent research cases | Should | S3 | US-15–16 | Developer / QA | Create, reopen, link, update with revision and export | Research review | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l059) |
| US-18 | Descriptive laboratory | Should | S3 | US-17; sufficient observations | Developer / QA | Save/reopen authorized runs; insufficient metrics stay unavailable | Research review | Implemented; offline checked | [Source/evidence — local reference](../holberton-local-references.md#l065) |
| US-19 | Managed private extraction | Should | S3 | US-15; connection policy; core | Backend / QA | Preview/confirm/start/incorporate only allowed requests | Private extraction review | Offline checks and historical authorized AAPL report | [Source/evidence — local reference](../holberton-local-references.md#l064) |
| US-20 | Language and motion settings | Could | S4 | User preferences and UI | Frontend / QA | Save locale; keep confirmed state on error; respect system motion | Usability review | Automated evidence; native accessibility incomplete | [Source/evidence — local reference](../holberton-local-references.md#l031) |
| US-21 | Remembered session | Could | S4 | US-15; retained profile cookies | Backend / QA | Correct expiry, token rotation and revocation | Session review | Offline checked; full Windows reboot unverified | [Source/evidence — local reference](../holberton-local-references.md#l067) |
| US-22 | Contextual assistant | Could | S4 | Authorized case evidence; optional provider config | Developer / QA | Preview uses permitted evidence; disabled provider stays explicit | Optional feature review | Local tests; external AI not exercised | [Source/evidence — local reference](../holberton-local-references.md#l058) |

## Definition of done and review gate

A verification task closes only when its acceptance evidence is recorded with
version, command or scenario, outcome, and limitation. Implementation presence
alone is insufficient. Anthony performs self-review and records AI assistance.
Mentor or independent review remains pending until documented. The
[development history](development_execution.md) is separate from this future
plan. The [QA record](final_integration_qa.md) includes a current lint failure,
so it must not be summarized as “all checks passed.”

## Evidence-backed development cycles

These analytical groups reconstruct development from artifacts. They are not
previously scheduled Agile sprints. A commit/report date is an evidence date;
work start, elapsed duration and effort are **unknown** unless separately recorded.
All roles and ownership are Anthony's. Proposed S1–S4 above remain future review
packages with unassigned start dates and proposed one-week durations.

| Cycle / evidence dates | Goal and stories | Priority / dependencies | Acceptance and observed boundary | Actual duration |
| --- | --- | --- | --- | --- |
| C1 · 22 October · `c046f7b`, `a409fa0` | Establish request-to-verified-view workflow; US-01–08, 10. | Must; engine, Atlas contracts and local state. | Receipts differ from verification; lock/recovery/reuse and consistent views have source/tests. Charter real/human acceptance remains separate. | Unknown; commits do not establish start/end of a sprint. |
| C2 · 23 October · `4909630`, `fd8dc5a` | Record objectives, stories, architecture and acceptance. | Must; C1 contracts and owner scope. | Charter and technical deliverables exist; reviewer adoption and schedule unknown. | Unknown. |
| C3 · 25–26 October reports / `58dfb964` | Retain research cases and descriptive results; later US-17–18. | Should; verified references and canonical reader. | Historical case restart and laboratory tests recorded; insufficient data remains explicit. | Unknown; report/commit span is not effort or sprint duration. |
| C4 · local reports through 3 November | Extend private API/UI, grants, extraction, settings and sessions; US-15–22. | Must for auth/grants; Should for research/extraction; Could for settings/session/assistant. Depends on C1/C3 and explicit ownership. | Source and offline tests support behavior; independent usability, native acceptance and current live services are not fully established. | Unknown; uncommitted increments have no complete commit timeline. |
| C5 · 8 November · HBT-FINAL-001 evidence | Reconcile academic scope and isolate regression checks. | Must for review; exact source, runtime and fixtures. | 717 Python passes/6 skips and 162 frontend passes; typecheck/build pass; Ruff I001 remains. | Unknown; test durations are not development hours. |

Sources and feature coverage: [development execution](development_execution.md).
This consolidation rechecks documentation and hashes; it does not rerun these
development cycles or application suites.
