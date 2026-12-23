"""Baseline suite for TG-DSC curves (Layer 2)."""

from __future__ import annotations

from typing import Optional, Sequence, Tuple

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import medfilt

from src.core.models import BaselineSettings, Window

WindowList = Sequence[Window]


def _odd_window(n: int, size: int) -> int:
    w = max(3, min(size, n if n % 2 else n - 1))
    return w if w % 2 else w - 1


def mask_from_windows(x: np.ndarray, windows: WindowList) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    mask = np.zeros(x.shape, dtype=bool)
    for lo, hi in windows:
        a, b = (lo, hi) if lo <= hi else (hi, lo)
        mask |= (x >= a) & (x <= b)
    return mask


def _window_median(x: np.ndarray, y: np.ndarray, window: Window) -> Tuple[float, float]:
    mask = mask_from_windows(x, [window])
    if not np.any(mask):
        # nearest point
        mid = 0.5 * (window[0] + window[1])
        idx = int(np.argmin(np.abs(x - mid)))
        return float(x[idx]), float(y[idx])
    return float(np.median(x[mask])), float(np.median(y[mask]))


def _linear_fit_window(x: np.ndarray, y: np.ndarray, window: Window) -> Tuple[float, float]:
    mask = mask_from_windows(x, [window])
    if np.count_nonzero(mask) < 2:
        x0, y0 = _window_median(x, y, window)
        return 0.0, y0
    slope, intercept = np.polyfit(x[mask], y[mask], 1)
    return float(slope), float(intercept)


def baseline_linear(x: np.ndarray, y: np.ndarray, left: Window, right: Window) -> np.ndarray:
    x_l, y_l = _window_median(x, y, left)
    x_r, y_r = _window_median(x, y, right)
    if abs(x_r - x_l) < 1e-12:
        return np.full_like(y, y_l, dtype=float)
    slope = (y_r - y_l) / (x_r - x_l)
    return y_l + slope * (x - x_l)


def baseline_polynomial(
    x: np.ndarray,
    y: np.ndarray,
    left: Window,
    right: Window,
    degree: int = 2,
) -> np.ndarray:
    mask = mask_from_windows(x, [left, right])
    if np.count_nonzero(mask) < 2:
        return baseline_linear(x, y, left, right)
    deg = max(1, min(int(degree), int(np.count_nonzero(mask)) - 1))
    coeffs = np.polyfit(x[mask], y[mask], deg)
    return np.polyval(coeffs, x)


def baseline_rolling_median(y: np.ndarray, window: int = 11) -> np.ndarray:
    w = _odd_window(len(y), window)
    return medfilt(np.asarray(y, dtype=float), kernel_size=w)


def baseline_asls(
    intensity: np.ndarray,
    lam: float = 1e5,
    p: float = 0.01,
    niter: int = 12,
) -> np.ndarray:
    """Asymmetric least squares baseline (Eilers & Boelens)."""
    y = np.asarray(intensity, dtype=float)
    n = len(y)
    if n < 3:
        return y.copy()
    # Second-difference operator, shape (n-2, n)
    D = np.zeros((n - 2, n), dtype=float)
    idx = np.arange(n - 2)
    D[idx, idx] = 1.0
    D[idx, idx + 1] = -2.0
    D[idx, idx + 2] = 1.0
    w = np.ones(n)
    z = y.copy()
    for _ in range(niter):
        W = np.diag(w)
        Z = W + lam * (D.T @ D)
        z = np.linalg.solve(Z, w * y)
        w = p * (y > z) + (1.0 - p) * (y < z)
    return z


def baseline_snip(intensity: np.ndarray, iterations: Optional[int] = None) -> np.ndarray:
    y = np.asarray(intensity, dtype=float).copy()
    n = len(y)
    if n < 5:
        return y
    shift = 0.0
    ymin = float(np.min(y))
    if ymin <= 0:
        shift = -ymin + 1e-9
    working = np.log(np.clip(y + shift, 1e-12, None))
    iters = int(iterations) if iterations else max(1, n // 4)
    for p in range(1, iters + 1):
        for i in range(p, n - p):
            avg = 0.5 * (working[i - p] + working[i + p])
            if avg < working[i]:
                working[i] = avg
    return np.exp(working) - shift


def baseline_tangential(
    x: np.ndarray,
    y: np.ndarray,
    left: Window,
    right: Window,
    n_iter: int = 10,
) -> np.ndarray:
    """Sigmoidal / tangential baseline used in thermal analysis.

    Left and right linear segments are blended by the conversion degree
    (cumulative peak area) between the anchor windows.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    slope_l, intercept_l = _linear_fit_window(x, y, left)
    slope_r, intercept_r = _linear_fit_window(x, y, right)
    left_line = slope_l * x + intercept_l
    right_line = slope_r * x + intercept_r
    x_l = max(left)
    x_r = min(right)
    if x_r < x_l:
        x_l, x_r = min(left), max(right)
    baseline = left_line.copy()
    for _ in range(max(1, n_iter)):
        peak = y - baseline
        alpha = np.zeros_like(x)
        inside = (x >= x_l) & (x <= x_r)
        if np.count_nonzero(inside) >= 2:
            xi = x[inside]
            pi = np.clip(peak[inside], 0.0, None)
            if float(np.max(np.abs(peak[inside]))) > 0 and float(np.trapezoid(pi, xi)) <= 0:
                pi = np.abs(peak[inside])
            cum = np.concatenate([[0.0], np.cumsum(0.5 * (pi[1:] + pi[:-1]) * np.diff(xi))])
            total = float(cum[-1]) if cum.size else 0.0
            if total > 1e-18:
                alpha_inside = cum / total
            else:
                span = max(x_r - x_l, 1e-12)
                alpha_inside = np.clip((xi - x_l) / span, 0.0, 1.0)
            alpha[inside] = alpha_inside
        alpha[x > x_r] = 1.0
        baseline = left_line + (right_line - left_line) * alpha
    return baseline


def baseline_spline(x: np.ndarray, y: np.ndarray, left: Window, right: Window) -> np.ndarray:
    x_l, y_l = _window_median(x, y, left)
    x_r, y_r = _window_median(x, y, right)
    slope_l, intercept_l = _linear_fit_window(x, y, left)
    slope_r, intercept_r = _linear_fit_window(x, y, right)
    # two interior knots from linear extrapolations keep C1-like ends
    mid1 = x_l + 0.33 * (x_r - x_l)
    mid2 = x_l + 0.67 * (x_r - x_l)
    y1 = slope_l * mid1 + intercept_l
    y2 = slope_r * mid2 + intercept_r
    xs = np.array([x_l, mid1, mid2, x_r], dtype=float)
    ys = np.array([y_l, y1, y2, y_r], dtype=float)
    order = np.argsort(xs)
    xs, ys = xs[order], ys[order]
    # unique x
    uniq_x, uniq_idx = np.unique(xs, return_index=True)
    spline = CubicSpline(uniq_x, ys[uniq_idx], bc_type="natural")
    out = spline(x)
    out[x < uniq_x[0]] = slope_l * x[x < uniq_x[0]] + intercept_l
    out[x > uniq_x[-1]] = slope_r * x[x > uniq_x[-1]] + intercept_r
    return out


def baseline_bezier(x: np.ndarray, y: np.ndarray, left: Window, right: Window) -> np.ndarray:
    """Cubic Bezier between left/right anchors; control points follow end tangents."""
    x = np.asarray(x, dtype=float)
    x_l, y_l = _window_median(x, y, left)
    x_r, y_r = _window_median(x, y, right)
    slope_l, _ = _linear_fit_window(x, y, left)
    slope_r, _ = _linear_fit_window(x, y, right)
    dx = (x_r - x_l) / 3.0
    p0 = np.array([x_l, y_l])
    p1 = np.array([x_l + dx, y_l + slope_l * dx])
    p2 = np.array([x_r - dx, y_r - slope_r * dx])
    p3 = np.array([x_r, y_r])

    def bezier(t: np.ndarray) -> np.ndarray:
        t = t[:, None]
        pts = (
            (1 - t) ** 3 * p0
            + 3 * (1 - t) ** 2 * t * p1
            + 3 * (1 - t) * t**2 * p2
            + t**3 * p3
        )
        return pts

    out = np.empty_like(x, dtype=float)
    left_mask = x <= x_l
    right_mask = x >= x_r
    mid = ~(left_mask | right_mask)
    slope_l_fit, intercept_l = _linear_fit_window(x, y, left)
    slope_r_fit, intercept_r = _linear_fit_window(x, y, right)
    out[left_mask] = slope_l_fit * x[left_mask] + intercept_l
    out[right_mask] = slope_r_fit * x[right_mask] + intercept_r
    if np.any(mid):
        # invert x(t) ≈ linear in t for a monotone temperature axis
        t = np.clip((x[mid] - x_l) / max(x_r - x_l, 1e-12), 0.0, 1.0)
        out[mid] = bezier(t)[:, 1]
    return out


def compute_baseline(
    x: np.ndarray,
    y: np.ndarray,
    settings: BaselineSettings,
) -> Tuple[np.ndarray, np.ndarray]:
    """Return (corrected, baseline)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    method = settings.method
    left = settings.left_window
    right = settings.right_window

    if method == "none":
        baseline = np.zeros_like(y)
    elif method == "linear":
        baseline = baseline_linear(x, y, left, right)
    elif method == "polynomial":
        baseline = baseline_polynomial(x, y, left, right, settings.poly_degree)
    elif method == "rolling_median":
        baseline = baseline_rolling_median(y, settings.rolling_window)
    elif method == "asls":
        baseline = baseline_asls(y, lam=settings.asls_lam, p=settings.asls_p)
    elif method == "snip":
        baseline = baseline_snip(y, settings.snip_iterations)
    elif method == "tangential":
        baseline = baseline_tangential(x, y, left, right)
    elif method == "spline":
        baseline = baseline_spline(x, y, left, right)
    elif method == "bezier":
        baseline = baseline_bezier(x, y, left, right)
    else:
        raise ValueError(f"Неизвестный метод базовой линии: {method}")

    corrected = y - baseline if settings.subtract else y.copy()
    return corrected, baseline
