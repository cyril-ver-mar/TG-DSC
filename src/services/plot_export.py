"""Publication figures via Matplotlib Agg — never Kaleido (Layer 4)."""

from __future__ import annotations

import io
from typing import Iterable, Literal, Optional, Sequence

ExportFormat = Literal["png", "tif", "svg"]

_MIME = {
    "png": "image/png",
    "tif": "image/tiff",
    "svg": "image/svg+xml",
}
_EXT = {"png": "png", "tif": "tif", "svg": "svg"}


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
) -> bytes:
    """Render named traces ``{x, y, name, color?}`` to PNG / TIFF / SVG."""
    import matplotlib

    matplotlib.use("Agg", force=True)
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(max(1.0, width_in), max(1.0, height_in)), dpi=max(72, int(dpi)))
    for tr in traces:
        x = list(tr.get("x") or [])
        y = list(tr.get("y") or [])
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
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if invert_x:
        ax.invert_xaxis()
    ax.grid(True, which="major", linewidth=0.5, alpha=0.7)
    handles, labels = ax.get_legend_handles_labels()
    if labels:
        ax.legend(frameon=False)
    fig.tight_layout()
    buf = io.BytesIO()
    save_fmt = "tiff" if fmt == "tif" else fmt
    fig.savefig(buf, format=save_fmt, dpi=max(72, int(dpi)), facecolor="white")
    plt.close(fig)
    return buf.getvalue()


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
