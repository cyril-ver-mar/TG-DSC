"""Plotly figures for TG/DTG/DSC (Layer 5). No Streamlit."""

from __future__ import annotations

from typing import Iterable, Optional, Sequence

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.core.analysis import tangent_segment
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
    dsc_diag: Optional[dict] = None,
    tg_diag: Optional[dict] = None,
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
    heat = curve.heat_flow
    if dsc_diag and dsc_diag.get("heat_flow") is not None:
        heat = np.asarray(dsc_diag["heat_flow"], dtype=float)
    if show_dsc:
        fig.add_trace(
            go.Scatter(x=x, y=heat, name=dsc_name, mode=mode, line=dict(color="#b45309")),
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
                        fill="tozeroy",
                        opacity=0.35,
                        line=dict(color=PALETTE[(i + 2) % len(PALETTE)], width=1.2),
                    ),
                    secondary_y=True,
                )
    if dsc_diag:
        _add_dsc_diagnostics(fig, curve, dsc_diag)
    if tg_diag:
        _add_tg_diagnostics(fig, curve, tg_diag)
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


def _add_dsc_diagnostics(fig: go.Figure, curve: ThermalCurve, diag: dict) -> None:
    peak = diag.get("peak") or {}
    heat = np.asarray(diag.get("heat_flow", curve.heat_flow), dtype=float)
    base = np.asarray(diag.get("baseline", np.zeros_like(heat)), dtype=float)
    t = np.asarray(curve.temperature_c, dtype=float)
    t0 = float(peak.get("bound_left_c", t.min()))
    t1 = float(peak.get("bound_right_c", t.max()))
    mask = (t >= min(t0, t1)) & (t <= max(t0, t1))
    if np.count_nonzero(mask) >= 2:
        fig.add_trace(
            go.Scatter(
                x=np.concatenate([t[mask], t[mask][::-1]]),
                y=np.concatenate([heat[mask], base[mask][::-1]]),
                fill="toself",
                fillcolor="rgba(180,83,9,0.18)",
                line=dict(width=0),
                name="Площадь пика",
                hoverinfo="skip",
            ),
            secondary_y=True,
        )
    span = 0.18 * max(t1 - t0, 10.0)
    for key_x, key_y, key_s, name in (
        ("left_inflection_c", "left_inflection_y", "left_slope", "Касательная слева"),
        ("right_inflection_c", "right_inflection_y", "right_slope", "Касательная справа"),
    ):
        if peak.get(key_x) is None:
            continue
        xs, ys = tangent_segment(
            float(peak[key_x]),
            float(peak.get(key_y, 0.0)),
            float(peak.get(key_s, 0.0)),
            float(peak[key_x]) - span,
            float(peak[key_x]) + span,
        )
        fig.add_trace(
            go.Scatter(x=xs, y=ys, name=name, line=dict(color="#9f1239", dash="dash", width=1.4)),
            secondary_y=True,
        )
    fig.add_trace(
        go.Scatter(
            x=[peak.get("t_onset_c"), peak.get("t_peak_c"), peak.get("t_endset_c")],
            y=[peak.get("onset_y"), peak.get("peak_y"), peak.get("endset_y")],
            mode="markers",
            name="Онсет / пик / эндсет",
            marker=dict(size=9, color="#9f1239"),
        ),
        secondary_y=True,
    )
    fig.add_annotation(
        x=float(peak.get("t_onset_c", t.min())),
        y=float(peak.get("onset_y", 0.0)),
        text=f"онсет {float(peak.get('t_onset_c', float('nan'))):.1f} °C",
        showarrow=True,
        arrowhead=0,
        ax=-50,
        ay=30,
        font=dict(color="#9f1239", size=11),
        yref="y2",
    )
    fig.add_annotation(
        x=float(peak.get("t_peak_c", t.mean())),
        y=float(peak.get("peak_y", 0.0)),
        text=f"пик {float(peak.get('t_peak_c', float('nan'))):.1f} °C",
        showarrow=True,
        arrowhead=0,
        ax=0,
        ay=-36,
        font=dict(color="#9f1239", size=11),
        yref="y2",
    )
    fig.add_annotation(
        x=float(peak.get("t_endset_c", t.max())),
        y=float(peak.get("endset_y", 0.0)),
        text=f"эндсет {float(peak.get('t_endset_c', float('nan'))):.1f} °C",
        showarrow=True,
        arrowhead=0,
        ax=55,
        ay=28,
        font=dict(color="#9f1239", size=11),
        yref="y2",
    )
    unit = "Дж/г" if (diag.get("integral") or {}).get("unit") == "J/g" else "мкВ·с/мг"
    area = (diag.get("integral") or {}).get("area", peak.get("area"))
    if area is not None:
        fig.add_annotation(
            x=float(peak.get("t_peak_c", t.mean())),
            y=float(peak.get("peak_y", np.nanmax(heat))),
            text=f"ΔH = {float(area):.4g} {unit}",
            showarrow=False,
            yshift=58,
            xshift=70,
            font=dict(color="#9f1239"),
            yref="y2",
        )


def _add_tg_diagnostics(fig: go.Figure, curve: ThermalCurve, diag: dict) -> None:
    t = np.asarray(curve.temperature_c, dtype=float)
    t0 = float(diag.get("bound_left_c", t.min()))
    t1 = float(diag.get("bound_right_c", t.max()))
    xs = np.array([t0, t1], dtype=float)
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=diag.get("pre_intercept", 0.0) + diag.get("pre_slope", 0.0) * xs,
            name="Касательная до ступени",
            line=dict(color="#1f4e79", dash="dash"),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=diag.get("post_intercept", 0.0) + diag.get("post_slope", 0.0) * xs,
            name="Касательная после ступени",
            line=dict(color="#1f4e79", dash="dot"),
        ),
        secondary_y=False,
    )
    mid_x = float(diag.get("t_mid_c", 0.5 * (t0 + t1)))
    xs_m, ys_m = tangent_segment(
        mid_x,
        float(diag.get("mid_y", 0.0)),
        float(diag.get("mid_slope", 0.0)),
        t0,
        t1,
    )
    fig.add_trace(
        go.Scatter(x=xs_m, y=ys_m, name="Касательная макс. крутизны", line=dict(color="#9f1239", dash="dash")),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=[diag.get("t_onset_c"), diag.get("t_endset_c")],
            y=[diag.get("onset_y"), diag.get("endset_y")],
            mode="markers",
            name="Онсет / эндсет ТГ",
            marker=dict(size=9, color="#1f4e79"),
        ),
        secondary_y=False,
    )
    fig.add_annotation(
        x=float(diag.get("t_onset_c", t0)),
        y=float(diag.get("onset_y", 100.0)),
        text=f"ТГ онсет {float(diag.get('t_onset_c', float('nan'))):.1f} °C",
        showarrow=True,
        arrowhead=0,
        ax=-90,
        ay=-40,
        font=dict(color="#1f4e79", size=11),
    )
    fig.add_annotation(
        x=float(diag.get("t_endset_c", t1)),
        y=float(diag.get("endset_y", 50.0)),
        text=f"ТГ эндсет {float(diag.get('t_endset_c', float('nan'))):.1f} °C",
        showarrow=True,
        arrowhead=0,
        ax=70,
        ay=-28,
        font=dict(color="#1f4e79", size=11),
    )
    fig.add_annotation(
        x=float(t.min() + 0.18 * (t.max() - t.min())),
        y=float(np.nanmax(curve.mass_pct)),
        text=(
            f"Δm = {float(diag.get('delta_m_pct', 0.0)):.2f} %; "
            f"остаток {float(diag.get('residual_mass_pct', 0.0)):.2f} %"
        ),
        showarrow=False,
        yshift=-18,
        font=dict(color="#1f4e79"),
    )


def deconvolution_figure(
    curve: ThermalCurve,
    *,
    observed: np.ndarray,
    fit: Optional[np.ndarray] = None,
    components: Optional[dict] = None,
    invert_x: bool = False,
    ylabel: str = "Сигнал",
) -> go.Figure:
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.72, 0.28],
        vertical_spacing=0.08,
    )
    x = np.asarray(curve.temperature_c, dtype=float)
    y = np.asarray(observed, dtype=float)
    mode = "lines+markers" if curve.coarse_spacing else "lines"
    fig.add_trace(
        go.Scatter(x=x, y=y, name="Наблюдаемая", mode=mode, line=dict(color="#1f4e79")),
        row=1,
        col=1,
    )
    if fit is not None and len(fit) == len(x):
        fig.add_trace(
            go.Scatter(x=x, y=fit, name=t("trace_fit"), line=dict(color="#365314", width=2)),
            row=1,
            col=1,
        )
        residual = y - np.asarray(fit, dtype=float)
        fig.add_trace(
            go.Scatter(x=x, y=residual, name="Остаток", line=dict(color="#9f1239")),
            row=2,
            col=1,
        )
    if components:
        for i, (name, comp) in enumerate(components.items()):
            arr = np.asarray(comp, dtype=float)
            if len(arr) != len(x):
                continue
            label = f"{i + 1}: {name}"
            fig.add_trace(
                go.Scatter(
                    x=x,
                    y=arr,
                    name=label,
                    fill="tozeroy",
                    opacity=0.4,
                    line=dict(color=PALETTE[(i + 2) % len(PALETTE)], width=1.2),
                ),
                row=1,
                col=1,
            )
            peak_i = int(np.nanargmax(np.abs(arr)))
            fig.add_annotation(
                x=float(x[peak_i]),
                y=float(arr[peak_i]),
                text=str(i + 1),
                showarrow=False,
                yshift=10,
                row=1,
                col=1,
            )
    fig.update_layout(
        legend=dict(orientation="h", y=-0.18),
        margin=dict(l=50, r=20, t=30, b=70),
        template="plotly_white",
        height=620,
        uirevision=f"fit-{curve.sample_id}",
    )
    fig.update_xaxes(title_text=t("plot_x_temp"), row=2, col=1)
    fig.update_yaxes(title_text=ylabel, row=1, col=1)
    fig.update_yaxes(title_text="Остаток", row=2, col=1)
    if invert_x:
        fig.update_xaxes(autorange="reversed")
    return fig
