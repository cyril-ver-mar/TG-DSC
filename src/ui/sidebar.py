"""Shared sidebar: active sample and exo direction."""

from __future__ import annotations

import streamlit as st

from src.ui.state import apply_pending, curves, get_curve, set_active
from src.utils.i18n import t
from src.utils.version import version_label


def render_sidebar() -> None:
    with st.sidebar:
        st.caption(version_label())
        items = curves()
        if not items:
            st.info(t("need_sample"))
            return
        labels = {c.sample_id: c.sample_name for c in items}
        ids = [c.sample_id for c in items]
        apply_pending("sidebar_active")
        current = st.session_state.get("active_id") or ids[0]
        if current not in ids:
            current = ids[0]
        choice = st.selectbox(
            t("active_sample"),
            options=ids,
            index=ids.index(current),
            format_func=lambda sid: labels.get(sid, sid),
            key="sidebar_active",
            persist_state="session",
        )
        set_active(choice)
        apply_pending("sidebar_exo")
        if "sidebar_exo" not in st.session_state:
            st.session_state["sidebar_exo"] = bool(st.session_state.get("exo_up", True))
        exo = st.toggle("Экзо вверх", key="sidebar_exo", persist_state="session")
        st.session_state["exo_up"] = bool(exo)
        curve = get_curve()
        if curve and curve.coarse_spacing:
            st.warning(t("coarse_warning", dt=curve.median_delta_t_c))
