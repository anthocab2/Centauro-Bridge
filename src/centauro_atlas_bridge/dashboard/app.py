"""Spanish local dashboard. Reruns only read; submissions are explicit session actions."""

import json
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from centauro_atlas_bridge.application.connections import probe_atlas, probe_massive
from centauro_atlas_bridge.application.coordinator import Coordinator
from centauro_atlas_bridge.application.models import (
    InputError,
    Profile,
    Request,
    load_profile,
)
from centauro_atlas_bridge.application.state import ACTIVE
from centauro_atlas_bridge.reading.canonical import ReadingError, read_extraction

from .appearance import STYLES, brand_html, logo_bytes
from .cases import cases_view, link_from_library, reset_case_opening
from .connection_help import CONNECTION_HELP, diagnostic_rows
from .demo import demo_dataset
from .inspector import inspect_document
from .laboratory import laboratory_view, reset_laboratory
from .library import (
    Notebook,
    catalog,
    comparison,
    entry_key,
    exact_records,
    export_csv,
    find_entries,
    matching_job,
    report_json,
)
from .presentation import dataset_frame, price_chart
from .session import DashboardSession, diagnostic_text

STATES = {
    "preparing": "Preparando",
    "executing": "En ejecución",
    "verifying": "Verificando",
    "verified": "Verificada",
    "failed": "Fallida",
    "interrupted": "Interrumpida",
}
MODES = {
    "new": "Extracción nueva",
    "resumed": "Reanudación",
    "reused": "Reutilización",
    "recovered": "Recuperación",
}
PHASES = {
    "pending": "Pendiente",
    "running": "En curso",
    "completed": "Completado",
    "failed": "Fallido",
    "interrupted": "Interrumpido",
    "unknown": "Desconocido",
    "partial_or_unknown": "Parcial o desconocido",
    "not_verified": "Sin verificar",
    "invalid": "Inválida",
    "verified": "Verificada",
}


def create_coordinator(state_dir=None):
    return Coordinator(state_dir)


def show_diagnostic(value):
    details = value if isinstance(value, dict) else {}
    code = details.get("code") if details else value
    code = code if isinstance(code, str) else None
    message, action = diagnostic_text(code)
    st.error(message)
    st.caption(f"Siguiente acción: {action}")
    rows = diagnostic_rows(details)
    if rows:
        with st.expander("Detalle de la comprobación"):
            for row in rows:
                st.caption(row)
            st.caption(
                "Estas observaciones ayudan a localizar el fallo; no demuestran por sí solas su causa."
            )


def page_header(section, title, description, explanation):
    # Streamlit supplies a stable .st-key-cb_hero selector for presentation-only CSS.
    # Preserve native headings, text, and help controls for accessibility and testing.
    with st.container(key="cb_hero"):
        st.caption(f"CENTAURO BRIDGE / {section.upper()}")
        heading, help_column = st.columns([5, 1], vertical_alignment="center")
        heading.title(title)
        with help_column, st.popover("Ayuda", icon=":material/info:"):
            st.markdown(f"**Acerca de {section.lower()}**")
            st.write(explanation)
        st.write(description)


def navigate(section, selected=None):
    st.session_state.pending_section = section
    if selected is not None:
        st.session_state.pending_entry = selected
    st.rerun()


def clear_profile_data():
    reset_laboratory()
    for key in (
        "atlas_probe",
        "massive_probe",
        "dataset",
        "dataset_demo",
        "dataset_job",
        "snapshots",
        "raw_document",
        "extraction_draft",
        "comparison_frame",
        "case_verifications",
        "case_failures",
        "case_preview",
    ):
        st.session_state.pop(key, None)


def overview_view(session, core, jobs):
    page_header(
        "Inicio",
        "Tu investigación, en orden.",
        "Extrae una vez. Encuentra, verifica y reutiliza tus datos.",
        "Los conjuntos se agrupan por extracción y destino. El catálogo procede de los trabajos "
        "de esta instalación; abrir un conjunto consulta su contenido actual en Atlas.",
    )
    entries = catalog(jobs)
    cols = st.columns(3)
    cols[0].metric("Conjuntos registrados", len(entries), border=True)
    cols[1].metric(
        "Trabajos verificados", sum(j["state"] == "verified" for j in jobs), border=True
    )
    cols[2].metric(
        "Reutilizaciones verificadas",
        sum(j.get("mode") == "reused" and j["state"] == "verified" for j in jobs),
        border=True,
    )
    left, right = st.columns([2, 1], gap="large")
    with left, st.container(border=True):
        st.subheader("Continúa donde lo dejaste")
        if entries:
            latest = entries[0]
            dataset_card(latest)
            if st.button("Abrir Mis datos", type="primary", icon=":material/database:"):
                navigate("Datos", latest.key)
        else:
            st.info(
                "Tu biblioteca está vacía. Crea una extracción o explora el ejemplo local."
            )
        if st.button("Preparar una extracción", icon=":material/add:"):
            navigate("Extracciones")
    with right, st.container(border=True):
        st.subheader("Tu espacio")
        st.write(
            "Perfil activo: "
            + (session.profile.profile_id if session.profile else "Sin configurar")
        )
        st.caption(
            "Las credenciales permanecen en esta sesión. Los trabajos se conservan al cerrar."
        )
        if st.button("Revisar conexiones", icon=":material/settings:"):
            navigate("Conexiones")
        st.divider()
        st.write("**1. Extrae** un periodo y un activo.")
        st.write("**2. Explora** los registros y su origen.")
        st.write("**3. Investiga** con notas y comparaciones.")
    with st.container(border=True):
        st.subheader("Actividad reciente")
        activity_table(jobs[:5])
        if st.button("Ver todo el historial"):
            navigate("Actividad")


def dataset_card(entry):
    request, job = entry.request, entry.job
    text = lambda value: escape(str(value))
    st.markdown(
        '<div class="cb-dataset-card"><div class="cb-card-top"><strong>'
        + text(request["ticker"])
        + "</strong><span>"
        + text(STATES.get(job["state"], "Sin verificar"))
        + " al finalizar</span></div>"
        + '<div class="cb-card-facts"><div><small>Periodo solicitado</small>'
        + text(request["start_date"])
        + " → "
        + text(request["end_date"])
        + "</div><div><small>Frecuencia</small>Una barra por día</div>"
        + "<div><small>Origen y destino</small>Massive → "
        + text(job["profile"]["destination_id"])
        + "</div><div><small>Trabajos asociados</small>"
        + str(len(entry.jobs))
        + " · Ajustado: "
        + ("sí" if request["adjusted"] else "no")
        + "</div></div></div>",
        unsafe_allow_html=True,
    )


def activity_table(jobs):
    if not jobs:
        st.info("Aún no hay trabajos guardados.")
        return
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Activo": j.get("request", {}).get("ticker", "—"),
                    "Estado": STATES.get(j["state"], "Desconocido"),
                    "Operación": MODES.get(j.get("mode"), "Por determinar"),
                    "Creado (UTC)": j.get("created_at", "—"),
                    "Trabajo": j.get("job_id", "—"),
                }
                for j in jobs
            ]
        ),
        hide_index=True,
        width="stretch",
    )


def profile_view(session, core, jobs, local_profile=None):
    page_header(
        "Conexiones",
        "Configura tus conexiones.",
        "Prepara el origen y el destino de tus datos. Las credenciales permanecen en esta sesión local.",
        "Activar un perfil valida su formato. El ping de Atlas sólo comprueba conexión; "
        "la prueba de Massive sólo confirma la operación indicada. Los permisos y el plan "
        "no se deducen de una etiqueta ni de un código de error.",
    )
    if st.session_state.pop("profile_activated", False):
        st.success(
            "Perfil activo en esta sesión. Su formato es válido; comprueba las conexiones para obtener evidencia actual."
        )
    active = any(job["state"] in ACTIVE for job in jobs)
    if active:
        st.info(
            "Hay un trabajo activo. El perfil podrá cambiarse cuando termine; puede consultar su estado en Extracciones."
        )
    with st.expander("Dónde conseguir las conexiones y cómo comprobarlas"):
        st.markdown(CONNECTION_HELP)
    if local_profile is not None:
        with st.container(border=True):
            st.markdown("**Perfil local preparado al arrancar**")
            st.caption(
                "Carga la configuración pública y las credenciales del entorno de este servidor. "
                "No inicia extracciones ni muestra las claves. Puede volver a cargarlo en una nueva pestaña "
                "mientras siga abierto el mismo servidor."
            )
            if st.button("Usar perfil local", disabled=active):
                try:
                    session.configure(load_profile(local_profile), core)
                    clear_profile_data()
                    st.session_state.profile_activated = True
                    st.rerun()
                except InputError:
                    st.error(
                        "No se pudo cargar el perfil local. Revise su archivo público y las credenciales "
                        "introducidas al arrancar; espere si hay un trabajo activo."
                    )
    configured = session.profile
    with st.form("profile_form"):
        st.subheader("Perfil de trabajo")
        left, right = st.columns(2)
        profile_id = left.text_input(
            "Nombre del perfil",
            value=configured.profile_id if configured else "mvp",
            disabled=active,
        )
        target = right.text_input(
            "Alias del destino Atlas",
            value=configured.destination_id if configured else "atlas-mvp",
            disabled=active,
        )
        database = left.text_input(
            "Base de datos",
            value=configured.database if configured else "centauro_bridge_mvp",
            disabled=active,
        )
        plan = right.text_input(
            "Plan declarado de Massive",
            value=configured.declared_plan if configured else "unknown",
            help="Una etiqueta declarada por usted; no implica capacidad comprobada.",
            disabled=active,
        )
        source, destination = st.columns(2)
        with source, st.container(border=True):
            st.markdown("**Massive · Origen**")
            st.caption("Acceso a las barras diarias del proveedor.")
            api_key = st.text_input(
                "Credencial de Massive",
                type="password",
                key="massive_credential",
                help="Si ya hay un perfil activo, dejar vacío conserva su credencial en esta sesión.",
                disabled=active,
            )
        with destination, st.container(border=True):
            st.markdown("**MongoDB Atlas · Destino**")
            st.caption("Conexión al clúster de la base seleccionada.")
            uri = st.text_input(
                "URI de MongoDB Atlas",
                type="password",
                key="atlas_credential",
                help="Si ya hay un perfil activo, dejar vacío conserva su conexión en esta sesión.",
                disabled=active,
            )
        saved = st.form_submit_button(
            "Activar perfil en esta sesión", type="primary", disabled=active
        )
    if saved:
        try:
            profile = Profile(
                profile_id,
                target,
                database,
                api_key or (configured.massive_api_key if configured else ""),
                uri or (configured.mongodb_uri if configured else ""),
                declared_plan=plan,
            )
            session.configure(profile, core)
            clear_profile_data()
            st.session_state.profile_activated = True
            st.rerun()
        except InputError:
            st.error(
                "No se pudo activar el perfil. Revise los nombres, la URI, la credencial y que no haya un trabajo activo."
            )
    if session.profile is None:
        st.caption("Activar un perfil no inicia extracciones ni prueba servicios.")
        return
    profile = session.profile
    st.divider()
    st.subheader("Evidencia de conexión")
    st.caption(
        f"Perfil activo: {profile.profile_id} · Massive → {profile.destination_id} / {profile.database} · Plan declarado: {profile.declared_plan}"
    )
    first, second = st.columns(2)
    with first, st.container(border=True):
        st.markdown("**MongoDB Atlas**")
        st.write("Comprueba únicamente que Atlas responda al ping.")
        if st.button("Comprobar ping de Atlas", disabled=active):
            with st.spinner("Comprobando Atlas…"):
                st.session_state.atlas_probe = probe_atlas(profile)
        evidence = st.session_state.get("atlas_probe")
        if evidence and evidence["status"] == "confirmed":
            st.success("Conexión comprobada mediante ping.")
            st.caption(
                f"{evidence['checked_at']} · Permisos de lectura y escritura: desconocidos."
            )
        elif evidence:
            show_diagnostic(evidence.get("diagnostic", {}))
        else:
            st.caption("Conexión: sin comprobar. Escritura: desconocida.")
    with second, st.container(border=True):
        st.markdown("**Massive**")
        st.write("Una petición de un día, límite 1, sin paginación ni almacenamiento.")
        with st.form("probe_form"):
            ticker = st.text_input("Activo de prueba", value="AAPL", disabled=active)
            day = st.date_input(
                "Día de prueba",
                value=datetime.now(UTC).date() - timedelta(days=1),
                disabled=active,
            )
            probe = st.form_submit_button("Comprobar esta operación", disabled=active)
        if probe:
            try:
                request = Request(ticker.upper(), day.isoformat(), day.isoformat())
                with st.spinner("Comprobando la solicitud acotada…"):
                    st.session_state.massive_probe = probe_massive(profile, request)
            except InputError:
                st.error("Revise el activo y la fecha de la prueba.")
        evidence = st.session_state.get("massive_probe")
        if evidence and evidence["status"] == "confirmed":
            st.success("Capacidad comprobada sólo para la operación mostrada.")
            st.caption(
                f"{evidence['request']['ticker']} · {evidence['request']['start_date']} · Ajustado: sí · Plan exacto: desconocido."
            )
            st.caption(f"Comprobado: {evidence['checked_at']}")
            if evidence["data_status"] == "empty":
                st.info("Respuesta válida sin resultados para ese día.")
        elif evidence:
            show_diagnostic(evidence.get("diagnostic", {}))
        else:
            st.caption(
                "Capacidad: desconocida. El formato válido no prueba acceso al proveedor."
            )


def job_details(job):
    st.subheader("Detalle del trabajo")
    a, b, c = st.columns(3)
    a.metric("Estado", STATES.get(job["state"], "Desconocido"), border=True)
    b.metric(
        "Tipo de ejecución", MODES.get(job.get("mode"), "Por determinar"), border=True
    )
    c.metric("Destino", job["profile"]["destination_id"], border=True)
    st.caption(f"Job ID: {job['job_id']}")
    st.caption(f"Extracción: {job['extraction_id']}")
    request = job["request"]
    st.write(
        f"**{request['ticker']}** · {request['start_date']} → {request['end_date']} · Ajustado: {'sí' if request['adjusted'] else 'no'} · Proveedor: {job['profile']['provider']}"
    )
    cols = st.columns(3)
    for column, key, title in zip(
        cols,
        ("execution_status", "storage_status", "verification_status"),
        ("Ejecución", "Almacenamiento", "Verificación"),
        strict=True,
    ):
        column.markdown(f"**{title}**  \n{PHASES.get(job[key], 'Desconocido')}")
    st.caption(
        f"Creado: {job['created_at']} · Actualizado: {job['updated_at']} · Finalizado: {job['finished_at'] or '—'} · Fechas UTC"
    )
    if job.get("resumed_from"):
        st.caption(f"Reanuda el trabajo: {job['resumed_from']}")
    if job.get("diagnostic"):
        show_diagnostic(job["diagnostic"])
    elif job["state"] == "verified":
        st.success(
            "El trabajo terminó con verificación satisfactoria. Abra Mis datos para comprobar y leer su contenido actual en Atlas."
        )
    else:
        st.info(
            "El trabajo continúa de forma independiente. Actualizar esta página sólo consulta su estado."
        )
    with st.expander("Solicitud y trazabilidad"):
        st.json(
            {
                "solicitud": request,
                "perfil": job["profile"],
                "transiciones": job["events"],
                "capacidad_observada": job.get("capability"),
                "conteo_historico_core": (job.get("result") or {}).get("bar_count"),
            }
        )


def extraction_view(session, core, jobs):
    page_header(
        "Nueva extracción",
        "Prepara una extracción.",
        "Una solicitud, un trabajo consultable. Sigue por separado ejecución, almacenamiento y verificación.",
        "El inicio siempre requiere una acción explícita. Actualizar sólo consulta el estado. "
        "El trabajador continúa aunque cierres esta vista; la instalación admite un trabajo "
        "activo y no tiene cola. Si el inicio es incierto, consulta el estado antes de repetir.",
    )
    if st.button("Actualizar estado", icon=":material/refresh:"):
        jobs = session.refresh(core)
    if session.unknown_pending:
        show_diagnostic("worker_start_unknown")
        if st.button("Consultar estado tras inicio incierto"):
            jobs = session.reconcile_unknown(core)
            st.info(
                "Estado consultado. Revise los trabajos antes de preparar otro intento."
            )
    active = any(job["state"] in ACTIVE for job in jobs)
    spent = session.nonce in session.used
    if (
        spent
        and not active
        and st.button(
            "Preparar otra solicitud",
            disabled=session.unknown_pending and not session.unknown_checked,
        )
    ):
        session.prepare_another(core)
        st.session_state.pop("extraction_draft", None)
        st.rerun()
    with st.expander("Nueva extracción", expanded=not active and not spent):
        if session.profile is None:
            st.info("Configure un perfil en Conexiones para habilitar el envío.")
        disabled = session.profile is None or active or spent or session.unknown_pending
        token = session.nonce
        draft = st.session_state.get("extraction_draft")
        if draft and (
            draft["nonce"] != token
            or session.profile is None
            or draft["profile"] != session.profile.public()
        ):
            st.session_state.pop("extraction_draft", None)
            draft = None
        st.caption(
            "1 · Elegir datos  →  2 · Revisar solicitud  →  3 · Seguir el trabajo"
        )
        with st.form("extraction_form"):
            cols = st.columns([1, 1, 1])
            ticker = cols[0].text_input("Activo", value="AAPL", disabled=disabled)
            start = cols[1].date_input(
                "Fecha inicial",
                value=datetime.now(UTC).date() - timedelta(days=7),
                disabled=disabled,
            )
            end = cols[2].date_input(
                "Fecha final",
                value=datetime.now(UTC).date() - timedelta(days=1),
                disabled=disabled,
            )
            adjusted = st.checkbox("Precios ajustados", value=True, disabled=disabled)
            submitted = st.form_submit_button(
                "Revisar solicitud", type="primary", disabled=disabled
            )
        if submitted:
            try:
                request = Request(
                    ticker.upper(), start.isoformat(), end.isoformat(), adjusted
                )
                if end >= datetime.now(UTC).date():
                    raise InputError("Elija días completos anteriores a hoy (UTC).")
                st.session_state.extraction_draft = {
                    "request": request.public(),
                    "profile": session.profile.public(),
                    "nonce": token,
                }
                st.rerun()
            except InputError:
                st.session_state.pop("extraction_draft", None)
                st.error(
                    "Revise el activo y el orden de las fechas. Use días completos anteriores a hoy (UTC)."
                )
        if draft:
            with st.container(border=True, key="request_review"):
                request = Request(**draft["request"])
                st.subheader("Revisa antes de ejecutar")
                st.write(
                    f"**{request.ticker}** · {request.start_date} → {request.end_date} · Diario · UTC"
                )
                st.caption(
                    f"Destino: {session.profile.destination_id} / {session.profile.database} · Ajustado: {'sí' if request.adjusted else 'no'}"
                )
                matches = [
                    j
                    for j in jobs
                    if j.get("request") == request.public()
                    and j.get("profile") == session.profile.public()
                    and j["state"] == "verified"
                ]
                if matches:
                    st.info(
                        "Ya existe una extracción verificada para esta solicitud. El motor comprobará si puede reutilizarla; no se fuerza una descarga nueva."
                    )
                    if st.button("Consultar el conjunto existente"):
                        navigate("Datos", entry_key(matches[0]))
                st.caption(
                    "Se enviará la solicitud revisada de arriba. Los cambios del formulario requieren pulsar Revisar solicitud de nuevo. La disponibilidad depende de Massive; no se rellenan días sin datos."
                )
                if st.button("Iniciar extracción", type="primary", disabled=disabled):
                    with st.spinner("Solicitando un trabajador al core…"):
                        session.submit(core, token, request=request)
                    st.rerun()
    if session.receipt:
        status = session.receipt.get("status")
        if status == "busy":
            st.info("Instalación ocupada. Consulte el trabajo activo.")
        elif status == "accepted":
            st.caption(
                "Solicitud aceptada por el core; esto no implica que la extracción haya terminado."
            )
        elif not session.unknown_pending:
            show_diagnostic(session.receipt.get("diagnostic", {}))
    if session.selected_job_id:
        current = next(
            (job for job in jobs if job["job_id"] == session.selected_job_id), None
        )
        if current:
            job_details(current)
    if st.button("Abrir historial de trabajos"):
        navigate("Actividad")


def activity_view(session, core, jobs):
    page_header(
        "Actividad",
        "Cada trabajo tiene historia.",
        "Consulta qué se obtuvo, qué se verificó y qué se reutilizó.",
        "Un trabajo registra un intento. Varios trabajos pueden apuntar al mismo conjunto. "
        "Los estados corresponden a su ejecución; abrir Mis datos verifica el contenido actual.",
    )
    if st.button("Actualizar estado", icon=":material/refresh:"):
        jobs = session.refresh(core)
    status = st.selectbox("Filtrar por estado", ["Todos", *STATES.values()])
    filtered = [
        job for job in jobs if status == "Todos" or STATES.get(job["state"]) == status
    ]
    activity_table(filtered)
    if not filtered:
        st.info("No hay trabajos para este filtro.")
        return
    ids = [job["job_id"] for job in filtered]
    index = ids.index(session.selected_job_id) if session.selected_job_id in ids else 0
    selected = st.selectbox(
        "Trabajo guardado",
        ids,
        index=index,
        format_func=lambda value: (
            f"{value[:12]} · {STATES.get(next(job['state'] for job in jobs if job['job_id'] == value), 'Desconocido')}"
        ),
    )
    session.selected_job_id = selected
    job = next(job for job in jobs if job["job_id"] == selected)
    job_details(job)
    if job.get("extraction_id") and st.button(
        "Ver conjunto en Mis datos", type="primary"
    ):
        navigate("Datos", entry_key(job))
    if job["state"] in {"failed", "interrupted"}:
        active = any(item["state"] in ACTIVE for item in jobs)
        spent = session.nonce in session.used
        if (
            spent
            and not active
            and st.button(
                "Preparar reanudación",
                disabled=session.unknown_pending and not session.unknown_checked,
            )
        ):
            session.prepare_another(core)
            st.rerun()
        can_resume = (
            session.profile is not None
            and session.profile.public() == job["profile"]
            and not active
            and not spent
            and not session.unknown_pending
        )
        if st.button("Reanudar con un nuevo trabajo", disabled=not can_resume):
            session.submit(core, session.nonce, resume_id=selected)
            st.rerun()
        if not can_resume:
            st.caption(
                "Para reanudar, active el perfil original y prepare otra solicitud cuando la instalación esté libre."
            )


def dataset_provenance(dataset, demo):
    with st.expander("Referencia y capturas canónicas"):
        st.caption("Extracción")
        st.code(dataset.extraction_id, language=None)
        st.caption(f"Referencia de lectura: {dataset.snapshot_id}")
        st.caption(f"Destino identificado: {dataset.destination_fingerprint}")
        st.write(
            "El conteo corresponde a las barras reconstruidas por el lector. "
            "El resultado histórico del core conserva bar_count=null y no se modifica al abrir los datos."
        )
        if demo:
            st.info(
                "Capturas sintéticas locales; no corresponden a documentos de Atlas."
            )
        st.json([asdict(capture) for capture in dataset.captures])


def render_dataset(dataset, demo, profile=None, job=None):
    if demo:
        st.warning(
            "DATOS DE PRUEBA · Serie sintética DEMO. No corresponde a cotizaciones reales ni demuestra conexión a Massive o Atlas."
        )
    request = dataset.request
    with st.container(border=True, key="dataset_identity"):
        st.subheader(f"{request.ticker} · Barras diarias")
        st.caption(
            f"Solicitado: {request.start_date} → {request.end_date} · UTC · "
            f"Proveedor: {dataset.provider} · Ajustado: {'sí' if request.adjusted else 'no'}"
        )
        st.caption(
            "Origen: ejemplo sintético local"
            if demo
            else "Origen: páginas canónicas leídas de Atlas"
        )
    checked = datetime.fromisoformat(dataset.read_at).strftime("%Y-%m-%d %H:%M UTC")
    if not dataset.bars:
        total, integrity = st.columns(2)
        total.metric("Total de barras leídas", 0, border=True)
        integrity.metric("Integridad al abrir", "Verificada", border=True)
        st.caption(f"Lectura comprobada: {checked}")
        st.info(
            "Extracción vacía válida: no hay barras que mostrar. No se rellenaron intervalos."
        )
        dataset_provenance(dataset, demo)
        st.download_button(
            "Descargar registros CSV",
            export_csv(dataset),
            file_name=f"{'DEMO-' if demo else ''}{request.ticker}-registros.csv",
            mime="text/csv",
        )
        st.download_button(
            "Descargar datos y procedencia JSON",
            report_json(dataset),
            file_name=f"{'DEMO-' if demo else ''}{request.ticker}-procedencia.json",
            mime="application/json",
        )
        if profile is not None and job is not None and not demo:
            canonical_document_view(profile, job, dataset)
        return
    observed_start, observed_end = (
        dataset.bars[0].timestamp.date(),
        dataset.bars[-1].timestamp.date(),
    )
    with st.container(border=True):
        left, right, chart_type = st.columns([1, 1, 1])
        filter_start = left.date_input(
            "Mostrar desde (UTC)",
            value=observed_start,
            min_value=observed_start,
            max_value=observed_end,
            key=f"from_{dataset.snapshot_id}",
        )
        filter_end = right.date_input(
            "Mostrar hasta (UTC)",
            value=observed_end,
            min_value=observed_start,
            max_value=observed_end,
            key=f"to_{dataset.snapshot_id}",
        )
        kind = chart_type.radio(
            "Tipo de gráfico", ["Velas", "Línea"], horizontal=True, key="chart_kind"
        )
        if filter_end < filter_start:
            st.error("El final del filtro debe ser igual o posterior al inicio.")
            return
        frame = dataset_frame(dataset, filter_start, filter_end)
    cols = st.columns(4)
    cols[0].metric("Barras en la selección", len(frame), border=True)
    cols[1].metric("Total de barras leídas", dataset.bar_count, border=True)
    cols[2].metric("Páginas canónicas", len(dataset.captures), border=True)
    cols[3].metric("Integridad al abrir", "Verificada", border=True)
    st.caption(
        f"Periodo observado: {observed_start} → {observed_end} · UTC · "
        f"Lectura: {checked} · Duplicados exactos consolidados: {dataset.exact_duplicates}"
    )
    chart_tab, records_tab, provenance_tab = st.tabs(
        ["Gráfico", "Registros exactos", "Procedencia"]
    )
    with chart_tab, st.container(border=True, key="price_panel"):
        st.subheader("Precio y volumen")
        st.caption(
            f"{len(frame)} barras visibles · Mismos filtros para tabla y gráfico · Zona horaria UTC"
        )
        if frame.empty:
            st.info(
                "No hay barras en este intervalo. Cambia el filtro para explorar otras fechas."
            )
        st.plotly_chart(
            price_chart(frame, kind),
            width="stretch",
            key="ohlcv_chart",
            theme=None,
            config={"displaylogo": False, "scrollZoom": False},
        )
    with records_tab, st.container(border=True):
        st.subheader("Barras de la selección")
        st.caption(
            "La tabla es una vista resumida. El inspector y las descargas conservan los valores numéricos leídos sin redondeo adicional."
        )
        st.dataframe(
            frame,
            width="stretch",
            hide_index=True,
            column_config={
                "Extracción": None,
                "Proveedor": None,
                "Activo": None,
                "Ajustado": None,
            },
        )
        records = exact_records(dataset, filter_start, filter_end)
        if records:
            row_index = st.selectbox(
                "Inspeccionar registro",
                range(len(records)),
                format_func=lambda i: records[i]["timestamp_utc"],
                key=f"record_{dataset.snapshot_id}",
            )
            # Render serialized text so JavaScript does not round BSON/int64 values.
            st.code(
                json.dumps(records[row_index], ensure_ascii=False, indent=2),
                language="json",
            )
            st.caption(
                "open = apertura · high = máximo · low = mínimo · close = cierre · volume = volumen · pages = páginas de origen."
            )
        downloads = st.columns(2)
        downloads[0].download_button(
            "Descargar registros CSV",
            data=export_csv(dataset, filter_start, filter_end),
            file_name=f"{'DEMO-' if demo else ''}{request.ticker}-registros.csv",
            mime="text/csv",
            icon=":material/download:",
        )
        downloads[1].download_button(
            "Descargar datos y procedencia JSON",
            data=report_json(dataset, filter_start, filter_end),
            file_name=f"{'DEMO-' if demo else ''}{request.ticker}-procedencia.json",
            mime="application/json",
            icon=":material/download:",
        )
    with provenance_tab:
        st.subheader("Del proveedor a tu investigación")
        st.write(
            "Massive → páginas canónicas en Atlas → barras verificadas → selección actual."
        )
        st.caption(
            f"Verificado al abrir: {checked}. Este snapshot no se actualiza solo; vuelve a verificar para consultar cambios posteriores."
        )
        dataset_provenance(dataset, demo)
        if profile is not None and job is not None and not demo:
            canonical_document_view(profile, job, dataset)


def canonical_document_view(profile, job, dataset):
    st.subheader("Documento canónico en Atlas")
    st.caption(
        "Consulta de sólo lectura. Se muestran campos de mercado y procedencia seleccionados, sin URLs de paginación ni campos de autenticación. Los valores no se redondean."
    )
    ids = [value for capture in dataset.captures for value in capture.document_ids]
    if not ids:
        return
    selected = st.selectbox("Documento de origen", ids)
    identity = (dataset.snapshot_id, selected, dataset.destination_fingerprint)
    if st.button("Consultar documento en Atlas", icon=":material/data_object:"):
        st.session_state.pop("raw_document", None)
        try:
            with st.spinner("Verificando el documento canónico…"):
                value = inspect_document(profile, job, dataset, selected)
            st.session_state.raw_document = (identity, value)
        except ReadingError as error:
            show_diagnostic(error.code)
    document = st.session_state.get("raw_document")
    if document and document[0] == identity:
        st.code(document[1], language="json", wrap_lines=True)
        st.download_button(
            "Descargar vista segura del documento",
            document[1],
            file_name="documento-canonico.json",
            mime="application/json",
        )


def notes_view(core, entry):
    notebook = Notebook(core.state.directory)
    saved = notebook.all().get(entry.key, {})
    versions = st.session_state.setdefault("note_versions", {})
    versions.setdefault(entry.key, saved.get("updated_at"))
    with st.expander("Nombre, etiquetas y notas de investigación"):
        st.caption(
            "Se guardan en este PC, separados de los datos de mercado. No escribas contraseñas ni claves aquí."
        )
        with st.form(f"notes_{entry.key}"):
            title = st.text_input(
                "Nombre del conjunto", value=saved.get("title", ""), max_chars=100
            )
            tags = st.text_input(
                "Etiquetas",
                value=saved.get("tags", ""),
                max_chars=200,
                placeholder="demo, investigación, tecnología",
            )
            note = st.text_area("Notas", value=saved.get("note", ""), max_chars=4000)
            favorite = st.checkbox(
                "Marcar como favorito", value=saved.get("favorite", False)
            )
            if st.form_submit_button("Guardar notas"):
                try:
                    updated = notebook.save(
                        entry.key,
                        title,
                        tags,
                        note,
                        favorite,
                        previous=versions[entry.key],
                    )
                    versions[entry.key] = updated["updated_at"]
                    st.success("Notas guardadas en este PC.")
                except InputError as error:
                    st.error(str(error))


def data_view(session, core, jobs):
    page_header(
        "Mis datos",
        "Tus datos, a mano.",
        "Encuentra, consulta y entiende lo que ya guardaste.",
        "La biblioteca agrupa los trabajos locales por conjunto y destino. No enumera toda tu cuenta Atlas. "
        "La etiqueta histórica del trabajo no sustituye la verificación actual. Abrir consulta Atlas; "
        "filtrar y exportar utilizan la lectura ya comprobada, sin iniciar extracciones.",
    )
    if st.session_state.get("dataset_demo"):
        if st.button("Salir del ejemplo local"):
            st.session_state.pop("dataset", None)
            st.session_state.dataset_demo = False
            st.rerun()
        render_dataset(st.session_state.dataset, True)
        return
    entries = catalog(jobs)
    if not entries:
        st.info(
            "Tu biblioteca está vacía. Prepara una extracción o explora los datos de prueba."
        )
        if st.button("Crear mi primera extracción", type="primary"):
            navigate("Extracciones")
        return
    annotations = Notebook(core.state.directory).all()
    search, status = st.columns([3, 1], vertical_alignment="bottom")
    query = search.text_input(
        "Buscar en Mis datos",
        placeholder="Activo, fechas, etiquetas o destino",
        key="library_query",
    )
    verified_only = status.checkbox(
        "Verificados al finalizar", value=False, key="library_verified"
    )
    favorite_only = status.checkbox(
        "Sólo favoritos", value=False, key="library_favorite"
    )
    targets = sorted({entry.job["profile"]["destination_id"] for entry in entries})
    target = (
        st.selectbox("Destino", ["Todos", *targets], key="library_target")
        if len(targets) > 1
        else "Todos"
    )
    available = find_entries(
        entries,
        query,
        verified_only,
        None if target == "Todos" else target,
        annotations,
    )
    if favorite_only:
        available = [
            entry
            for entry in available
            if annotations.get(entry.key, {}).get("favorite")
        ]
    if not available:
        st.info("No hay conjuntos que coincidan con los filtros.")
        return
    ids = [entry.key for entry in available]
    if st.session_state.get("pending_entry") in ids:
        st.session_state.library_selected = st.session_state.pop("pending_entry")
    if st.session_state.get("library_selected") not in ids:
        st.session_state.library_selected = ids[0]

    def label(value):
        entry = next(e for e in available if e.key == value)
        name = annotations.get(value, {}).get("title") or entry.request["ticker"]
        return f"{name} · {entry.request['start_date']} → {entry.request['end_date']} · {entry.job['profile']['destination_id']} · {value[:6]}"

    left, right = st.columns([2.3, 1], gap="large")
    with left, st.container(border=True, key="library_panel"):
        st.subheader("Biblioteca")
        st.caption(
            f"{len(available)} conjuntos · {len(jobs)} trabajos en esta instalación"
        )
        selected = st.selectbox(
            "Conjunto guardado", ids, format_func=label, key="library_selected"
        )
        entry = next(e for e in available if e.key == selected)
        dataset_card(entry)
    job = matching_job(entry, session.profile)
    identity = (selected, job["job_id"])
    if st.session_state.get("dataset_job") != identity:
        st.session_state.pop("dataset", None)
        st.session_state.pop("raw_document", None)
    matches = session.profile is not None and session.profile.public() == job["profile"]
    active = any(item["state"] in ACTIVE for item in jobs)
    failure = st.session_state.pop("library_error", None)
    if failure and failure[0] == selected:
        show_diagnostic(failure[1])
    with right, st.container(border=True):
        st.subheader("Detalle del conjunto")
        st.write(f"**{entry.request['ticker']}** · Diario · UTC")
        st.caption(f"Trabajos asociados: {len(entry.jobs)}")
        snapshot = st.session_state.get("snapshots", {}).get(selected)
        if snapshot and matches:
            st.write(f"Registros leídos: **{snapshot.bar_count}**")
            st.write(f"Páginas canónicas: **{len(snapshot.captures)}**")
            st.write(f"Duplicados exactos: **{snapshot.exact_duplicates}**")
            st.caption(f"Verificado al abrir: {snapshot.read_at}")
        else:
            st.caption(
                "Registros y páginas: pendientes de lectura. No se deducen del número de trabajos."
            )
        st.caption(f"Último trabajo: {entry.jobs[0].get('created_at', '—')} · UTC")
        if st.button("Ver trabajos asociados"):
            session.selected_job_id = job["job_id"]
            navigate("Actividad")
    if not matches:
        st.info(
            "Active el perfil y destino originales en Conexiones para abrir esta extracción."
        )
        if st.button("Ir a Conexiones"):
            navigate("Conexiones")
    if st.button(
        "Verificar y abrir datos",
        type="primary",
        disabled=not matches or active or job["state"] in ACTIVE,
        icon=":material/folder_open:",
    ):
        st.session_state.pop("dataset", None)
        st.session_state.pop("raw_document", None)
        st.session_state.setdefault("snapshots", {}).pop(selected, None)
        try:
            with st.spinner("Leyendo y verificando las páginas canónicas…"):
                dataset = read_extraction(session.profile, job)
            st.session_state.dataset = dataset
            st.session_state.dataset_job = identity
            st.session_state.snapshots[selected] = dataset
            st.rerun()
        except ReadingError as error:
            st.session_state.library_error = (selected, error.code)
            st.rerun()
    dataset = st.session_state.get("dataset")
    if (
        dataset is not None
        and matches
        and st.session_state.get("dataset_job") == identity
    ):
        render_dataset(dataset, False, session.profile, job)
    notes_view(core, entry)
    link_from_library(
        session,
        core,
        entry,
        navigate,
        read_extraction,
        disabled=not matches or active or job["state"] != "verified",
    )


def research_view(session, core, jobs):
    page_header(
        "Investigación",
        "Compara con contexto.",
        "Series verificadas, notas propias y resultados que puedes reproducir.",
        "La comparación usa cierres de conjuntos abiertos en esta sesión. Exige el mismo proveedor "
        "y ajuste, conserva sólo instantes comunes y no rellena huecos. Base 100 permite comparar "
        "variaciones relativas; no es una recomendación financiera.",
    )
    snapshots = st.session_state.get("snapshots", {})
    if len(snapshots) < 2:
        st.info(
            "Necesitas abrir y verificar al menos dos conjuntos distintos en Mis datos. Reutilizar una extracción no crea un segundo conjunto para comparar."
        )
        if st.button("Elegir conjuntos en Mis datos", type="primary"):
            navigate("Datos")
    else:
        options = list(snapshots)
        selected = st.multiselect(
            "Conjuntos a comparar",
            options,
            default=options[:2],
            max_selections=4,
            format_func=lambda key: (
                f"{snapshots[key].request.ticker} · {snapshots[key].request.start_date} → {snapshots[key].request.end_date} · {key[:6]}"
            ),
        )
        normalize = st.checkbox("Comparar variación desde base 100", value=True)
        if len(selected) >= 2:
            try:
                frame = comparison([snapshots[key] for key in selected], normalize)
                chart = go.Figure()
                for column in frame:
                    chart.add_scatter(
                        x=frame.index,
                        y=frame[column],
                        mode="lines+markers",
                        name=column,
                        connectgaps=False,
                    )
                chart.update_layout(
                    template="plotly_dark",
                    height=360,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    xaxis_title="Fecha · UTC",
                    yaxis_title="Base 100" if normalize else "Cierre",
                    legend={"orientation": "h"},
                )
                st.plotly_chart(chart, width="stretch", theme=None)
                st.caption(
                    f"{len(frame)} instantes comunes. Sólo observaciones disponibles; no se interpolan ni rellenan días."
                )
                if len(frame) == 1:
                    st.info(
                        "Sólo hay un instante común: no permite observar una evolución temporal."
                    )
                st.dataframe(frame, width="stretch")
                st.download_button(
                    "Descargar comparación CSV",
                    frame.to_csv().encode("utf-8-sig"),
                    file_name="comparacion.csv",
                    mime="text/csv",
                )
                with st.expander("Fuentes de esta comparación"):
                    st.json(
                        [
                            {
                                "extraction_id": snapshots[key].extraction_id,
                                "snapshot_id": snapshots[key].snapshot_id,
                                "read_at": snapshots[key].read_at,
                            }
                            for key in selected
                        ]
                    )
            except InputError as error:
                st.warning(str(error))
    st.subheader("Tu cuaderno")
    annotations = Notebook(core.state.directory).all()
    entries = {entry.key: entry for entry in catalog(jobs)}
    notes = [
        (key, value)
        for key, value in annotations.items()
        if key in entries
        and any(value.get(k) for k in ("note", "tags", "title", "favorite"))
    ]
    if not notes:
        st.caption(
            "Guarda un nombre, etiquetas o una nota desde el conjunto en Mis datos."
        )
    for key, note in notes:
        with st.container(border=True):
            st.write(note.get("title") or entries[key].request["ticker"])
            if note.get("tags"):
                st.text(note["tags"])
            if note.get("note"):
                st.text(note["note"])
            st.caption(f"Guardado localmente: {note['updated_at']}")
            if st.button("Abrir conjunto", key=f"note_open_{key}"):
                navigate("Datos", key)


def main(state_dir=None, local_profile=None):
    st.set_page_config(
        page_title="Centauro Bridge", page_icon=logo_bytes(), layout="wide"
    )
    st.markdown(STYLES, unsafe_allow_html=True)
    if "dashboard_session" not in st.session_state:
        st.session_state.dashboard_session = DashboardSession()
    if "pending_section" in st.session_state:
        st.session_state.section = st.session_state.pop("pending_section")
        if st.session_state.get("pending_entry"):
            st.session_state.library_query = ""
            st.session_state.library_verified = False
            st.session_state.library_favorite = False
            st.session_state.library_target = "Todos"
    st.session_state.setdefault("section", "Inicio")
    if st.session_state.pop("demo_navigation", False):
        st.session_state.section = "Datos"
    session = st.session_state.dashboard_session
    try:
        core = create_coordinator(state_dir)
        jobs = session.refresh(core)
        with st.sidebar:
            st.markdown(brand_html(), unsafe_allow_html=True)
            st.caption("ESPACIO DE INVESTIGACIÓN")
            section = st.radio(
                "Navegación",
                [
                    "Inicio",
                    "Datos",
                    "Extracciones",
                    "Actividad",
                    "Investigación",
                    "Expedientes",
                    "Laboratorio",
                    "Conexiones",
                ],
                format_func=lambda name: {
                    "Datos": "Mis datos",
                    "Extracciones": "Nueva extracción",
                }.get(name, name),
                key="section",
            )
            st.divider()
            st.caption("PERFIL ACTIVO")
            st.write(
                session.profile.profile_id if session.profile else "Sin configurar"
            )
            active = next((job for job in jobs if job["state"] in ACTIVE), None)
            st.caption("TRABAJADOR")
            st.write(STATES[active["state"]] if active else "Sin trabajo activo")
            st.divider()
            if st.button("Explorar datos de prueba", width="stretch"):
                st.session_state.dataset = demo_dataset()
                st.session_state.dataset_demo = True
                # Radio already exists; navigate on the next rerun via a pending value.
                st.session_state.demo_navigation = True
                st.rerun()
            st.caption("Ejemplo sintético, sin credenciales ni conexiones.")
            st.caption("Centauro Bridge · Entorno local")
            st.caption("Origen y contexto, siempre visibles.")
        if st.session_state.get("last_section") != section:
            reset_case_opening()
            reset_laboratory()
            st.session_state.last_section = section
        if section == "Inicio":
            overview_view(session, core, jobs)
        elif section == "Conexiones":
            profile_view(session, core, jobs, local_profile)
        elif section == "Extracciones":
            extraction_view(session, core, jobs)
        elif section == "Actividad":
            activity_view(session, core, jobs)
        elif section == "Investigación":
            research_view(session, core, jobs)
        elif section == "Expedientes":
            cases_view(
                session, core, navigate, page_header, render_dataset, read_extraction
            )
        elif section == "Laboratorio":
            laboratory_view(session, core, navigate, page_header, read_extraction)
        else:
            data_view(session, core, jobs)
    except Exception:  # noqa: BLE001 -- UI must not render traceback or credential-bearing exception
        st.error(
            "No se pudo completar la operación local. Revise la configuración y consulte los trabajos antes de reintentar."
        )
