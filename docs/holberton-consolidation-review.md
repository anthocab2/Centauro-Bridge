# Scope and Evidence Reconciliation

**HBT-CENTAUR-ALL-STAGES-001 · 8 November 2026 · Documentation-only review**

## Inspected baseline

The actual current Centauro Bridge checkout is the owner's 22 October product
checkout under `Documents/Codex/2026-10-22/aq/outputs/Centauro-Bridge`, not an
older exported ZIP. Branch `main`, local HEAD and freshly fetched `origin/main`
all identify `58dfb964c62e759d92f6d78fb9deeb93b6fb8ca3`. The working tree is
dirty and includes substantial pre-existing local development. A baseline of
854 non-ignored files and the Git index was recorded before this assignment's
edits. The owner review ZIP contains before/after status and preservation checks.

The publication baseline contains Python/CLI/Streamlit, cases and the original
descriptive lab. The local tree additionally contains React/TypeScript, FastAPI,
private accounts/grants, settings, launchers and related tests/docs. These are
implemented local extensions, not features already present in public `main`.
No product publication is performed by this consolidation.

## Plan versus implementation

| Layer | Historical contract | Current interpretation |
| --- | --- | --- |
| Original MVP | Charter: local single-user daily-data workflow, one provider, Atlas, canonical view and recovery. | Preserved as the acceptance baseline; current capabilities do not rewrite it. |
| Committed research | `58dfb964`: persistent cases and descriptive laboratory. | Scope extension supported by commits and dated tests/reports. |
| Local private beta | React/FastAPI, accounts/resources, research, activity, settings and local Windows launch. | Later uncommitted implementation; separate local/source and acceptance status. |
| Original Stage 3 HTTP design | Earlier blueprint has no custom REST API. | True for its named historical version; the preserved current-local addendum documents the later API. |
| Academic closure | Two real tickers, two timed volunteers, reliability and handover. | Partial / not verified / partial; presentation still PENDING. |

The [Stage 2 audit](stage_2/AUDIT_AND_EVOLUTION.md),
[objective status](stage_2/OBJECTIVE_STATUS.md) and
[current Stage 3 baseline](stage_3/CURRENT_LOCAL_BASELINE.md) already explain
these distinctions. All Stage 2/3 files, including earlier local addenda, are
preserved unchanged in this task. Existing historical future-tense statements
describe their original date; this reconciliation gives the current disposition.

## Evidence register

| Evidence | What it supports | What it does not establish |
| --- | --- | --- |
| Commits `c046f7b`, `a409fa0`, `4909630`, `fd8dc5a`, `58dfb964` | Dated core, reader, Charter, design and research milestones. | Sprint duration, hours, meetings, independent reviews. |
| [Development log — local reference](holberton-local-references.md#l015), [validation history — local reference](holberton-local-references.md#l019) | Recorded engineering progression, incidents and dated results. | Current acceptance merely because a historical result passed. |
| [HBT-FINAL-001 QA](stage_4/final_integration_qa.md) and immutable logs | 717 Python passes/6 skips, 162 frontend passes, typecheck/build pass, Ruff I001 fail. | A new run in this consolidation, complete security/usability, or private-checker approval. |
| Source manifest and current hashes | Whether the retained test source still matches local source. | New behavioral execution or current external-service availability. |
| [Historical real integration — local reference](holberton-local-references.md#l016), [private extraction report — local reference](holberton-local-references.md#l004) | AAPL data and scoped reuse/restart evidence on their stated dates. | A second distinct symbol, current live health, or timing against an agreed Week 1 start. |
| Owner's motivation supplied in this chat | Authentic reason for selecting the problem, translated in Stage 1. | New interviews, measured market demand or group brainstorming. |
| Independent old-project backup and deletion record | Original six files/full history retained; earlier remote deletion acknowledged. | Completion of Centauro publication or permission to delete anything now. |

### CB-BETA-CLOSE-001 boundary

At the initial inspection, CB-BETA-CLOSE-001 had provisional results and no
established approved closure. During consolidation, a newer local closure
report and sanitized evidence appeared concurrently. That report claims local
beta readiness with explicit remaining native/ETN limits. Owner approval of
that delivery is not established in this task, so its results are **not** adopted
as approved academic closure evidence. Its files and operational work remain
outside this consolidation; no private state or ETN data is copied here.

The preservation check also detected an external concurrent change to
`scripts/validate_beta_closure.py`. It was not authored, reverted or packaged by
this task. The application source, frontend and tests remain identical to this
task's baseline. Separately, 255 of the 256 files in the older HBT-FINAL-001
manifest match; `scripts/validate_restored_beta.py` already differed when this
task began. Therefore the old suite result is evidence for its recorded source,
not proof that every current auxiliary validation script was tested. The
review package records both differences and excludes concurrent CB work.

### Ruff provenance

The existing local file `tests/webapi/test_file_identity.py` is absent from
published HEAD. Its SHA-256 matches the earlier documentation baseline and
retained tested source, establishing that I001 was pre-existing. It is not a
regression introduced by this consolidation. The original author/date cannot
be established from that untracked file and is not asserted. No code fix is
authorized or made here.

## Objective gaps and required human work

The [Charter review](stage_2/OBJECTIVE_STATUS.md) remains the acceptance source:
two AAPL dates represent one distinct ticker; there are no two verified timed
independent volunteer sessions; the combined reliability/handover objective
retains those dependencies and an unconfirmed schedule. Anthony must review
personal reflections, agree a later exact demo, rehearse, deliver, record the
event and obtain academic feedback. Any new real-data work needs a separate
scoped authorization and must not be inferred from this documentation task.

## Publication and retirement disposition

All five stages are organized locally and indexed by [task](holberton-stage-status.md).
Links to local-only source/evidence resolve in this checkout but may not exist
on GitHub. The review package records the documentation-only publication
candidate's missing dependencies; it does not silently publish application code.

The [historical preservation record](history/holberton-stage-1-retirement.md)
documents that the remote deletion already occurred under prior authorization.
Retain the independently verified backup; no new deletion is needed. The
current request's intact-remote criterion remains an explicit pre-existing
exception. This assignment stops at owner audit, with no commit, push or deletion.

## Publication follow-up — 8 November 2026

The owner authorized publication after the audit. See the [publication scope](holberton-publication.md)
for the public/local evidence boundary. This publishes the documentation;
academic acceptance and the real presentation remain pending.
