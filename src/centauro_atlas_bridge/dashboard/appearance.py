"""Local brand assets and a small set of presentation-only overrides."""

import base64
from importlib.resources import files


def logo_bytes():
    return (
        files("centauro_atlas_bridge.dashboard")
        .joinpath("assets/centauro-simbolo-concepto.png")
        .read_bytes()
    )


def brand_html():
    encoded = base64.b64encode(logo_bytes()).decode("ascii")
    return (
        '<div class="cb-brand">'
        '<span class="cb-logo-tile"><span class="cb-emblem" role="img" aria-label="Símbolo de Centauro Bridge" '
        f'style="--cb-logo:url(data:image/png;base64,{encoded})"></span></span>'
        '<div><strong>Centauro</strong><span class="cb-wordmark">BRIDGE</span></div>'
        "</div>"
    )


STYLES = """<style>
.stApp {
    background: radial-gradient(ellipse at 88% 0%, rgba(121,174,96,0.055), transparent 42%),
        #0D1511;
}
.block-container {
    max-width: 1440px; padding: 4.5rem clamp(1.25rem, 3vw, 2.75rem) 3rem;
}
h1, h2, h3 {letter-spacing: -0.025em; text-wrap: balance;}
.stApp [data-testid="stHeader"] {background: rgba(13,21,17,0.94);}
.cb-brand {display: flex; align-items: center; gap: 0.7rem; margin-bottom: 1.5rem;}
.cb-brand strong {font-size: 1.2rem; color: #EEF3EA;}
.cb-wordmark {display: block; color: #A8B5A4; font-size: 0.8rem; letter-spacing: 0.16em;}
.cb-logo-tile {flex: 0 0 56px; background: #2B3A27; border-radius: 0.5rem;}
.cb-emblem {display: block; width: 56px; height: 56px; background: #79AE60;
    mask: var(--cb-logo) center / contain no-repeat;
    -webkit-mask: var(--cb-logo) center / contain no-repeat;}
[data-testid="stSidebar"] {
    border-right: 1px solid #2A3327;
    background: linear-gradient(180deg, #162019 0%, #101813 64%);
}
[data-testid="stSidebar"] [role="radiogroup"] {gap: 0.3rem;}
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.65rem 0.75rem; border: 1px solid transparent;
    border-radius: 0.6rem; min-height: 44px;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: rgba(121,174,96,0.12); border-color: rgba(121,174,96,0.23);
}
.stApp [data-testid="stCaptionContainer"] {
    color: #A8B5A4;
    font-size: 0.85rem;
    opacity: 1;
}
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(121,174,96,0.055), transparent 72%), #14201A;
    border-radius: 0.9rem;
    box-shadow: inset 0 1px 0 rgba(238,243,234,0.035), 0 8px 24px rgba(0,0,0,0.1);
}
[data-testid="stMetricLabel"] {color: #A8B5A4;}
[data-testid="stMetricValue"] {
    font-size: clamp(1.35rem, 2.1vw, 1.85rem); font-weight: 650;
    font-variant-numeric: tabular-nums; letter-spacing: -0.025em;
}
.stApp [data-testid="stForm"] {
    border-radius: 1rem; border-color: #2A3327;
    background: linear-gradient(150deg, rgba(238,243,234,0.025), transparent 65%);
    box-shadow: 0 10px 30px rgba(0,0,0,0.08);
}
.st-key-price_panel, .st-key-dataset_identity {background: #14201A;}
.st-key-dataset_identity {
    background: linear-gradient(110deg, #1B2D20, #14201A 70%);
    border-left: 3px solid #79AE60;
}
.stApp button {border-radius: 0.6rem; min-height: 2.5rem;}
button[kind^="primary"]:not(:disabled) {color: #10170D;}
button[kind^="primary"]:not(:disabled):hover {
    box-shadow: 0 4px 18px rgba(121,174,96,0.18);
}
.stApp :is(button, a, input, select, textarea, [tabindex]):focus-visible {
    outline: 2px solid #79AE60; outline-offset: 3px;}
/* Polished motion, without data-dependent illusions or animated financial values. */
.st-key-cb_hero {
    position: relative;
    overflow: hidden;
    padding: 1.25rem 1.6rem 1.4rem;
    border: 1px solid rgba(121,174,96,0.24);
    border-radius: 1rem;
    background: radial-gradient(ellipse at 94% 3%, rgba(121,174,96,0.08), transparent 55%),
        linear-gradient(115deg, #192B1F 0%, #14201A 58%, #101A15 100%);
    box-shadow: inset 0 1px 0 rgba(238,243,234,0.045), 0 14px 36px rgba(0,0,0,0.17);
    animation: cb-enter 340ms ease-out both;
}
.st-key-cb_hero::before {
    content: "";
    position: absolute;
    top: -7rem;
    right: -5rem;
    width: 18rem;
    height: 18rem;
    border-radius: 50%;
    background: radial-gradient(circle,rgba(121,174,96,0.16),transparent 68%);
    pointer-events: none;
}
.st-key-cb_hero h1 {letter-spacing: -0.04em; line-height: 1.12;}
.st-key-cb_hero [data-testid="stCaptionContainer"] {
    letter-spacing: 0.055em;
}
.st-key-price_panel, .st-key-dataset_identity {
    border-radius: 0.85rem;
    transition: border-color 180ms ease, box-shadow 180ms ease;
}
.st-key-price_panel:hover, .st-key-dataset_identity:hover {
    box-shadow: 0 12px 34px rgba(0,0,0,0.18);
}
.stApp button:not(:disabled) {
    transition: transform 150ms ease, box-shadow 150ms ease;
}
.stApp button:not(:disabled):hover {transform: translateY(-1px);}
.stApp button:not(:disabled):active {transform: translateY(0);}
.cb-logo-tile {transition: box-shadow 190ms ease;}
.cb-brand:hover .cb-logo-tile {box-shadow: 0 0 0 2px rgba(121,174,96,0.25);}
@keyframes cb-enter {
    from {opacity: 0; transform: translateY(8px);}
    to {opacity: 1; transform: translateY(0);}
}
@media (prefers-reduced-motion: reduce) {
    .st-key-cb_hero {animation: none;}
    .st-key-price_panel, .st-key-dataset_identity, .stApp button:not(:disabled), .cb-logo-tile {
        transition: none;
    }
    .stApp button:not(:disabled):hover, .stApp button:not(:disabled):active {
        transform: none;
    }
}
@media (max-width: 640px) {
    .block-container {padding: 4.5rem 1rem 3rem;}
    .st-key-cb_hero {padding: 1rem 1.1rem;}
    .st-key-cb_hero h1 {font-size: 1.65rem; overflow-wrap: anywhere;}
    [data-testid="stMetricValue"] {font-size: 1.45rem;}
}
/* Research workspace: charcoal surfaces, lime actions and stable native controls. */
.stApp {background: #101411; color: #EEF3EA;}
.stApp [data-testid="stHeader"] {background: rgba(16,20,17,0.96);}
.block-container {max-width: 1480px; padding-top: 3.8rem;}
.stApp [data-testid="stSidebar"] {background: #151A16; border-right-color: #303A30;}
.stApp [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #CCF689; color: #15200E; border-color: #CCF689;
}
.stApp [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {color: #15200E;}
.stApp .st-key-cb_hero {
    background: #101411; border: 0; box-shadow: none;
    padding: 0.6rem 0 1.2rem;
}
.stApp .st-key-cb_hero::before {display: none;}
.stApp .st-key-cb_hero h1 {font-weight: 650;}
.stApp [data-testid="stMetric"] {background: #1A211B; border-color: #303B30; box-shadow: none;}
.stApp [data-testid="stVerticalBlockBorderWrapper"] {border-radius: 1rem;}
.st-key-library_panel, .st-key-price_panel, .st-key-dataset_identity, .st-key-request_review {
    background: #1A211B; border-radius: 1rem;
}
.stApp button[kind="primary"]:not(:disabled), .stApp button[kind="primaryFormSubmit"]:not(:disabled) {
    background: #CCF689; border-color: #CCF689; color: #15200E;
}
.stApp button[kind="primary"]:not(:disabled):hover {background: #D9FAA7; border-color: #D9FAA7;}
.cb-dataset-card {background: #232D22; border: 1px solid #4A603D; border-radius: 1rem; padding: 1.2rem; margin: 0.2rem 0 0.8rem;}
.cb-card-top {display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; flex-wrap: wrap;}
.cb-card-top strong {font-size: 1.55rem; color: #F1F6EA; letter-spacing: -0.03em;}
.cb-card-top span {font-size: 0.78rem; color: #DAEDCA; background: #35472C; padding: 0.3rem 0.65rem; border-radius: 0.5rem;}
.cb-card-facts {display: grid; grid-template-columns: 1fr 1fr; gap: 1.2rem; margin-top: 1rem; font-size: 0.9rem;}
.cb-card-facts small {display: block; color: #B5C2AE; font-size: 0.77rem; margin-bottom: 0.25rem;}
.stApp [data-testid="stTabs"] [role="tablist"] {gap: 0.5rem; flex-wrap: wrap;}
.stApp [data-testid="stTabs"] [role="tab"] {white-space: normal; height: auto; min-height: 44px;}
.stApp [data-testid="stCaptionContainer"] {opacity: 1; color: #B5C2AE;}
@media (max-width: 640px) {
    .cb-card-facts {grid-template-columns: 1fr; gap: 0.8rem;}
    .block-container {padding-top: 4rem;}
    .stApp .st-key-cb_hero h1 {font-size: 1.8rem;}
}
</style>"""
