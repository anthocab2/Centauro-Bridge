from datetime import date

import pytest

from centauro_atlas_bridge.dashboard.demo import demo_dataset
from centauro_atlas_bridge.dashboard.presentation import dataset_frame, price_chart


def test_table_and_chart_share_exact_filtered_dataset():
    dataset = demo_dataset()
    frame = dataset_frame(dataset, date(2026, 10, 5), date(2026, 10, 9))
    chart = price_chart(frame)
    assert len(frame) == 5
    assert list(chart.data[0].x) == list(frame["Fecha (UTC)"])
    assert list(chart.data[1].x) == list(frame["Fecha (UTC)"])
    for name, column in [
        ("open", "Apertura"),
        ("high", "Máximo"),
        ("low", "Mínimo"),
        ("close", "Cierre"),
    ]:
        assert list(getattr(chart.data[0], name)) == list(frame[column])
    assert list(chart.data[1].y) == list(frame["Volumen"])
    assert set(frame["Extracción"]) == {dataset.extraction_id}
    assert set(frame["Activo"]) == {"DEMO"}


def test_filter_without_bars_does_not_fill_gaps():
    frame = dataset_frame(demo_dataset(), date(2026, 10, 3), date(2026, 10, 4))
    assert frame.empty
    assert len(price_chart(frame).data[0].x) == 0


@pytest.mark.parametrize("kind", ["Velas", "Línea"])
def test_single_bar_labels_the_observed_utc_instant_without_inventing_ticks(kind):
    frame = dataset_frame(demo_dataset(), date(2026, 10, 5), date(2026, 10, 5))
    chart = price_chart(frame, kind)
    assert len(frame) == 1
    assert list(chart.layout.xaxis2.tickvals) == list(frame["Fecha (UTC)"])
    assert chart.layout.xaxis2.ticktext[0].endswith("UTC")
    assert len(chart.data[0].x) == len(chart.data[1].y) == 1


@pytest.mark.parametrize("start,end", [(5, 9), (3, 4)])
def test_line_and_volume_keep_filtered_values_including_empty_selection(start, end):
    frame = dataset_frame(demo_dataset(), date(2026, 10, start), date(2026, 10, end))
    chart = price_chart(frame, "Línea")
    assert list(chart.data[0].x) == list(frame["Fecha (UTC)"])
    assert list(chart.data[0].y) == list(frame["Cierre"])
    assert list(chart.data[1].x) == list(frame["Fecha (UTC)"])
    assert list(chart.data[1].y) == list(frame["Volumen"])
    assert all(timestamp.tzinfo is not None for timestamp in chart.data[0].x)
