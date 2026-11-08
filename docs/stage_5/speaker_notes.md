# Speaker Notes

HBT-CENTAUR-ALL-STAGES-001 · Same order as the editable 12-slide deck.
Source citations and evidence boundaries accompany each slide.

## Slide 1 — Introduction

Introduce a solo software engineering project: reliable, traceable market-data research.

Centauro Bridge is my individual Holberton project. It connects data collection, verification, exploration and research in a local application. I am responsible for project management, source control, backend, frontend, integration, QA and documentation. Codex and ChatGPT assisted the work as tools; they are not teammates or independent reviewers. The material is prepared for academic review. Delivering this talk and receiving an evaluation are separate events that must be recorded after they happen.

Evidence: [0_team_formation](../stage_1/0_team_formation.md) · [FINAL_REPORT](../stage_5/FINAL_REPORT.md).

## Slide 2 — Problem

Fragmented data requests, uncertain integrity and difficult reuse.

My motivation was to solve a real difficulty: obtaining, verifying and organizing financial data reliably. I wanted to turn dispersed information into clear, traceable and reproducible research while applying what I learned in software engineering. A downloaded response alone does not explain which request produced it, whether collection finished, or whether the records still match the stored evidence. Centauro addresses those connections. The intended users are students and data researchers; no new interviews, measured demand or time-saving study is claimed.

Evidence: [1_research_brainstorming](../stage_1/1_research_brainstorming.md).

## Slide 3 — Why Centauro Bridge was selected

A bounded integrated workflow, compared retrospectively with simpler approaches.

The Stage 1 comparison considers manual scripts, basic extraction and storage, and an integrated application. This is a retrospective engineering evaluation, not a claim that an original brainstorming meeting or numeric vote occurred. The integrated approach connects acquisition to verification and later research reuse, using the existing Python foundation. The seven criteria cover feasibility, the real problem, MVP scope, risks, resources, scalability and academic value. The earlier inventory concept is historical only. Its original files and Git history are backed up; the old remote was deleted under a separate owner instruction.

Evidence: [2_idea_evaluation](../stage_1/2_idea_evaluation.md) · [holberton-stage-1-retirement](../history/holberton-stage-1-retirement.md).

## Slide 4 — Development stages

Dated core/design/research milestones followed by local beta extensions.

Git records the core and canonical reader on 22 October, then the Charter and technical design on 23 October. The 26 October commit includes persistent research cases and the descriptive laboratory. Later local reports describe the private web beta, extraction workflow, settings and sessions through 3 November. Those local increments are not all published in GitHub main. On 8 November HBT-FINAL-001 reconciled the academic material and recorded isolated tests. These dates identify artifacts, not the duration of historical sprints. The current consolidation preserves code and all Stage 2 and Stage 3 files.

Evidence: [development_execution](../stage_4/development_execution.md) · [0-sprint_plan](../stage_4/0-sprint_plan.md).

## Slide 5 — Architecture

React/FastAPI extends the preserved Python core; Atlas and SQLite serve different roles.

The current local React interface calls FastAPI services that check sessions and resource ownership. Managed extraction delegates to the existing coordinator and worker. The canonical reader verifies retained extraction evidence before normal viewing. Atlas holds provider captures and extraction evidence; SQLite holds local job, account and research state. The published baseline also includes Streamlit and the CLI. This is a source-based architecture diagram, not a display of current external-service health. A local account system does not establish distributed workers, public hosting or unlimited parallel extraction.

Evidence: [CURRENT_LOCAL_BASELINE](../stage_3/CURRENT_LOCAL_BASELINE.md) · [local-api-and-data-reference](../stage_3/local-api-and-data-reference.md).

## Slide 6 — Technology stack

Python, React/TypeScript, FastAPI, Atlas/SQLite and prepared WSL runtime.

Python provides the ingestion, recovery, verification and descriptive analysis layers. React and TypeScript provide the newer browser interface, with FastAPI at its local service boundary. MongoDB Atlas and SQLite have different data responsibilities rather than being interchangeable storage choices. The Windows launcher selects a prepared Ubuntu/WSL runtime by the dependency-lock hash. That matters for reproducibility: an older fallback interpreter lacked a dependency during the earlier audit. Passing with the correct runtime does not remove the need for a documented setup and handover.

Evidence: [CURRENT_LOCAL_BASELINE](../stage_3/CURRENT_LOCAL_BASELINE.md) · [final_integration_qa](../stage_4/final_integration_qa.md).

## Slide 7 — Main features

Request, extract, store, verify, explore and research, with private local services.

The workflow moves from a request to extraction, storage, verification, exploration and research. A request receipt, completed job and verified dataset are distinct states. The original MVP supports recovery, reuse and consistent table/chart filtering. Later features add private accounts, My data, My research, saved laboratory results, Activity, settings and educational help. The implementation map links every requested module to source and tests. Descriptive analysis reports unavailable metrics when observations are insufficient; it does not predict returns or execute trades. Resource grants are checked separately from signing in.

Evidence: [development_execution](../stage_4/development_execution.md) · [CURRENT_LOCAL_BASELINE](../stage_3/CURRENT_LOCAL_BASELINE.md).

## Slide 8 — Tests and results

Historical 717 Python passes / 6 skips, 162 frontend passes; Ruff remains failed.

The retained HBT-FINAL-001 logs from 8 November report 717 Python tests passed and six external Atlas tests skipped. The frontend has 162 passes; TypeScript and production build passed. Ruff failed with one existing I001 import-order finding. These are earlier recorded executions, not new application tests in this consolidation. A newer CB-BETA-CLOSE-001 closure report appeared concurrently, but owner approval is not established here; its results are not adopted as approved academic closure. Automated tests support behavior but do not satisfy the Charter's second distinct real ticker or two independent timed volunteer sessions. The combined reliability and handover objective remains partial.

Evidence: [final_integration_qa](../stage_4/final_integration_qa.md) · [OBJECTIVE_STATUS](../stage_2/OBJECTIVE_STATUS.md).

## Slide 9 — MVP demonstration

Exact full-application demo will be agreed and rehearsed later; no new extraction.

The exact full-application demonstration will be agreed and rehearsed in a separate step. This slide describes the intended learning sequence only: inspect a dataset and its provenance, reopen research and descriptive results, and distinguish activity from verification. No new financial dataset or extraction is prepared by this assignment. Existing synthetic fixtures may be considered later and must be labeled as synthetic. If the application or login fails during delivery, use the architecture and workflow slides with dated evidence, explain what was omitted, and avoid changing accounts, permissions or private research live.

Evidence: [demo_checklist](../stage_5/demo_checklist.md) · [3-presentation_delivery](../stage_5/3-presentation_delivery.md).

## Slide 10 — Challenges and lessons

Preserve contracts, record evidence and separate automation from human acceptance.

The artifacts show several engineering lessons. Verification needs to remain valid across failures and interface changes. Stable core contracts let later interfaces reuse behavior. Resource ownership must be explicit for private research. Runtime and test-input provenance matter: the earlier audit corrected an interpreter mismatch and an omitted fixture without changing the product. Scope growth also needs clear records, because the current beta exceeds the original single-user plan. AI-assisted work still requires source inspection and checks. Personal reflections about difficulty, time management and priorities remain for me to confirm; no group retrospective or independent sign-off is invented.

Evidence: [sprint_reviews_retrospectives](../stage_4/sprint_reviews_retrospectives.md) · [solo_retrospective](../stage_5/solo_retrospective.md).

## Slide 11 — Next steps

Close exact Charter gaps, review technical debt/publication and perform real delivery.

The next steps are bounded acceptance work, not an invented release promise. First, plan the missing second real-symbol evidence and two independent volunteer sessions with the required authorization and records. Address the existing lint finding in a separate code task and complete native Windows/PWA and accessibility acceptance. Review the local/public source gap before authorizing a coherent publication. Finally, agree and rehearse the full demo, deliver the presentation and record date, audience, evaluation, feedback and limitations. No deadline, budget, reviewer identity or successful result is invented for these future actions.

Evidence: [OBJECTIVE_STATUS](../stage_2/OBJECTIVE_STATUS.md) · [3-presentation_delivery](../stage_5/3-presentation_delivery.md) · [holberton-consolidation-review](../holberton-consolidation-review.md).

## Slide 12 — Conclusion

Implemented local workflow, unified academic evidence, explicit remaining gates.

Centauro Bridge demonstrates an implemented local workflow from data requests to traceable research. The documentation now organizes all five Stages, preserves the historical Charter and design, and explains later extensions with evidence. Thirteen tasks have substantive review documents; presentation delivery remains pending until the event is performed and recorded. Technical and human acceptance gaps remain visible rather than being hidden behind passing automated tests. The materials are ready for owner audit. Academic approval, product release and publication are separate decisions, and no commit, push or deletion occurs in this consolidation.

Evidence: [holberton-stage-status](../holberton-stage-status.md) · [FINAL_REPORT](../stage_5/FINAL_REPORT.md).
