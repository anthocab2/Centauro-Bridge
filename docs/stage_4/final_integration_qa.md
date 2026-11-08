# Final Integration and QA

**HBT-FINAL-001 · 8 November 2026 · Anthony owns QA; AI-assisted checks**

## Recorded HBT-FINAL-001 offline checks

Checks ran against an isolated copy of the existing source/tests/frontend.
The production checkout, private SQLite state, datasets, credentials, running
services and Atlas were not used as test destinations. The Python process and
children used a task-only network audit hook denying non-loopback connections
and DNS, sanitized service-key environment variables, and
`CENTAURO_REAL_ATLAS=0`. Existing integration tests retain their normal gate.
No product test, skip condition, timeout or assertion was weakened.

| Check | Current outcome | Evidence |
| --- | --- | --- |
| Full Python suite, selected lock-matched WSL runtime | **717 passed, 6 skipped, 0 failed** | [Final log](evidence/python-final.log) |
| Frontend test compilation and Node tests | **162 passed, 0 failed, 0 skipped** | [Test log](evidence/frontend-test.log) |
| TypeScript `--noEmit` | **Pass**, exit 0 | [Exact execution record](evidence/qa-execution.json) |
| Vite production build | **Pass**, exit 0, in isolated frontend directory | [Build log](evidence/frontend-build.log) |
| `ruff check .` | **Fail**, exit 1: I001 at `tests/webapi/test_file_identity.py:1` | [Lint log](evidence/ruff.log) |

The six skipped tests require explicit real Atlas access. They are not passes.
The three Python warnings are one Starlette/httpx deprecation and two JUnit
`record_property` compatibility warnings. Passing tests do not imply a security
certification, complete usability, or achieved charter objectives.

## Commands and execution details

The [execution JSON](evidence/qa-execution.json) records actual absolute
executables, arguments, working directories, exit codes, durations and attempts.
The commands below show the same operations using the named runtime and isolated
copy for readability. `PYTHON` is the existing prepared runtime selected by the
SHA-256 of `uv.lock`; `NODE` is the bundled Node executable. No package installation
or download was performed.

```text
PYTHON -m pytest -q -ra --durations=5 --junitxml=.../pytest-final.xml
RUFF check .
NODE node_modules/typescript/bin/tsc --noEmit
NODE node_modules/typescript/bin/tsc -p tsconfig.test.json
NODE --test <each existing tests/*.test.mjs file>
NODE node_modules/vite/bin/vite.js build
```

The configured `pnpm test` runs the same test compilation and Node test runner;
the configured `pnpm build` combines TypeScript and Vite. This task invoked
their installed tools directly in the isolated copy. The
[source manifest](evidence/source-manifest.json) identifies the source baseline.
Delivered log copies normalize line endings to LF for Git; their results and
messages are unchanged. Original process logs remain in the private task work area.

Two setup problems are retained in the execution record: direct use of the old
`.venv` produced 18 collection errors because `exchange_calendars` was absent;
the first prepared-runtime copy ran 716 passes, 6 skips and one failure because
the audit copy omitted `docs/pwa-icon-provenance.json`. That existing fixture
was copied unchanged, then the full suite was rerun to the final result above.
These were environment/copy problems, not application fixes. The lint finding
is a remaining source-tree issue and was not changed under this authorization.

## Critical workflow evidence

| Area | Evidence scope |
| --- | --- |
| Lock, persistent jobs and interrupted recovery | [Coordination tests — local reference](../holberton-local-references.md#l055) exercise subprocess fixtures, busy responses, retained verification lock, restart and recovery. Included in the full suite. |
| Completed reuse and integrity failures | [Completion/recovery tests](../../tests/unit/test_massive_completion_recovery.py) and [canonical reader tests — local reference](../holberton-local-references.md#l056) cover re-verification, corrupted/missing evidence and read consistency. |
| Private access, persistence and revocation | [Web tests — local reference](../holberton-local-references.md#l057) use temporary state and test clients for accounts, A/B boundaries, grants, cases, analyses, extraction policies and sessions. |
| UI and data presentation | [Frontend tests — local reference](../holberton-local-references.md#l030) and Streamlit AppTest cover programmatic interactions and rendering contracts. They do not replace independent human usability or full native accessibility testing. |
| Historical real provider/Atlas integration | [25 October report — local reference](../holberton-local-references.md#l016) and [2 November local extraction report — local reference](../holberton-local-references.md#l004) identify real AAPL extraction/read/reuse/research and restart evidence. Not rerun now. |
| Synthetic demo | [Demo source — local reference](../holberton-local-references.md#l034) and existing demo tests use isolated fixtures. No synthetic symbol counts toward real extraction objectives. |

## Historical evidence and remaining gates

The 26 October result of **319 Python passes and 6 skips** belongs to the older
committed product, not this run. Later [release — local reference](../holberton-local-references.md#l007),
[extraction — local reference](../holberton-local-references.md#l004), [settings — local reference](../holberton-local-references.md#l008),
and [session — local reference](../holberton-local-references.md#l006) reports describe their dated versions.
Their totals are not additive and are not substituted for the current result.

The reviewed usability reports cover integrated-browser interactions and
selected viewports. Native Windows/PWA reopen/reboot, full zoom/motion/keyboard
coverage and two timed volunteer sessions remain incompletely verified. No new
live application walkthrough or current external-service health check was run.
The [demo checklist](../stage_5/demo_checklist.md) is prepared, not delivered.

**Disposition:** documentation and evidence are ready for owner review. The
lint issue and acceptance gaps prevent an unconditional “all checks passed” or
“all charter objectives achieved” declaration. Any application/test correction
or live-service action requires separate authorization.

## HBT-CENTAUR-ALL-STAGES-001 evidence disposition

This consolidation reads the logs and compares the source manifest; it does
**not** rerun pytest, frontend tests, TypeScript, Vite, Ruff, the beta application
or live integrations. “Current outcome” above refers to the HBT-FINAL-001
baseline. Product code is preserved, and the delivered audit records whether
the manifest matches the inspected local source. Of 256 manifest files, 255
match; `scripts/validate_restored_beta.py` already differed at this task's
baseline. A separate concurrent update to `scripts/validate_beta_closure.py`
was not authored here. Neither auxiliary script is certified by the old suite
result; application source, frontend and tests remain unchanged by this task.

A newer CB-BETA-CLOSE-001 closure report and evidence appeared concurrently.
Owner approval of that delivery is not established here. Its results are
therefore excluded from accepted academic closure claims in these Stages.
No private databases, account records, operational credentials or ETN plan are
incorporated into this consolidation's evidence package.

The Ruff finding predates this assignment and the earlier documentation work.
The offending file has SHA-256
`c09ac31047a386f81a63544b4f611569ac88f8df58db78d0eb5421611fd961c5`
in the earlier audit baseline, tested source and current checkout. It is local
untracked work, absent from published HEAD. This establishes pre-existence; it
does not establish the original author or creation date. See the review ZIP's
`validation.json` for the recorded comparisons. No lint fix was made here.
