"""One filtered frame feeds both the table and every plotted trace."""

from datetime import date

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from centauro_atlas_bridge.reading.canonical import CanonicalDataset

COLUMNS = [
    "Fecha (UTC)",
    "Apertura",
    "Máximo",
    "Mínimo",
    "Cierre",
    "Volumen",
    "Activo",
    "Proveedor",
    "Ajustado",
    "Extracción",
    "Páginas",
]


def dataset_frame(
    dataset: CanonicalDataset, start: date | None = None, end: date | None = None
) -> pd.DataFrame:
    rows = [
        [
            bar.timestamp,
            bar.open,
            bar.high,
            bar.low,
            bar.close,
            bar.volume,
            dataset.request.ticker,
            dataset.provider,
            dataset.request.adjusted,
            dataset.extraction_id,
            ", ".join(map(str, bar.pages)),
        ]
        for bar in dataset.bars
        if (start is None or bar.timestamp.date() >= start)
        and (end is None or bar.timestamp.date() <= end)
    ]
    frame = pd.DataFrame(rows, columns=COLUMNS)
    frame["Fecha (UTC)"] = pd.to_datetime(frame["Fecha (UTC)"], utc=True)
    return frame


def price_chart(frame: pd.DataFrame, kind: str = "Velas"):
    if kind not in {"Velas", "Línea"}:
        raise ValueError("Tipo de gráfico desconocido")
    chart = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.06,
        row_heights=[0.76, 0.24],
    )
    if kind == "Velas":
        price = go.Candlestick(
            x=frame["Fecha (UTC)"].tolist(),
            open=frame["Apertura"].tolist(),
            high=frame["Máximo"].tolist(),
            low=frame["Mínimo"].tolist(),
            close=frame["Cierre"].tolist(),
            increasing_line_color="#79AE60",
            increasing_fillcolor="#79AE60",
            decreasing_line_color="#B5A38A",
            decreasing_fillcolor="#B5A38A",
            name="OHLC · UTC",
        )
    else:
        price = go.Scatter(
            x=frame["Fecha (UTC)"].tolist(),
            y=frame["Cierre"].tolist(),
            mode="lines+markers",
            line={"color": "#79AE60", "width": 2},
            marker={"size": 4},
            connectgaps=False,
            name="Cierre · UTC",
            hovertemplate="%{x|%Y-%m-%d %H:%M} UTC<br>Cierre: %{y}<extra></extra>",
        )
    chart.add_trace(price, row=1, col=1)
    chart.add_trace(
        go.Bar(
            x=frame["Fecha (UTC)"].tolist(),
            y=frame["Volumen"].tolist(),
            marker_color="#91A18D",
            name="Volumen",
            hovertemplate="%{x|%Y-%m-%d %H:%M} UTC<br>Volumen: %{y}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    chart.update_layout(
        template="plotly_dark",
        height=400,
        margin={"l": 8, "r": 8, "t": 16, "b": 8},
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Segoe UI, Arial, sans-serif", "color": "#EEF3EA", "size": 12},
        hoverlabel={
            "bgcolor": "#1A2A20",
            "font_color": "#EEF3EA",
            "bordercolor": "#79AE60",
        },
        xaxis_rangeslider_visible=False,
    )
    chart.update_yaxes(
        gridcolor="#2E4032", zerolinecolor="#2E4032", automargin=True, nticks=5
    )
    chart.update_xaxes(
        gridcolor="#2E4032", tickfont_color="#A8B5A4", nticks=4, automargin=True
    )
    chart.update_yaxes(title_text="Precio", row=1, col=1)
    chart.update_yaxes(title_text="Volumen", row=2, col=1, nticks=3)
    chart.update_xaxes(title_text="Fecha · UTC", row=2, col=1)
    if len(frame) == 1:
        # A one-day extraction has one observed instant. Plotly's automatic
        # sub-millisecond ticks otherwise suggest a time interval we did not read.
        timestamp = frame["Fecha (UTC)"].iloc[0]
        chart.update_xaxes(
            tickmode="array",
            tickvals=[timestamp],
            ticktext=[timestamp.strftime("%Y-%m-%d<br>%H:%M UTC")],
        )
    return chart
