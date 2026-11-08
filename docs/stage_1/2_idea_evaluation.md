# Task 2 — Idea Evaluation

**Project:** Centauro Bridge

**Status:** Retrospective qualitative evaluation

## Evaluation basis

This task explains the selected project's rationale using the problem analysis
in [Task 1](1_research_brainstorming.md) and the existing
[Stage 2 charter](../stage_2/PROJECT_CHARTER.md). The original Frost & Scoop
Stock Flow scoring belongs to the [historical submission](README.md#project-change-and-source-history)
and is not reused as evidence for Centauro Bridge.

There are no new numeric scores, recorded group votes, or claims that these
alternatives were evaluated before implementation.

## Comparison of approaches

| Criterion | Separate scripts and manual files | Basic extraction and storage tool | Integrated local Centauro Bridge |
| --- | --- | --- | --- |
| Feasibility | Small initial implementation, but the operator must coordinate each step. | Feasible for acquiring and retaining responses; verification and exploration need explicit additions. | Feasible as a bounded extension of the existing Python engine, with one provider and small requests. |
| Potential impact | Helps collection but leaves repeated handoffs and checks to the user. | Reduces repeated download/storage work but leaves checking and research to separate steps. | Connects collection, status, evidence, and exploration; expected benefits still need user validation. |
| Complexity | Low initial UI complexity; operational coordination remains manual. | Moderate provider/database integration complexity; limited presentation and research support. | Higher integration and failure-state complexity, controlled by a local single-user MVP. |
| Traceability | Depends on consistently maintained manual manifests and verification steps. | Can retain request metadata, but storage alone does not verify completeness or canonical consistency. | Uses request identities, extraction evidence, recovery, and a canonical reader as explicit parts of the workflow. |
| Technical alignment | Exercises Python and APIs with limited product integration. | Exercises provider adapters, persistence, and operational error handling. | Connects Python, APIs, MongoDB Atlas, local state, testing, UI design, and architecture. |
| Maintenance | Separate scripts can drift and require repeated manual coordination. | Fewer product layers, but changes still cross provider and storage contracts. | More layers to maintain, offset by explicit contracts and regression checks. |
| Expansion potential | Possible through new scripts, with more handoffs to manage. | A foundation for a reader and UI, with further integration required. | Verified references support cases and descriptive analysis without replacing the ingestion engine. |

These are design tradeoffs, not benchmark results or market research findings.

## Selection rationale

Centauro Bridge is the project selected by the owner for the Holberton
portfolio. It directly addresses the fragmented data workflow and provides a
coherent software engineering problem: retain evidence while moving from a
request to records that can be inspected and reused.

The existing engine makes incremental development practical, while the
single-user original scope limits coordination and deployment complexity.
An integrated design also creates a foundation for later persistent research
without treating every later feature as part of the original MVP.

The simpler approaches remain valid for narrower needs. They are not chosen
here because they leave more of the requested extraction-to-verification
workflow outside the application.

## Constraints and tradeoffs

Provider access, permitted date ranges, Atlas connectivity, and verification
cost remain constraints. Integration increases the number of failure states to
handle; one developer must also limit scope and arrange independent feedback.
The charter's small requests, explicit states, recovery scenarios, and proposed
usability checks address those risks.

The selection does not claim proven time savings, scalability, financial
returns, completed acceptance tests, or approval by an academic reviewer.

## Required criteria — explicit retrospective matrix

The following evaluation supplements the earlier tradeoff table. It is a
qualitative assessment prepared on 8 November 2026, with no historical voting,
weights or measured ranking attributed to the owner.

| Criterion | Manual scripts/files | Basic extraction/storage | Centauro Bridge | Evidence or limit |
| --- | --- | --- | --- | --- |
| Technical feasibility | Small scripts are straightforward; coordination is manual. | Provider and database adapters are feasible. | Existing Python core and reader support incremental integration. | Commits `c046f7b` and `a409fa0`; implementation does not establish service availability. |
| Real problem addressed | Collects data but leaves provenance checks to the operator. | Retains responses but needs separate verification and analysis. | Connects requests, stored evidence and reproducible research. | Owner motivation and Charter purpose; no demand survey. |
| MVP scope | Narrow initial scope, fragmented handoffs. | Bounded acquisition scope, missing integrated exploration. | One provider, daily bars, local operator, one active extraction and verified table/chart. | Charter §3; accounts/research are later extensions. |
| Risks | Manual inconsistency and missing provenance. | Access failures and incomplete captures. | More failure states, access limits and solo QA load. | Charter §4; recovery and canonical checks mitigate but do not remove risks. |
| Available resources | Python skills and local tools. | Existing ingestion engine plus authorized provider/storage access when available. | Same foundation, local machine/WSL, version control and test tooling; Anthony holds all roles. | Source, dependency locks and runtime reports; no assumed budget, team or subscription entitlement. |
| Scalability | More scripts increase operational effort. | Further adapters and coordination would be required. | Separated contracts allow extension, but current local locking is not distributed processing. | Architectural potential only; no load benchmark or scalability claim. |
| Academic and professional value | Demonstrates scripting. | Demonstrates API/storage integration. | Demonstrates requirements, contracts, integrity, recovery, UI, access boundaries and evidence-based QA. | Stage 3 design and Stage 4 source/test map; no grade, employment or endorsement inferred. |

The original objectives remain the Charter's real-data, volunteer-usability
and reliability targets. This later evaluation explains the choice; it does
not redefine those targets to match the current beta or declare them achieved.
