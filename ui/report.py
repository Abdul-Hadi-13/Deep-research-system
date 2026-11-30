"""Results rendering: report sections, critic feedback, raw agent output."""
import time

import streamlit as st

from ui.components import esc, parse_score, raw_html, score_ring_html, split_sections, trunc


def render_results(results: dict, meta: dict, topic: str, final: bool = True) -> None:
    """Render whatever results exist. `final=False` is used for live partial renders during a run
    (skips widgets that need stable keys such as the download button)."""
    if not results:
        return

    report = results.get("writer")
    if report:
        sources = meta.get("sources", [])
        words = len(report.split())
        bits = [f"{words:,} words"]
        if sources:
            bits.append(f"{len(sources)} sources")
        st.markdown(
            f'<div class="rm-section-title">Research report</div>'
            f'<div class="rm-report-head"><div class="rm-report-title">{esc(trunc(topic, 120))}</div>'
            f'<div class="rm-report-meta">{" · ".join(bits)}</div></div>',
            unsafe_allow_html=True,
        )

        parsed = split_sections(report)
        if parsed:
            pre, items = parsed
            if pre:
                st.markdown(pre)
            for title, body in items:
                with st.expander(title, expanded=True):
                    st.markdown(body)
        else:
            with st.expander("Report", expanded=True):
                st.markdown(report)

        if final:
            c1, c2 = st.columns([1, 2])
            with c1:
                st.download_button(
                    label="Download report (.md)",
                    data=report,
                    file_name=f"research_report_{int(time.time())}.md",
                    mime="text/markdown",
                    key="dl_report",
                    use_container_width=True,
                )
            with st.expander("Copy as Markdown"):
                st.code(report, language="markdown")  # st.code has a built-in copy button

    critic = results.get("critic")
    if critic:
        st.markdown('<div class="rm-section-title">Critic feedback</div>', unsafe_allow_html=True)
        score = parse_score(critic)
        if score is not None:
            left, right = st.columns([1, 5])
            with left:
                st.markdown(score_ring_html(score), unsafe_allow_html=True)
            with right:
                st.markdown(critic)
        else:
            st.markdown(critic)

    if "search" in results or "reader" in results:
        st.markdown('<div class="rm-section-title">Agent outputs</div>', unsafe_allow_html=True)
        if "search" in results:
            with st.expander("Search Agent output (raw)"):
                st.markdown(raw_html(results["search"]), unsafe_allow_html=True)
        if "reader" in results:
            with st.expander("Reader Agent output (raw)"):
                st.markdown(raw_html(results["reader"]), unsafe_allow_html=True)

