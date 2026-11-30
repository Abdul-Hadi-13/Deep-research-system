import time

import streamlit as st
import streamlit.components.v1 as components

from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
from ui.components import (
    AGENTS, as_text, brand_html, compact_header_html, dashboard_html, extract_sources,
    extract_tool_calls, hero_text_html, static_network_html,
)
from ui.hero3d import hero_html
from ui.report import render_results
from ui.styles import apply_styles

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="auto",
)

# ── Session state ────────────────────────────────────────────────────────────
defaults = {
    "results": {}, "meta": {}, "running": False, "done": False,
    "active_topic": "", "history": [], "topic_input": "",
    "opt_3d": True, "opt_motion": False,
}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

apply_styles(reduce_motion=st.session_state.opt_motion)

EXAMPLES = ["LLM agents 2025", "CRISPR gene editing", "Fusion energy"]


# ── Callbacks (run before the script reruns, so they may set widget state) ──
def _new_research():
    st.session_state.update(results={}, meta={}, running=False, done=False,
                            active_topic="", topic_input="")


def _load_history(i: int):
    h = st.session_state.history[i]
    st.session_state.update(results=h["results"], meta=h["meta"], running=False, done=True,
                            active_topic=h["topic"], topic_input=h["topic"])


def _use_example(text: str):
    st.session_state.topic_input = text


# ── Sidebar: navigation, history, display settings ──────────────────────────
with st.sidebar:
    st.markdown(brand_html(), unsafe_allow_html=True)
    st.button("New research", key="btn_new", type="primary", on_click=_new_research,
              use_container_width=True)

    st.markdown('<div class="rm-side-title">History</div>', unsafe_allow_html=True)
    if st.session_state.history:
        for i, h in enumerate(st.session_state.history):
            label = h["topic"] if len(h["topic"]) <= 34 else h["topic"][:33].rstrip() + "…"
            st.button(label, key=f"hist_{h['id']}", on_click=_load_history, args=(i,),
                      use_container_width=True, help=h["topic"])
        st.markdown('<div class="rm-side-note">History lasts for this browser session.</div>',
                    unsafe_allow_html=True)
    else:
        st.markdown('<div class="rm-side-empty">Finished research appears here.</div>',
                    unsafe_allow_html=True)

    st.markdown('<div class="rm-side-title">Display</div>', unsafe_allow_html=True)
    st.toggle("3D visuals", key="opt_3d")
    st.toggle("Reduce motion", key="opt_motion")

   

# ── Header + input ───────────────────────────────────────────────────────────
def render_hero_3d():
    """st.components.v1.html is deprecated in recent Streamlit; prefer st.iframe when present."""
    markup = hero_html(AGENTS)
    if hasattr(st, "iframe"):
        st.iframe(markup, height=430)
    else:
        components.html(markup, height=430)


def render_input(compact: bool):
    st.text_area(
        "Research question",
        key="topic_input",
        height=96 if compact else 140,
        placeholder="What do you want to understand? e.g. Quantum computing breakthroughs in 2025",
    )
    clicked = st.button("Start research", key="btn_run", type="primary",
                        use_container_width=True, disabled=st.session_state.running)
    if not compact:
        st.markdown('<div class="rm-side-note" style="margin:.9rem 0 .4rem">Try one of these</div>',
                    unsafe_allow_html=True)
        cols = st.columns(len(EXAMPLES))
        for col, ex in zip(cols, EXAMPLES):
            with col:
                st.button(ex, key=f"ex_{ex}", on_click=_use_example, args=(ex,),
                          use_container_width=True)
    return clicked


is_idle = not st.session_state.running and not st.session_state.results

if is_idle:
    left, right = st.columns([6, 5], gap="large")
    with left:
        st.markdown(hero_text_html(), unsafe_allow_html=True)
        run_btn = render_input(compact=False)
    with right:
        if st.session_state.opt_3d:
            render_hero_3d()
        else:
            st.markdown(static_network_html(), unsafe_allow_html=True)
else:
    st.markdown(compact_header_html(st.session_state.active_topic), unsafe_allow_html=True)
    run_btn = render_input(compact=True)

if run_btn:
    topic_now = st.session_state.topic_input.strip()
    if not topic_now:
        st.warning("Enter a research question to begin.")
    else:
        st.session_state.update(results={}, meta={}, running=True, done=False,
                                active_topic=topic_now)
        st.rerun()

# ── Dashboard + live results placeholders ────────────────────────────────────
st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
dash_ph = st.empty()
live_ph = st.empty()

dash_ph.markdown(
    dashboard_html(st.session_state.results, st.session_state.meta,
                   st.session_state.running, st.session_state.active_topic),
    unsafe_allow_html=True,
)

# ── Run pipeline (same four steps, same prompts as before) ──────────────────
if st.session_state.running and not st.session_state.done:
    topic_val = st.session_state.active_topic
    results: dict = {}
    meta = {"sources": [], "tool_calls": {}, "timings": {}, "errors": {}}

    def refresh(running: bool = True):
        st.session_state.results = dict(results)
        st.session_state.meta = meta
        dash_ph.markdown(dashboard_html(results, meta, running, topic_val), unsafe_allow_html=True)
        with live_ph.container():
            render_results(results, meta, topic_val, final=False)

    def step_search():
        sr = build_search_agent().invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
        })
        return sr["messages"]

    def step_reader():
        rr = build_reader_agent().invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic_val}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{results['search'][:800]}"
            )]
        })
        return rr["messages"]

    def step_writer():
        research_combined = (
            f"SEARCH RESULTS:\n{results['search']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
        )
        return writer_chain.invoke({"topic": topic_val, "research": research_combined})

    def step_critic():
        return critic_chain.invoke({"report": results["writer"]})

    steps = [("search", step_search), ("reader", step_reader),
             ("writer", step_writer), ("critic", step_critic)]

    refresh()
    for key, fn in steps:
        started = time.perf_counter()
        try:
            out = fn()
        except Exception as exc:  # surface the failure on the agent card instead of a traceback
            meta["errors"][key] = f"{type(exc).__name__}: {exc}"
            break
        meta["timings"][key] = time.perf_counter() - started

        if key in ("search", "reader"):          # agents return a message list
            results[key] = as_text(out[-1].content)
            meta["tool_calls"][key] = extract_tool_calls(out)
            if key == "search":
                meta["sources"] = extract_sources(out, results[key])
        else:                                    # chains return a string
            results[key] = out
        refresh()

    failed = bool(meta["errors"])
    st.session_state.running = False
    st.session_state.done = not failed
    st.session_state.results = dict(results)
    st.session_state.meta = meta

    if not failed:
        st.session_state.history.insert(0, {
            "id": int(time.time() * 1000), "topic": topic_val,
            "results": dict(results), "meta": meta,
        })
        del st.session_state.history[20:]
        st.rerun()

    # failed: keep the partial results on screen and explain what happened
    refresh(running=False)
    err_key = next(iter(meta["errors"]))
    name = next(a["name"] for a in AGENTS if a["key"] == err_key)
    st.error(f"{name} failed: {meta['errors'][err_key]}\n\nCheck your API keys and network, then start again.")

elif st.session_state.results:
    with live_ph.container():
        render_results(st.session_state.results, st.session_state.meta,
                       st.session_state.active_topic, final=True)

st.markdown('<div class="rm-footer">ResearchMind · LangChain multi-agent pipeline · Streamlit</div>',
            unsafe_allow_html=True)
