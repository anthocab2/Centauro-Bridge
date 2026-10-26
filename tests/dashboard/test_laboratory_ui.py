from dataclasses import asdict

import pytest
from streamlit.testing.v1 import AppTest

from centauro_atlas_bridge.dashboard import app
from centauro_atlas_bridge.dashboard.laboratory import derived_frame, normalized_chart
from centauro_atlas_bridge.reading.canonical import ReadingError, reconstruct
from centauro_atlas_bridge.research.lab_demo import demo_analysis
from centauro_atlas_bridge.research.laboratory import AnalysisStore
from centauro_atlas_bridge.research.store import CaseStore
from tests.dashboard.test_app import button
from tests.dashboard.test_cases_ui import create_case, setup_ui
from tests.reading.test_canonical import evidence, row


def lab_ui(tmp_path, monkeypatch):
    at, core, entry = setup_ui(tmp_path, monkeypatch)
    dataset = reconstruct(*evidence([[[row(2)]]]))
    calls = []

    def reader(*_):
        calls.append("read")
        return dataset

    monkeypatch.setattr(app, "read_extraction", reader)
    create_case(at)
    button(at, "Elegir datasets en Mis datos").click().run()
    button(at, "Verificar y vincular al expediente").click().run()
    button(at, "Abrir Laboratorio").click().run()
    assert not at.exception and not at.error
    calls.clear()
    return at, core, entry, calls


def test_single_real_contract_bar_compute_save_history_new_session_no_jobs(
    tmp_path, monkeypatch
):
    at, core, entry, calls = lab_ui(tmp_path, monkeypatch)
    at.run()
    assert calls == []
    button(at, "Calcular análisis").click().run()
    assert calls == ["read"] and not at.error and not at.exception
    assert [m.value for m in at.metric] == ["No calculable"] * 3
    at.run()
    assert calls == ["read"]
    button(at, "Guardar análisis").click().run()
    assert any("guardado en este equipo" in s.value for s in at.success)
    case = CaseStore(tmp_path).list()[0]
    history = AnalysisStore(tmp_path).history(case.case_id)
    assert len(history) == 1
    button(at, "Reabrir análisis guardado").click().run()
    assert any("Histórico, requiere revalidar" in w.value for w in at.warning)
    assert not any("lecturas canónicas nuevas" in s.value for s in at.success)
    assert calls == ["read"]
    fresh = AppTest.from_file(entry, default_timeout=20).run()
    fresh.radio(key="section").set_value("Laboratorio").run()
    assert button(fresh, "Calcular análisis").disabled
    button(fresh, "Reabrir análisis guardado").click().run()
    assert not fresh.exception and not fresh.error
    assert any("Histórico, requiere revalidar" in w.value for w in fresh.warning)
    assert [m.value for m in fresh.metric] == ["No calculable"] * 3
    assert AnalysisStore(tmp_path).history(case.case_id) == history
    assert core.starts == 1 and core.resumes == 0


def test_demo_explicit_synthetic_no_save_and_same_graph_table_data(
    tmp_path, monkeypatch
):
    at, core, _, calls = lab_ui(tmp_path, monkeypatch)
    button(at, "Ver demo de dos series sintéticas").click().run()
    assert not at.exception and not at.error
    assert any("DEMO / DATOS SINTÉTICOS" in w.value for w in at.warning)
    assert not any(b.label == "Guardar análisis" for b in at.button)
    assert calls == [] and core.starts == 1
    assert "-1.00%" in [m.value for m in at.metric]
    result = demo_analysis()
    frame = derived_frame(result)
    assert at.dataframe[0].value.equals(frame)
    chart = normalized_chart(frame)
    assert list(chart.data[0].y) == pytest.approx([100, 110, 99])
    assert list(chart.data[1].y) == [100, 100, 100]
    assert list(chart.data[0].x) == list(
        frame[frame.Serie == "DEMO-A · 1"]["Fecha de sesión"]
    )
    button(at, "Volver a mis expedientes").click().run()
    assert not any("DEMO /" in w.value for w in at.warning)


def test_error_clears_old_result_archived_empty_and_navigation(tmp_path, monkeypatch):
    at, _, _, calls = lab_ui(tmp_path, monkeypatch)
    button(at, "Calcular análisis").click().run()
    assert len(at.metric) == 3

    def failed(*_):
        raise ReadingError("read_failed")

    monkeypatch.setattr(app, "read_extraction", failed)
    button(at, "Calcular análisis").click().run()
    assert at.error and not at.metric and not at.exception
    assert not any(b.label == "Guardar análisis" for b in at.button)
    at.multiselect(key="lab_inputs").set_value([]).run()
    assert button(at, "Calcular análisis").disabled
    case_store = CaseStore(tmp_path)
    case = case_store.list()[0]
    case_store.update(
        case.case_id,
        case.revision,
        title=case.title,
        objective=case.objective,
        notes=case.notes,
        status="archived",
    )
    at.run()
    assert button(at, "Calcular análisis").disabled
    assert any("archivado" in i.value for i in at.info)
    before = asdict(case_store.get(case.case_id))
    at.radio(key="section").set_value("Expedientes").run()
    at.radio(key="section").set_value("Laboratorio").run()
    assert not at.metric and len(calls) == 1
    assert asdict(case_store.get(case.case_id)) == before
