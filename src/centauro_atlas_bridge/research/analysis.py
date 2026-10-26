"""Pure, deterministic price-only analysis. No IO, clocks, UI or database clients."""

import csv
import hashlib
import io
import json
import math
import statistics
from dataclasses import asdict, dataclass
from datetime import date, datetime
from itertools import pairwise
from zoneinfo import ZoneInfo

from centauro_atlas_bridge.application.models import Request

from .models import CaseError, hex_id, revision_number

MAX_POINTS = 10000
MAX_RESULT_BYTES = 2_000_000
METHOD = {
    "version": "descriptive-v1",
    "session_date": "America/New_York; fecha del timestamp del proveedor, sin calendario de festivos",
    "alignment": "intersection; sin interpolación ni relleno",
    "return": "close[t] / close[t-1] - 1; cierres observados sucesivos",
    "cumulative_return": "close[-1] / close[0] - 1; requiere 2 cierres",
    "normalized": "100 * close[t] / close[0]",
    "annualized_volatility": "stdev muestral de retornos (ddof=1) * sqrt(252); requiere 3 cierres",
    "max_drawdown": "min(normalized[t] / max(normalized[0:t+1]) - 1); signo no positivo; requiere 2 cierres",
    "scope": "Price-only; no retorno total, garantía de riesgo ni recomendación de inversión",
}
WARNING_CODES = {
    "insufficient_observations",
    "partial_coverage",
    "no_common_sessions",
    "observed_gaps",
    "price_only",
    "synthetic_demo",
}


class AnalysisError(CaseError):
    """Only locally authored messages; never rejected values or provider exceptions."""


def canonical_json(value):
    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical_json(value)).hexdigest()


def day(value):
    try:
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise AnalysisError("Fecha del análisis inválida; usa AAAA-MM-DD.") from None


def finite(value):
    # BSON Int64 is an int subclass; bool, strings and Decimal128 aren't closes.
    try:
        valid = (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )
    except (OverflowError, ValueError, TypeError):
        valid = False
    if not valid:
        raise AnalysisError(
            "El análisis contiene un número no finito o un tipo no admitido."
        )
    return value


@dataclass(frozen=True)
class DatasetInputRef:
    destination_fingerprint: str
    extraction_id: str
    snapshot_id: str
    provider: str
    ticker: str
    adjusted: bool
    interval: str
    start_date: str
    end_date: str

    def __post_init__(self):
        for value in (
            self.destination_fingerprint,
            self.extraction_id,
            self.snapshot_id,
        ):
            hex_id(value)
        Request(self.ticker, self.start_date, self.end_date, self.adjusted)
        if self.provider != "massive" or self.interval != "1day":
            raise AnalysisError(
                "Se requieren datos diarios del mismo proveedor Massive."
            )

    @property
    def identity(self):
        return self.destination_fingerprint, self.extraction_id


@dataclass(frozen=True)
class AnalysisSpec:
    case_id: str | None
    case_revision_at_start: int | None
    inputs: tuple[DatasetInputRef, ...]
    date_from: str
    date_to: str
    source_kind: str = "canonical"
    schema_version: int = 1
    alignment_policy: str = "intersection"
    metric_version: str = "descriptive-v1"
    annualization_sessions: int = 252
    session_timezone: str = "America/New_York"

    def __post_init__(self):
        if self.source_kind == "canonical":
            hex_id(self.case_id, 32)
            revision_number(self.case_revision_at_start)
        elif (
            self.source_kind != "synthetic_demo"
            or self.case_id is not None
            or self.case_revision_at_start is not None
        ):
            raise AnalysisError("Origen del análisis inválido.")
        if (
            type(self.schema_version) is not int
            or self.schema_version != 1
            or self.alignment_policy != "intersection"
            or self.metric_version != "descriptive-v1"
            or type(self.annualization_sessions) is not int
            or self.annualization_sessions != 252
            or self.session_timezone != "America/New_York"
        ):
            raise AnalysisError("Versión o metodología de análisis no admitida.")
        if (
            not isinstance(self.inputs, tuple)
            or not 1 <= len(self.inputs) <= 4
            or any(type(ref) is not DatasetInputRef for ref in self.inputs)
            or len({ref.identity for ref in self.inputs}) != len(self.inputs)
        ):
            raise AnalysisError("Selecciona entre uno y cuatro datasets distintos.")
        if day(self.date_from) > day(self.date_to):
            raise AnalysisError("El inicio no puede ser posterior al final.")
        if (
            len(
                {
                    (r.destination_fingerprint, r.provider, r.adjusted, r.interval)
                    for r in self.inputs
                }
            )
            != 1
        ):
            raise AnalysisError(
                "Comparación incompatible: exige el mismo destino, proveedor, ajuste y frecuencia."
            )

    @property
    def fingerprint(self):
        return digest(asdict(self))


@dataclass(frozen=True)
class Observation:
    timestamp: datetime
    close: int | float


@dataclass(frozen=True)
class InputSeries:
    reference: DatasetInputRef
    observations: tuple[Observation, ...]


@dataclass(frozen=True)
class Metric:
    value: float | None
    reason: str | None
    n: int

    def __post_init__(self):
        if type(self.n) is not int or not 0 <= self.n <= MAX_POINTS:
            raise AnalysisError("Tamaño de muestra inválido.")
        if self.value is None:
            if self.reason != "insufficient_observations":
                raise AnalysisError("Falta la razón de la métrica no calculable.")
        elif self.reason is not None:
            raise AnalysisError("Una métrica calculada no admite razón de ausencia.")
        else:
            finite(self.value)


@dataclass(frozen=True)
class Point:
    session_date: str
    normalized: float
    observed_return: float | None
    drawdown: float

    def __post_init__(self):
        day(self.session_date)
        if finite(self.normalized) <= 0 or finite(self.drawdown) > 0:
            raise AnalysisError("Curva derivada inválida.")
        if self.observed_return is not None:
            finite(self.observed_return)


@dataclass(frozen=True)
class SeriesResult:
    reference: DatasetInputRef
    available_observations: int
    range_observations: int
    aligned_observations: int
    coverage_percent: float | None
    observed_from: str | None
    observed_to: str | None
    cumulative_return: Metric
    annualized_volatility: Metric
    max_drawdown: Metric
    points: tuple[Point, ...]

    def __post_init__(self):
        counts = (
            self.aligned_observations,
            self.range_observations,
            self.available_observations,
        )
        if (
            any(type(n) is not int or not 0 <= n <= MAX_POINTS for n in counts)
            or tuple(sorted(counts)) != counts
        ):
            raise AnalysisError("Cobertura de análisis inválida.")
        if (
            not isinstance(self.points, tuple)
            or len(self.points) != self.aligned_observations
            or any(type(p) is not Point for p in self.points)
        ):
            raise AnalysisError("Curva y cobertura no coinciden.")
        if self.points:
            dates = [p.session_date for p in self.points]
            if dates != sorted(set(dates)) or (
                self.observed_from,
                self.observed_to,
            ) != (dates[0], dates[-1]):
                raise AnalysisError("Fechas de la curva incoherentes.")
            if (
                self.points[0].normalized != 100.0
                or self.points[0].observed_return is not None
            ):
                raise AnalysisError("Base de la curva inválida.")
        elif self.observed_from is not None or self.observed_to is not None:
            raise AnalysisError("Un resultado vacío no tiene fechas observadas.")
        expected = (
            100 * self.aligned_observations / self.range_observations
            if self.range_observations
            else None
        )
        if self.coverage_percent != expected:
            raise AnalysisError("Porcentaje de cobertura incoherente.")
        for metric, minimum, n in (
            (self.cumulative_return, 2, len(self.points)),
            (self.max_drawdown, 2, len(self.points)),
            (self.annualized_volatility, 3, max(0, len(self.points) - 1)),
        ):
            if (
                type(metric) is not Metric
                or metric.n != n
                or (metric.value is None) != (len(self.points) < minimum)
            ):
                raise AnalysisError("Métrica y tamaño de muestra incoherentes.")


@dataclass(frozen=True)
class AnalysisResult:
    spec: AnalysisSpec
    analysis_fingerprint: str
    series: tuple[SeriesResult, ...]
    common_dates: tuple[str, ...]
    warnings: tuple[str, ...]

    def __post_init__(self):
        if (
            type(self.spec) is not AnalysisSpec
            or self.analysis_fingerprint != self.spec.fingerprint
        ):
            raise AnalysisError("Huella de análisis incoherente.")
        if (
            not isinstance(self.series, tuple)
            or len(self.series) != len(self.spec.inputs)
            or any(type(s) is not SeriesResult for s in self.series)
            or tuple(s.reference for s in self.series) != self.spec.inputs
        ):
            raise AnalysisError("Las series no corresponden a la especificación.")
        if not isinstance(self.common_dates, tuple) or any(
            tuple(p.session_date for p in s.points) != self.common_dates
            for s in self.series
        ):
            raise AnalysisError("Las series no comparten la alineación declarada.")
        if any(
            not self.spec.date_from <= d <= self.spec.date_to for d in self.common_dates
        ):
            raise AnalysisError("La curva está fuera del rango solicitado.")
        if not isinstance(self.warnings, tuple) or any(
            w not in WARNING_CODES for w in self.warnings
        ):
            raise AnalysisError("Advertencia de análisis no admitida.")


def _observed(series):
    if (
        not isinstance(series.observations, tuple)
        or len(series.observations) > MAX_POINTS
    ):
        raise AnalysisError("Máximo 10000 observaciones por serie en esta versión.")
    values = {}
    previous = None
    for observation in series.observations:
        if type(observation) is not Observation:
            raise AnalysisError("Observación de análisis inválida.")
        instant = observation.timestamp
        if (
            not isinstance(instant, datetime)
            or instant.tzinfo is None
            or instant.utcoffset() is None
        ):
            raise AnalysisError("Cada timestamp necesita zona horaria explícita.")
        close = finite(observation.close)
        session = instant.astimezone(ZoneInfo("America/New_York")).date().isoformat()
        if close <= 0:
            raise AnalysisError("Los cierres deben ser positivos.")
        if previous is not None and instant <= previous or session in values:
            raise AnalysisError(
                "Hay fechas desordenadas o sesiones duplicadas; no se calcula."
            )
        if not series.reference.start_date <= session <= series.reference.end_date:
            raise AnalysisError("Observación fuera de las fechas de procedencia.")
        values[session] = close
        previous = instant
    return values


def compute(spec, inputs):
    if (
        type(spec) is not AnalysisSpec
        or not isinstance(inputs, tuple)
        or any(type(s) is not InputSeries for s in inputs)
        or tuple(s.reference for s in inputs) != spec.inputs
    ):
        raise AnalysisError("Los datos no corresponden a la especificación.")
    observed = [_observed(s) for s in inputs]
    selected = [
        {d: c for d, c in values.items() if spec.date_from <= d <= spec.date_to}
        for values in observed
    ]
    dates = tuple(sorted(set.intersection(*(set(values) for values in selected))))
    warnings = {"price_only"}
    if spec.source_kind == "synthetic_demo":
        warnings.add("synthetic_demo")
    if len(dates) < 3:
        warnings.add("insufficient_observations")
    if not dates:
        warnings.add("no_common_sessions")
    if any(len(values) != len(dates) for values in selected):
        warnings.add("partial_coverage")
    if any((day(b) - day(a)).days > 1 for a, b in pairwise(dates)):
        warnings.add("observed_gaps")
    results = []
    try:
        for ref, original, values in zip(spec.inputs, observed, selected, strict=True):
            closes = [values[d] for d in dates]
            normalized = [100 * (c / closes[0]) for c in closes]
            returns = [b / a - 1 for a, b in pairwise(closes)]
            for value in (*normalized, *returns):
                finite(value)
            peak = 100.0
            points = []
            for i, (d, level) in enumerate(zip(dates, normalized, strict=True)):
                peak = max(peak, level)
                points.append(
                    Point(d, level, returns[i - 1] if i else None, level / peak - 1)
                )
            count = len(closes)

            def metric(value, needed, n, count=count):
                return (
                    Metric(value, None, n)
                    if count >= needed
                    else Metric(None, "insufficient_observations", n)
                )

            results.append(
                SeriesResult(
                    ref,
                    len(original),
                    len(values),
                    count,
                    100 * count / len(values) if values else None,
                    dates[0] if dates else None,
                    dates[-1] if dates else None,
                    metric(
                        closes[-1] / closes[0] - 1 if count >= 2 else None, 2, count
                    ),
                    metric(
                        statistics.stdev(returns) * math.sqrt(252)
                        if count >= 3
                        else None,
                        3,
                        max(0, count - 1),
                    ),
                    metric(
                        min(p.drawdown for p in points) if count >= 2 else None,
                        2,
                        count,
                    ),
                    tuple(points),
                )
            )
    except (OverflowError, ZeroDivisionError, statistics.StatisticsError):
        raise AnalysisError("El cálculo excede el rango numérico admitido.") from None
    result = AnalysisResult(
        spec, spec.fingerprint, tuple(results), dates, tuple(sorted(warnings))
    )
    if len(canonical_json(asdict(result))) > MAX_RESULT_BYTES:
        raise AnalysisError("Resultado demasiado grande; reduce el rango del análisis.")
    return result


def result_from_dict(value):
    """Strict reconstruction: unknown keys and free text cannot enter an export."""
    try:
        value = dict(value)
        spec = dict(value.pop("spec"))
        spec["inputs"] = tuple(DatasetInputRef(**ref) for ref in spec["inputs"])
        series = []
        for item in value.pop("series"):
            item = dict(item)
            item["reference"] = DatasetInputRef(**item["reference"])
            item["points"] = tuple(Point(**p) for p in item["points"])
            for name in ("cumulative_return", "annualized_volatility", "max_drawdown"):
                item[name] = Metric(**item[name])
            series.append(SeriesResult(**item))
        return AnalysisResult(
            AnalysisSpec(**spec),
            series=tuple(series),
            common_dates=tuple(value.pop("common_dates")),
            warnings=tuple(value.pop("warnings")),
            **value,
        )
    except (KeyError, TypeError, ValueError, AttributeError):
        raise AnalysisError(
            "Resultado guardado inválido o incompatible; no se declara verificado."
        ) from None


def result_json(result):
    checked = result_from_dict(asdict(result))
    return canonical_json(
        {
            "result": asdict(checked),
            "methodology": METHOD,
            "notice": "Resultado descriptivo; requiere revalidar para evidencia actual. Sin barras OHLCV ni notas.",
        }
    )


def result_csv(result):
    checked = result_from_dict(asdict(result))
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(
        [
            "source_kind",
            "analysis_fingerprint",
            "ticker",
            "extraction_id",
            "snapshot_id",
            "session_date",
            "normalized_100",
            "observed_return",
            "drawdown",
        ]
    )
    for series in checked.series:
        for point in series.points:
            writer.writerow(
                [
                    checked.spec.source_kind,
                    checked.analysis_fingerprint,
                    series.reference.ticker,
                    series.reference.extraction_id,
                    series.reference.snapshot_id,
                    point.session_date,
                    point.normalized,
                    point.observed_return,
                    point.drawdown,
                ]
            )
    return out.getvalue().encode("utf-8")


def metrics_csv(result):
    checked = result_from_dict(asdict(result))
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(
        [
            "source_kind",
            "analysis_fingerprint",
            "ticker",
            "extraction_id",
            "snapshot_id",
            "metric",
            "value",
            "reason",
            "n",
            "annualization_sessions",
        ]
    )
    for series in checked.series:
        for name in ("cumulative_return", "annualized_volatility", "max_drawdown"):
            metric = getattr(series, name)
            writer.writerow(
                [
                    checked.spec.source_kind,
                    checked.analysis_fingerprint,
                    series.reference.ticker,
                    series.reference.extraction_id,
                    series.reference.snapshot_id,
                    name,
                    metric.value,
                    metric.reason,
                    metric.n,
                    checked.spec.annualization_sessions,
                ]
            )
    return out.getvalue().encode("utf-8")
