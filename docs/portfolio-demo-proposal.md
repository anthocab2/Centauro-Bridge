# Public source and synthetic demo

Local validation: November 26–27, 2026. Public source base:
`b549c2342b9d503271761d43939bc4476117e4b7`. No production application code,
private data, original repositories, or provider settings were changed.

## Existing synthetic example

The public package targets **Python 3.11** (`>=3.11,<3.12`). Its `dashboard.py`
entrypoint loads the original Streamlit UI from the installed package.
The sidebar action **Explorar datos de prueba** creates an existing fictional
`DEMO` dataset. **Laboratorio → Ver demo de dos series sintéticas** opens an
independent illustrative calculation. Neither action requires a provider profile.

These routes were checked in a new Windows virtual environment with Python
3.11.9 from the official Python NuGet distribution. Its Python Software Foundation
signature was verified before execution. Existing runtime and test dependencies
were installed from PyPI without importing credentials or private state.

For an ordinary public checkout, after creating a clean Python 3.11 environment:

```bash
python -m pip install .
python -m streamlit run dashboard.py --server.address 127.0.0.1 -- --state-dir .portfolio-demo-state
```

Use a **new, empty** `.portfolio-demo-state`, keep it out of commits and
distribution archives, and do not activate a provider profile or start an
extraction. The validation used a non-editable package installation with `uv pip
install` and the same declared dependencies; the `pip` commands above are the
corresponding standard setup, not a separately executed installation run.

The separate portfolio review ZIP contains `demo/launch_demo.py`, `app.py`,
`guard/sitecustomize.py`, `verify_demo.py`, exact tested Windows dependency
versions, and its own README. Its launcher uses fresh temporary state, disables
dotenv loading and Streamlit usage statistics, and blocks external Python socket
connections while permitting loopback required by Windows/Streamlit. This is a
test/demo harness, not a new interface or provider simulator. Those harness
files are review artifacts; they have not been added to public main.

### What was verified

- The original Home opens with no configured profile and no saved extraction.
- The existing data example displays a visible synthetic-data warning.
- JSON and CSV exports contain the fictional `DEMO` records.
- The two-series Laboratory example is labeled synthetic and has no action to
  save the demo as a real analysis.
- The automated demo check retains no extraction jobs or active provider profile.
- External connection and DNS attempts are rejected by the task-local guard.

The fixture series demonstrate UI behavior and descriptive calculations, not
live market observations, provider connectivity, profitability, or performance.
There is no hosted deployment. Actual data linkage, canonical provider reads,
and real-case analysis require their own profile and permissions.

The existing [quick start](quickstart.md) and [Demo Day notes](demo-day.md)
retain the owner's historical local workflow. Their saved datasets and private
state are not clean-install fixtures and were not imported for this check.

## Proposed offline walkthrough

**Recording plan only.** The review includes authentic still screenshots, not
a published video or a deployed beta. Suggested title:
**Synthetic demo / local proof of concept**.

1. **0–15 s:** Home — explain traceability and show the empty local state.
2. **15–45 s:** open the existing synthetic data example; keep its warning
   visible while showing the chart, records, provenance, and exports.
3. **45–65 s:** explain that cases preserve research questions and references.
   An empty fictional case may illustrate the form; do not claim the sidebar
   sample has been linked and provider-verified.
4. **65–100 s:** open the built-in two-series Laboratory example; show the
   synthetic warning, normalization, descriptive metrics, and methodology.
5. **100–120 s:** distinguish public Streamlit source, private data requirements,
   and the newer local React/FastAPI beta.

No fresh market extraction, private collection, account identifier, credential,
real research note, or licensed dataset is needed. No new fixture route was
implemented. Any later provider access or deployment needs separate scope and
budget approval; proposed external API/cloud spend for this local demo is $0.

## Separate CI proposal

The review ZIP includes an **inactive proposal** for a manual Windows/Python 3.11
GitHub Actions workflow: install the tested dependency snapshot, run bounded
offline tests and the demo check, and lint the three verified source files.
It uses read-only repository permissions, no secrets, no provider calls, and a
10-minute timeout. Dependency installation requires network; runtime checks
restrict connections to loopback. Full-repository lint and the full test suite
are not claimed clean. No workflow was enabled and no CI badge or Release added.

Publishing the launcher/guard and activating CI require owner approval of their
exact paths and workflow. No code beta, original private source, or production
configuration belongs in that change.
