"""Publication figures via Matplotlib Agg — never Kaleido (Layer 4)."""

from __future__ import annotations

import io
from typing import Literal, Optional, Sequence

ExportFormat = Literal["png", "tif", "svg"]

_MIME = {
    "png": "image/png",
    "tif": "image/tiff",
    "svg": "image/svg+xml",
}
_EXT = {"png": "png", "tif": "tif", "svg": "svg"}


def _save(fig, fmt: ExportFormat, dpi: int) -> bytes:
    import matplotlib.pyplot as plt

    buf = io.BytesIO()
    save_fmt = "tiff" if fmt == "tif" else fmt
    fig.savefig(buf, format=save_fmt, dpi=max(72, int(dpi)), facecolor="white")
    plt.close(fig)
    return buf.getvalue()


def figure_bytes(
    traces: Sequence[dict],
    *,
    fmt: ExportFormat = "png",
    xlabel: str = "Температура, °C",
    ylabel: str = "",
    title: str = "",
    width_in: float = 8.0,
    height_in: float = 5.0,
    dpi: int = 300,
    invert_x: bool = False,
    font_size: float = 11.0,
    show_legend: bool = True,
    diagnostics: Optional[dict] = None,
) -> bytes:
    """Render named traces ``{x, y, name, color?}`` to PNG / TIFF / SVG."""
    import matplotlib

    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": float(font_size)})
    fig, ax = plt.subplots(figsize=(max(1.0, width_in), max(1.0, height_in)), dpi=max(72, int(dpi)))
    for tr in traces:
        x = [] if tr.get("x") is None else list(tr.get("x"))
        y = [] if tr.get("y") is None else list(tr.get("y"))
        if not x or not y or len(x) != len(y):
            continue
        ax.plot(
            x,
            y,
            label=tr.get("name"),
            color=tr.get("color"),
            lw=float(tr.get("lw") or 1.6),
            linestyle=tr.get("ls") or "-",
        )
    if diagnostics:
        _draw_diagnostics_mpl(ax, diagnostics)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if invert_x:
        ax.invert_xaxis()
    ax.grid(True, which="major", linewidth=0.5, alpha=0.7)
    handles, labels = ax.get_legend_handles_labels()
    if show_legend and labels:
        ax.legend(frameon=False)
    fig.tight_layout()
    return _save(fig, fmt, dpi)


def dual_axis_figure_bytes(
    *,
    x: Sequence[float],
    mass: Sequence[float],
    right_traces: Sequence[dict],
    fmt: ExportFormat = "png",
    xlabel: str = "T, °C",
    left_ylabel: str = "Масса, %",
    right_ylabel: str = "ДСК/ДТА, ДТГ",
    title: str = "",
    width_in: float = 8.0,
    height_in: float = 5.0,
    dpi: int = 300,
    font_size: float = 11.0,
    show_legend: bool = True,
    invert_x: bool = False,
    annotations: Optional[Sequence[dict]] = None,
) -> bytes:
    """Dual-axis publication figure: TG on the left, DSC/DTG on the right."""
    import matplotlib

    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": float(font_size)})
    fig, ax_l = plt.subplots(figsize=(max(1.0, width_in), max(1.0, height_in)), dpi=max(72, int(dpi)))
    ax_r = ax_l.twinx()
    ax_l.plot(list(x), list(mass), color="#1f4e79", lw=1.8, label="ТГ")
    for tr in right_traces:
        rx = list(x) if tr.get("x") is None else list(tr.get("x"))
        ry = [] if tr.get("y") is None else list(tr.get("y"))
        if not ry or len(rx) != len(ry):
            continue
        ax_r.plot(
            rx,
            ry,
            label=tr.get("name"),
            color=tr.get("color"),
            lw=float(tr.get("lw") or 1.5),
            linestyle=tr.get("ls") or "-",
        )
    if annotations:
        for ann in annotations:
            ax_l.axvline(float(ann["x"]), color="#78716c", ls=":", lw=0.9)
            ax_l.annotate(
                str(ann.get("text") or ""),
                xy=(float(ann["x"]), float(ann.get("y", max(mass) if len(mass) else 0))),
                xytext=(0, 8),
                textcoords="offset points",
                ha="center",
                fontsize=max(8.0, float(font_size) - 1),
            )
    ax_l.set_xlabel(xlabel)
    ax_l.set_ylabel(left_ylabel)
    ax_r.set_ylabel(right_ylabel)
    if title:
        ax_l.set_title(title)
    if invert_x:
        ax_l.invert_xaxis()
    ax_l.grid(True, which="major", linewidth=0.5, alpha=0.7)
    if show_legend:
        h1, l1 = ax_l.get_legend_handles_labels()
        h2, l2 = ax_r.get_legend_handles_labels()
        ax_l.legend(h1 + h2, l1 + l2, frameon=False)
    fig.tight_layout()
    return _save(fig, fmt, dpi)


def _draw_diagnostics_mpl(ax, diagnostics: dict) -> None:
    kind = diagnostics.get("kind")
    if kind == "dsc":
        peak = diagnostics.get("peak") or {}
        t = diagnostics.get("temperature_c")
        heat = diagnostics.get("heat_flow")
        base = diagnostics.get("baseline")
        if t is not None and heat is not None and base is not None:
            ax.plot(t, base, color="#44403c", ls="--", lw=1.2, label="Базовая линия")
            t0 = float(peak.get("bound_left_c", min(t)))
            t1 = float(peak.get("bound_right_c", max(t)))
            import numpy as np

            tt = np.asarray(t, dtype=float)
            mask = (tt >= min(t0, t1)) & (tt <= max(t0, t1))
            ax.fill_between(
                tt[mask],
                np.asarray(heat, dtype=float)[mask],
                np.asarray(base, dtype=float)[mask],
                color="#b45309",
                alpha=0.18,
                label="Площадь пика",
            )
        for x, y, slope, name in (
            (peak.get("left_inflection_c"), peak.get("left_inflection_y"), peak.get("left_slope"), "Касательная слева"),
            (peak.get("right_inflection_c"), peak.get("right_inflection_y"), peak.get("right_slope"), "Касательная справа"),
        ):
            if x is None:
                continue
            span = 12.0
            xs = [float(x) - span, float(x) + span]
            ys = [float(y) + float(slope or 0.0) * (xs[0] - float(x)), float(y) + float(slope or 0.0) * (xs[1] - float(x))]
            ax.plot(xs, ys, color="#9f1239", ls="--", lw=1.1, label=name)
        for x, y, text in (
            (peak.get("t_onset_c"), peak.get("onset_y"), "онсет"),
            (peak.get("t_peak_c"), peak.get("peak_y"), "пик"),
            (peak.get("t_endset_c"), peak.get("endset_y"), "эндсет"),
        ):
            if x is None:
                continue
            ax.scatter([x], [y], color="#9f1239", zorder=4)
            ax.annotate(f"{text} {float(x):.1f} °C", (float(x), float(y or 0.0)), textcoords="offset points", xytext=(0, 8), ha="center")
        integral = diagnostics.get("integral") or {}
        if integral.get("area") is not None:
            unit = "Дж/г" if integral.get("unit") == "J/g" else "мкВ·с/мг"
            ax.annotate(
                f"ΔH = {float(integral['area']):.4g} {unit}",
                xy=(float(peak.get("t_peak_c") or 0.0), float(peak.get("peak_y") or 0.0)),
                textcoords="offset points",
                xytext=(0, 22),
                ha="center",
                color="#9f1239",
            )
    elif kind == "tg":
        step = diagnostics.get("step") or {}
        t0 = float(step.get("bound_left_c", 0.0))
        t1 = float(step.get("bound_right_c", 1.0))
        xs = [t0, t1]
        ax.plot(
            xs,
            [step.get("pre_intercept", 0.0) + step.get("pre_slope", 0.0) * t0,
             step.get("pre_intercept", 0.0) + step.get("pre_slope", 0.0) * t1],
            color="#1f4e79",
            ls="--",
            label="Касательная до ступени",
        )
        ax.plot(
            xs,
            [step.get("post_intercept", 0.0) + step.get("post_slope", 0.0) * t0,
             step.get("post_intercept", 0.0) + step.get("post_slope", 0.0) * t1],
            color="#1f4e79",
            ls=":",
            label="Касательная после ступени",
        )
        mid = float(step.get("t_mid_c", 0.5 * (t0 + t1)))
        slope = float(step.get("mid_slope", 0.0))
        ymid = float(step.get("mid_y", 0.0))
        ax.plot(
            xs,
            [ymid + slope * (t0 - mid), ymid + slope * (t1 - mid)],
            color="#9f1239",
            ls="--",
            label="Касательная макс. крутизны",
        )
        for x, y, text in (
            (step.get("t_onset_c"), step.get("onset_y"), "онсет"),
            (step.get("t_endset_c"), step.get("endset_y"), "эндсет"),
        ):
            if x is None:
                continue
            ax.scatter([x], [y], color="#1f4e79", zorder=4)
            ax.annotate(f"{text} {float(x):.1f} °C", (float(x), float(y or 0.0)), textcoords="offset points", xytext=(0, -12), ha="center")
        ax.annotate(
            f"Δm = {float(step.get('delta_m_pct', 0.0)):.2f} %; остаток {float(step.get('residual_mass_pct', 0.0)):.2f} %",
            xy=(mid, ymid),
            textcoords="offset points",
            xytext=(0, -22),
            ha="center",
            color="#1f4e79",
        )


def mime_for(fmt: ExportFormat) -> str:
    return _MIME[fmt]


def ext_for(fmt: ExportFormat) -> str:
    return _EXT[fmt]


def plotly_traces_from_figure(fig) -> list[dict]:
    traces = []
    for tr in fig.data:
        x = list(tr.x) if getattr(tr, "x", None) is not None else []
        y = list(tr.y) if getattr(tr, "y", None) is not None else []
        traces.append(
            {
                "x": x,
                "y": y,
                "name": getattr(tr, "name", None),
                "color": getattr(getattr(tr, "line", None), "color", None),
            }
        )
    return traces
