import copy
import json
import math
import statistics
from dataclasses import asdict, replace
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest
from bson import Decimal128, Int64

from centauro_atlas_bridge.research.analysis import (
    AnalysisError,
    AnalysisSpec,
    DatasetInputRef,
    InputSeries,
    Observation,
    canonical_json,
    compute,
    metrics_csv,
    result_csv,
    result_from_dict,
    result_json,
)
from centauro_atlas_bridge.research.lab_demo import demo_analysis


def series(prices=(100, 110, 99), days=None, index=0):
    ref = DatasetInputRef(
        "a" * 64,
        f"{index + 1:064x}",
        f"{index + 10:064x}",
        "massive",
        f"TEST{index}",
        True,
        "1day",
        "2025-01-01",
        "2025-01-31",
    )
    days = list(range(6, 6 + len(prices))) if days is None else days
    return InputSeries(
        ref,
        tuple(
            Observation(datetime(2025, 1, d, tzinfo=ZoneInfo("America/New_York")), p)
            for d, p in zip(days, prices, strict=True)
        ),
    )


def spec_for(inputs, **kwargs):
    return AnalysisSpec(
        "f" * 32,
        1,
        tuple(s.reference for s in inputs),
        kwargs.pop("date_from", "2025-01-01"),
        kwargs.pop("date_to", "2025-01-31"),
        **kwargs,
    )


@pytest.mark.parametrize(
    "prices,total,drawdown,vol",
    [
        ((100, 110, 99), -0.01, -0.1, statistics.stdev([0.1, -0.1]) * math.sqrt(252)),
        ((100, 100, 100), 0, 0, 0),
        ((100, 110, 121), 0.21, 0, 0),
        ((100, 90, 81), -0.19, -0.19, 0),
    ],
)
def test_known_math_and_no_mutation(prices, total, drawdown, vol):
    inputs = (series(prices),)
    before = copy.deepcopy(inputs)
    spec = spec_for(inputs)
    result = compute(spec, inputs)
    value = result.series[0]
    assert value.cumulative_return.value == pytest.approx(total, abs=1e-12)
    assert value.max_drawdown.value == pytest.approx(drawdown, abs=1e-12)
    assert value.annualized_volatility.value == pytest.approx(vol, abs=1e-12)
    assert value.annualized_volatility.n == 2
    assert inputs == before
    assert compute(spec, inputs) == result
    assert result_from_dict(json.loads(canonical_json(asdict(result)))) == result


@pytest.mark.parametrize("count", [0, 1, 2])
def test_insufficient_observations_not_fabricated_zeros(count):
    inputs = (series((100, 110)[:count]),)
    result = compute(spec_for(inputs), inputs).series[0]
    assert result.annualized_volatility.value is None
    assert result.annualized_volatility.reason == "insufficient_observations"
    assert (result.cumulative_return.value is None) == (count < 2)
    assert (result.max_drawdown.value is None) == (count < 2)
    if count == 1:
        assert result.points[0].normalized == 100
        assert result.points[0].observed_return is None


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        -float("inf"),
        0,
        -2,
        True,
        "100",
        Decimal128("100"),
        10**1000,
    ],
)
def test_bad_closes_block(value):
    inputs = (series((100, value, 99)),)
    with pytest.raises(AnalysisError):
        compute(spec_for(inputs), inputs)


def test_bson_int64_and_aware_timestamps():
    inputs = (series((Int64(100), Int64(110), Int64(99))),)
    assert compute(spec_for(inputs), inputs).series[
        0
    ].cumulative_return.value == pytest.approx(-0.01)
    bad = replace(inputs[0], observations=(Observation(datetime(2025, 1, 6), 100),))  # noqa: DTZ001 -- invalid fixture
    with pytest.raises(AnalysisError, match="zona"):
        compute(spec_for((bad,)), (bad,))


@pytest.mark.parametrize("days", [[6, 6, 7], [6, 8, 7]])
def test_duplicate_and_disordered_sessions_block(days):
    inputs = (series(days=days),)
    with pytest.raises(AnalysisError, match="desordenadas|duplicadas"):
        compute(spec_for(inputs), inputs)


@pytest.mark.parametrize("count", [2, 3, 4])
def test_intersection_coverage_and_returns_use_same_points(count):
    inputs = tuple(
        series((100, 110, 99), days=[6 + i, 10, 11], index=i) for i in range(count)
    )
    result = compute(spec_for(inputs), inputs)
    assert result.common_dates == ("2025-01-10", "2025-01-11")
    assert "partial_coverage" in result.warnings
    for item in result.series:
        assert item.range_observations == 3 and item.aligned_observations == 2
        assert item.coverage_percent == pytest.approx(200 / 3)
        assert [p.normalized for p in item.points] == pytest.approx([100, 90])
        assert item.cumulative_return.value == pytest.approx(-0.1)
        assert item.annualized_volatility.value is None


def test_no_overlap_empty_range_gaps_and_dst_session_convention():
    inputs = (series(days=[6, 7, 8]), series(days=[9, 10, 11], index=1))
    result = compute(spec_for(inputs), inputs)
    assert not result.common_dates and "no_common_sessions" in result.warnings
    assert all(s.cumulative_return.value is None for s in result.series)
    empty = compute(
        spec_for(inputs, date_from="2025-02-01", date_to="2025-02-02"), inputs
    )
    assert all(s.coverage_percent is None for s in empty.series)
    ref = replace(inputs[0].reference, start_date="2025-03-01", end_date="2025-03-31")
    dst = InputSeries(
        ref,
        (
            Observation(datetime(2025, 3, 7, 5, tzinfo=UTC), 100),
            Observation(datetime(2025, 3, 10, 4, tzinfo=UTC), 110),
        ),
    )
    dst_spec = replace(spec_for((dst,)), date_from="2025-03-07", date_to="2025-03-10")
    result = compute(dst_spec, (dst,))
    assert result.common_dates == ("2025-03-07", "2025-03-10")
    assert "observed_gaps" in result.warnings
    # Early UTC on Jan 7 is still Jan 6 in New York.
    early = replace(
        inputs[0], observations=(Observation(datetime(2025, 1, 7, 1, tzinfo=UTC), 100),)
    )
    assert compute(spec_for((early,)), (early,)).common_dates == ("2025-01-06",)


@pytest.mark.parametrize(
    "changes", [{"destination_fingerprint": "b" * 64}, {"adjusted": False}]
)
def test_incompatible_comparison(changes):
    first = series()
    second = series(index=1)
    second = replace(second, reference=replace(second.reference, **changes))
    with pytest.raises(AnalysisError, match="incompatible"):
        spec_for((first, second))


@pytest.mark.parametrize(
    "changes",
    [{"interval": "1hour"}, {"provider": "other"}, {"snapshot_id": "unknown"}],
)
def test_invalid_input_reference(changes):
    with pytest.raises(ValueError):
        replace(series().reference, **changes)


def test_spec_bounds_identity_and_fingerprint():
    one = series()
    with pytest.raises(AnalysisError):
        spec_for((one, one))
    with pytest.raises(AnalysisError):
        spec_for(tuple(series(index=i) for i in range(5)))
    spec = spec_for((one,))
    for changes in [
        {"annualization_sessions": True},
        {"date_from": "2025-02-01"},
        {"metric_version": "secret"},
        {"session_timezone": "UTC"},
    ]:
        with pytest.raises(ValueError):
            replace(spec, **changes)
    assert replace(spec, date_to="2025-01-30").fingerprint != spec.fingerprint
    changed_ref = replace(one.reference, snapshot_id="b" * 64)
    assert replace(spec, inputs=(changed_ref,)).fingerprint != spec.fingerprint


def test_strict_serialization_demo_and_exports():
    result = demo_analysis()
    assert result.spec.source_kind == "synthetic_demo" and result.spec.case_id is None
    assert result.series[0].cumulative_return.value == pytest.approx(-0.01)
    assert result.series[1].annualized_volatility.value == 0
    assert demo_analysis() == result
    exported = result_json(result)
    assert result_json(result) == exported and b"synthetic_demo" in exported
    assert b"annualized_volatility" in metrics_csv(result)
    for prohibited in [b'"close"', b'"open"', b'"volume"', b"mongodb://", b'"notes"']:
        assert prohibited not in exported and prohibited not in result_csv(result)
    malicious = asdict(result)
    malicious["notes"] = "private secret"
    with pytest.raises(AnalysisError, match="inválido"):
        result_from_dict(malicious)
    invalid = asdict(result)
    invalid["series"][0]["cumulative_return"]["value"] = float("nan")
    with pytest.raises(AnalysisError):
        result_from_dict(invalid)


def test_numeric_overflow_and_output_limits(monkeypatch):
    inputs = (series((1e-308, 1e308, 1e-308)),)
    with pytest.raises(AnalysisError):
        compute(spec_for(inputs), inputs)
    inputs = (series(),)
    monkeypatch.setattr("centauro_atlas_bridge.research.analysis.MAX_RESULT_BYTES", 100)
    with pytest.raises(AnalysisError, match="grande"):
        compute(spec_for(inputs), inputs)
    monkeypatch.setattr("centauro_atlas_bridge.research.analysis.MAX_POINTS", 2)
    with pytest.raises(AnalysisError, match="observaciones"):
        compute(spec_for(inputs), inputs)
