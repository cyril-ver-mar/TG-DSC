"""Shared fixtures and synthetic NETZSCH / peak builders."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from src.core.models import ThermalCurve
from src.core.parser import parse_netzsch_file

FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def sample_ag() -> ThermalCurve:
    return parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")


@pytest.fixture
def sample_pvt() -> ThermalCurve:
    return parse_netzsch_file(FIXTURES / "sample_PVT.txt")


def gaussian(x: np.ndarray, height: float, center: float, sigma: float) -> np.ndarray:
    return height * np.exp(-0.5 * ((x - center) / sigma) ** 2)


def write_calibrated_dsc(path: Path, *, exo: str = "+1") -> Path:
    """Fine-grid calibrated DSC with a known Gaussian peak."""
    time_min = np.linspace(0.0, 20.0, 401)
    temp = 40.0 + 8.0 * time_min  # 8 K/min
    # peak at t=10 min → T=120 °C, height 2 mW/mg, sigma 0.6 min
    heat = gaussian(time_min, 2.0, 10.0, 0.6)
    mass = np.full_like(time_min, 100.0)
    dtg = np.zeros_like(time_min)
    sens = np.full_like(time_min, 12.5)
    lines = [
        "#FORMAT:NETZSCH5",
        "#DECIMAL:POINT",
        "#SEPARATOR:SEMICOLON",
        "#MTYPE:DSC",
        f"#EXO:{exo}",
        "#SAMPLE MASS /mg:10.0",
        "#INSTRUMENT:synthetic",
        "##Temp./°C;Time/min;DSC/(mW/mg);Mass/%;DTG/(%/min);Sensit./(uV/mW)",
    ]
    for i in range(time_min.size):
        lines.append(
            f"{temp[i]:.5f};{time_min[i]:.5f};{heat[i]:.8e};{mass[i]:.5f};{dtg[i]:.5f};{sens[i]:.5f}"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def make_curve_from_arrays(
    temperature: np.ndarray,
    time_min: np.ndarray,
    heat: np.ndarray,
    mass: np.ndarray,
    *,
    kind: str = "dsc",
    sensitivity: float = 10.0,
    exo: str = "+1",
) -> ThermalCurve:
    dtg = np.gradient(mass, time_min)
    return ThermalCurve(
        temperature_c=np.asarray(temperature, dtype=float),
        time_min=np.asarray(time_min, dtype=float),
        heat_flow=np.asarray(heat, dtype=float),
        mass_pct=np.asarray(mass, dtype=float),
        dtg_per_min=np.asarray(dtg, dtype=float),
        sensitivity=np.full_like(temperature, sensitivity, dtype=float),
        heat_flow_kind=kind,
        heat_flow_unit="mW/mg" if kind == "dsc" else "uV/mg",
        metadata={"EXO": exo, "SAMPLE MASS /mg": "10"},
        median_delta_t_c=float(np.median(np.diff(temperature))),
    )
