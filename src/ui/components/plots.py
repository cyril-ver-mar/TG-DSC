"""Plotly figures for TG/DTG/DSC (Layer 5). No Streamlit."""

from __future__ import annotations

from typing import Iterable, Optional, Sequence

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.core.models import ThermalCurve
from src.utils.i18n import t

PALETTE = ["#1f4e79", "#b45309", "#0f766e", "#9f1239", "#365314", "#6b21a8", "#44403c"]


def _length_ok(x: np.ndarray, y: Optional[np.ndarray]) -> bool:
    return y is not None and len(x) == len(y)


def overlay_figure(
    curves: Sequence[ThermalCurve],
    *,
    channel: str,
    invert_x: bool = False,
    x_range: Optional[tuple[float, float]] = None,
    y_range: Optional[tuple[float, float]] = None,
) -> go.Figure:
    fig = go.Figure()
    ylabel = {"tg": "Масса, %", "dtg": "ДТГ, %/мин", "dsc": "ДСК/ДТА"}[channel]
    for i, curve in enumerate(curves):
        y = {"tg": curve.mass_pct, "dtg": curve.dtg_per_min, "dsc": curve.heat_flow}[channel]
        if channel == "dsc":
            ylabel = "ДСК, мВт/мг" if curve.heat_flow_kind == "dsc" else "ДТА, мкВ/мг"
        fig.add_trace(
            go.Scatter(
                x=curve.temperature_c,
                y=y,
                mode="lines+markers" if curve.coarse_spacing else "lines",
                name=curve.sample_name,
                line=dict(color=PALETTE[i % len(PALETTE)], width=2),
            )
        )
    fig.update_layout(
        xaxis_title=t("plot_x_temp"),
        yaxis_title=ylabel,
        legend=dict(orientation="h", y=-0.2),
        margin=dict(l=50, r=20, t=30, b=60),
        uirevision="overlay",
        template="plotly_white",
        height=460,
    )
    if invert_x:
        fig.update_xaxes(autorange="reversed")
    if x_range:
        fig.update_xaxes(range=list(x_range))
    if y_range:
        fig.update_yaxes(range=list(y_range))
    return fig


def workspace_figure(
    curve: ThermalCurve,
    *,
    invert_x: bool = False,
    show_tg: bool = True,
    show_dtg: bool = True,
    show_dsc: bool = True,
    baseline: Optional[np.ndarray] = None,
    corrected: Optional[np.ndarray] = None,
    preview: Optional[np.ndarray] = None,
    fit: Optional[np.ndarray] = None,
    components: Optional[dict] = None,
    vlines: Optional[Iterable[float]] = None,
) -> go.Figure:
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    x = curve.temperature_c
    mode = "lines+markers" if curve.coarse_spacing else "lines"
    if show_tg:
        fig.add_trace(
            go.Scatter(x=x, y=curve.mass_pct, name=t("trace_tg"), mode=mode, line=dict(color="#1f4e79")),
            secondary_y=False,
        )
    if show_dtg:
        fig.add_trace(
            go.Scatter(
                x=x,
                y=curve.dtg_per_min,
                name=t("trace_dtg"),
                mode=mode,
                line=dict(color="#0f766e", dash="dot"),
            ),
            secondary_y=True,
        )
    dsc_name = "ДСК, мВт/мг" if curve.heat_flow_kind == "dsc" else "ДТА, мкВ/мг"
    if show_dsc:
        fig.add_trace(
            go.Scatter(x=x, y=curve.heat_flow, name=dsc_name, mode=mode, line=dict(color="#b45309")),
            secondary_y=True,
        )
    if _length_ok(x, baseline):
        fig.add_trace(
            go.Scatter(x=x, y=baseline, name=t("trace_baseline"), line=dict(color="#44403c", dash="dash")),
            secondary_y=True,
        )
    if _length_ok(x, corrected):
        fig.add_trace(
            go.Scatter(x=x, y=corrected, name=t("trace_corrected"), line=dict(color="#9f1239")),
            secondary_y=True,
        )
    if _length_ok(x, preview):
        fig.add_trace(
            go.Scatter(x=x, y=preview, name=t("trace_preview"), line=dict(color="#6b21a8", dash="dot")),
            secondary_y=True,
        )
    if _length_ok(x, fit):
        fig.add_trace(
            go.Scatter(x=x, y=fit, name=t("trace_fit"), line=dict(color="#365314", width=2)),
            secondary_y=True,
        )
    if components:
        for i, (name, y) in enumerate(components.items()):
            arr = np.asarray(y, dtype=float)
            if _length_ok(x, arr):
                fig.add_trace(
                    go.Scatter(
                        x=x,
                        y=arr,
                        name=str(name),
                        line=dict(color=PALETTE[(i + 2) % len(PALETTE)], width=1.2),
                    ),
                    secondary_y=True,
                )
    if vlines:
        for xv in vlines:
            fig.add_vline(x=float(xv), line_width=1, line_dash="dot", line_color="#78716c")
    fig.update_layout(
        xaxis_title=t("plot_x_temp"),
        legend=dict(orientation="h", y=-0.22),
        margin=dict(l=50, r=50, t=30, b=70),
        uirevision=f"workspace-{curve.sample_id}",
        template="plotly_white",
        height=500,
    )
    fig.update_yaxes(title_text="Масса, %", secondary_y=False)
    fig.update_yaxes(title_text="ДТГ / тепловой поток", secondary_y=True)
    if invert_x:
        fig.update_xaxes(autorange="reversed")
    return fig
