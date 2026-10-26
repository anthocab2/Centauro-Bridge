"""Explicit calculate/save/reopen actions. Historical results never imply a fresh read."""

from dataclasses import asdict
from datetime import UTC, date, datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from centauro_atlas_bridge.application.state import ACTIVE
from centauro_atlas_bridge.research.analysis import (
    METHOD,
    metrics_csv,
    result_csv,
    result_json,
)
from centauro_atlas_bridge.research.lab_demo import demo_analysis
from centauro_atlas_bridge.research.laboratory import (
    AnalysisStore,
    LaboratoryService,
    execution_json,
)
from centauro_atlas_bridge.research.models import CaseError
from centauro_atlas_bridge.research.service import CaseService
from centauro_atlas_bridge.research.store import CaseStore

WARNINGS = {
    "price_only": "Precios de cierre: no es retorno total ni recomendación de inversión. El ajuste no demuestra inclusión de dividendos.",
    "insufficient_observations": "Observaciones insuficientes para alguna métrica. Retorno y drawdown requieren 2 cierres; volatilidad, 3 cierres.",
    "partial_coverage": "Cobertura parcial: se usan sólo fechas comunes. Ninguna serie se excluye silenciosamente.",
    "no_common_sessions": "No hay fechas de sesión comunes dentro del rango. Las métricas no son calculables.",
    "observed_gaps": "Hay fechas separadas por más de un día: los retornos abarcan cierres observados sucesivos. No se interpolan huecos ni se presume un fallo de ingesta.",
    "synthetic_demo": "DEMO / DATOS SINTÉTICOS. Ejemplo de cálculo; no procede de Atlas ni se guarda en expedientes reales.",
}


def reset_laboratory():
    for key in (
        "lab_draft",
        "lab_saved",
        "lab_saved_run",
        "lab_demo_result",
        "lab_context",
        "lab_historical",
    ):
        st.session_state.pop(key, None)


def derived_frame(result):
    return pd.DataFrame(
        [
            {
                "Serie": f"{series.reference.ticker} · {i + 1}",
                "Fecha de sesión": point.session_date,
                "Base 100": point.normalized,
                "Retorno observado": point.observed_return,
                "Drawdown": point.drawdown,
            }
            for i, series in enumerate(result.series)
            for point in series.points
        ],
        columns=[
            "Serie",
            "Fecha de sesión",
            "Base 100",
            "Retorno observado",
            "Drawdown",
        ],
    )


def normalized_chart(frame):
    figure = go.Figure()
    palette = ["#C5F279", "#86BAA1", "#C6AF89", "#8EA9D6"]
    for i, (name, part) in enumerate(frame.groupby("Serie", sort=False)):
        figure.add_trace(
            go.Scatter(
                x=part["Fecha de sesión"],
                y=part["Base 100"],
                name=name,
                mode="lines+markers",
                line={"color": palette[i % 4]},
            )
        )
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="#162019",
        plot_bgcolor="#162019",
        font={"color": "#EEF3EA"},
        height=370,
        margin={"l": 12, "r": 12, "t": 25, "b": 12},
        xaxis_title="Fecha de sesión · America/New_York",
        yaxis_title="Precio normalizado · Base 100",
        legend={"orientation": "h", "y": 1.15},
        hovermode="x unified",
    )
    return figure


def render_analysis(
    result, *, historical=False, computed_at=None, verified_at=(), execution=None
):
    if result.spec.source_kind == "synthetic_demo":
        st.warning(WARNINGS["synthetic_demo"])
    elif historical:
        st.warning(
            "Último análisis guardado / Histórico, requiere revalidar. Abrir este resultado no consulta Atlas."
        )
    else:
        st.success("Análisis calculado con lecturas canónicas nuevas en esta sesión.")
    st.caption(
        f"Rango solicitado: {result.spec.date_from} → {result.spec.date_to} · Intersección: {len(result.common_dates)} sesiones · {result.spec.metric_version}"
    )
    if computed_at:
        st.caption(f"Calculado: {computed_at}")
    for warning in result.warnings:
        if warning != "synthetic_demo":
            st.info(WARNINGS[warning])
    for i, series in enumerate(result.series):
        with st.container(border=True):
            st.subheader(f"{series.reference.ticker} · Serie {i + 1}")
            st.caption(
                f"Observadas en origen: {series.available_observations} · En rango: {series.range_observations} · Alineadas: {series.aligned_observations}"
            )
            coverage = (
                f"{series.coverage_percent:.1f}%"
                if series.coverage_percent is not None
                else "No calculable (rango vacío)"
            )
            st.caption(
                f"Cobertura de intersección / rango: {coverage} · Periodo observado: {series.observed_from or 'sin datos'} → {series.observed_to or 'sin datos'}"
            )
            for col, (label, metric) in zip(
                st.columns(3),
                (
                    ("Retorno acumulado", series.cumulative_return),
                    ("Volatilidad anualizada", series.annualized_volatility),
                    ("Drawdown máximo (≤ 0)", series.max_drawdown),
                ),
                strict=True,
            ):
                with col:
                    st.metric(
                        label,
                        f"{metric.value:.2%}"
                        if metric.value is not None
                        else "No calculable",
                    )
                    st.caption(
                        f"N={metric.n}"
                        + (" · insufficient_observations" if metric.reason else "")
                    )
    frame = derived_frame(result)
    st.subheader("Comparación normalizada")
    st.caption(
        "Una sola observación puede mostrar base 100; no acredita rendimiento ni evolución temporal."
    )
    if not frame.empty:
        st.plotly_chart(normalized_chart(frame), width="stretch", key="lab_chart")
        st.dataframe(frame, hide_index=True, width="stretch", key="lab_table")
    else:
        st.info("Sin puntos para la gráfica o tabla en la intersección solicitada.")
    with st.expander("Método y procedencia"):
        for label, formula in METHOD.items():
            st.write(f"**{label}**: {formula}")
        st.caption(
            "Convención 252 sesiones/año, volatilidad muestral ddof=1. Sin calendario bursátil completo ni validación de festivos."
        )
        st.code(result.analysis_fingerprint, language=None)
        st.json(
            {"specification": asdict(result.spec), "verified_at": list(verified_at)}
        )
        if result.spec.source_kind == "synthetic_demo":
            st.caption(
                "Las huellas de la demo identifican fixtures sintéticos, no snapshots certificados de Atlas."
            )
    prefix = "DEMO" if result.spec.source_kind == "synthetic_demo" else "analisis"
    st.download_button(
        "Exportar análisis JSON",
        execution_json(execution) if execution else result_json(result),
        f"{prefix}-{result.analysis_fingerprint[:12]}.json",
        "application/json",
    )
    st.download_button(
        "Exportar métricas CSV",
        metrics_csv(result),
        f"{prefix}-metricas-{result.analysis_fingerprint[:12]}.csv",
        "text/csv",
    )
    st.download_button(
        "Exportar curvas CSV",
        result_csv(result),
        f"{prefix}-{result.analysis_fingerprint[:12]}.csv",
        "text/csv",
    )
    st.caption(
        "Exportación de estadísticas y curvas derivadas, sin OHLCV completo, credenciales, rutas privadas ni notas del expediente."
    )


def laboratory_view(session, core, navigate, page_header, reader):
    page_header(
        "Laboratorio",
        "De los datos a la evidencia.",
        "Estudia datos históricos verificados. No ejecuta operaciones.",
        "Elige referencias de un expediente, calcula explícitamente y guarda el resultado. Los históricos requieren revalidar; las demos son sintéticas.",
    )
    if st.button("Ver demo de dos series sintéticas"):
        reset_laboratory()
        st.session_state.lab_demo_result = demo_analysis()
    if demo := st.session_state.get("lab_demo_result"):
        if st.button("Volver a mis expedientes"):
            reset_laboratory()
            st.rerun()
        render_analysis(demo)
        return
    store = CaseStore(core.state.directory)
    cases = store.list()
    if not cases:
        st.info("Crea un expediente y vincula datasets en Mis datos para empezar.")
        if st.button("Ir a Expedientes"):
            navigate("Expedientes")
        return
    labels = {
        c.case_id: f"{c.title} · {'Archivado' if c.status == 'archived' else 'Activo'} · {len(c.datasets)} referencias"
        for c in cases
    }
    if pending := st.session_state.pop("lab_pending_case", None):
        st.session_state.lab_case = pending
    if st.session_state.get("lab_case") not in labels:
        st.session_state.lab_case = cases[0].case_id
    chosen = st.selectbox(
        "Expediente del laboratorio",
        list(labels),
        format_func=labels.get,
        key="lab_case",
    )
    case = store.get(chosen)
    st.caption(f"Expediente: {case.case_id} · Revisión {case.revision}")
    case_service = CaseService(store, core.state.status, reader)
    lab = LaboratoryService(case_service)
    if st.session_state.get("lab_case_context") != (chosen, case.revision):
        if st.session_state.get("lab_draft"):
            st.warning(
                "El expediente cambió. El análisis anterior no se guardará; revisa las referencias y calcula de nuevo."
            )
        reset_laboratory()
        st.session_state.lab_case_context = (chosen, case.revision)
        st.session_state.lab_inputs = [":".join(r.identity) for r in case.datasets]
        st.session_state.lab_from = date.fromisoformat(
            min(
                (r.start_date for r in case.datasets),
                default=datetime.now(UTC).date().isoformat(),
            )
        )
        st.session_state.lab_to = date.fromisoformat(
            max(
                (r.end_date for r in case.datasets),
                default=datetime.now(UTC).date().isoformat(),
            )
        )
    refs = {":".join(r.identity): r for r in case.datasets}
    selected = st.multiselect(
        "Datasets del expediente (1 a 4)",
        list(refs),
        format_func=lambda key: (
            f"{refs[key].ticker} · {refs[key].start_date} → {refs[key].end_date} · {refs[key].extraction_id[:8]}"
        ),
        max_selections=4,
        key="lab_inputs",
    )
    for key in selected:
        ref = refs[key]
        st.caption(
            f"{ref.ticker}: {case_service.resolve(*ref.identity, session.profile).message}"
        )
    cols = st.columns(2)
    start = cols[0].date_input("Analizar desde (sesión ET)", key="lab_from")
    end = cols[1].date_input("Analizar hasta (sesión ET)", key="lab_to")
    st.caption(
        "Intersección de fechas de sesión · America/New_York · Sin interpolación · 252 sesiones/año"
    )
    if not refs:
        st.info("El expediente aún no tiene datasets; vincúlalos desde Mis datos.")
    if session.profile is None:
        st.info(
            "Activa el perfil original en Conexiones para calcular. Puedes consultar el histórico sin conexión."
        )
    if case.status == "archived":
        st.info(
            "Expediente archivado: histórico disponible; reactívalo en Expedientes para calcular."
        )
    identities = tuple(refs[key].identity for key in selected)
    context = (
        chosen,
        case.revision,
        identities,
        start.isoformat(),
        end.isoformat(),
        session.profile.public()["destination_fingerprint"]
        if session.profile
        else None,
    )
    if st.session_state.get("lab_context") != context:
        reset_laboratory()
        st.session_state.lab_context = context
    active = any(j["state"] in ACTIVE for j in core.state.status())
    if st.button(
        "Calcular análisis",
        type="primary",
        disabled=not selected
        or session.profile is None
        or case.status != "active"
        or active,
    ):
        st.session_state.pop("lab_draft", None)
        st.session_state.pop("lab_saved", None)
        st.session_state.pop("lab_historical", None)
        try:
            with st.spinner("Verificando referencias y calculando el análisis…"):
                st.session_state.lab_draft = lab.calculate(
                    chosen,
                    case.revision,
                    identities,
                    start.isoformat(),
                    end.isoformat(),
                    session.profile,
                )
        except CaseError as error:
            st.error(str(error))
    if draft := st.session_state.get("lab_draft"):
        if st.button(
            "Guardar análisis",
            disabled=st.session_state.get("lab_saved") == draft.analysis_run_id,
        ):
            try:
                st.session_state.lab_saved_run = lab.save(draft)
                st.session_state.lab_saved = draft.analysis_run_id
            except CaseError as error:
                st.error(str(error))
        if st.session_state.get("lab_saved") == draft.analysis_run_id:
            st.success(
                "Análisis guardado en este equipo. Se conserva después de reiniciar."
            )
        st.caption(
            f"Ejecución: {draft.analysis_run_id} · Verificado en esta apertura: {', '.join(draft.verified_at)}"
        )
        execution = (
            st.session_state.lab_saved_run
            if st.session_state.get("lab_saved") == draft.analysis_run_id
            else draft
        )
        render_analysis(
            draft.result,
            computed_at=draft.computed_at,
            verified_at=draft.verified_at,
            execution=execution,
        )
    st.subheader("Historial del expediente")
    try:
        history = AnalysisStore(core.state.directory).history(chosen)
    except CaseError as error:
        st.error(str(error))
        return
    if not history:
        st.caption("Aún no hay análisis guardados para este expediente.")
    else:
        runs = {r.draft.analysis_run_id: r for r in history}
        saved_id = st.selectbox(
            "Análisis guardado",
            list(runs),
            format_func=lambda key: (
                f"{runs[key].saved_at} · {key[:8]} · {runs[key].draft.result.analysis_fingerprint[:8]}"
            ),
        )
        if st.button("Reabrir análisis guardado"):
            st.session_state.pop("lab_draft", None)
            st.session_state.pop("lab_saved", None)
            st.session_state.lab_historical = saved_id
            st.rerun()
        if historical_id := st.session_state.get("lab_historical"):
            historical = runs.get(historical_id)
            if historical:
                st.caption(
                    f"Ejecución histórica: {historical_id} · Revisión guardada: {historical.case_revision_at_save} · Revisión actual: {case.revision}"
                )
                render_analysis(
                    historical.draft.result,
                    historical=True,
                    computed_at=historical.draft.computed_at,
                    verified_at=historical.draft.verified_at,
                    execution=historical,
                )
