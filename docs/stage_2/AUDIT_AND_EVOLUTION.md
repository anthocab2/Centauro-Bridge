# Stage 2 — Documentation Audit and Evolution Addendum

**Revision:** HBT-DOC-ALIGN-001 · **Date:** 8 November 2026

**Scope:** Documentary coverage and version clarification

**Status:** Prepared for owner and academic review

## Original plan preserved

[PROJECT_CHARTER.md](PROJECT_CHARTER.md), version 1.0 prepared on 23 October 2026,
and [0-project_objectives.md](0-project_objectives.md) remain unchanged.
Their proposed four-week plan describes the original single-user MVP; it is
not a retrospective completion report. This addendum records later source
evidence without changing its objectives, start date, or acceptance criteria.

## Requirement coverage

| Required section | Existing evidence | Documentary result |
| --- | --- | --- |
| Purpose and two or three SMART objectives | Charter §1; Task 0: two small extractions by Week 2, two usability sessions by Week 3, four reliability scenarios and handover by Week 4. | Covered by three specific, measurable, time-bound proposed targets; access, volunteers, and the agreed start date remain prerequisites. |
| Stakeholders and real roles | Charter §2: Anthony owns coordination/development; mentor, volunteers, and additional contributors are unconfirmed; providers are dependencies. | Covered without assigning participation to unconfirmed people. Anthony is the individual developer for the current portfolio. |
| In-scope and out-of-scope features | Charter §3: one local user, daily data, one provider, Atlas, verification/recovery, table/chart; excludes accounts, public hosting, trading, and other expansions. | Covered for the original MVP. Later local accounts are an extension, not an original requirement. |
| Risks and mitigation | Charter §4: access, provider limits, data integrity, privacy, scope, and availability; responses and responsible roles included. | Covered; risk ratings are planning estimates. |
| Timeline or phases | Charter §5: prerequisites, workflow, usability, and reliability/delivery across four relative weeks. | Covered; calendar dates and reviewer adoption are still unconfirmed. |

“Covered” means the required content is present. It does not mean a mentor
approved it or that the objectives have been achieved. No new extraction,
volunteer test, or reliability scenario was run for this audit.

## Verified source boundaries

On this audit date, local HEAD and remote `main` both referenced
`58dfb964c62e759d92f6d78fb9deeb93b6fb8ca3`. The working tree also contained
pre-existing uncommitted development.

| Layer | Inspected evidence | Interpretation |
| --- | --- | --- |
| Original MVP | [Charter §3](PROJECT_CHARTER.md#3-scope) and [Stage 3 baseline](../stage_3/TECHNICAL_DOCUMENTATION.md#1-purpose-scope-and-baseline), which names commit `4909630a`. | Local Streamlit/CLI, one operator, one active extraction; no custom HTTP API or account system in that baseline. |
| Later committed research | [Research cases](../expedientes.md), [laboratory](../laboratorio.md), and [research source — local reference](../holberton-local-references.md#l037), present in `58dfb964`. | Persistent cases and descriptive analyses extend the original collection/exploration scope. |
| Later local frontend/API | [Frontend package — local reference](../holberton-local-references.md#l020), [read API — local reference](../holberton-local-references.md#l043), and [private beta API — local reference](../holberton-local-references.md#l044). | React/TypeScript and FastAPI exist locally as uncommitted development; they are not part of the inspected remote commit. |
| Later local access and research | [Accounts — local reference](../holberton-local-references.md#l040), [private cases — local reference](../holberton-local-references.md#l051), [private datasets — local reference](../holberton-local-references.md#l052), [private activity — local reference](../holberton-local-references.md#l050), and [private laboratory — local reference](../holberton-local-references.md#l053). | Private accounts, sessions, workspace/resource controls, and private research are source-confirmed extensions. This audit does not retest their behavior. |
| Local launch and synthetic demo | [Beta launcher — local reference](../holberton-local-references.md#l045), [demo launcher — local reference](../holberton-local-references.md#l034), and its [fixture configuration — local reference](../holberton-local-references.md#l036). | Beta defaults to 8530; the separate synthetic demo derives port 8538 from its fixture. Neither endpoint's current availability was tested. |

Links to uncommitted files resolve in the inspected checkout. They do not imply
those targets already exist on GitHub or authorize their publication.
Publishing this documentation alone would require a separate link review for
these local-source references.

## Current ownership and scope interpretation

Anthony is the responsible individual developer. The charter's possible
contributors and reviewers remain proposals; Chris and Miguel are not assigned
Centauro Bridge roles. Their names in the historical inventory project do not
establish participation here.

The later private beta changes the user/account model and adds API and
authorization responsibilities. It does not establish distributed extraction
support or turn the product into a public hosted service. The charter's
single-active-extraction boundary must not be inferred to have changed merely
because local accounts exist.

Persistent research and a descriptive laboratory extend the original scope.
They do not imply trading, brokerage, automated investment, or predictions.
The original objectives retain their original acceptance meaning; no achieved
result or revised schedule is declared by this addendum.

## Follow-up boundaries

- [Stage 1](../stage_1/README.md) is now the retrospective Centauro Bridge
  submission inside the main repository; the separate historical repository
  remains untouched.
- Stage 3 needs a later architecture, API, account/privacy, data-model, and
  research-workflow review. Its existing files are preserved in this task.
- Stages 4 and 5 contain only empty directory markers until official
  requirements are provided.
- Academic acceptance of the project change and any future rebaselining of the
  charter remain review decisions, not approvals claimed by this audit.

## HBT-FINAL-001 continuation

The later assignment supplied Stage 4–5 requirements and authorized Stage 3
reconciliation. The placeholder-only and deferred-Stage-3 decisions above record
the earlier task scope. They are superseded by the [current technical baseline](../stage_3/CURRENT_LOCAL_BASELINE.md)
and [stage status matrix](../holberton-stage-status.md). For actual charter
achievement, use [OBJECTIVE_STATUS.md](OBJECTIVE_STATUS.md).
