"""Shortlist cards: one per candidate, each with a price range and a Pick button.

Drawn by app.py under the chat while the trip is in the selection phase. The
cards only show what is already in the graph state (names, reasons and prices
from the scorer, feasibility and shortlist nodes); a click is handed back to
app.py, which resumes the graph with it.
"""

import streamlit as st


def format_inr(amount: int) -> str:
    """Rupees with Indian digit grouping: 123456 -> "₹1,23,456"."""
    digits = str(int(amount))
    if len(digits) <= 3:
        return f"₹{digits}"
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        head, groups = head[:-2], [head[-2:], *groups]
    return "₹" + ",".join([head, *groups, tail])


def render(candidates: list[dict]) -> dict | None:
    """Draw the cards; return the candidate whose Pick button was clicked, if any."""
    st.markdown("**Your shortlist**")
    clicked = None
    for c in candidates:
        with st.container(border=True):
            st.markdown(f"**{c['name']}**")
            if c.get("reason"):
                st.write(c["reason"])
            # "Estimate" on every card: these come from fare and hotel tables,
            # not live prices (HLD.md "Price honesty").
            st.caption(f"About {format_inr(c['floor_inr'])} – {format_inr(c['typical_inr'])} "
                       "for the whole trip (estimate, budget to mid-range)")
            if st.button(f"Pick {c['name']}", key=f"pick-{c['dest_id']}"):
                clicked = c
    return clicked
