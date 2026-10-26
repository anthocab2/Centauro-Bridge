"""Explicit synthetic examples; no case, canonical certification or persistence."""

from datetime import datetime
from zoneinfo import ZoneInfo

from .analysis import (
    AnalysisSpec,
    DatasetInputRef,
    InputSeries,
    Observation,
    compute,
    digest,
)


def demo_analysis():
    series = []
    for ticker, prices in (("DEMO-A", (100, 110, 99)), ("DEMO-B", (100, 100, 100))):
        ref = DatasetInputRef(
            digest("DEMO destination"),
            digest(["DEMO", ticker]),
            digest(["synthetic fixture", ticker, prices]),
            "massive",
            ticker,
            True,
            "1day",
            "2025-01-06",
            "2025-01-08",
        )
        observations = tuple(
            Observation(
                datetime(2025, 1, 6 + i, tzinfo=ZoneInfo("America/New_York")), close
            )
            for i, close in enumerate(prices)
        )
        series.append(InputSeries(ref, observations))
    spec = AnalysisSpec(
        None,
        None,
        tuple(s.reference for s in series),
        "2025-01-06",
        "2025-01-08",
        "synthetic_demo",
    )
    return compute(spec, tuple(series))
