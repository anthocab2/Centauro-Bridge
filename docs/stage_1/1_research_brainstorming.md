# Task 1 — Research and Brainstorming

**Project:** Centauro Bridge

**Status:** Retrospective problem analysis

## Historical distinction

The original Stage 1 explored Frost & Scoop Stock Flow and related inventory,
waste, and shift-task concepts. Those ideas belong to the
[unchanged historical submission](README.md#project-change-and-source-history).
The approaches below are reconstructed for this revision from Centauro Bridge's
documented purpose and available implementation. They are not presented as
ideas discussed or researched by the original team.

## Problem and intended users

Collecting market data with separate scripts and manual handoffs can fragment
extraction, storage, checking, and exploration. A saved response alone may not
show which request produced it, whether all pages were captured, whether a
failed run can resume, or whether the data being displayed still matches its
stored evidence.

Students and data researchers need a clear path from a small daily-data request
to verified records they can inspect and reuse. The project owner also needs to
understand job state, diagnose failures, and preserve reproducible evidence.
These are target-user needs, not findings from new user interviews.

## Evidence reviewed

- The [Stage 2 charter](../stage_2/PROJECT_CHARTER.md) defines the purpose,
  single-user scope, provider/storage constraints, and proposed acceptance work.
- The [Stage 3 technical baseline](../stage_3/TECHNICAL_DOCUMENTATION.md)
  distinguishes accepted jobs from verified results and documents recovery,
  canonical reading, and consistent table/chart filtering.
- The committed research implementation and later local web implementation
  support the version distinctions in the
  [evolution addendum](../stage_2/AUDIT_AND_EVOLUTION.md).

This is document and source inspection. It establishes what is specified or
implemented, not measured demand, time savings, or successful field research.

## Retrospective brainstorming

The following “How might we” questions organize the current analysis:

- How might we preserve the relationship between a request and its stored data?
- How might we distinguish submission, execution, storage, and verification?
- How might we recover interrupted work without silently mixing captures?
- How might we make the chart and table describe the same verified records?
- How might we retain dataset references and research notes for later use?

Three reasonable approaches are considered:

1. **Separate scripts and manual files:** collect and inspect data with explicit
   manual steps and records.
2. **A basic extraction and storage tool:** automate provider requests and
   persistence while leaving independent verification, exploration, and reuse
   to separate research steps.
3. **An integrated local workflow — Centauro Bridge:** connect requests,
   extraction, Atlas storage, verification, and exploration; extend verified
   references into persistent research as the product evolves.

A retrospective SCAMPER reading suggests substituting repeatable requests for
manual handoffs, combining job state with evidence, adapting the existing
Python engine to a local UI, and reusing verified references for research.
These are analytical observations in this revision, not historical workshops.

## Outcome

The problem supports a bounded integrated workflow with one initial provider,
small daily-data requests, and verification before normal viewing.
The [next task](2_idea_evaluation.md) compares these approaches qualitatively.
There is no transferred inventory timing target or invented research metric.

## Owner-confirmed motivation and evidence classification

In the owner's statement supplied in this conversation for HBT-LANDING-001,
Anthony explained that he wanted to solve the difficulty of obtaining,
verifying and organizing reliable financial data. He wanted to turn dispersed
information into clear, traceable and reproducible research while applying
software engineering learning to a real problem. This is a faithful English
paraphrase of the supplied motivation, not an interview conducted in this task.

The historical inventory alternatives are documented only in the preserved
old-project backup. No contemporaneous record establishes that the three
Centauro approaches above were compared before implementation. They are
comparative proposals made during retrospective documentation. The Charter,
core commits and canonical-reader design support the engineering problem and
selected scope; they do not prove market demand or that competitors were tested.
