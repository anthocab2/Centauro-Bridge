# Task 0 — Team Formation

**Project:** Centauro Bridge

**Owner and developer:** Anthony (`anthocab2`)

## Retrospective context

This task adapts the original Frost & Scoop Stock Flow submission to the
selected Centauro Bridge project. The [revision and history note](README.md#project-change-and-source-history)
explains the change. The original submission's three-person arrangement is not
evidence of participation in Centauro Bridge.

## Individual project responsibilities

Anthony is responsible for the individual project's delivery across these areas:

| Area | Responsibility |
| --- | --- |
| Coordination and product ownership | Prioritize work, control scope, record decisions, and organize academic review. |
| Backend | Maintain Python extraction, job state, recovery, verification, and service integration. |
| Frontend | Maintain the local user journey and its integration with the backend; distinguish the original Streamlit UI from the later React/TypeScript beta. |
| Architecture | Keep ingestion, canonical reading, presentation, and research responsibilities clear. |
| Database | Maintain Atlas data/evidence contracts and local SQLite state, with appropriate access boundaries. |
| Testing | Prepare reproducible checks, document observed results and limitations, and keep synthetic evidence distinct from real-service evidence. |
| Documentation | Maintain the README and academic stages, source references, version boundaries, and review records. |

Chris and Miguel are named in the historical inventory submission only.
No contribution or responsibility is attributed to them in Centauro Bridge
without supporting evidence.

## Coordination and review

For this individual project, Anthony owns implementation and scope decisions.
The working approach is to keep tasks and decisions in the repository, make
small reviewable changes, and document blockers and validation before delivery.
This describes the coordination approach, not a record of meetings held.

Academic feedback and independent review are separate from implementation.
The mentor/reviewer and two volunteer users proposed in the
[Stage 2 charter](../stage_2/PROJECT_CHARTER.md#2-stakeholders-and-roles)
remain unconfirmed in that plan. No Discord discussion, team consensus, reviewer
approval, or volunteer participation is asserted here.

The resulting responsibility model is one developer covering the full product,
with external academic review to be arranged and recorded when it occurs.

## HBT-FINAL-001 solo-project clarification — 8 November 2026

Anthony is the sole human project member. He is Project Owner, Project Manager,
Software Developer, Frontend/Backend Developer, Source Control Manager, QA
owner, Technical Documentation owner, and Presenter. These are responsibilities
held by one person, not independent approval roles.

The inspected work demonstrates a technical focus on Python, API integration,
data storage, verification/recovery, and frontend integration. These are
evidence-based descriptions of the work; Anthony should confirm any personal
assessment of strengths or areas for improvement before presentation.

ChatGPT supports planning and auditing. Codex supports implementation and
testing. Both are AI tools, not human teammates, independent QA reviewers,
mentors, or academic approvers. Anthony remains responsible for understanding,
reviewing, and presenting the work.

For version control, keep changes small, inspect diffs and affected tests, record
the baseline and results, and publish only with authorization. A self-review
must remain labeled self-review. Proposed pull requests or mentor reviews do
not establish that any review occurred. The present assignment makes local
documentation changes only, without staging, commit, push, or merge.

Solo development concentrates implementation and checking in the same person.
Blind spots, workload, context switching, and dependency on AI suggestions are
risks. Explicit acceptance criteria, reproducible tests, source-linked claims,
and a later human academic review help address them. No independent review is
claimed. Decisions and blockers are recorded in documentation rather than
invented meetings or stand-ups.

## Current role allocation and MTE v2.0

| Required role | Assigned human | Responsibility |
| --- | --- | --- |
| Project Manager | Anthony | Scope, priorities, acceptance gates and review schedule. |
| Source Control Manager | Anthony | Baseline, bounded diffs, history and authorized publication. |
| Quality Assurance | Anthony | Reproducible checks, failure records and evidence limitations. |
| Backend Developer | Anthony | Python core, FastAPI and service contracts. |
| Frontend Developer | Anthony | React/TypeScript and existing local interfaces. |
| Database / Integration Developer | Anthony | Atlas evidence, SQLite state and provider integration. |
| Documentation Lead | Anthony | Stage reports, traceability, runbooks and presentation. |

MTE v2.0 is applied here as directed reading, an explicit baseline, bounded
changes, checks appropriate to the change, and a short evidence-based report.
It is the owner's working method, not a claimed external certification. Plans
are reviewed against actual artifacts; unknown dates and failed checks remain
visible. Commit/push is a separate authorized step. Codex is a technical
assistance tool, never another team member or an independent QA signatory.
