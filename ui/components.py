"""HTML builders and parsing helpers. Everything displayed is derived from real pipeline output."""
import html
import re
from collections import Counter
from urllib.parse import urlparse

# The four real stages of the existing backend (agents.py / app.py).
AGENTS = [
    {"key": "search", "name": "Search Agent", "kind": "Agent with web_search (Tavily)",
     "desc": "Finds recent web sources", "working": "Searching the web", "color": "#22d3ee"},
    {"key": "reader", "name": "Reader Agent", "kind": "Agent with scrape_url",
     "desc": "Reads the most relevant page", "working": "Scraping the most relevant source", "color": "#60a5fa"},
    {"key": "writer", "name": "Writer Chain", "kind": "LLM chain",
     "desc": "Drafts the structured report", "working": "Drafting the report", "color": "#a78bfa"},
    {"key": "critic", "name": "Critic Chain", "kind": "LLM chain",
     "desc": "Reviews and scores the report", "working": "Reviewing the report", "color": "#e879f9"},
]

_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true">{}</svg>'
ICONS = {
    "search": _SVG.format('<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>'),
    "reader": _SVG.format('<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>'),
    "writer": _SVG.format('<path d="M4 20l1-4L16.5 4.5a2 2 0 0 1 3 3L8 19z"/><path d="M14 7l3 3"/>'),
    "critic": _SVG.format('<path d="M4 12.5l5 5L20 6.5"/>'),
}


# ── small utils ──────────────────────────────────────────────────────────────
def esc(text) -> str:
    """HTML-escape and neutralise '$' so Streamlit does not treat it as LaTeX."""
    return html.escape(str(text), quote=True).replace("$", "&#36;")


def compact(markup: str) -> str:
    """Collapse HTML to one line: blank lines / indentation would break Streamlit's markdown."""
    return " ".join(l.strip() for l in markup.splitlines() if l.strip())


def as_text(content) -> str:
    """Message content can be a string or a list of content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            parts.append(block.get("text", "") if isinstance(block, dict) else str(block))
        return "".join(parts)
    return str(content)


def domain(url: str) -> str:
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host or url


def safe_url(url: str) -> bool:
    return urlparse(url).scheme in ("http", "https")


def trunc(text: str, n: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


# ── parsing real backend output ──────────────────────────────────────────────
def extract_sources(messages, fallback_text: str = "") -> list:
    """Sources come from the web_search tool output ('Title: ... URL: ...' blocks)."""
    seen, out = set(), []
    for m in messages or []:
        if getattr(m, "type", "") != "tool":
            continue
        text = as_text(getattr(m, "content", ""))
        for title, url in re.findall(r"Title:\s*(.+?)\s*\n\s*URL:\s*(\S+)", text):
            if url not in seen and safe_url(url):
                seen.add(url)
                out.append({"title": title, "url": url})
    if not out:  # fall back to URLs mentioned in the agent's final answer
        for url in re.findall(r"https?://[^\s)\]>\"']+", fallback_text or ""):
            url = url.rstrip(".,;")
            if url not in seen:
                seen.add(url)
                out.append({"title": domain(url), "url": url})
    return out


def extract_tool_calls(messages) -> list:
    calls = []
    for m in messages or []:
        for c in getattr(m, "tool_calls", None) or []:
            calls.append({"name": c.get("name", "tool"), "args": c.get("args", {})})
    return calls


def parse_score(text: str):
    m = re.search(r"Score:\s*\**\s*(\d+(?:\.\d+)?)\s*/\s*10", text or "", re.I)
    if not m:
        return None
    value = float(m.group(1))
    return value if 0 <= value <= 10 else None


_HEAD = re.compile(r"^[ ]{0,3}#{1,3}[ \t]+(.+?)[ \t]*#*[ \t]*$", re.M)


def split_sections(markdown: str):
    """Split a markdown report on #/##/### headings. Returns (preamble, [(title, body)]) or None."""
    matches = list(_HEAD.finditer(markdown or ""))
    if len(matches) < 2:
        return None
    pre = markdown[: matches[0].start()].strip()
    items = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(markdown)
        body = markdown[m.end():end].strip()
        title = re.sub(r"[*_`]+", "", m.group(1)).strip()
        if body:
            items.append((title, body))
    return (pre, items) if len(items) >= 2 else None


# ── dashboard ────────────────────────────────────────────────────────────────
def stage_states(results: dict, meta: dict, running: bool) -> dict:
    errors = meta.get("errors", {})
    states, active = {}, False
    for a in AGENTS:
        k = a["key"]
        if k in results:
            states[k] = "done"
        elif k in errors:
            states[k] = "error"
        elif running and not active and not errors:
            states[k], active = "running", True
        else:
            states[k] = "waiting"
    return states


def _detail(a: dict, state: str, results: dict, meta: dict, topic: str) -> str:
    k = a["key"]
    if state == "waiting":
        return a["desc"]
    if state == "running":
        if k == "search" and topic:
            return f"Searching the web for “{trunc(topic, 70)}”"
        return a["working"]
    if state == "error":
        return trunc(meta.get("errors", {}).get(k, "Failed"), 160)
    if k == "search":
        n = len(meta.get("sources", []))
        return f"{n} source{'s' if n != 1 else ''} found" if n else "Search complete"
    if k == "reader":
        for c in meta.get("tool_calls", {}).get("reader", []):
            url = (c.get("args") or {}).get("url")
            if url:
                return f"Read {domain(url)}"
        return "Page read"
    if k == "writer":
        return f"{len(results.get('writer', '').split()):,} word report"
    score = parse_score(results.get("critic", ""))
    return f"Score {score:g}/10" if score is not None else "Review complete"


def _meta_line(key: str, state: str, meta: dict) -> str:
    bits = []
    t = meta.get("timings", {}).get(key)
    if state in ("done", "error") and t is not None:
        bits.append(f"{t:.1f}s")
    calls = Counter(c["name"] for c in meta.get("tool_calls", {}).get(key, []))
    if calls and state == "done":
        bits.append(", ".join(f"{n} ×{c}" if c > 1 else n for n, c in calls.items()))
    return " · ".join(bits)


def dashboard_html(results: dict, meta: dict, running: bool, topic: str = "") -> str:
    states = stage_states(results, meta, running)
    done_n = sum(s == "done" for s in states.values())
    errors = meta.get("errors", {})

    if errors:
        failed = next(a["name"] for a in AGENTS if a["key"] in errors)
        chip, cls, sub = f"Stopped at {failed}", "err", "A stage failed. Details are shown on its card."
    elif done_n == len(AGENTS):
        chip, cls, sub = "Complete", "ok", "All four stages finished."
    elif running:
        cur = next(a for a in AGENTS if states[a["key"]] == "running")
        chip, cls, sub = f"Running: stage {done_n + 1} of {len(AGENTS)}", "run", cur["working"] + "…"
    else:
        chip, cls, sub = "Ready", "idle", "The four agents run in sequence once you start."

    track = "".join(f'<span class="{states[a["key"]]}"></span>' for a in AGENTS)
    cards = ""
    for a in AGENTS:
        s = states[a["key"]]
        label = {"waiting": "Waiting", "running": "Running", "done": "Done", "error": "Failed"}[s]
        cards += f"""
        <div class="rm-agent is-{s}" style="--accent:{a['color']}">
          <div class="rm-agent-top">
            <div class="rm-orb">{ICONS[a['key']]}</div>
            <div><div class="rm-agent-name">{esc(a['name'])}</div><div class="rm-agent-kind">{esc(a['kind'])}</div></div>
          </div>
          <span class="rm-pill">{label}</span>
          <p class="rm-agent-task">{esc(_detail(a, s, results, meta, topic))}</p>
          <div class="rm-bar"><span></span></div>
          <div class="rm-agent-meta">{esc(_meta_line(a['key'], s, meta))}</div>
        </div>"""

    sources = meta.get("sources", [])
    total = sum(meta.get("timings", {}).values())
    stats = f"""
    <div class="rm-stats">
      <div class="rm-stat"><b>{done_n} / {len(AGENTS)}</b><span>Stages complete</span></div>
      <div class="rm-stat"><b>{len(sources) if sources else '–'}</b><span>Sources collected</span></div>
      <div class="rm-stat"><b>{f'{total:.0f}s' if total else '–'}</b><span>Time in finished stages</span></div>
    </div>"""

    src_html = ""
    if sources:
        chips = "".join(
            f'<a class="rm-src" href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">'
            f'<b>{esc(domain(s["url"]))}</b><span>{esc(trunc(s["title"], 70))}</span></a>'
            for s in sources[:8]
        )
        src_html = f'<div class="rm-sources-title">Sources found by the Search Agent</div><div class="rm-sources">{chips}</div>'

    return compact(f"""
    <section class="rm-panel" aria-label="Agent workflow">
      <div class="rm-dash-head">
        <div><div class="rm-h3">Agent workflow</div><div class="rm-muted">{esc(sub)}</div></div>
        <span class="rm-chip {cls}"><i></i>{esc(chip)}</span>
      </div>
      <div class="rm-track" role="presentation">{track}</div>
      <div class="rm-flow">{cards}</div>
      {stats}{src_html}
    </section>""")


# ── sidebar / hero / results fragments ───────────────────────────────────────
def brand_html() -> str:
    return compact("""
    <div class="rm-brand"><div class="rm-logo"></div>
    <div><b>ResearchMind</b><span>Multi-agent research</span></div></div>""")


def hero_text_html() -> str:
    return compact("""
    <h1 class="rm-hero-title">Explore<br>the unknown.</h1>
    <p class="rm-hero-sub">Four AI agents search the web, read the best source, write a structured
    report and critique it. You get the full report with every source linked.</p>""")


def compact_header_html(topic: str) -> str:
    title = esc(trunc(topic, 140)) if topic else "Research workspace"
    return compact(f'<div class="rm-compact-title">{title}</div><div class="rm-compact-sub">ResearchMind multi-agent research</div>')


def score_ring_html(score: float) -> str:
    return compact(f'<div class="rm-ring" style="--p:{score * 10:g}" role="img" aria-label="Critic score {score:g} out of 10"><b>{score:g}</b><small>/10</small></div>')


def raw_html(text: str) -> str:
    return compact(f'<div class="rm-raw">{esc(text).replace(chr(10), "<br>")}</div>')


def static_network_html() -> str:
    """Lightweight fallback shown when 3D visuals are switched off."""
    return compact("""
    <div class="rm-static"><svg viewBox="0 0 520 340" role="img" aria-label="Agent network">
    <defs><radialGradient id="g"><stop offset="0" stop-color="#22d3ee" stop-opacity=".25"/><stop offset="1" stop-opacity="0"/></radialGradient></defs>
    <ellipse cx="260" cy="170" rx="250" ry="150" fill="url(#g)"/>
    <g stroke="#6f8cff" stroke-opacity=".5" fill="none"><path d="M70 110 L190 220 L330 100 L450 210"/><path d="M70 110 L330 100" stroke-opacity=".2"/><path d="M190 220 L450 210" stroke-opacity=".2"/></g>
    <g><circle cx="70" cy="110" r="14" fill="#22d3ee"/><circle cx="190" cy="220" r="14" fill="#60a5fa"/>
    <circle cx="330" cy="100" r="14" fill="#a78bfa"/><circle cx="450" cy="210" r="14" fill="#e879f9"/></g>
    <g fill="#c9d6f2" font-size="13" text-anchor="middle" font-family="sans-serif">
    <text x="70" y="146">Search</text><text x="190" y="256">Reader</text><text x="330" y="136">Writer</text><text x="450" y="246">Critic</text></g>
    </svg></div>""")
