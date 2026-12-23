"""Thermal-analysis domain models (Layer 2)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple
from uuid import uuid4

import numpy as np

Window = Tuple[float, float]


@dataclass
class ThermalCurve:
    """One NETZSCH measurement used across the pipeline."""

    temperature_c: np.ndarray
    time_min: np.ndarray
    heat_flow: np.ndarray
    mass_pct: np.ndarray
    dtg_per_min: np.ndarray
    sensitivity: np.ndarray
    heat_flow_kind: str  # "dsc" | "dta"
    heat_flow_unit: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    source_path: str = ""
    encoding: str = ""
    delimiter: str = ";"
    decimal: str = "."
    dtg_computed: bool = False
    dtg_dT: Optional[np.ndarray] = None
    coarse_spacing: bool = False
    median_delta_t_c: float = 0.0
    warnings: List[str] = field(default_factory=list)
    sample_id: str = field(default_factory=lambda: uuid4().hex[:10])

    @property
    def n_points(self) -> int:
        return int(np.asarray(self.temperature_c).size)

    @property
    def sample_name(self) -> str:
        raw = str(self.metadata.get("FILE") or self.metadata.get("SAMPLE") or self.source_path)
        return raw or self.sample_id

    @property
    def sample_mass_mg(self) -> Optional[float]:
        value = self.metadata.get("SAMPLE MASS /mg")
        try:
            return float(value) if value not in (None, "") else None
        except (TypeError, ValueError):
            return None

    @property
    def exo_sign(self) -> int:
        raw = str(self.metadata.get("EXO", "+1")).strip()
        if raw.startswith("-"):
            return -1
        return 1

    def copy(self) -> "ThermalCurve":
        return ThermalCurve(
            temperature_c=np.asarray(self.temperature_c, dtype=float).copy(),
            time_min=np.asarray(self.time_min, dtype=float).copy(),
            heat_flow=np.asarray(self.heat_flow, dtype=float).copy(),
            mass_pct=np.asarray(self.mass_pct, dtype=float).copy(),
            dtg_per_min=np.asarray(self.dtg_per_min, dtype=float).copy(),
            sensitivity=np.asarray(self.sensitivity, dtype=float).copy(),
            heat_flow_kind=self.heat_flow_kind,
            heat_flow_unit=self.heat_flow_unit,
            metadata=dict(self.metadata),
            source_path=self.source_path,
            encoding=self.encoding,
            delimiter=self.delimiter,
            decimal=self.decimal,
            dtg_computed=self.dtg_computed,
            dtg_dT=None if self.dtg_dT is None else np.asarray(self.dtg_dT, dtype=float).copy(),
            coarse_spacing=self.coarse_spacing,
            median_delta_t_c=self.median_delta_t_c,
            warnings=list(self.warnings),
            sample_id=self.sample_id,
        )

    def to_serializable(self) -> Dict[str, Any]:
        return {
            "temperature_c": np.asarray(self.temperature_c, dtype=float).tolist(),
            "time_min": np.asarray(self.time_min, dtype=float).tolist(),
            "heat_flow": np.asarray(self.heat_flow, dtype=float).tolist(),
            "mass_pct": np.asarray(self.mass_pct, dtype=float).tolist(),
            "dtg_per_min": np.asarray(self.dtg_per_min, dtype=float).tolist(),
            "sensitivity": np.asarray(self.sensitivity, dtype=float).tolist(),
            "heat_flow_kind": self.heat_flow_kind,
            "heat_flow_unit": self.heat_flow_unit,
            "metadata": self.metadata,
            "source_path": self.source_path,
            "encoding": self.encoding,
            "delimiter": self.delimiter,
            "decimal": self.decimal,
            "dtg_computed": self.dtg_computed,
            "dtg_dT": None if self.dtg_dT is None else np.asarray(self.dtg_dT, dtype=float).tolist(),
            "coarse_spacing": self.coarse_spacing,
            "median_delta_t_c": self.median_delta_t_c,
            "warnings": list(self.warnings),
            "sample_id": self.sample_id,
        }

    @classmethod
    def from_serializable(cls, payload: Dict[str, Any]) -> "ThermalCurve":
        dtg_dt = payload.get("dtg_dT")
        return cls(
            temperature_c=np.asarray(payload["temperature_c"], dtype=float),
            time_min=np.asarray(payload["time_min"], dtype=float),
            heat_flow=np.asarray(payload["heat_flow"], dtype=float),
            mass_pct=np.asarray(payload["mass_pct"], dtype=float),
            dtg_per_min=np.asarray(payload["dtg_per_min"], dtype=float),
            sensitivity=np.asarray(payload["sensitivity"], dtype=float),
            heat_flow_kind=str(payload.get("heat_flow_kind", "dta")),
            heat_flow_unit=str(payload.get("heat_flow_unit", "")),
            metadata=dict(payload.get("metadata") or {}),
            source_path=str(payload.get("source_path", "")),
            encoding=str(payload.get("encoding", "")),
            delimiter=str(payload.get("delimiter", ";")),
            decimal=str(payload.get("decimal", ".")),
            dtg_computed=bool(payload.get("dtg_computed", False)),
            dtg_dT=None if dtg_dt is None else np.asarray(dtg_dt, dtype=float),
            coarse_spacing=bool(payload.get("coarse_spacing", False)),
            median_delta_t_c=float(payload.get("median_delta_t_c", 0.0)),
            warnings=list(payload.get("warnings") or []),
            sample_id=str(payload.get("sample_id") or uuid4().hex[:10]),
        )


@dataclass
class PeakConfig:
    name: str
    center: float
    tolerance: float = 5.0
    sigma: float = 8.0
    amplitude: Optional[float] = None
    fraction: float = 0.5
    asymmetry: float = 0.1
    fix_center: bool = False
    fix_fwhm: bool = False
    uid: str = field(default_factory=lambda: uuid4().hex[:8])

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PeakConfig":
        payload = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        if not payload.get("uid"):
            payload["uid"] = uuid4().hex[:8]
        return cls(**payload)


@dataclass
class FitConstraints:
    enable_fix_fwhm: bool = False
    shared_sigma: bool = False
    sigma_min: float = 0.2
    sigma_max: float = 80.0


@dataclass
class BaselineSettings:
    method: str = "linear"
    left_window: Window = (40.0, 80.0)
    right_window: Window = (450.0, 490.0)
    poly_degree: int = 2
    rolling_window: int = 11
    asls_lam: float = 1e5
    asls_p: float = 0.01
    snip_iterations: Optional[int] = None
    subtract: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "method": self.method,
            "left_window": list(self.left_window),
            "right_window": list(self.right_window),
            "poly_degree": self.poly_degree,
            "rolling_window": self.rolling_window,
            "asls_lam": self.asls_lam,
            "asls_p": self.asls_p,
            "snip_iterations": self.snip_iterations,
            "subtract": self.subtract,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaselineSettings":
        left = data.get("left_window") or (40.0, 80.0)
        right = data.get("right_window") or (450.0, 490.0)
        return cls(
            method=str(data.get("method", "linear")),
            left_window=(float(left[0]), float(left[1])),
            right_window=(float(right[0]), float(right[1])),
            poly_degree=int(data.get("poly_degree", 2)),
            rolling_window=int(data.get("rolling_window", 11)),
            asls_lam=float(data.get("asls_lam", 1e5)),
            asls_p=float(data.get("asls_p", 0.01)),
            snip_iterations=data.get("snip_iterations"),
            subtract=bool(data.get("subtract", True)),
        )


BASELINE_METHODS: Sequence[str] = (
    "none",
    "linear",
    "polynomial",
    "asls",
    "snip",
    "rolling_median",
    "tangential",
    "spline",
    "bezier",
)

PEAK_MODELS: Sequence[str] = (
    "gaussian",
    "lorentzian",
    "voigt",
    "pseudovoigt",
    "fraser_suzuki",
)

SMOOTH_METHODS: Sequence[str] = (
    "none",
    "savgol",
    "median",
    "moving_average",
)
