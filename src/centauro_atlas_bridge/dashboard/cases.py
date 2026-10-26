"""Explicit case actions; reruns resolve local availability without network calls."""

import streamlit as st

from centauro_atlas_bridge.research.models import (
    CaseError,
    CaseValidationError,
    export_case,
)
from centauro_atlas_bridge.research.service import CaseService, CaseUnavailable
from centauro_atlas_bridge.research.store import CaseStore


def reset_case_opening():
    for key in ("case_open_id", "case_verifications", "case_preview", "case_failures"):
        st.session_state.pop(key, None)


def _saved(case, message):
    st.session_state.pending_case_selected = case.case_id
    st.session_state.case_flash = message
    reset_case_opening()
    st.rerun()


def _fields(prefix, case=None):
    values, errors = {}, {}
    for name, label, maximum in (
        ("title", "Nombre del expediente", 100),
        ("objective", "Objetivo de investigación", 1200),
        ("notes", "Notas del expediente", 4000),
    ):
        key = prefix + name
        if key not in st.session_state:
            st.session_state[key] = getattr(case, name) if case else ""
        widget = st.text_input if name == "title" else st.text_area
        values[name] = widget(label, max_chars=maximum, key=key)
        errors[name] = st.empty()
    return values, errors


def new_case_form(store):
    with st.expander("Crear expediente", expanded=not store.list()):
        st.caption(
            "Pon nombre a tu investigación y explica la pregunta que quieres estudiar. Puedes guardar un expediente vacío."
        )
        with st.form("new_case"):
            values, errors = _fields("case_new_")
            submitted = st.form_submit_button("Crear expediente", type="primary")
        if submitted:
            try:
                case = store.create(**values)
            except CaseValidationError as error:
                errors[error.field].error(str(error))
            except CaseError as error:
                st.error(str(error))
            else:
                st.session_state.case_clear_new = True
                _saved(case, "Expediente creado y guardado en este equipo.")


def edit_case_form(store, case):
    if st.session_state.get("case_open_id") != case.case_id:
        reset_case_opening()
        st.session_state.case_open_id = case.case_id
        st.session_state.case_edit_revision = case.revision
        for name in ("title", "objective", "notes", "status"):
            st.session_state["case_edit_" + name] = getattr(case, name)
    expected = st.session_state.case_edit_revision
    if expected != case.revision:
        st.warning(
            "Hay una versión más reciente. Tu borrador sigue aquí; cópialo antes de recargar para combinarlo."
        )
    with st.form("edit_case"):
        values, errors = _fields("case_edit_", case)
        status = st.selectbox(
            "Estado del expediente",
            ["active", "archived"],
            format_func=lambda value: {"active": "Activo", "archived": "Archivado"}[
                value
            ],
            key="case_edit_status",
        )
        submitted = st.form_submit_button("Guardar expediente", type="primary")
    if submitted:
        try:
            updated = store.update(case.case_id, expected, **values, status=status)
        except CaseValidationError as error:
            errors[error.field].error(str(error))
        except CaseError as error:
            st.error(str(error))
        else:
            _saved(
                updated,
                "Cambios guardados. El expediente se conserva al cerrar la aplicación.",
            )
    if st.button(
        "Reabrir versión guardada",
        help="Descarta el borrador sin guardar y vuelve a cargar desde disco. Las referencias vuelven a estar pendientes de verificación.",
    ):
        _saved(
            case,
            "Expediente reabierto desde disco. Verifica sus referencias antes de usar los datos.",
        )


def cases_view(session, core, navigate, page_header, render_dataset, reader):
    store = CaseStore(core.state.directory)
    service = CaseService(store, core.state.status, reader)
    page_header(
        "Expedientes",
        "Una pregunta, un expediente.",
        "Organiza datasets, objetivos y notas. Retoma tu investigación después de cerrar.",
        "El expediente guarda referencias y texto local, no otra copia de tus barras. Cada apertura distingue disponibilidad de integridad; verifica los datos con su perfil original.",
    )
    if st.session_state.pop("case_clear_new", False):
        for name in ("title", "objective", "notes"):
            st.session_state.pop("case_new_" + name, None)
    if message := st.session_state.pop("case_flash", None):
        st.success(message)
    new_case_form(store)
    cases = store.list()
    if not cases:
        st.info(
            "Todavía no hay expedientes. Crea el primero para guardar una pregunta y sus referencias."
        )
        return
    labels = {
        case.case_id: f"{case.title} · {'Archivado' if case.status == 'archived' else 'Activo'} · {len(case.datasets)}/4 datasets"
        for case in cases
    }
    if pending := st.session_state.pop("pending_case_selected", None):
        st.session_state.case_selected = pending
    if st.session_state.get("case_selected") not in labels:
        st.session_state.case_selected = cases[0].case_id
    selected = st.selectbox(
        "Expediente guardado", list(labels), format_func=labels.get, key="case_selected"
    )
    case = store.get(selected)
    st.caption(
        f"Identidad del expediente: {case.case_id} · Revisión {case.revision} · Guardado: {case.updated_at}"
    )
    edit_case_form(store, case)
    if st.button("Abrir Laboratorio"):
        st.session_state.lab_pending_case = case.case_id
        navigate("Laboratorio")
    st.subheader(f"Datasets vinculados · {len(case.datasets)}/4")
    st.caption(
        "Guarda las ediciones antes de cambiar asociaciones. Desvincular conserva el dataset y los trabajos originales."
    )
    if st.button("Elegir datasets en Mis datos"):
        navigate("Datos")
    if not case.datasets:
        st.info(
            "Este expediente aún no tiene datasets. Vincula uno desde Mis datos después de verificarlo."
        )
    verifications = st.session_state.setdefault("case_verifications", {})
    failures = st.session_state.setdefault("case_failures", {})
    for ref in case.datasets:
        key = ":".join(ref.identity)
        resolution = service.resolve(*ref.identity, session.profile)
        if resolution.job is None:
            verifications.pop(key, None)
        with st.container(border=True):
            st.subheader(ref.ticker)
            st.text(
                f"{ref.provider} · {ref.start_date} → {ref.end_date} · Diario · Ajustado: {'sí' if ref.adjusted else 'no'}"
            )
            st.caption(
                f"Destino: {ref.destination_fingerprint[:12]} · Extracción: {ref.extraction_id[:12]}"
            )
            if key in verifications and resolution.job is not None:
                st.success(f"Verificado en esta apertura · {verifications[key]}")
            elif key in failures and resolution.job is not None:
                st.warning(failures[key])
            else:
                st.info(resolution.message)
            st.caption(
                f"Referencia vinculada: {ref.linked_at}. Su verificación histórica no certifica la integridad actual."
            )
            if st.button(
                "Abrir y verificar datos",
                key="case_open_" + key,
                disabled=resolution.job is None,
            ):
                verifications.pop(key, None)
                failures.pop(key, None)
                st.session_state.pop("case_preview", None)
                try:
                    with st.spinner("Verificando con el lector canónico…"):
                        dataset, job = service.open(*ref.identity, session.profile)
                    verifications[key] = dataset.read_at
                    st.session_state.case_preview = (dataset, job)
                except CaseUnavailable as error:
                    failures[key] = str(error)
                st.rerun()
            if st.button("Desvincular del expediente", key="case_unlink_" + key):
                try:
                    updated = store.unlink(
                        case.case_id, st.session_state.case_edit_revision, *ref.identity
                    )
                except CaseError as error:
                    st.error(str(error))
                else:
                    _saved(
                        updated,
                        "Referencia desvinculada. Los datos originales se conservan.",
                    )
    st.download_button(
        "Exportar referencias JSON",
        export_case(case),
        file_name=f"expediente-{case.case_id}.json",
        mime="application/json",
    )
    st.caption(
        "Exportación técnica: no incluye nombre, objetivo, notas, barras, credenciales ni configuración local."
    )
    if preview := st.session_state.get("case_preview"):
        dataset, job = preview
        identity = dataset.destination_fingerprint, dataset.extraction_id
        if (
            session.profile is not None
            and job["profile"] == session.profile.public()
            and identity in {ref.identity for ref in case.datasets}
            and service.resolve(*identity, session.profile).job is not None
        ):
            st.divider()
            render_dataset(dataset, False, session.profile, job)


def link_from_library(session, core, entry, navigate, reader, disabled=False):
    store = CaseStore(core.state.directory)
    with st.expander("Añadir a expediente"):
        st.caption(
            "Se verificará de nuevo con el lector canónico antes de guardar la referencia. No se crea otra extracción."
        )
        active = [case for case in store.list() if case.status == "active"]
        if active:
            labels = {case.case_id: case.title for case in active}
            if st.session_state.get("case_link_target") not in labels:
                st.session_state.case_link_target = active[0].case_id
            chosen = st.selectbox(
                "Expediente de destino",
                list(labels),
                format_func=labels.get,
                key="case_link_target",
            )
            case = next(case for case in active if case.case_id == chosen)
            context = chosen, entry.key
            if st.session_state.get("case_link_context") != context:
                st.session_state.case_link_context = context
                st.session_state.case_link_revision = case.revision
            if st.session_state.case_link_revision != case.revision:
                st.warning(
                    "El expediente cambió. Actualiza la selección antes de vincular."
                )
                if st.button("Actualizar expediente de destino"):
                    st.session_state.case_link_revision = case.revision
                    st.rerun()
            if st.button(
                "Verificar y vincular al expediente", disabled=disabled, type="primary"
            ):
                try:
                    with st.spinner("Verificando el dataset antes de vincular…"):
                        updated = CaseService(store, core.state.status, reader).link(
                            chosen,
                            st.session_state.case_link_revision,
                            entry.job["profile"]["destination_fingerprint"],
                            entry.extraction_id,
                            session.profile,
                        )
                except CaseError as error:
                    st.error(str(error))
                else:
                    st.session_state.pending_case_selected = updated.case_id
                    st.session_state.case_link_context = None
                    st.session_state.case_flash = "Dataset vinculado y guardado. Su disponibilidad se comprueba en cada apertura."
                    navigate("Expedientes")
        else:
            st.info("Crea un expediente activo para asociar este dataset.")
        if st.button("Crear o abrir expedientes"):
            navigate("Expedientes")
