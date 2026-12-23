"""Preview / apply blank subtraction and mass normalization (Layer 4)."""

from __future__ import annotations

from typing import Any, Dict, Optional

from src.core.models import ThermalCurve
from src.core.preprocess import apply_preprocess


def preview_preprocess(
    sample: ThermalCurve,
    *,
    blank: Optional[ThermalCurve] = None,
    subtract_tg: bool = False,
    subtract_heat: bool = False,
    normalize_mass: bool = False,
    t_ref_c: Optional[float] = None,
) -> Dict[str, Any]:
    processed = apply_preprocess(
        sample,
        blank=blank,
        subtract_tg=subtract_tg,
        subtract_heat=subtract_heat,
        normalize_mass=normalize_mass,
        t_ref_c=t_ref_c,
    )
    return {
        "sample_id": sample.sample_id,
        "curve": processed.to_serializable(),
        "settings": {
            "blank_id": None if blank is None else blank.sample_id,
            "subtract_tg": subtract_tg,
            "subtract_heat": subtract_heat,
            "normalize_mass": normalize_mass,
            "t_ref_c": t_ref_c,
        },
    }
