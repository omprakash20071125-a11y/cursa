import streamlit as st
import uuid
import html as html_mod
from workflow import ai_tutor
from langgraph.types import Command

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TopicLens",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS · TopicLens design system ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Wix+Madefor+Display:wght@400;500;600;700;800&family=Instrument+Sans:wght@400;500;600;700&family=Source+Code+Pro:wght@400;500;600&display=swap');

/* ── Tokens (light) ─────────────────────────────────────────────────────────── */
:root {
    --primary: #95002A;
    --on-primary: #FFFFFF;
    --primary-container: #BE123C;
    --secondary: #006399;
    --secondary-container: #BFE1FF;
    --on-secondary-container: #004F7B;
    --tertiary: #00524B;
    --error: #BA1A1A;
    --error-container: #FFDAD6;
    --on-error-container: #93000A;
    --surface: #FFF8F7;
    --sc-lowest: #FFFFFF;
    --sc-low: #FFF0F0;
    --sc: #FFE9E9;
    --sc-high: #FFE1E2;
    --sc-highest: #F9DCDC;
    --on-surface: #271718;
    --on-surface-variant: #5B4041;
    --outline: #8F6F70;
    --outline-variant: #E3BDBF;
    --success-container: #D3F0EC;
    --pane-tint: #FCEFEF;
    --r-sm: 4px;
    --r-md: 6px;
    --r-lg: 10px;
    --r-full: 9999px;
    --t-state: 120ms ease-out;
    --ease-enter: cubic-bezier(0.2, 0, 0, 1);
}

/* ── Tokens (dark) ──────────────────────────────────────────────────────────── */
@media (prefers-color-scheme: dark) {
    :root {
        --primary: #FFB2B7;
        --on-primary: #67001B;
        --primary-container: #FFC9CC;
        --secondary: #94CCFF;
        --secondary-container: #0B4A73;
        --on-secondary-container: #C9E3FF;
        --tertiary: #82D5CA;
        --error: #FFB4AB;
        --error-container: #5C1A17;
        --on-error-container: #FFDAD6;
        --surface: #1E0F10;
        --sc-lowest: #180A0B;
        --sc-low: #271718;
        --sc: #2B1B1C;
        --sc-high: #372626;
        --sc-highest: #423031;
        --on-surface: #F9DCDC;
        --on-surface-variant: #E3BDBF;
        --outline: #AA888A;
        --outline-variant: #5B4041;
        --success-container: #0B3531;
        --pane-tint: #2B1B1C;
    }
}

/* ── Motion primitives ──────────────────────────────────────────────────────── */
@property --p { syntax: '<number>'; inherits: false; initial-value: 0; }
@keyframes rise    { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@keyframes ringin  { from { --p: 0; } }
@keyframes pulse   { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: .45; transform: scale(1.5); } }
@keyframes shimmer { 100% { transform: translateX(100%); } }
@keyframes spin    { to { transform: rotate(360deg); } }
@keyframes fall    { 0% { transform: translateY(-24px) rotate(0); opacity: 0; } 12% { opacity: 1; } 100% { transform: translateY(190px) rotate(420deg); opacity: 0; } }

/* ── Base ───────────────────────────────────────────────────────────────────── */
html, body, .stApp {
    background-color: var(--surface) !important;
    font-family: 'Instrument Sans', sans-serif;
}
.stApp {
    color: var(--on-surface) !important;
    background-image:
        radial-gradient(color-mix(in srgb, var(--outline) 20%, transparent) 1px, transparent 1.3px),
        radial-gradient(900px 440px at 88% -8%, color-mix(in srgb, var(--primary) 8%, transparent), transparent 70%),
        radial-gradient(760px 420px at -6% 104%, color-mix(in srgb, var(--secondary) 9%, transparent), transparent 70%) !important;
    background-size: 26px 26px, auto, auto !important;
    background-attachment: fixed !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }
.stApp p, .stApp li, .stApp label, .stApp span, .stApp div { font-family: 'Instrument Sans', sans-serif; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding: 2.5rem 2.5rem 3rem !important; max-width: 1120px !important; }
h1, h2, h3 { font-family: 'Wix Madefor Display', sans-serif; color: var(--on-surface); }
code, pre { font-family: 'Source Code Pro', monospace; font-size: 13px; }
:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }

/* ── Ring (progress / score) ────────────────────────────────────────────────── */
.ring {
    --p: 0; --c: var(--primary); --s: 56px; --w: 6px;
    width: var(--s); height: var(--s); border-radius: 50%; flex-shrink: 0; position: relative;
    display: grid; place-items: center;
    background: conic-gradient(var(--c) calc(var(--p) * 1%), var(--sc-highest) 0);
    animation: ringin 900ms var(--ease-enter) both;
}
.ring::before { content: ""; position: absolute; inset: var(--w); border-radius: 50%; background: var(--sc-lowest); }
.ring > span { position: relative; font-family: 'Wix Madefor Display', sans-serif; font-weight: 700; font-size: calc(var(--s) * 0.27); color: var(--on-surface); letter-spacing: -0.3px; }
.ring > span small { font-size: 0.6em; color: var(--on-surface-variant); font-weight: 600; }

/* ── Sidebar ────────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] { background: var(--sc-low) !important; border-right: 1px solid var(--outline-variant); }
[data-testid="stSidebar"][aria-expanded="true"] { min-width: 300px !important; max-width: 300px !important; width: 300px !important; }
[data-testid="stSidebarUserContent"] { padding: 0 8px 24px; }
.brand { display: flex; align-items: center; gap: 12px; padding-top: 4px; }
.brand-logo { width: 38px; height: 38px; border-radius: var(--r-md); background: var(--primary); color: var(--on-primary); display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.brand-name { font-family: 'Wix Madefor Display', sans-serif; font-size: 18px; font-weight: 700; line-height: 22px; color: var(--on-surface); }
.brand-sub { font-size: 13px; color: var(--on-surface-variant); line-height: 18px; }
.side-rule { height: 1px; background: var(--outline-variant); margin: 20px 0; }
.side-label { font-family: 'Wix Madefor Display', sans-serif; font-size: 15px; font-weight: 600; color: var(--on-surface); margin-bottom: 4px; }
.side-value { font-size: 13px; color: var(--secondary); font-weight: 500; margin-bottom: 8px; word-break: break-word; }
.side-text { font-size: 13px; color: var(--on-surface-variant); line-height: 20px; }
.side-ring { display: flex; align-items: center; gap: 14px; margin-top: 10px; }
.stat-row { display: flex; justify-content: space-between; align-items: center; font-size: 14px; padding: 8px 0; color: var(--on-surface); border-bottom: 1px solid var(--outline-variant); }
.stat-row:last-of-type { border-bottom: none; }
.stat-val { font-family: 'Source Code Pro', monospace; font-size: 13px; font-weight: 600; color: var(--on-surface); }
.tip { margin-top: 20px; background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-left: 3px solid var(--secondary); border-radius: var(--r-md); padding: 12px 14px; }
.tip-k { font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--secondary); margin-bottom: 4px; }
.tip-t { font-size: 13px; line-height: 20px; color: var(--on-surface-variant); }
.side-foot { font-size: 12px; color: var(--on-surface-variant); line-height: 18px; margin-top: 24px; padding-top: 16px; border-top: 1px solid var(--outline-variant); }

/* ── Top bar ────────────────────────────────────────────────────────────────── */
.topbar { display: flex; align-items: center; justify-content: space-between; padding-bottom: 14px; border-bottom: 1px solid var(--outline-variant); margin-bottom: 28px; }
.topbar-left { display: flex; align-items: center; gap: 10px; font-family: 'Wix Madefor Display', sans-serif; font-size: 15px; font-weight: 600; color: var(--on-surface); }
.topbar-left svg { color: var(--primary); }
.topbar-chip { display: inline-flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 500; letter-spacing: 0.2px; padding: 4px 12px; border: 1px solid var(--outline-variant); border-radius: var(--r-full); background: var(--sc-lowest); color: var(--on-surface-variant); }
.dot { width: 7px; height: 7px; border-radius: 50%; background: var(--primary); display: inline-block; animation: pulse 1.8s ease-in-out infinite; }

/* ── Hero ───────────────────────────────────────────────────────────────────── */
.hero { position: relative; padding: 6px 0 4px; min-height: 196px; }
.hero-text { padding-right: 230px; animation: rise 300ms var(--ease-enter) both; }
.live-pill { display: inline-flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 600; letter-spacing: 0.2px; padding: 5px 12px; border-radius: var(--r-full); background: var(--sc-high); color: var(--primary); border: 1px solid var(--outline-variant); margin-bottom: 16px; }
.hero-title { font-family: 'Wix Madefor Display', sans-serif; font-size: 48px; font-weight: 800; line-height: 56px; letter-spacing: -1px; color: var(--on-surface); margin-bottom: 10px; }
.hl { color: var(--primary); background: linear-gradient(transparent 64%, color-mix(in srgb, var(--primary) 20%, transparent) 64%); padding: 0 4px; margin: 0 -4px; }
.hero-sub { color: var(--on-surface-variant); font-size: 17px; line-height: 27px; max-width: 560px; margin-bottom: 26px; }
.lens { position: absolute; right: 6px; top: -4px; width: 190px; height: 190px; pointer-events: none; }
.lens .rg { position: absolute; border-radius: 50%; border: 1px solid var(--outline-variant); }
.lens .a { inset: 0; } .lens .b { inset: 26px; } .lens .c { inset: 52px; border-color: var(--primary); opacity: .45; }
.lens .core { position: absolute; inset: 72px; border-radius: 50%; background: var(--primary); color: var(--on-primary); display: grid; place-items: center; font-size: 24px; }
.lens .orbit { position: absolute; inset: 0; animation: spin 14s linear infinite; }
.lens .orbit i { position: absolute; top: -5px; left: 50%; width: 10px; height: 10px; margin-left: -5px; border-radius: 50%; background: var(--secondary); }
.lens .o2 { inset: 26px; animation-duration: 9s; animation-direction: reverse; }
.lens .o2 i { background: var(--primary); }
@media (max-width: 860px) { .lens { display: none; } .hero-text { padding-right: 0; } .hero-title { font-size: 34px; line-height: 42px; } }

.field-label { font-size: 14px; font-weight: 600; color: var(--on-surface); margin-bottom: 8px; }
.st-key-search_card { background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-lg); padding: 20px 20px 14px; margin-bottom: 8px; }

.steps { display: flex; gap: 16px; margin: 32px 0 8px; flex-wrap: wrap; }
.step { flex: 1; min-width: 210px; display: flex; gap: 14px; align-items: flex-start; background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 16px; transition: border-color var(--t-state); animation: rise 300ms var(--ease-enter) both; }
.step:nth-child(2) { animation-delay: 70ms; } .step:nth-child(3) { animation-delay: 140ms; }
.step:hover { border-color: var(--primary); }
.step-n { width: 30px; height: 30px; flex-shrink: 0; border-radius: 50%; background: var(--sc-high); color: var(--primary); font-family: 'Wix Madefor Display', sans-serif; font-weight: 700; font-size: 14px; display: grid; place-items: center; }
.info-title { font-family: 'Wix Madefor Display', sans-serif; font-size: 16px; font-weight: 600; color: var(--on-surface); margin-bottom: 2px; }
.info-text { font-size: 14px; color: var(--on-surface-variant); line-height: 22px; }

/* ── Inputs ─────────────────────────────────────────────────────────────────── */
.stTextInput > label { display: none !important; }
.stTextInput > div > div { background: transparent !important; border: none !important; box-shadow: none !important; }
.stTextInput input {
    background-color: var(--sc-lowest) !important; border: 1px solid var(--outline-variant) !important;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='%238F6F70'%3E%3Cpath d='M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z'/%3E%3C/svg%3E") !important;
    background-repeat: no-repeat !important; background-position: 14px center !important;
    border-radius: var(--r-sm) !important; color: var(--on-surface) !important;
    font-family: 'Instrument Sans', sans-serif !important;
    font-size: 16px !important; height: 48px !important; padding: 0 16px 0 44px !important;
    transition: border-color var(--t-state), box-shadow var(--t-state);
}
.stTextInput input:hover { border-color: var(--outline) !important; }
.stTextInput input:focus { border-color: var(--primary) !important; box-shadow: 0 0 0 2px var(--primary) !important; }
.stTextInput input::placeholder { color: var(--outline) !important; }

/* ── Buttons ────────────────────────────────────────────────────────────────── */
button[kind="primary"], [data-testid="stBaseButton-primary"] {
    background: var(--primary) !important; color: var(--on-primary) !important;
    border: 1px solid var(--primary) !important; border-radius: var(--r-sm) !important;
    font-weight: 600 !important; min-height: 48px; padding: 0 26px !important;
    transition: background var(--t-state), border-color var(--t-state), transform var(--t-state) !important; box-shadow: none !important;
}
button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover { background: var(--primary-container) !important; border-color: var(--primary-container) !important; }
button[kind="primary"]:active, [data-testid="stBaseButton-primary"]:active { transform: translateY(1px); }
button[kind="secondary"], [data-testid="stBaseButton-secondary"] {
    background: var(--sc-lowest) !important; color: var(--on-surface) !important;
    border: 1px solid var(--outline-variant) !important; border-radius: var(--r-sm) !important;
    font-weight: 500 !important; transition: border-color var(--t-state), background var(--t-state) !important; box-shadow: none !important;
}
button[kind="secondary"]:hover, [data-testid="stBaseButton-secondary"]:hover { border-color: var(--primary) !important; background: var(--sc-low) !important; color: var(--on-surface) !important; }
.stButton > button p { color: inherit !important; font-size: 14px !important; font-weight: inherit !important; font-family: 'Instrument Sans', sans-serif !important; white-space: nowrap; }
.stButton > button:disabled { background: var(--sc-high) !important; color: var(--outline) !important; border-color: var(--outline-variant) !important; cursor: not-allowed !important; }
[class*="st-key-start_btn"] button { width: 100%; }
[class*="st-key-chip_"] button { width: 100%; min-height: 34px !important; border-radius: var(--r-full) !important; padding: 0 12px !important; }
[class*="st-key-chip_"] button p { font-size: 13px !important; }
[class*="st-key-new_topic_side"] button { width: 100%; }

/* ── Topic card ─────────────────────────────────────────────────────────────── */
.topic-card { position: relative; overflow: hidden; display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-lg); padding: 18px 26px; margin-bottom: 28px; animation: rise 260ms var(--ease-enter) both; }
.topic-card-left { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
.topic-card-name { font-family: 'Wix Madefor Display', sans-serif; font-size: 24px; font-weight: 700; letter-spacing: -0.3px; color: var(--on-surface); }
.chip-blue { font-size: 13px; font-weight: 500; padding: 3px 12px; border-radius: var(--r-full); background: var(--secondary-container); color: var(--on-secondary-container); }
.topic-card-meta { font-size: 13px; color: var(--on-surface-variant); }

.bar { height: 8px; border-radius: var(--r-full); background: var(--sc-highest); overflow: hidden; }
.bar > div { height: 100%; border-radius: var(--r-full); background: var(--primary); transition: width 200ms var(--ease-enter); }
.bar > div.val-high { background: var(--tertiary); } .bar > div.val-mid { background: var(--secondary); } .bar > div.val-low { background: var(--error); }

/* ── Outline (subtopics) ────────────────────────────────────────────────────── */
.outline-head { display: flex; justify-content: space-between; gap: 8px; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--on-surface-variant); margin: 4px 4px 12px; }
.outline-head span:last-child { letter-spacing: 0; text-transform: none; text-align: right; }
.outline-item { display: flex; align-items: flex-start; gap: 12px; background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 14px 14px; margin-bottom: 12px; transition: border-color var(--t-state), transform var(--t-state); animation: rise 280ms var(--ease-enter) both; }
.outline-n { width: 28px; height: 28px; flex-shrink: 0; border-radius: 50%; display: grid; place-items: center; font-family: 'Wix Madefor Display', sans-serif; font-size: 13px; font-weight: 700; border: 1.5px solid var(--outline-variant); color: var(--on-surface-variant); background: var(--sc-lowest); }
.outline-body { flex: 1; min-width: 0; }
.outline-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.outline-name { font-family: 'Wix Madefor Display', sans-serif; font-size: 16px; font-weight: 600; color: var(--on-surface); line-height: 22px; }
.outline-icon { font-size: 16px; font-weight: 700; color: var(--primary); }
.outline-brief { font-size: 14px; color: var(--on-surface-variant); line-height: 21px; margin-top: 4px; }
.outline-item.active { border-color: var(--primary); box-shadow: 0 0 0 1px var(--primary); background: var(--sc-low); }
.outline-item.active .outline-n { background: var(--primary); border-color: var(--primary); color: var(--on-primary); }
.outline-item.active .outline-name { color: var(--primary); }
.outline-item.done .outline-n { background: var(--tertiary); border-color: var(--tertiary); color: var(--surface); }
.outline-item.done .outline-icon { color: var(--tertiary); }
.outline-item.locked { background: var(--sc-low); }
.outline-item.locked .outline-name { color: var(--on-surface-variant); }

/* ── Main pane ──────────────────────────────────────────────────────────────── */
.pane { background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-top: 3px solid var(--primary); border-radius: var(--r-md); padding: 24px 28px 28px; margin-bottom: 16px; animation: rise 280ms var(--ease-enter) both; }
.pane-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; }
.pane-kicker { font-size: 13px; color: var(--secondary); font-weight: 600; margin-bottom: 2px; }
.pane-title { font-family: 'Wix Madefor Display', sans-serif; font-size: 30px; font-weight: 700; line-height: 38px; letter-spacing: -0.4px; color: var(--on-surface); }
.meta-row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 14px; }
.meta { font-size: 12px; font-weight: 500; padding: 4px 10px; border-radius: var(--r-full); background: var(--sc-low); border: 1px solid var(--outline-variant); color: var(--on-surface-variant); }
.pane-rule { height: 1px; background: var(--outline-variant); margin: 18px 0 20px; }
.eyebrow { font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--on-surface-variant); margin: 0 0 10px; }
.pane-lead { font-size: 18px; line-height: 30px; color: var(--on-surface); margin: 0 0 28px; }
.status-chip { font-size: 12px; font-weight: 500; padding: 4px 12px; border-radius: var(--r-sm); border: 1px solid var(--outline-variant); background: var(--sc-low); color: var(--on-surface-variant); white-space: nowrap; }
.status-chip.ok { color: var(--tertiary); border-color: var(--tertiary); background: var(--success-container); }
.status-chip.bad { color: var(--error); border-color: var(--error); background: var(--error-container); }

/* Resources */
.res { --rc: var(--secondary); position: relative; display: flex; align-items: center; gap: 14px; background: var(--pane-tint); border: 1px solid var(--outline-variant); border-left: 3px solid var(--rc); border-radius: var(--r-md); padding: 12px 16px 12px 14px; margin-bottom: 10px; transition: border-color var(--t-state), background var(--t-state), transform var(--t-state); }
.res:hover { border-color: var(--rc); background: var(--sc-low); transform: translateX(2px); }
.res.t-video { --rc: var(--primary); } .res.t-handson { --rc: var(--tertiary); } .res.t-reading { --rc: var(--secondary); } .res.t-web { --rc: var(--outline); }
.res a { color: var(--on-surface) !important; text-decoration: none !important; }
.res a::after { content: ""; position: absolute; inset: 0; }
.res:hover a { color: var(--rc) !important; }
.res-ico { width: 40px; height: 40px; flex-shrink: 0; border-radius: var(--r-md); background: var(--sc-lowest); border: 1px solid var(--outline-variant); display: grid; place-items: center; font-size: 18px; }
.res-type { font-size: 11px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--rc); margin-bottom: 1px; }
.res-title { font-weight: 600; font-size: 16px; line-height: 24px; word-break: break-word; }
.res-why { font-size: 14px; color: var(--on-surface-variant); line-height: 21px; margin-top: 2px; word-break: break-word; }
.res-go { font-size: 13px; font-weight: 600; color: var(--on-surface-variant); white-space: nowrap; }
.res:hover .res-go { color: var(--rc); }

/* Quick-check teaser */
.qc-card { display: flex; align-items: center; gap: 16px; background: linear-gradient(135deg, var(--pane-tint), var(--sc-lowest)); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 18px 22px; margin-bottom: 14px; animation: rise 320ms var(--ease-enter) both; }
.qc-ico { width: 44px; height: 44px; flex-shrink: 0; border-radius: 50%; background: var(--secondary-container); color: var(--on-secondary-container); display: grid; place-items: center; font-size: 20px; }
.qc-title { font-family: 'Wix Madefor Display', sans-serif; font-size: 18px; font-weight: 600; color: var(--on-surface); }
.qc-text { font-size: 14px; line-height: 22px; color: var(--on-surface-variant); }
.qc-dots { display: flex; gap: 5px; margin-left: auto; }
.qc-dots i { width: 8px; height: 8px; border-radius: 50%; background: var(--sc-highest); display: block; }

/* ── Quiz ───────────────────────────────────────────────────────────────────── */
.q-prog { display: flex; align-items: center; gap: 14px; margin: 0 0 16px; }
.q-prog-t { font-size: 13px; font-weight: 600; color: var(--on-surface-variant); white-space: nowrap; }
.q-prog .bar { flex: 1; }
.q-dots { display: flex; gap: 6px; }
.q-dots i { width: 10px; height: 10px; border-radius: 50%; border: 1.5px solid var(--outline-variant); display: block; transition: background var(--t-state), border-color var(--t-state); }
.q-dots i.on { background: var(--primary); border-color: var(--primary); }
.quiz-card { display: flex; gap: 14px; align-items: flex-start; background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 18px 22px; margin: 4px 0 8px; }
.q-badge { width: 30px; height: 30px; flex-shrink: 0; border-radius: 50%; background: var(--secondary-container); color: var(--on-secondary-container); font-family: 'Wix Madefor Display', sans-serif; font-weight: 700; font-size: 14px; display: grid; place-items: center; }
.q-number { font-size: 12px; font-weight: 500; letter-spacing: 0.2px; color: var(--secondary); margin-bottom: 2px; }
.q-text { font-size: 16px; font-weight: 600; color: var(--on-surface); line-height: 26px; }
div[data-testid="stRadio"] > label { display: none !important; }
div[data-testid="stRadio"] div[role="radiogroup"] { gap: 8px !important; display: flex !important; flex-direction: column !important; margin-bottom: 20px; }
div[data-testid="stRadio"] label {
    background: var(--sc-lowest) !important; border: 1px solid var(--outline-variant) !important;
    border-radius: var(--r-sm) !important; padding: 10px 16px !important; cursor: pointer !important;
    transition: border-color var(--t-state), background var(--t-state);
}
div[data-testid="stRadio"] label:hover { border-color: var(--primary) !important; background: var(--sc-low) !important; }
div[data-testid="stRadio"] label:has(input:checked) { border-color: var(--primary) !important; background: var(--sc-high) !important; box-shadow: 0 0 0 1px var(--primary); }
div[data-testid="stRadio"] label p { color: var(--on-surface) !important; font-size: 14px !important; }

/* ── Score ──────────────────────────────────────────────────────────────────── */
.score-hero { position: relative; overflow: hidden; display: flex; align-items: center; gap: 28px; flex-wrap: wrap; background: var(--pane-tint); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 22px 26px; margin-bottom: 28px; }
.score-pct { font-family: 'Wix Madefor Display', sans-serif; font-size: 28px; font-weight: 700; letter-spacing: -0.4px; color: var(--on-surface); }
.score-label { font-size: 15px; color: var(--on-surface-variant); margin-top: 2px; }
.confetti { position: absolute; inset: 0; pointer-events: none; }
.confetti i { position: absolute; top: 0; width: 7px; height: 11px; border-radius: 2px; opacity: 0; animation: fall 2.4s ease-in both; }

.answer-row { display: flex; align-items: flex-start; gap: 12px; padding: 12px 16px; border-radius: var(--r-md); margin-bottom: 8px; font-size: 14px; line-height: 22px; }
.answer-correct { background: var(--success-container); border: 1px solid var(--tertiary); color: var(--on-surface); }
.answer-wrong   { background: var(--error-container); border: 1px solid var(--error); color: var(--on-error-container); }
.answer-icon { font-weight: 700; flex-shrink: 0; }
.answer-correct .answer-icon { color: var(--tertiary); }
.answer-wrong .answer-icon { color: var(--error); }
.answer-text { flex: 1; }
.answer-expl { font-size: 13px; margin-top: 4px; opacity: 0.88; }

/* ── Final ──────────────────────────────────────────────────────────────────── */
.final-card { position: relative; overflow: hidden; display: flex; align-items: center; gap: 32px; flex-wrap: wrap; background: var(--sc-lowest); border: 1px solid var(--primary); border-radius: var(--r-lg); padding: 32px 36px; margin-bottom: 20px; animation: rise 300ms var(--ease-enter) both; }
.final-card .lens { right: -30px; top: -30px; opacity: .5; }
.final-k { font-size: 13px; font-weight: 600; color: var(--secondary); margin-bottom: 4px; }
.final-title { font-family: 'Wix Madefor Display', sans-serif; font-size: 36px; font-weight: 800; line-height: 44px; letter-spacing: -0.6px; color: var(--on-surface); margin-bottom: 6px; }
.final-sub { color: var(--on-surface-variant); font-size: 16px; line-height: 26px; max-width: 440px; }
.stat-grid { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 28px; }
.stat-card { flex: 1; min-width: 180px; background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 16px 20px; animation: rise 320ms var(--ease-enter) both; }
.stat-card .big { font-family: 'Wix Madefor Display', sans-serif; font-size: 32px; font-weight: 700; line-height: 40px; }
.stat-card .lbl { font-size: 13px; color: var(--on-surface-variant); }
.bar-row { background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 14px 18px; margin-bottom: 8px; }
.bar-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; font-size: 14px; }
.bar-name { color: var(--on-surface); font-weight: 600; }
.bar-val { font-family: 'Source Code Pro', monospace; font-weight: 600; font-size: 13px; }
.val-high { color: var(--tertiary); } .val-mid { color: var(--secondary); } .val-low { color: var(--error); }
.section-title { font-family: 'Wix Madefor Display', sans-serif; font-size: 20px; font-weight: 600; letter-spacing: -0.15px; color: var(--on-surface); margin: 0 0 12px; }

/* ── Loading skeleton ───────────────────────────────────────────────────────── */
.load-steps { list-style: none; padding: 0; margin: 20px 0 28px; display: flex; flex-direction: column; gap: 10px; }
.load-steps li { display: flex; align-items: center; gap: 12px; font-size: 15px; color: var(--on-surface-variant); }
.load-steps li i { width: 10px; height: 10px; border-radius: 50%; background: var(--primary); display: block; animation: pulse 1.4s ease-in-out infinite; }
.load-steps li:nth-child(2) i { animation-delay: .35s; } .load-steps li:nth-child(3) i { animation-delay: .7s; }
.load-grid { display: grid; grid-template-columns: 1fr 2.15fr; gap: 28px; }
.sk { position: relative; overflow: hidden; background: var(--sc-high); border-radius: var(--r-sm); height: 14px; margin-bottom: 10px; }
.sk::after { content: ""; position: absolute; inset: 0; transform: translateX(-100%); background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--sc-lowest) 75%, transparent), transparent); animation: shimmer 1.4s infinite; }
.sk-card { background: var(--sc-lowest); border: 1px solid var(--outline-variant); border-radius: var(--r-md); padding: 16px; margin-bottom: 12px; }
@media (max-width: 760px) { .load-grid { grid-template-columns: 1fr; } }

/* ── Misc ───────────────────────────────────────────────────────────────────── */
.muted { font-size: 14px; color: var(--on-surface-variant); }
.try-label { font-size: 14px; color: var(--on-surface-variant); padding-top: 6px; }
.stSpinner > div { border-top-color: var(--primary) !important; }
.stAlert { border-radius: var(--r-sm) !important; }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
</style>
""", unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "phase": "start",
        "thread_id": str(uuid.uuid4()),
        "graph_state": None,
        "topic": "",
        "quiz_answers": [],
        "subtopics_done": [],
        # frontend-computed score (never read from graph)
        "fe_score": 0,
        "fe_passed": False,
        "questions_snap": [],
        "correct_answers_snap": [],
        # ── FIX: snapshot the subtopic index at submit time so the score
        #    phase uses the correct index even after the graph increments
        #    current_topic_counter.
        "submitted_topic_idx": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Helpers ────────────────────────────────────────────────────────────────────
def run_until_interrupt(inputs=None, command=None):
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    if command is not None:
        list(ai_tutor.stream(command, config, stream_mode="values"))
    else:
        list(ai_tutor.stream(inputs, config, stream_mode="values"))
    snapshot = ai_tutor.get_state(config)
    interrupt_val = (
        snapshot.tasks[0].interrupts[0].value
        if snapshot.tasks and snapshot.tasks[0].interrupts
        else None
    )
    return snapshot, interrupt_val


def compute_score(user_answers: list, correct_answers: list) -> tuple[int, int]:
    """
    Compare user_answers (list of 'a'/'b'/'c'/'d') against correct_answers
    (list of 'a'/'b'/'c'/'d') captured at submission time — never re-read
    from graph state so a retry quiz cannot corrupt the score.
    """
    total = len(correct_answers)
    if total == 0:
        return 0, 0
    score = sum(
        1
        for i, correct in enumerate(correct_answers)
        if i < len(user_answers) and user_answers[i].strip().lower() == correct.strip().lower()
    )
    return score, total


def esc(s) -> str:
    return html_mod.escape(" ".join(str(s).split()))


def clip(s, limit: int) -> str:
    s = " ".join(str(s).split())
    s = s[:limit] + ("…" if len(s) > limit else "")
    return html_mod.escape(s)


def _h(s: str) -> str:
    """Collapse multi-line HTML to one line so Markdown never splits the block."""
    return "".join(line.strip() for line in s.splitlines())


RES_META = {
    "video":      ("t-video",   "▶",  "Video"),
    "hands-on":   ("t-handson", "💻", "Hands-on"),
    "reading":    ("t-reading", "📄", "Reading"),
    "web search": ("t-web",     "🔍", "Web search"),
}


def score_color(score, total) -> str:
    pct = (score / total * 100) if total else 0
    if pct >= 80: return "val-high"
    if pct >= 60: return "val-mid"
    return "val-low"


def reset_all():
    for k in list(st.session_state.keys()):
        del st.session_state[k]
    st.rerun()


def lens_decor(extra_class: str = "") -> str:
    return (
        f'<div class="lens {extra_class}"><div class="rg a"></div><div class="rg b"></div><div class="rg c"></div>'
        '<div class="orbit"><i></i></div><div class="orbit o2"><i></i></div><div class="core">🔍</div></div>'
    )


def confetti_html() -> str:
    lefts  = [6, 14, 22, 31, 40, 48, 57, 65, 73, 81, 89, 95, 11, 52, 36, 78]
    delays = [0, .2, .5, .1, .7, .3, .9, .15, .6, .4, .8, .25, 1.0, .55, .35, .05]
    colors = ["var(--primary)", "var(--secondary)", "var(--tertiary)", "var(--primary-container)"]
    bits = "".join(
        f'<i style="left:{l}%;animation-delay:{d}s;background:{colors[i % 4]}"></i>'
        for i, (l, d) in enumerate(zip(lefts, delays))
    )
    return f'<div class="confetti">{bits}</div>'


TIPS = {
    "start":     ("Tip", "Be specific. “Backpropagation in neural networks” gives a sharper path than just “AI”."),
    "loading":   ("Tip", "Good paths take a moment. Subtopics are ordered so each one builds on the last."),
    "resources": ("Tip", "Skim the resources first, then take the quiz. Testing yourself beats rereading."),
    "quiz":      ("Tip", "Trust your first instinct, then check the breakdown. Wrong answers teach the most."),
    "score":     ("Tip", "Missed a few? Revisit the resource that matches the question before retrying."),
    "final":     ("Tip", "Come back to weak subtopics in a few days. Spaced practice makes it stick."),
}

BOOK_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M21 5c-1.11-.35-2.33-.5-3.5-.5-1.95 0-4.05.4-5.5 1.5-1.45-1.1-3.55-1.5-5.5-1.5S2.45 4.9 1 6v14.65c0 .25.25.5.5.5.1 0 .15-.05.25-.05C3.1 20.45 5.05 20 6.5 20c1.95 0 4.05.4 5.5 1.5 1.35-.85 3.8-1.5 5.5-1.5 1.65 0 3.35.3 4.75 1.05.1.05.15.05.25.05.25 0 .5-.25.5-.5V6c-.6-.45-1.25-.75-2-1zm0 13.5c-1.1-.35-2.3-.5-3.5-.5-1.7 0-4.15.65-5.5 1.5V8c1.35-.85 3.8-1.5 5.5-1.5 1.2 0 2.4.15 3.5.5v11.5z"/></svg>'
LENS_SVG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>'


# ── Shared UI blocks ───────────────────────────────────────────────────────────
def _progress_state():
    """(subtopics, current, done_ids) from graph state, or None before a path exists."""
    gs = st.session_state.graph_state
    if not gs or "sub_topic" not in gs:
        return None
    subtopics = gs["sub_topic"].sub_topic
    current   = gs.get("current_topic_counter", 0)
    done_ids  = {d["idx"] for d in st.session_state.subtopics_done if isinstance(d, dict)}
    return subtopics, current, done_ids


def render_sidebar():
    ps = _progress_state()
    done = [d for d in st.session_state.subtopics_done if isinstance(d, dict)]
    tip_k, tip_t = TIPS.get(st.session_state.phase, TIPS["start"])
    with st.sidebar:
        st.markdown(_h(f"""
        <div class="brand">
          <div class="brand-logo">{BOOK_SVG}</div>
          <div><div class="brand-name">TopicLens</div><div class="brand-sub">Study decomposer</div></div>
        </div>
        <div class="side-rule"></div>
        """), unsafe_allow_html=True)

        if ps:
            subtopics, _, done_ids = ps
            total = len(subtopics)
            completed = len(done_ids)
            pct = int(completed / total * 100) if total else 0
            avg = int(sum(d.get("score", 0) for d in done) / (len(done) * 5) * 100) if done else 0
            st.markdown(_h(f"""
            <div class="side-label">Current topic</div>
            <div class="side-value">{esc(st.session_state.topic)}</div>
            <div class="side-ring">
              <div class="ring" style="--p:{pct};--s:64px;--w:7px;"><span>{pct}<small>%</small></span></div>
              <div><div class="side-label" style="margin:0;">Progress</div>
              <div class="side-text">{completed} of {total} subtopics completed</div></div>
            </div>
            <div class="side-rule"></div>
            <div class="stat-row"><span>Average score</span><span class="stat-val">{avg}%</span></div>
            <div class="stat-row"><span>Pass mark</span><span class="stat-val">75%</span></div>
            <div class="stat-row"><span>Questions per quiz</span><span class="stat-val">5</span></div>
            """), unsafe_allow_html=True)
        else:
            st.markdown(_h("""
            <div class="side-label">How it works</div>
            <div class="side-text">Break a topic into subtopics, study the resources for each, then take a quick check to move on.</div>
            <div class="side-rule"></div>
            <div class="stat-row"><span>Pass mark</span><span class="stat-val">75%</span></div>
            <div class="stat-row"><span>Questions per quiz</span><span class="stat-val">5</span></div>
            """), unsafe_allow_html=True)

        if st.session_state.phase != "start":
            st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
            if st.button("Start a new topic", key="new_topic_side"):
                reset_all()

        st.markdown(_h(f"""
        <div class="tip"><div class="tip-k">{tip_k}</div><div class="tip-t">{tip_t}</div></div>
        <div class="side-foot">Your progress is kept until you start a new topic.</div>
        """), unsafe_allow_html=True)


def render_topbar(status: str, live: bool = False):
    dot = '<i class="dot"></i>' if live else ""
    st.markdown(_h(f"""
    <div class="topbar">
      <div class="topbar-left">{LENS_SVG}<span>Topic breakdown workspace</span></div>
      <span class="topbar-chip">{dot}{esc(status)}</span>
    </div>
    """), unsafe_allow_html=True)


def render_topic_card():
    ps = _progress_state()
    if not ps:
        return None
    subtopics, current, done_ids = ps
    total = len(subtopics)
    completed = len(done_ids)
    pct = int(completed / total * 100) if total else 0
    st.markdown(_h(f"""
    <div class="topic-card">
      <div class="topic-card-left">
        <div class="ring" style="--p:{pct};--s:52px;--w:6px;"><span>{pct}<small>%</small></span></div>
        <span class="topic-card-name">{esc(st.session_state.topic)}</span>
        <span class="chip-blue">{total} subtopics</span>
      </div>
      <span class="topic-card-meta">{completed} of {total} reviewed</span>
    </div>
    """), unsafe_allow_html=True)
    return ps


def render_outline(subtopics, current, done_ids):
    items = ""
    for i, sub in enumerate(subtopics):
        if i in done_ids:
            state, icon, num = "done", "", "✓"
        elif i == current:
            state, icon, num = "active", "›", str(i + 1)
        else:
            state, icon, num = "locked", "", str(i + 1)
        items += (
            f'<div class="outline-item {state}" style="animation-delay:{i * 60}ms">'
            f'<span class="outline-n">{num}</span><div class="outline-body"><div class="outline-row">'
            f'<span class="outline-name">{esc(sub.subtopic_name)}</span>'
            f'<span class="outline-icon">{icon}</span></div>'
            f'<div class="outline-brief">{clip(sub.breif, 90)}</div></div></div>'
        )
    st.markdown(
        '<div class="outline-head"><span>Subtopics</span><span>Pass each quiz to unlock the next</span></div>' + items,
        unsafe_allow_html=True,
    )


def workspace(status: str):
    """Top bar + topic card + (outline | main pane). Returns the main-pane column."""
    render_topbar(status)
    ps = render_topic_card()
    left, right = st.columns([1, 2.15], gap="large")
    if ps:
        with left:
            render_outline(*ps)
    return right


# ── Phase router ───────────────────────────────────────────────────────────────
phase = st.session_state.phase

# (score phase renders the sidebar itself, after it records the pass)
if phase != "score":
    render_sidebar()


# ── START ──────────────────────────────────────────────────────────────────────
if phase == "start":
    render_topbar("Ready")
    st.markdown(_h(f"""
    <div class="hero">
      <div class="hero-text">
        <span class="live-pill"><i class="dot"></i>AI study workspace</span>
        <div class="hero-title">Break down <span class="hl">any topic</span></div>
        <div class="hero-sub">Enter a subject and get a structured study path: clear subtopics, curated resources and a quick check to lock it in.</div>
      </div>
      {lens_decor()}
    </div>
    """), unsafe_allow_html=True)

    with st.container(key="search_card"):
        st.markdown('<div class="field-label">Topic to study</div>', unsafe_allow_html=True)
        c_input, c_btn = st.columns([5, 1.6], gap="small")
        with c_input:
            topic = st.text_input("topic", placeholder="e.g. Transformers in NLP, Docker networking, Calculus derivatives",
                                  label_visibility="collapsed")
        with c_btn:
            start_clicked = st.button("Break down topic", type="primary", key="start_btn")

        examples = ["Neural networks", "Cellular respiration", "Keynesian economics", "Constitutional law"]
        cols = st.columns([0.45, 1.25, 1.55, 1.6, 1.45, 2.0], gap="small")
        with cols[0]:
            st.markdown('<div class="try-label">Try:</div>', unsafe_allow_html=True)
        for i, ex in enumerate(examples):
            with cols[i + 1]:
                if st.button(ex, key=f"chip_{i}"):
                    st.session_state.topic = ex
                    st.session_state.phase = "loading"
                    st.rerun()

    if start_clicked:
        if topic.strip():
            st.session_state.topic = topic.strip()
            st.session_state.phase = "loading"
            st.rerun()
        else:
            st.error("Enter a topic to continue.")

    st.markdown(_h("""
    <div class="steps">
      <div class="step"><span class="step-n">1</span><div>
        <div class="info-title">Break it down</div>
        <div class="info-text">Your topic is split into bite-sized subtopics in a logical learning order.</div></div></div>
      <div class="step"><span class="step-n">2</span><div>
        <div class="info-title">Study the best sources</div>
        <div class="info-text">Videos, articles and hands-on guides picked for each subtopic.</div></div></div>
      <div class="step"><span class="step-n">3</span><div>
        <div class="info-title">Check and advance</div>
        <div class="info-text">Score 75% or more on each quick check to unlock the next subtopic.</div></div></div>
    </div>
    """), unsafe_allow_html=True)


# ── LOADING ────────────────────────────────────────────────────────────────────
elif phase == "loading":
    render_topbar("Building path", live=True)
    sk_cards = "".join(
        '<div class="sk-card"><div class="sk" style="width:60%"></div><div class="sk" style="width:90%;margin-bottom:0"></div></div>'
        for _ in range(4)
    )
    st.markdown(_h(f"""
    <div class="pane-kicker">Building your study path</div>
    <div class="hero-title" style="font-size:40px;line-height:48px;margin-bottom:0;">{esc(st.session_state.topic)}</div>
    <ul class="load-steps">
      <li><i></i>Breaking your topic into subtopics</li>
      <li><i></i>Finding the best resources for each one</li>
      <li><i></i>Writing your quick checks</li>
    </ul>
    <div class="load-grid">
      <div>{sk_cards}</div>
      <div class="pane">
        <div class="sk" style="width:30%"></div><div class="sk" style="width:70%;height:26px;margin-bottom:22px"></div>
        <div class="sk" style="width:95%"></div><div class="sk" style="width:88%"></div><div class="sk" style="width:60%;margin-bottom:24px"></div>
        <div class="sk" style="height:56px"></div><div class="sk" style="height:56px"></div>
      </div>
    </div>
    """), unsafe_allow_html=True)

    with st.spinner("Generating subtopics and fetching resources…"):
        snapshot, interrupt_val = run_until_interrupt(
            inputs={
                "topic": st.session_state.topic,
                "current_topic_counter": 0,
                "score_per_subtopic": [],
                "user_answers": [],
            }
        )
        st.session_state.graph_state = snapshot.values
        st.session_state.phase = "resources" if interrupt_val is not None else "final"
    st.rerun()


# ── RESOURCES ─────────────────────────────────────────────────────────────────
elif phase == "resources":
    gs  = st.session_state.graph_state
    idx = gs.get("current_topic_counter", 0)
    sub = gs["sub_topic"].sub_topic[idx]
    total_sub = len(gs["sub_topic"].sub_topic)

    with workspace("Study"):
        res_html = ""
        n_res = 0
        resources = gs.get("resource_of_current_subtopic")
        if resources:
            for r in resources.resource:
                n_res += 1
                cls, ico, label = RES_META.get(r.type.lower(), RES_META["reading"])
                why = clip(r.why_this_resource, 200)
                title_clean = esc(r.title)
                url_clean   = r.url.replace('"', '%22')
                res_html += (
                    f'<div class="res {cls}" style="animation:rise 280ms var(--ease-enter) both;animation-delay:{n_res * 50}ms">'
                    f'<div class="res-ico">{ico}</div><div style="flex:1;min-width:0;">'
                    f'<div class="res-type">{label}</div>'
                    f'<div class="res-title"><a href="{url_clean}" target="_blank">{title_clean}</a></div>'
                    f'<div class="res-why">{why}</div></div><span class="res-go">Open ↗</span></div>'
                )

        st.markdown(
            f'<div class="pane"><div class="pane-top"><div>'
            f'<div class="pane-kicker">Subtopic {idx + 1} of {total_sub}</div>'
            f'<div class="pane-title">{esc(sub.subtopic_name)}</div></div>'
            f'<span class="status-chip">Studying</span></div>'
            f'<div class="meta-row"><span class="meta">📚 {n_res} resources</span>'
            f'<span class="meta">🧠 5 questions</span><span class="meta">🎯 75% to advance</span></div>'
            f'<div class="pane-rule"></div>'
            f'<div class="eyebrow">Core intuition</div>'
            f'<p class="pane-lead">{esc(sub.breif)}</p>'
            f'<div class="eyebrow">Study resources</div>{res_html}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="qc-card"><div class="qc-ico">🧠</div><div>'
            f'<div class="qc-title">Quick check</div>'
            f'<div class="qc-text">5 questions on {esc(sub.subtopic_name)}. Score 75% or more to unlock the next subtopic.</div></div>'
            f'<div class="qc-dots"><i></i><i></i><i></i><i></i><i></i></div></div>',
            unsafe_allow_html=True,
        )

        if st.button("Take the quiz", type="primary", key="take_quiz"):
            st.session_state.phase = "quiz"
            st.session_state.quiz_answers = []
            st.rerun()


# ── QUIZ ───────────────────────────────────────────────────────────────────────
elif phase == "quiz":
    gs   = st.session_state.graph_state
    idx  = gs.get("current_topic_counter", 0)
    sub  = gs["sub_topic"].sub_topic[idx]
    quiz = gs.get("quiz")
    total_sub = len(gs["sub_topic"].sub_topic)

    with workspace("Quick check"):
        st.markdown(_h(f"""
        <div class="pane" style="margin-bottom:16px;">
          <div class="pane-top"><div>
            <div class="pane-kicker">Subtopic {idx + 1} of {total_sub} · Quick check</div>
            <div class="pane-title">{esc(sub.subtopic_name)}</div>
          </div><span class="status-chip">75% to advance</span></div>
        </div>
        """), unsafe_allow_html=True)

        progress_slot = st.empty()
        answers_collected = {}

        if quiz:
            for i, q in enumerate(quiz.question):
                st.markdown(_h(f"""
                <div class="quiz-card">
                  <span class="q-badge">{i + 1}</span>
                  <div><div class="q-number">Question {i + 1} of {len(quiz.question)}</div>
                  <div class="q-text">{esc(q.question)}</div></div>
                </div>
                """), unsafe_allow_html=True)

                chosen = st.radio(
                    label=f"q{i}",
                    options=[f"A.  {q.option.a}", f"B.  {q.option.b}",
                             f"C.  {q.option.c}", f"D.  {q.option.d}"],
                    key=f"quiz_q_{i}",
                    index=None,
                    label_visibility="collapsed",
                )
                answers_collected[i] = chosen

        n_total    = len(answers_collected)
        n_answered = sum(1 for v in answers_collected.values() if v is not None)
        dots = "".join(f'<i class="{"on" if v is not None else ""}"></i>' for v in answers_collected.values())
        pct_done = int(n_answered / n_total * 100) if n_total else 0
        progress_slot.markdown(_h(f"""
        <div class="q-prog">
          <span class="q-prog-t">{n_answered} of {n_total} answered</span>
          <div class="bar"><div style="width:{pct_done}%"></div></div>
          <div class="q-dots">{dots}</div>
        </div>
        """), unsafe_allow_html=True)

        all_answered = len(answers_collected) > 0 and all(v is not None for v in answers_collected.values())

        if not all_answered:
            st.markdown('<p class="muted">Answer all questions to submit.</p>', unsafe_allow_html=True)

        if st.button("Submit answers", type="primary", disabled=not all_answered, key="submit_quiz"):
            # Map "A.  something" → "a"
            final_answers = [
                answers_collected[i][0].lower()
                for i in range(len(quiz.question))
            ]

            # ── Snapshot correct answers NOW, before the graph can replace the quiz
            correct_answers_snapshot = [
                q.correct_answer.strip().lower() for q in quiz.question
            ]
            # ── Also snapshot question objects so the breakdown shows the RIGHT quiz
            questions_snapshot = list(quiz.question)

            st.session_state.quiz_answers           = final_answers
            st.session_state.correct_answers_snap   = correct_answers_snapshot
            st.session_state.questions_snap         = questions_snapshot
            # ── FIX: snapshot the subtopic index NOW, before the graph advances
            #    current_topic_counter, so the score phase marks the correct subtopic.
            st.session_state.submitted_topic_idx    = idx

            # ── FRONTEND SCORE CALCULATION (uses snapshot, immune to retry rewrites)
            score, total = compute_score(final_answers, correct_answers_snapshot)
            passed = (score / total * 100) >= 75 if total else False
            st.session_state.fe_score  = score
            st.session_state.fe_passed = passed
            # ─────────────────────────────────────────────────────────────────────

            with st.spinner("Submitting answers…"):
                snapshot, interrupt_val = run_until_interrupt(
                    command=Command(resume=final_answers)
                )
                st.session_state.graph_state        = snapshot.values
                st.session_state.phase              = "score"
                st.session_state.graph_has_interrupt = interrupt_val is not None
            st.rerun()


# ── SCORE ──────────────────────────────────────────────────────────────────────
elif phase == "score":
    gs = st.session_state.graph_state

    # ── FIX: use the index snapshotted at submit time, not the (now-advanced)
    #    current_topic_counter from the graph, so we mark the RIGHT subtopic.
    idx = st.session_state.get("submitted_topic_idx", gs.get("current_topic_counter", 0))

    # Always use the snapshotted questions & correct answers taken at submit time
    # so a retry-generated quiz never corrupts what's displayed here
    questions_snap       = st.session_state.get("questions_snap", [])
    correct_answers_snap = st.session_state.get("correct_answers_snap", [])
    user_answers         = st.session_state.get("quiz_answers", [])

    score  = st.session_state.fe_score
    total  = len(questions_snap) if questions_snap else 5
    pct    = int((score / total) * 100) if total else 0
    passed = st.session_state.fe_passed

    ring_color = "var(--tertiary)" if passed else "var(--error)"
    msg = "Nicely done. On to the next subtopic." if passed else "Not quite. Try a fresh quiz."

    # Mark done BEFORE anything renders so the outline, topic card and sidebar
    # all reflect the pass on this very render.
    if passed:
        done = st.session_state.subtopics_done
        if not any(d.get("idx") == idx for d in done):
            done.append({"idx": idx, "score": score})
            st.session_state.subtopics_done = done

    render_sidebar()

    sub_names = gs["sub_topic"].sub_topic
    sub_name  = sub_names[idx].subtopic_name if idx < len(sub_names) else "Results"

    with workspace("Results"):
        # Answer breakdown — rendered from snapshots, 100% stable
        rows = ""
        if questions_snap and user_answers:
            opt_getters = {
                "a": lambda q: q.option.a, "b": lambda q: q.option.b,
                "c": lambda q: q.option.c, "d": lambda q: q.option.d,
            }
            for i, q in enumerate(questions_snap):
                user_ans = user_answers[i] if i < len(user_answers) else "?"
                correct  = correct_answers_snap[i] if i < len(correct_answers_snap) else "?"
                is_correct = user_ans.strip().lower() == correct.strip().lower()
                row_cls    = "answer-correct" if is_correct else "answer-wrong"
                icon       = "✓" if is_correct else "✗"

                user_text    = opt_getters[user_ans](q) if user_ans in opt_getters else "?"
                correct_text = opt_getters[correct](q)  if correct  in opt_getters else "?"

                detail = (
                    f"Correct: {correct.upper()}. {esc(correct_text)}"
                    if is_correct else
                    f"Your answer: {user_ans.upper()}. {esc(user_text)} &nbsp;·&nbsp; Correct: {correct.upper()}. {esc(correct_text)}"
                )
                expl = (" · " + clip(q.explanation, 140)) if not is_correct and q.explanation else ""

                rows += (
                    f'<div class="{row_cls} answer-row"><span class="answer-icon">{icon}</span>'
                    f'<div class="answer-text"><strong>Q{i + 1}:</strong> {clip(q.question, 90)}'
                    f'<div class="answer-expl">{detail}{expl}</div></div></div>'
                )

        chip = '<span class="status-chip ok">Passed</span>' if passed else '<span class="status-chip bad">Below 75%</span>'
        breakdown = f'<div class="eyebrow">Answer breakdown</div>{rows}' if rows else ""
        celebrate = confetti_html() if passed else ""

        st.markdown(
            f'<div class="pane"><div class="pane-top"><div>'
            f'<div class="pane-kicker">Subtopic {idx + 1} of {len(sub_names)} · Results</div>'
            f'<div class="pane-title">{esc(sub_name)}</div></div>{chip}</div>'
            f'<div class="pane-rule"></div>'
            f'<div class="score-hero">{celebrate}'
            f'<div class="ring" style="--p:{pct};--s:112px;--w:10px;--c:{ring_color};">'
            f'<span>{score}<small>/{total}</small></span></div>'
            f'<div><div class="score-pct">{pct}%</div><div class="score-label">{msg}</div></div></div>'
            f'{breakdown}</div>',
            unsafe_allow_html=True,
        )

        graph_has_interrupt = st.session_state.get("graph_has_interrupt", False)

        if passed:
            if st.button("Continue", type="primary", key="continue_btn"):
                if graph_has_interrupt:
                    st.session_state.phase = "resources"
                else:
                    st.session_state.phase = "final"
                st.rerun()
        else:
            if st.button("Retry quiz", type="primary", key="retry_btn"):
                if graph_has_interrupt:
                    # Clear old radio selections so Streamlit doesn't pre-fill them
                    for k in list(st.session_state.keys()):
                        if k.startswith("quiz_q_"):
                            del st.session_state[k]
                    # Pull fresh quiz from graph (graph already ran generate_quiz again)
                    config   = {"configurable": {"thread_id": st.session_state.thread_id}}
                    snapshot = ai_tutor.get_state(config)
                    st.session_state.graph_state        = snapshot.values
                    st.session_state.quiz_answers       = []
                    st.session_state.questions_snap     = []
                    st.session_state.correct_answers_snap = []
                    st.session_state.phase = "quiz"
                else:
                    st.session_state.phase = "final"
                st.rerun()


# ── FINAL ──────────────────────────────────────────────────────────────────────
elif phase == "final":
    topic      = st.session_state.topic
    done_list  = st.session_state.subtopics_done   # [{idx, score}, ...]
    total_q    = len(done_list) * 5
    total_s    = sum(d.get("score", 0) for d in done_list)
    overall    = int((total_s / total_q) * 100) if total_q else 0
    oc         = "val-high" if overall >= 80 else ("val-mid" if overall >= 60 else "val-low")
    ring_c     = {"val-high": "var(--tertiary)", "val-mid": "var(--secondary)", "val-low": "var(--error)"}[oc]
    headline   = "Outstanding work" if overall >= 90 else ("Topic complete" if overall >= 75 else "Finished. Worth a second pass")

    # Also pull subtopic names from graph state for the table
    gs        = st.session_state.graph_state or {}
    subtopics = gs.get("sub_topic")

    render_topbar("Complete")

    st.markdown(_h(f"""
    <div class="final-card">
      {lens_decor()}
      <div class="ring" style="--p:{overall};--s:136px;--w:12px;--c:{ring_c};"><span>{overall}<small>%</small></span></div>
      <div>
        <div class="final-k">Course summary</div>
        <div class="final-title">{headline}</div>
        <div class="final-sub">You finished <strong style="color:var(--primary)">{esc(topic)}</strong>. Here's how you did across every subtopic.</div>
      </div>
    </div>
    <div class="stat-grid">
      <div class="stat-card"><div class="big {oc}">{overall}%</div><div class="lbl">Overall score</div></div>
      <div class="stat-card" style="animation-delay:70ms"><div class="big">{len(done_list)}</div><div class="lbl">Subtopics completed</div></div>
      <div class="stat-card" style="animation-delay:140ms"><div class="big">{total_s}/{total_q}</div><div class="lbl">Correct answers</div></div>
    </div>
    """), unsafe_allow_html=True)

    if done_list:
        st.markdown('<div class="section-title">Score by subtopic</div>', unsafe_allow_html=True)

        for d in done_list:
            idx  = d.get("idx", 0)
            sc   = d.get("score", 0)
            name = subtopics.sub_topic[idx].subtopic_name if subtopics and idx < len(subtopics.sub_topic) else f"Subtopic {idx + 1}"
            vc   = score_color(sc, 5)
            st.markdown(_h(f"""
            <div class="bar-row">
              <div class="bar-top"><span class="bar-name">{esc(name)}</span>
              <span class="bar-val {vc}">{sc}/5 ({int(sc / 5 * 100)}%)</span></div>
              <div class="bar"><div class="{vc}" style="width:{int(sc / 5 * 100)}%"></div></div>
            </div>
            """), unsafe_allow_html=True)

    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)

    if st.button("Start a new topic", type="primary", key="new_topic_main"):
        reset_all()
