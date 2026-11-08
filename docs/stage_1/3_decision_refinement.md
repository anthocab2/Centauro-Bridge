# Task 3 — Decision and Refinement

**Selected project:** Centauro Bridge

**Revision context:** [Retrospective project change](README.md#project-change-and-source-history)

## Problem and users

Centauro Bridge helps students and data researchers collect, check, explore,
and reuse market data without losing the evidence linking records to their
extraction. Anthony develops and operates the individual project. Academic
reviewers assess the work; external providers are dependencies, not teammates.

## Central workflow

**Request → Extraction → Storage → Verification → Exploration → Research**

A user defines a supported symbol and daily date range. The Python engine
extracts from Massive and stores data and extraction evidence in MongoDB Atlas.
The application tracks job state separately from verification. The canonical
reader checks stored evidence before presenting records for exploration.
Research features retain references, questions, notes, and analyses for reuse.

The final research step reflects product evolution; it is not retroactively
inserted into the original Stage 2 acceptance criteria.

## Original MVP baseline

The [23 October 2026 charter](../stage_2/PROJECT_CHARTER.md) defines:

- One local user and one active extraction per installation.
- One initial provider, Massive, and an authorized Atlas destination.
- Small daily OHLCV requests, with CLI and local dashboard access.
- Explicit job status, interrupted-work recovery, and completed-request reuse.
- Verification before viewing, with altered or incomplete data blocked.
- A consistent date-filtered table and chart, a guide, and acceptance evidence.

Its proposed objectives remain the reference for validation: two small
extractions by Week 2, two independent usability sessions by Week 3, and four
reliability scenarios plus handover by Week 4. The start date is to be agreed;
these are targets, not achievements asserted by this revision.

## Later additions and publication boundary

| Version context | Evidence and interpretation |
| --- | --- |
| Original planning and Stage 3 baseline | Single-user local Streamlit/CLI workflow; no custom application HTTP API or multiuser authentication. |
| Committed baseline `58dfb964` | Persistent research cases and a descriptive laboratory are present alongside Streamlit. These extend the original MVP. |
| Later local working tree inspected on 8 November 2026 | React/TypeScript, FastAPI routes, private accounts/workspaces, authorized datasets/activity, and private research services are present as uncommitted development. |
| Local launch configuration | The private beta defaults to port 8530. The separate graduation demo uses synthetic fixtures on port 8538. Source configuration is not a fresh availability check. |

The [evolution addendum](../stage_2/AUDIT_AND_EVOLUTION.md) links the inspected
files. Local beta capabilities are not presented as published on GitHub.

## Boundaries and risks

The project is a data collection and research application. It does not execute
trades, act as a broker, automate investments, or predict financial returns.
Public hosting, distributed execution, streaming, and additional providers are
outside the original MVP. Private accounts and the later laboratory are scope
extensions, not evidence that the charter originally included them.

Verification checks consistency against retained evidence; it does not prove
that market values are correct or provide independent protection against an
attacker replacing all related evidence. Service failures, access limits,
privacy, incomplete data, and scope growth require explicit handling.

## Expected outcome

The intended outcome is a reproducible path from a request to inspectable data
and reusable research references. Its usefulness and acceptance must be
supported by appropriately dated evidence. This documentation revision adds
no runtime result or performance claim.

## Technology choices and future work — final documentation revision

Python preserves the existing ingestion and recovery engine. MongoDB Atlas
retains provider captures and extraction evidence; SQLite stores local job and
research/account state. Streamlit and the CLI remain the historical interface.
The inspected local extension uses React/TypeScript and FastAPI to support a
browser interface with private accounts and explicit resource access. WSL/Ubuntu
provides the local Python runtime. See the [current technical baseline](../stage_3/CURRENT_LOCAL_BASELINE.md).

Constraints include one active extraction per installation, configured provider
access and date limits, local runtime/dependency setup, and one developer's time.
Future work should prioritize the missing charter evidence, documented lint
debt, native Windows/accessibility checks, and reproducible handover. Additional
providers or distributed processing require separate scope decisions. External
AI and paid subscriptions are not delivered service commitments.

These priorities are proposals. They do not authorize implementation, service
operations, or spending in this documentation assignment.
