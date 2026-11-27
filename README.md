# Centauro Bridge

A Python application for traceable market-data workflows and reproducible research.

**[Try the interactive web demo (English)](https://centauro-bridge-demo-completa.lightsong38.chatgpt.site)** — an illustrative walkthrough using synthetic data, simulated connections and simulated extractions. It is separate from the public Python/Streamlit application and its real backend.

## Problem

Collected data is difficult to reuse when its origin, integrity, and research
history are unclear. An analysis needs identifiable sources and a recorded method.

## Solution

Centauro Bridge combines ingestion, provenance verification, saved research
cases, and descriptive analysis. Selected ingestion components come from the
private **Centauro Atlas Bridge** engine, with [documented source history](docs/project-story.md).

## Architecture

```text
Massive API → ingestion and verification → MongoDB Atlas
                                      ↓
                       research cases → Laboratory
                       local SQLite state and history
```

**Python 3.11 · Streamlit · pandas · Plotly · MongoDB · SQLite**

See the [architecture](docs/architecture.md) and [Laboratory methodology](docs/laboratorio.md).
The public application uses Streamlit; the newer React/FastAPI beta remains local.

## Local synthetic demo (public source)

The original Laboratory explicitly labels the example as synthetic. Its figures
are fictional calculation outputs, not investment results or provider connectivity.

![Centauro Bridge Laboratory with its synthetic-data warning visible](docs/images/public-streamlit-laboratory-20261126.jpg)

1. Start the public application with Python 3.11 and a new isolated state directory.
2. Choose **Explorar datos de prueba** for the existing fictional data example.
3. Open **Laboratorio → Ver demo de dos series sintéticas** for the independent
   two-series analysis example. No provider credentials are needed for these routes.

[Setup, verified scope, and demo walkthrough](docs/portfolio-demo-proposal.md#existing-synthetic-example).
Real data requires an authorized provider profile. The interactive web demo linked above is separate from the local Python application and does not demonstrate live provider access.

## Tests

Local validation on November 26–27, 2026, using a clean Windows/Python 3.11.9
environment: **126 selected tests passed**, **2 demo/network checks passed**,
and lint passed for three scoped source files. Runtime checks blocked external
connections and used synthetic fixtures. These results apply to the public Python application, not the separate web demo. They do not certify the full
test suite, global lint, or live Atlas/Massive access.

See the [validation scope](docs/portfolio-demo-proposal.md#what-was-verified).

## Documentation and history

[User guide](docs/user-guide.md) · [Research cases](docs/expedientes.md) ·
[Historical validation and delivery records](docs/history/portfolio-records-before-final-20261127.md) ·
[Academic deliverables](docs/holberton-stage-status.md)

Historical reports retain their original dates and limitations. This is a research
project; trading, profitability, and commercial deployment are not claimed.
