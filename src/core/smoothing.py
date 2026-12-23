"""Optional non-destructive smoothing (Layer 2)."""

from __future__ import annotations

from typing import Sequence, Tuple

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import medfilt, savgol_filter

SMOOTH_METHODS: Sequence[str] = ("none", "savgol", "median", "moving_average")


def _odd_window(n: int, size: int) -> int:
    w = max(3, min(int(size), n if n % 2 else n - 1))
    return w if w % 2 else w - 1


def smooth_curve(
    y: np.ndarray,
    method: str = "none",
    window_size: int = 7,
    savgol_poly: int = 2,
) -> np.ndarray:
    """Return a smoothed copy. Does not modify the input array."""
    y = np.asarray(y, dtype=float)
    if method == "none" or window_size < 3 or y.size < 3:
        return y.copy()
    window = _odd_window(len(y), window_size)
    if method == "median":
        return medfilt(y, kernel_size=window)
    if method == "moving_average":
        return uniform_filter1d(y, size=window, mode="nearest")
    if method == "savgol":
        poly = max(1, min(int(savgol_poly), window - 1))
        return savgol_filter(y, window_length=window, polyorder=poly)
    raise ValueError(f"Неизвестный метод сглаживания: {method}")


def smooth_preview_pair(
    y: np.ndarray,
    method: str,
    window_size: int = 7,
    savgol_poly: int = 2,
) -> Tuple[np.ndarray, np.ndarray]:
    raw = np.asarray(y, dtype=float)
    return raw, smooth_curve(raw, method=method, window_size=window_size, savgol_poly=savgol_poly)
