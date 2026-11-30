"""Global styling for ResearchMind: design tokens, Streamlit overrides, components."""
import streamlit as st

_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=Figtree:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root{
  --bg0:#04060f; --bg1:#070b1a;
  --panel:rgba(14,22,48,.55); --panel-2:rgba(20,30,64,.5);
  --line:rgba(140,170,255,.16); --line-hi:rgba(110,210,255,.42);
  --text:#e7eefc; --muted:#8fa3c7; --faint:#5d7096;
  --cyan:#22d3ee; --blue:#60a5fa; --violet:#a78bfa; --fuchsia:#e879f9;
  --ok:#34d399; --err:#fb7185;
  --r-lg:20px; --r-md:14px; --r-sm:10px;
  --f-display:'Sora','Segoe UI',system-ui,sans-serif;
  --f-body:'Figtree','Segoe UI',system-ui,sans-serif;
  --f-mono:'IBM Plex Mono',ui-monospace,Consolas,monospace;
}

/* ---------- Atmosphere ---------- */
html,body,[class*="css"]{font-family:var(--f-body);color:var(--text);}
.stApp{background:var(--bg0);isolation:isolate;}
.stApp::before{content:"";position:fixed;inset:-25%;z-index:-2;pointer-events:none;
  background:
   radial-gradient(40% 35% at 18% 12%,rgba(34,211,238,.16),transparent 70%),
   radial-gradient(38% 34% at 85% 20%,rgba(139,92,246,.18),transparent 70%),
   radial-gradient(45% 40% at 55% 100%,rgba(37,99,235,.17),transparent 70%);
  animation:rm-drift 42s ease-in-out infinite alternate;will-change:transform;}
.stApp::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.55;
  background-image:
   radial-gradient(1px 1px at 12% 22%,rgba(190,225,255,.8),transparent),
   radial-gradient(1px 1px at 68% 14%,rgba(190,225,255,.6),transparent),
   radial-gradient(1.5px 1.5px at 38% 62%,rgba(160,200,255,.7),transparent),
   radial-gradient(1px 1px at 84% 74%,rgba(200,180,255,.7),transparent),
   radial-gradient(1px 1px at 24% 88%,rgba(190,225,255,.6),transparent);
  background-size:520px 520px;animation:rm-stars 120s linear infinite;}
@keyframes rm-drift{to{transform:translate3d(3%,2%,0) scale(1.06);}}
@keyframes rm-stars{to{background-position:0 520px;}}

#MainMenu,footer,[data-testid="stDecoration"],[data-testid="stToolbar"]{visibility:hidden;display:none;}
[data-testid="stHeader"]{background:transparent;}
.block-container{max-width:1240px;padding:2.2rem 2rem 4rem;}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{background:rgba(5,8,22,.78);backdrop-filter:blur(18px);
  -webkit-backdrop-filter:blur(18px);border-right:1px solid var(--line);}
[data-testid="stSidebar"] .block-container,[data-testid="stSidebarContent"]{padding-top:1.4rem;}
.rm-brand{display:flex;align-items:center;gap:.7rem;margin-bottom:1.2rem;}
.rm-logo{width:36px;height:36px;border-radius:11px;position:relative;
  background:conic-gradient(from 210deg,var(--cyan),var(--violet),var(--blue),var(--cyan));
  box-shadow:0 0 22px rgba(34,211,238,.35);}
.rm-logo::after{content:"";position:absolute;inset:3px;border-radius:9px;background:var(--bg1);}
.rm-logo::before{content:"";position:absolute;z-index:1;left:50%;top:50%;width:10px;height:10px;
  margin:-5px 0 0 -5px;border-radius:50%;background:var(--cyan);box-shadow:0 0 12px var(--cyan);}
.rm-brand b{display:block;font-family:var(--f-display);font-size:1.05rem;letter-spacing:-.01em;}
.rm-brand span{font-size:.76rem;color:var(--muted);}
.rm-side-title{font-family:var(--f-display);font-size:.8rem;font-weight:600;color:var(--muted);
  margin:1.5rem 0 .55rem;}
.rm-side-empty{font-size:.82rem;color:var(--faint);line-height:1.5;}
.rm-side-note{font-size:.78rem;color:var(--faint);line-height:1.55;margin-top:.4rem;}
.rm-side-note code{font-family:var(--f-mono);color:var(--muted);font-size:.74rem;}

/* ---------- Typography ---------- */
h1,h2,h3,h4{font-family:var(--f-display);letter-spacing:-.02em;}
.rm-hero-title{font-family:var(--f-display);font-weight:700;font-size:clamp(2.6rem,5.4vw,4.4rem);
  line-height:1.02;letter-spacing:-.04em;margin:.2rem 0 1rem;
  background:linear-gradient(120deg,#f4f8ff 0%,#9fe8ff 45%,#b9a6ff 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;}
.rm-hero-sub{color:var(--muted);font-size:1.05rem;line-height:1.65;max-width:34rem;margin:0 0 1.6rem;}
.rm-compact-title{font-family:var(--f-display);font-weight:600;font-size:clamp(1.3rem,2.6vw,1.9rem);
  letter-spacing:-.03em;margin:.1rem 0 .25rem;overflow-wrap:anywhere;}
.rm-compact-sub{color:var(--muted);font-size:.9rem;margin-bottom:1.1rem;}
.rm-section-title{font-family:var(--f-display);font-size:1.25rem;font-weight:600;margin:2.2rem 0 .9rem;}

/* ---------- Inputs ---------- */
.stTextArea label p{font-family:var(--f-display);font-size:.82rem;font-weight:600;color:var(--muted);}
.stTextArea textarea{background:rgba(10,16,38,.7)!important;color:var(--text)!important;
  border:1px solid var(--line)!important;border-radius:var(--r-md)!important;
  font-family:var(--f-body)!important;font-size:1.02rem!important;line-height:1.55!important;
  padding:1rem 1.1rem!important;transition:border-color .2s,box-shadow .2s;}
.stTextArea textarea:focus{border-color:var(--cyan)!important;box-shadow:0 0 0 3px rgba(34,211,238,.14),0 0 28px rgba(34,211,238,.12)!important;}
.stTextArea textarea::placeholder{color:var(--faint)!important;}

.stButton>button,.stDownloadButton>button{border-radius:var(--r-sm);font-family:var(--f-display);
  font-weight:600;font-size:.88rem;border:1px solid var(--line);color:var(--text);
  background:rgba(20,30,64,.55);transition:transform .18s,border-color .18s,box-shadow .18s,background .18s;}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-1px);
  border-color:var(--line-hi);box-shadow:0 6px 22px rgba(34,211,238,.14);color:#fff;}
.stButton>button:active{transform:translateY(0);}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{
  background:linear-gradient(120deg,#0ea5c6 0%,#4f6bff 55%,#8b5cf6 100%);border:none;color:#fff;
  padding:.7rem 1.4rem;font-size:.98rem;box-shadow:0 8px 30px rgba(79,107,255,.35);}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{
  box-shadow:0 12px 38px rgba(79,107,255,.5);filter:brightness(1.08);}
.stButton>button:disabled{opacity:.5;transform:none;box-shadow:none;}
[data-testid="stSidebar"] .stButton>button{justify-content:flex-start;text-align:left;font-weight:500;}
[data-testid="stSidebar"] .stButton>button[kind="primary"],
[data-testid="stSidebar"] .stButton>button[data-testid="stBaseButton-primary"]{justify-content:center;}
:focus-visible{outline:2px solid var(--cyan)!important;outline-offset:2px;}

/* ---------- Panels ---------- */
.rm-panel{background:var(--panel);border:1px solid var(--line);border-radius:var(--r-lg);
  padding:1.5rem 1.6rem;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  box-shadow:0 20px 60px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.04);}
.rm-dash-head{display:flex;align-items:flex-start;justify-content:space-between;gap:1rem;flex-wrap:wrap;margin-bottom:1.1rem;}
.rm-h3{font-family:var(--f-display);font-size:1.1rem;font-weight:600;}
.rm-muted{color:var(--muted);font-size:.88rem;margin-top:.2rem;overflow-wrap:anywhere;}
.rm-chip{font-family:var(--f-display);font-size:.78rem;font-weight:600;padding:.35rem .8rem;border-radius:999px;
  border:1px solid var(--line);color:var(--muted);display:inline-flex;align-items:center;gap:.5rem;white-space:nowrap;}
.rm-chip i{width:7px;height:7px;border-radius:50%;background:currentColor;}
.rm-chip.run{color:var(--cyan);border-color:rgba(34,211,238,.4);background:rgba(34,211,238,.08);}
.rm-chip.run i{animation:rm-blink 1.1s ease-in-out infinite;}
.rm-chip.ok{color:var(--ok);border-color:rgba(52,211,153,.4);background:rgba(52,211,153,.08);}
.rm-chip.err{color:var(--err);border-color:rgba(251,113,133,.4);background:rgba(251,113,133,.08);}
@keyframes rm-blink{50%{opacity:.25;}}

.rm-track{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:1.2rem;}
.rm-track span{height:5px;border-radius:99px;background:rgba(140,170,255,.12);position:relative;overflow:hidden;}
.rm-track span.done{background:linear-gradient(90deg,var(--cyan),var(--violet));}
.rm-track span.error{background:var(--err);}
.rm-track span.running::after{content:"";position:absolute;inset:0;
  background:linear-gradient(90deg,transparent,rgba(34,211,238,.9),transparent);animation:rm-shimmer 1.3s linear infinite;}
@keyframes rm-shimmer{from{transform:translateX(-100%);}to{transform:translateX(100%);}}

/* Agent flow */
.rm-flow{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;}
.rm-agent{position:relative;display:flex;flex-direction:column;gap:.7rem;padding:1.1rem 1.1rem 1rem;
  border-radius:var(--r-md);background:var(--panel-2);border:1px solid var(--line);
  transition:border-color .3s,box-shadow .3s,transform .25s;}
.rm-agent:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--accent) 50%,transparent);}
.rm-agent.is-running{border-color:color-mix(in srgb,var(--accent) 70%,transparent);
  box-shadow:0 0 0 1px color-mix(in srgb,var(--accent) 25%,transparent),0 0 34px color-mix(in srgb,var(--accent) 22%,transparent);}
.rm-agent.is-done{border-color:color-mix(in srgb,var(--accent) 38%,transparent);}
.rm-agent.is-error{border-color:rgba(251,113,133,.55);}
.rm-agent-top{display:flex;align-items:center;gap:.75rem;}
.rm-orb{position:relative;flex:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;
  color:var(--accent);border:1px solid color-mix(in srgb,var(--accent) 45%,transparent);
  background:radial-gradient(circle at 35% 30%,color-mix(in srgb,var(--accent) 32%,transparent),transparent 70%),rgba(255,255,255,.02);}
.rm-orb svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;}
.is-waiting .rm-orb{opacity:.55;}
.is-running .rm-orb::after{content:"";position:absolute;inset:-6px;border-radius:50%;border:1px solid var(--accent);
  animation:rm-ring 1.8s ease-out infinite;}
@keyframes rm-ring{from{transform:scale(.8);opacity:.9;}to{transform:scale(1.35);opacity:0;}}
.rm-agent-name{font-family:var(--f-display);font-weight:600;font-size:.95rem;line-height:1.2;}
.rm-agent-kind{font-size:.74rem;color:var(--faint);margin-top:.15rem;}
.rm-pill{align-self:flex-start;font-size:.74rem;font-weight:600;padding:.18rem .6rem;border-radius:99px;
  background:rgba(140,170,255,.1);color:var(--muted);}
.is-running .rm-pill{background:color-mix(in srgb,var(--accent) 18%,transparent);color:var(--accent);}
.is-done .rm-pill{background:rgba(52,211,153,.14);color:var(--ok);}
.is-error .rm-pill{background:rgba(251,113,133,.14);color:var(--err);}
.rm-agent-task{margin:0;font-size:.84rem;line-height:1.5;color:var(--muted);overflow-wrap:anywhere;min-height:2.5em;}
.is-running .rm-agent-task,.is-done .rm-agent-task{color:var(--text);}
.rm-bar{height:4px;border-radius:99px;background:rgba(140,170,255,.12);overflow:hidden;}
.rm-bar span{display:block;height:100%;width:0;border-radius:inherit;background:var(--accent);}
.is-running .rm-bar span{width:38%;animation:rm-slide 1.5s ease-in-out infinite;}
.is-done .rm-bar span{width:100%;}
.is-error .rm-bar span{width:100%;background:var(--err);}
@keyframes rm-slide{0%{transform:translateX(-110%);}100%{transform:translateX(280%);}}
.rm-agent-meta{font-family:var(--f-mono);font-size:.72rem;color:var(--faint);min-height:1.1em;overflow-wrap:anywhere;}
@media (min-width:1101px){
  .rm-agent:not(:last-child)::after{content:"";position:absolute;top:2.1rem;right:-14px;width:14px;height:1px;
    background:linear-gradient(90deg,var(--accent),transparent);}
}

/* Stats + sources */
.rm-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:1.1rem;}
.rm-stat{padding:.85rem 1rem;border-radius:var(--r-sm);background:rgba(8,14,34,.55);border:1px solid var(--line);}
.rm-stat b{display:block;font-family:var(--f-display);font-size:1.35rem;font-weight:600;letter-spacing:-.02em;}
.rm-stat span{font-size:.78rem;color:var(--muted);}
.rm-sources-title{font-family:var(--f-display);font-size:.85rem;font-weight:600;color:var(--muted);margin:1.2rem 0 .6rem;}
.rm-sources{display:flex;flex-wrap:wrap;gap:8px;}
.rm-src{display:flex;flex-direction:column;gap:.1rem;max-width:100%;padding:.55rem .85rem;border-radius:var(--r-sm);
  background:rgba(8,14,34,.55);border:1px solid var(--line);text-decoration:none!important;
  transition:border-color .18s,transform .18s;}
.rm-src:hover{border-color:var(--line-hi);transform:translateY(-1px);}
.rm-src b{font-size:.82rem;color:var(--cyan);font-weight:600;}
.rm-src span{font-size:.76rem;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:260px;}

/* ---------- Results ---------- */
.rm-report-head{display:flex;justify-content:space-between;align-items:flex-end;gap:1rem;flex-wrap:wrap;margin-bottom:.6rem;}
.rm-report-title{font-family:var(--f-display);font-size:1.5rem;font-weight:600;letter-spacing:-.03em;overflow-wrap:anywhere;}
.rm-report-meta{font-size:.84rem;color:var(--muted);}
[data-testid="stExpander"]{background:var(--panel);border:1px solid var(--line)!important;border-radius:var(--r-md)!important;
  overflow:hidden;animation:rm-rise .55s cubic-bezier(.2,.7,.2,1) both;}
[data-testid="stExpander"] summary{font-family:var(--f-display);font-weight:600;color:var(--text);}
[data-testid="stExpander"] summary:hover{color:var(--cyan);}
@keyframes rm-rise{from{opacity:0;transform:translateY(10px);}to{opacity:1;transform:none;}}
.stMarkdown p,.stMarkdown li{line-height:1.78;color:#d3def5;}
.stMarkdown a{color:var(--cyan);text-decoration-color:rgba(34,211,238,.4);}
.stMarkdown a:hover{text-decoration-color:var(--cyan);}
.stMarkdown h1,.stMarkdown h2,.stMarkdown h3{color:var(--text);}
.rm-ring{--p:0;width:92px;height:92px;border-radius:50%;display:grid;place-items:center;
  background:conic-gradient(var(--cyan) calc(var(--p)*1%),rgba(140,170,255,.14) 0);position:relative;}
.rm-ring::before{content:"";position:absolute;inset:7px;border-radius:50%;background:#0a1130;}
.rm-ring b{position:relative;font-family:var(--f-display);font-size:1.5rem;font-weight:700;}
.rm-ring small{position:relative;color:var(--muted);font-size:.8rem;margin-left:2px;align-self:end;margin-bottom:1.55rem;}
.rm-raw{max-height:420px;overflow:auto;font-size:.84rem;line-height:1.7;color:#b8c6e6;
  font-family:var(--f-mono);overflow-wrap:anywhere;padding:.2rem .1rem;}
[data-testid="stAlert"]{border-radius:var(--r-md);}
.rm-footer{text-align:center;color:var(--faint);font-size:.78rem;margin-top:3.5rem;}

/* ---------- Hero static fallback ---------- */
.rm-static{height:430px;display:grid;place-items:center;}
.rm-static svg{width:100%;max-width:520px;height:auto;}


/* explicit colours so custom headings never depend on the active Streamlit theme */
.rm-brand b,.rm-h3,.rm-agent-name,.rm-compact-title,.rm-report-title,.rm-stat b,.rm-section-title,.rm-ring b{color:var(--text);}
.stTextArea [data-baseweb="textarea"],.stTextArea [data-baseweb="base-input"]{background:rgba(10,16,38,.7)!important;
  border:1px solid var(--line)!important;border-radius:var(--r-md)!important;transition:border-color .2s,box-shadow .2s;}
.stTextArea [data-baseweb="textarea"]:focus-within{border-color:var(--cyan)!important;
  box-shadow:0 0 0 3px rgba(34,211,238,.14),0 0 28px rgba(34,211,238,.12);}
.stTextArea textarea{background:transparent!important;border:none!important;box-shadow:none!important;}
[data-testid="stSidebar"] label p,[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{color:var(--muted)!important;font-size:.88rem;}
.rm-side-note code{background:rgba(140,170,255,.12);padding:.1rem .4rem;border-radius:6px;color:var(--text);}

/* ---------- Responsive ---------- */
@media (max-width:1100px){.rm-flow{grid-template-columns:repeat(2,1fr);}}
@media (max-width:640px){
  .block-container{padding:1.4rem 1rem 3rem;}
  .rm-flow{grid-template-columns:1fr;}
  .rm-stats{grid-template-columns:1fr 1fr;}
  .rm-panel{padding:1.1rem 1rem;}
  .rm-hero-sub{font-size:.98rem;}
}

@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important;}
}
"""

_NO_MOTION = "*,*::before,*::after{animation:none!important;transition:none!important;}"


def apply_styles(reduce_motion: bool = False) -> None:
    css = _CSS + (_NO_MOTION if reduce_motion else "")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
