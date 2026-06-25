"""
==========================================================================================
 config.py — Static configuration: visual styling and local mock data layer
==========================================================================================
"""

# ==========================================================================================
# CUSTOM CSS — GardenAI visual identity
# ------------------------------------------------------------------------------------------
# Rebuilt to fix several broken/overlapping rule blocks from the previous version
# (mismatched braces had silently merged .page-banner into .bed-cell, and
# .feature-chip into the grid-mode rules). Same green/cream/terracotta palette,
# now with consistent structure plus a small set of tasteful, reduced-motion-aware
# animations so the app feels alive rather than static.
# ==========================================================================================

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --bg:           #F7F4EE;
    --bg-deep:      #EDE8DC;
    --surface:      #FFFFFF;
    --surface-2:    #F9F7F3;
    --border:       #DDD8CC;
    --border-soft:  #EAE6DC;

    --green-900:    #1A2E1A;
    --green-700:    #2D4A2D;
    --green-500:    #3D6B3D;
    --green-300:    #6B9E6B;
    --green-100:    #C8DBC8;
    --green-50:     #EBF3EB;

    --amber-800:    #5C3D1E;
    --amber-600:    #8B5E2E;
    --amber-400:    #C4882A;
    --amber-200:    #E8C98A;
    --amber-50:     #FBF3E2;

    --terra-600:    #A0522D;
    --terra-400:    #CD7040;
    --terra-100:    #F2D4C0;

    --text-primary:   #1A2418;
    --text-secondary: #4A5644;
    --text-muted:     #7A8674;
    --text-inverse:   #F7F4EE;

    --radius-sm:  8px;
    --radius-md:  14px;
    --radius-lg:  20px;
    --radius-xl:  28px;

    --shadow-sm:  0 1px 3px rgba(26,36,24,0.08);
    --shadow-md:  0 4px 16px rgba(26,36,24,0.10);
    --shadow-lg:  0 8px 32px rgba(26,36,24,0.13);

    --transition: all 0.18s ease;
}

*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, sans-serif;
    font-size: 15px;
    line-height: 1.6;
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
}

.stApp { background-color: var(--bg); }

/* ── Motion system ──────────────────────────────────────────────────────── */
@keyframes fadeInUp   { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fadeIn     { from { opacity: 0; } to { opacity: 1; } }
@keyframes popIn      { from { opacity: 0; transform: scale(0.92); } to { opacity: 1; transform: scale(1); } }
@keyframes shimmer    { 0% { background-position: 0% 50%; } 100% { background-position: 200% 50%; } }
@keyframes gentlePulse{ 0%, 100% { box-shadow: 0 0 0 0 rgba(61,107,61,0.35); } 50% { box-shadow: 0 0 0 6px rgba(61,107,61,0); } }
@keyframes leafSway   { 0%, 100% { transform: rotate(-3deg); } 50% { transform: rotate(3deg); } }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; transition-duration: 0.001ms !important; }
}

/* ── Typography ── */
h1, h2, h3, h4 {
    font-family: 'Playfair Display', Georgia, serif !important;
    color: var(--green-900) !important;
    line-height: 1.25;
    letter-spacing: -0.2px;
}
h1 { font-size: 2.0rem !important; font-weight: 700 !important; }
h2 { font-size: 1.55rem !important; }
h3 { font-size: 1.25rem !important; }
h4 { font-size: 1.05rem !important; }

p, label, .stMarkdown, li { color: var(--text-secondary); }
.stCaption, small, caption { color: var(--text-muted) !important; font-size: 0.83rem; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--green-900) 0%, #0F1E0F 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] * { color: #C8DBC8 !important; }
section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] small { color: #6B9E6B !important; }
section[data-testid="stSidebar"] h3 { color: #EBF3EB !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: var(--radius-sm);
    padding: 6px 10px;
    margin: 2px 0;
    transition: var(--transition);
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
    background: rgba(255,255,255,0.08);
    transform: translateX(2px);
}

/* ── Hero banner (landing page) ── */
.hero-banner {
    background: linear-gradient(120deg, var(--green-700) 0%, var(--green-900) 55%, #0A1A0A 100%);
    background-size: 200% 200%;
    border-radius: var(--radius-xl);
    padding: 52px 56px;
    margin-bottom: 28px;
    box-shadow: var(--shadow-lg);
    position: relative;
    overflow: hidden;
    animation: fadeInUp 0.5s ease both, shimmer 14s ease-in-out infinite alternate;
}
.hero-banner::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse 60% 80% at 90% 50%, rgba(107,158,107,0.16) 0%, transparent 70%);
    pointer-events: none;
}
.hero-banner h1 {
    color: #EBF3EB !important;
    margin: 0 0 10px 0;
    font-size: 2.6rem !important;
}
.hero-banner p {
    color: var(--green-100) !important;
    margin: 0;
    font-size: 1.05rem;
    max-width: 560px;
    font-weight: 400;
    line-height: 1.65;
}

/* ── Page banner (sub-pages) ── */
.page-banner {
    background: linear-gradient(135deg, var(--green-700) 0%, var(--green-900) 100%);
    border-radius: var(--radius-lg);
    padding: 28px 34px;
    margin-bottom: 24px;
    box-shadow: var(--shadow-md);
    animation: fadeInUp 0.4s ease both;
}
.page-banner h1 { color: #EBF3EB !important; margin: 0 0 6px 0; font-size: 1.9rem !important; }
.page-banner p {
    color: var(--green-100) !important;
    margin: 0;
    font-size: 0.92rem;
    opacity: 0.9;
}

/* ── Feature chips on landing ── */
.feature-chip {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 18px 20px;
    box-shadow: var(--shadow-sm);
    transition: var(--transition);
    animation: fadeInUp 0.45s ease both;
}
.feature-chip:hover {
    box-shadow: var(--shadow-md);
    border-color: var(--green-300);
    transform: translateY(-3px);
}
.feature-chip h4 {
    margin: 0 0 5px 0;
    color: var(--green-900) !important;
    font-family: 'Playfair Display', serif !important;
    font-size: 0.98rem !important;
}
.feature-chip p {
    margin: 0;
    color: var(--text-muted) !important;
    font-size: 0.84rem;
}

/* ── Cards ── */
.cozy-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 22px 24px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-sm);
    transition: var(--transition);
    animation: fadeInUp 0.4s ease both;
}
.cozy-card:hover { box-shadow: var(--shadow-md); }

.cozy-card-sage {
    background: var(--green-50);
    border: 1px solid var(--green-100);
    border-radius: var(--radius-lg);
    padding: 20px 22px;
    margin-bottom: 16px;
    animation: fadeInUp 0.4s ease both;
}

.cozy-card-coffee {
    background: var(--green-900);
    border-radius: var(--radius-lg);
    padding: 20px 22px;
    margin-bottom: 16px;
    animation: fadeInUp 0.4s ease both;
}
.cozy-card-coffee * { color: var(--green-100) !important; }

/* ── Plant recommendation card ── */
.plant-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 18px;
    margin-bottom: 12px;
    box-shadow: var(--shadow-sm);
    transition: transform 0.18s ease, box-shadow 0.18s ease;
    animation: popIn 0.35s ease both;
}
.plant-card:hover {
    box-shadow: var(--shadow-md);
    border-color: var(--green-300);
    transform: translateY(-3px) scale(1.01);
}
.plant-card:nth-of-type(1) { animation-delay: 0.02s; }
.plant-card:nth-of-type(2) { animation-delay: 0.06s; }
.plant-card:nth-of-type(3) { animation-delay: 0.10s; }
.plant-card:nth-of-type(4) { animation-delay: 0.14s; }
.plant-card:nth-of-type(5) { animation-delay: 0.18s; }
.plant-card:nth-of-type(6) { animation-delay: 0.22s; }
.plant-emoji {
    font-size: 2.4rem;
    line-height: 1;
    display: block;
    margin-bottom: 6px;
    transition: transform 0.2s ease;
}
.plant-card:hover .plant-emoji { transform: scale(1.15) rotate(-4deg); }
.match-bar-track {
    background: var(--bg-deep);
    border-radius: 999px;
    height: 6px;
    width: 100%;
    overflow: hidden;
    margin-top: 8px;
}
.match-bar-fill {
    background: linear-gradient(90deg, var(--green-500), var(--green-300));
    height: 100%;
    border-radius: 999px;
    transition: width 0.6s ease;
}

/* ── Pills / tags ── */
.pill {
    display: inline-block;
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.2px;
    margin-right: 5px;
    animation: popIn 0.25s ease both;
}
.pill-moss        { background: var(--green-50);  color: var(--green-700); }
.pill-terracotta  { background: var(--terra-100); color: var(--terra-600); }

/* ── Reasoning trace / JSON panel (Settings → How it thinks) ── */
.json-panel {
    background: #141C14;
    color: #A8C8A8;
    border-radius: var(--radius-md);
    padding: 14px 16px;
    font-family: 'JetBrains Mono', 'Fira Code', 'Courier New', monospace;
    font-size: 0.78rem;
    white-space: pre-wrap;
    max-height: 380px;
    overflow-y: auto;
    border: 1px solid rgba(168,200,168,0.15);
    animation: fadeIn 0.3s ease both;
}

/* ── Metrics ── */
div[data-testid="stMetricValue"] {
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    color: var(--green-900) !important;
    font-family: 'Playfair Display', serif !important;
}
div[data-testid="stMetricLabel"] { color: var(--text-muted) !important; font-size: 0.82rem !important; }
div[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 14px 18px;
    box-shadow: var(--shadow-sm);
    transition: var(--transition);
    animation: fadeInUp 0.35s ease both;
}
div[data-testid="stMetric"]:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

/* ── Buttons ── */
.stButton button {
    border-radius: var(--radius-sm);
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-primary) !important;
    font-weight: 600;
    font-size: 0.88rem;
    transition: var(--transition);
}
.stButton button:hover {
    background: var(--green-50);
    border-color: var(--green-300);
    color: var(--green-700) !important;
    transform: translateY(-1px);
}
.stButton button:active { transform: translateY(0) scale(0.98); }
div[data-testid="stFormSubmitButton"] button,
.stButton button[kind="primary"] {
    background: linear-gradient(135deg, var(--green-700) 0%, var(--green-900) 100%) !important;
    color: #EBF3EB !important;
    border: none !important;
    box-shadow: var(--shadow-sm);
}
.stButton button[kind="primary"]:hover {
    background: linear-gradient(135deg, var(--green-500) 0%, var(--green-700) 100%) !important;
    box-shadow: var(--shadow-md);
    animation: gentlePulse 1.6s ease-in-out infinite;
}

/* ── Form inputs ── */
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox > div, .stMultiSelect > div {
    border-radius: var(--radius-sm) !important;
    border-color: var(--border) !important;
    background: var(--surface) !important;
    transition: var(--transition);
}
div[data-testid="stNumberInput"] label {
    margin-bottom: 8px !important;
    line-height: 1.5 !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--green-300) !important;
    box-shadow: 0 0 0 3px rgba(107,158,107,0.15) !important;
}
.stMultiSelect span[data-baseweb="tag"] {
    background: var(--green-500) !important;
    border-radius: 999px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-deep);
    border-radius: var(--radius-md);
    padding: 4px;
    gap: 2px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: var(--radius-sm);
    padding: 7px 18px;
    font-weight: 500;
    color: var(--text-muted) !important;
    background: transparent;
    transition: var(--transition);
}
.stTabs [aria-selected="true"] {
    background: var(--surface) !important;
    color: var(--green-900) !important;
    font-weight: 600;
    box-shadow: var(--shadow-sm);
}
.stTabs [data-baseweb="tab-panel"] { animation: fadeIn 0.3s ease both; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    border: 1px solid var(--border-soft);
    font-weight: 600;
    color: var(--text-primary) !important;
}

/* ── Dataframe ── */
.stDataFrame { border-radius: var(--radius-md); overflow: hidden; }

/* ── Selectbox / slider labels ── */
.stSelectbox label, .stMultiSelect label, .stSlider label { color: var(--text-secondary) !important; font-weight: 500; }
.stSlider [data-baseweb="slider"] { accent-color: var(--green-500); }

/* ── Calendar ── */
.cal-cell {
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 8px;
    min-height: 68px;
    background: var(--surface);
    transition: var(--transition);
}
.cal-cell:hover { border-color: var(--green-300); box-shadow: var(--shadow-sm); transform: translateY(-1px); }
.cal-cell-today {
    background: var(--green-900);
    border-color: var(--green-700);
    animation: gentlePulse 2.4s ease-in-out infinite;
}
.cal-cell-today * { color: var(--green-100) !important; }
.cal-day-num { font-weight: 700; font-size: 0.84rem; display: block; margin-bottom: 2px; }
.cal-tag {
    font-size: 0.69rem;
    display: block;
    margin-top: 2px;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* ── Info/Warning/Error ── */
.stAlert { border-radius: var(--radius-md) !important; animation: fadeInUp 0.3s ease both; }
.stInfo { background: var(--green-50) !important; border-left-color: var(--green-500) !important; }
.stSuccess { border-left-color: var(--green-500) !important; }

/* ── Divider / Progress / Page link ── */
hr { border-color: var(--border-soft) !important; margin: 20px 0 !important; }
.stProgress > div > div { background: var(--green-500) !important; border-radius: 999px; transition: width 0.5s ease; }
.stProgress > div { background: var(--bg-deep) !important; border-radius: 999px; }
.stPageLink a { color: var(--green-500) !important; font-weight: 600; text-decoration: none; transition: var(--transition); }
.stPageLink a:hover { color: var(--green-700) !important; text-decoration: underline; transform: translateX(2px); }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-deep); }
::-webkit-scrollbar-thumb { background: var(--green-100); border-radius: 999px; }
::-webkit-scrollbar-thumb:hover { background: var(--green-300); }

/* ── Garden-bed SVG wrapper (render.py) — gentle pop on (re)generation ── */
.svg-grid-wrap { animation: popIn 0.4s ease both; }

/* ── Selected-plant chip row (Custom Builder) ── */
.custom-chip-row .pill { animation: popIn 0.25s ease both; }
</style>


"""


# ==========================================================================================
# PLANT_DATABASE — 500+ plant entries
# Categories: vegetables, fruits, herbs, flowers
# Fields: sun, water, space_sqft, yield_score, season, soil_ph, emoji,
#         watering_days, fertilize_weeks, prune, description, category
# ==========================================================================================

def _p(sun, water, space, yield_s, season, ph_lo, ph_hi, emoji, water_days, fert_wks, prune, desc, category="vegetable"):
    return {
        "sun": sun, "water": water, "space_sqft": space, "yield_score": yield_s,
        "season": season, "soil_ph": (ph_lo, ph_hi), "emoji": emoji,
        "watering_days": water_days, "fertilize_weeks": fert_wks, "prune": prune,
        "description": desc, "category": category,
    }

FS = "full_sun"
PS = "partial_shade"
SH = "shade"
DS = "deep_shade"

PLANT_DATABASE = {
    # ── VEGETABLES ──────────────────────────────────────────────────────────────
    "tomato":             _p(FS,"medium",4,9,"summer",6.0,6.8,"🍅",2,3,True,"Classic sun-lover. Needs staking, deep watering, and lots of warmth."),
    "cherry_tomato":      _p(FS,"medium",3,8,"summer",6.0,6.8,"🍒",2,3,True,"Prolific small fruits, great for containers and beginners."),
    "roma_tomato":        _p(FS,"medium",4,8,"summer",6.0,6.8,"🍅",2,3,True,"Meaty paste tomato, disease-resistant and high-yielding."),
    "heirloom_tomato":    _p(FS,"medium",5,7,"summer",6.0,6.8,"🌺",2,3,True,"Extraordinary flavour, unique colours. Needs extra care."),
    "pepper":             _p(FS,"medium",2,7,"summer",5.5,7.0,"🫑",2,3,True,"Warm-season fruiting plant. Loves heat and full sun."),
    "bell_pepper":        _p(FS,"medium",2,7,"summer",6.0,6.8,"🫑",2,3,True,"Sweet thick-walled pepper, very productive in warm climates."),
    "chili_pepper":       _p(FS,"medium",2,7,"summer",6.0,6.8,"🌶️",2,3,True,"Heat varies by variety. Loves hot dry conditions."),
    "jalapeno":           _p(FS,"medium",2,6,"summer",6.0,6.8,"🌶️",2,3,True,"Medium heat, very popular in Mexican cooking."),
    "habanero":           _p(FS,"low",2,5,"summer",6.0,7.0,"🔥",3,4,False,"Very hot pepper, drought-tolerant once established."),
    "cucumber":           _p(FS,"high",6,8,"summer",6.0,7.0,"🥒",1,3,True,"Fast-growing vine, needs a trellis or ample space."),
    "squash":             _p(FS,"high",9,8,"summer",6.0,6.8,"🎃",2,3,True,"Vigorous vine, extremely productive. Needs lots of space."),
    "zucchini":           _p(FS,"medium",6,9,"summer",6.0,7.5,"🥒",2,2,True,"Among the most productive veggies. Pick small for best flavour."),
    "pumpkin":            _p(FS,"medium",16,6,"fall",6.0,6.8,"🎃",2,3,True,"Long vines, needs full sun and plenty of space."),
    "butternut_squash":   _p(FS,"medium",9,7,"fall",6.0,6.8,"🧡",2,3,True,"Sweet, nutty winter squash. Stores well after harvest."),
    "acorn_squash":       _p(FS,"medium",9,7,"fall",6.0,6.8,"🍂",2,3,True,"Compact winter squash, good for small gardens."),
    "corn":               _p(FS,"medium",1,7,"summer",5.8,6.8,"🌽",2,3,False,"Plant in blocks, not rows, for good pollination."),
    "sweet_corn":         _p(FS,"medium",1,8,"summer",5.8,6.8,"🌽",2,3,False,"Extra-sweet varieties. Harvest when silks turn brown."),
    "carrot":             _p(FS,"medium",1,7,"spring",6.0,6.8,"🥕",3,4,False,"Needs deep loose soil. Don't add fresh manure."),
    "rainbow_carrot":     _p(FS,"medium",1,6,"spring",6.0,6.8,"🌈",3,4,False,"Purple, yellow, white, and red varieties. Striking in salads."),
    "parsnip":            _p(FS,"medium",1,5,"fall",6.0,7.0,"🥕",3,5,False,"Frost sweetens the roots. Slow to germinate."),
    "turnip":             _p(FS,"medium",1,5,"fall",6.0,7.0,"🔵",3,4,False,"Both roots and greens are edible. Fast-maturing."),
    "rutabaga":           _p(FS,"medium",2,5,"fall",6.0,7.0,"🟣",3,5,False,"Large sweet root, very hardy in cold climates."),
    "radish":             _p(FS,"high",0,7,"spring",6.0,7.0,"🌸",1,4,False,"Ready in 3-4 weeks. Excellent for filling gaps."),
    "daikon_radish":      _p(FS,"medium",1,5,"fall",6.0,7.0,"⬜",2,4,False,"Long white Asian radish. Great soil aerator."),
    "beet":               _p(FS,"medium",1,6,"spring",6.0,7.0,"🫚",2,4,False,"Both leaves and roots are edible. Bolts in heat."),
    "golden_beet":        _p(FS,"medium",1,6,"spring",6.0,7.0,"🟡",2,4,False,"Milder than red beets, doesn't bleed color."),
    "potato":             _p(FS,"medium",4,8,"summer",5.0,6.0,"🥔",3,4,True,"Hilling as they grow increases yield dramatically."),
    "sweet_potato":       _p(FS,"medium",4,7,"summer",5.5,6.5,"🍠",3,4,False,"Warm season only. Vines can be very decorative."),
    "yam":                _p(FS,"medium",4,5,"summer",5.5,6.5,"🍠",3,5,False,"True yams prefer hot humid climates. Starchy staple."),
    "lettuce":            _p(PS,"high",1,7,"spring",6.0,7.0,"🥬",1,3,False,"Cut-and-come-again harvesting. Bolts in summer heat."),
    "butterhead_lettuce": _p(PS,"high",1,6,"spring",6.0,7.0,"🥗",1,3,False,"Soft buttery leaves. Very tender, bolt-resistant."),
    "romaine_lettuce":    _p(PS,"high",1,6,"spring",6.0,7.0,"🥬",1,3,False,"Tall crisp heads, heat-tolerant among lettuces."),
    "oak_leaf_lettuce":   _p(PS,"medium",1,5,"spring",6.0,7.0,"🍃",1,3,False,"Decorative ruffled leaves, good heat tolerance."),
    "arugula":            _p(PS,"medium",1,6,"spring",5.5,7.0,"🌿",1,3,False,"Peppery leaves. Quick to bolt in warm weather."),
    "spinach":            _p(PS,"high",1,7,"spring",6.5,7.5,"🥬",1,3,False,"Cool-weather green. Nutrient-dense and quick-growing."),
    "swiss_chard":        _p(PS,"medium",2,7,"summer",6.0,7.0,"🌈",2,3,False,"Colourful stems. Very heat-tolerant leafy green."),
    "kale":               _p(PS,"medium",2,7,"fall",6.0,7.5,"🥬",3,4,False,"Cold-hardy superfood. Taste improves after frost."),
    "curly_kale":         _p(PS,"medium",2,6,"fall",6.0,7.5,"💚",3,4,False,"Ruffled leaves trap dressings. Very hardy."),
    "lacinato_kale":      _p(PS,"medium",2,7,"fall",6.0,7.5,"🦕",3,4,False,"Also called dinosaur kale. Dark blue-green leaves."),
    "collard_greens":     _p(PS,"medium",2,6,"fall",6.0,7.0,"🥬",3,4,False,"Southern staple. Very heat and cold tolerant."),
    "bok_choy":           _p(PS,"high",1,7,"spring",6.0,7.0,"🥦",1,3,False,"Asian greens. Quick-growing, mild and crunchy."),
    "napa_cabbage":       _p(PS,"high",3,6,"fall",6.0,7.0,"🥬",2,3,False,"Long sweet heads. Great for kimchi and stir-fry."),
    "cabbage":            _p(FS,"medium",3,6,"fall",6.0,7.5,"🥬",2,4,False,"Compact heads. Very cold-hardy, great for storage."),
    "red_cabbage":        _p(FS,"medium",3,6,"fall",6.0,7.5,"🟣",2,4,False,"Striking purple heads. Nutritious and stores well."),
    "savoy_cabbage":      _p(FS,"medium",3,5,"fall",6.0,7.5,"💚",2,4,False,"Crinkled leaves, sweeter than regular cabbage."),
    "broccoli":           _p(FS,"medium",4,7,"fall",6.0,7.0,"🥦",2,3,False,"Harvest main head then wait for side shoots."),
    "broccolini":         _p(FS,"medium",2,6,"fall",6.0,7.0,"🥦",2,3,False,"Slender tender stems. Milder than broccoli."),
    "cauliflower":        _p(FS,"high",4,6,"fall",6.0,7.0,"⬜",2,3,False,"Blanch heads by tying leaves for white colour."),
    "romanesco":          _p(FS,"high",4,5,"fall",6.0,7.0,"💚",2,3,False,"Fractal spirals of lime-green heads. Stunning and tasty."),
    "brussels_sprouts":   _p(FS,"medium",4,5,"fall",6.0,7.0,"🟢",3,4,True,"Long season crop. Frost improves flavour greatly."),
    "kohlrabi":           _p(FS,"medium",2,5,"spring",5.5,6.8,"🔵",2,3,False,"Sputnik-shaped swollen stem. Crisp and sweet."),
    "celery":             _p(PS,"high",1,5,"summer",6.0,7.0,"🥬",1,2,False,"Needs consistent moisture. Long growing season."),
    "celeriac":           _p(PS,"high",2,5,"fall",6.0,7.0,"⬜",1,3,False,"Celery-flavored root. Harvest in late autumn."),
    "fennel":             _p(FS,"medium",2,5,"fall",5.5,7.0,"🌿",3,4,False,"Anise flavour. Bulb, fronds, and seeds all edible."),
    "asparagus":          _p(FS,"medium",4,6,"spring",6.5,7.5,"🌿",4,6,False,"Perennial. Establish for 3 years before harvesting."),
    "artichoke":          _p(FS,"medium",9,5,"summer",6.0,7.0,"🌸",3,4,True,"Stunning perennial. Harvest before buds open."),
    "leek":               _p(FS,"medium",1,5,"fall",6.0,7.5,"🌿",3,4,False,"Mild onion flavour. Very cold-hardy."),
    "onion":              _p(FS,"medium",1,6,"spring",6.0,7.0,"🧅",4,5,False,"Day-length sensitive. Choose variety for your latitude."),
    "red_onion":          _p(FS,"medium",1,6,"spring",6.0,7.0,"🧅",4,5,False,"Milder and sweeter than yellow onions."),
    "shallot":            _p(FS,"low",1,5,"fall",6.0,7.5,"🧅",5,6,False,"Gourmet alternative to onion. Plant sets in autumn."),
    "garlic":             _p(FS,"low",1,6,"fall",6.0,7.0,"🧄",5,6,False,"Plant in fall, harvest following summer. Natural pest deterrent."),
    "elephant_garlic":    _p(FS,"low",2,5,"fall",6.0,7.0,"🧄",5,6,False,"Giant mild-flavoured garlic. Actually a leek relative."),
    "green_onion":        _p(FS,"medium",0,7,"spring",6.0,7.0,"🌱",2,4,False,"Quick-growing scallions. Harvest at any size."),
    "chives":             _p(FS,"medium",1,5,"spring",6.0,7.0,"💜",3,5,True,"Perennial herb/veggie. Edible purple flowers too."),
    "pea":                _p(FS,"medium",1,7,"spring",6.0,7.5,"🫛",2,4,False,"Fix nitrogen. Cool-season only, sow early."),
    "snow_pea":           _p(FS,"medium",1,7,"spring",6.0,7.5,"💚",2,4,False,"Eat pods flat before peas develop."),
    "snap_pea":           _p(FS,"medium",1,7,"spring",6.0,7.5,"🫛",2,4,False,"Sweet, crunchy edible pods. Kids love them."),
    "bean":               _p(FS,"medium",2,8,"summer",6.0,7.0,"🫘",3,4,False,"Direct sow after frost. Fix nitrogen in soil."),
    "green_bean":         _p(FS,"medium",1,8,"summer",6.0,7.0,"💚",2,4,False,"Bush varieties for small spaces, pole for trellises."),
    "runner_bean":        _p(FS,"high",2,8,"summer",6.0,7.0,"🌺",2,3,False,"Decorative scarlet flowers and large flat pods."),
    "borlotti_bean":      _p(FS,"medium",2,6,"summer",6.0,7.0,"🫘",3,4,False,"Speckled shell beans. Shelled or dried."),
    "broad_bean":         _p(FS,"medium",2,7,"spring",6.0,7.5,"🟢",3,5,False,"Sow in autumn for early spring harvest."),
    "edamame":            _p(FS,"medium",2,7,"summer",6.0,7.0,"🫘",2,4,False,"Fresh soybeans. Harvest when pods are plump."),
    "lentil":             _p(FS,"low",1,5,"spring",6.0,8.0,"🟤",4,6,False,"Drought-tolerant legume. Needs long cool season."),
    "chickpea":           _p(FS,"low",2,5,"spring",6.0,7.5,"⚪",4,6,False,"Long season, drought-tolerant. Harvest dry or fresh."),
    "eggplant":           _p(FS,"medium",3,7,"summer",5.5,7.0,"🍆",2,3,True,"Needs warmth. Start indoors 8 weeks before transplant."),
    "japanese_eggplant":  _p(FS,"medium",3,7,"summer",5.5,7.0,"🍆",2,3,True,"Long slender fruits, less bitter, fewer seeds."),
    "white_eggplant":     _p(FS,"medium",3,6,"summer",5.5,7.0,"⬜",2,3,True,"Milder flavour. Decorative round white fruits."),
    "okra":               _p(FS,"low",2,7,"summer",6.0,7.0,"🌟",3,4,True,"Tropical crop. Loves heat. Pick every 2 days."),
    "tomatillo":          _p(FS,"medium",3,7,"summer",6.0,7.0,"🫒",2,3,True,"Husked tomato relative. Essential for salsa verde."),
    "ground_cherry":      _p(FS,"medium",2,6,"summer",6.0,7.0,"🫒",2,4,False,"Sweet caramel-vanilla flavour. Self-husking."),
    "winter_melon":       _p(FS,"medium",9,5,"summer",6.0,7.0,"🟢",3,4,False,"Giant Asian gourd. Stores all winter."),
    "bitter_melon":       _p(FS,"medium",6,5,"summer",5.5,6.5,"🥒",2,3,False,"Tropical vine, very distinctive bitter taste."),
    "water_chestnut":     _p(FS,"high",2,4,"summer",6.0,7.5,"⚪",1,4,False,"Aquatic corm. Needs consistently boggy soil."),
    "jerusalem_artichoke":_p(FS,"low",4,6,"fall",5.5,7.5,"🌻",5,6,False,"Sunflower relative with edible tubers. Can spread."),
    "salsify":            _p(FS,"medium",1,4,"fall",6.0,7.5,"⬜",3,5,False,"Oyster-flavoured root. Very easy to grow."),
    "scorzonera":         _p(FS,"medium",1,4,"fall",6.0,7.5,"⬜",3,5,False,"Black-skinned root, mild flavour. Perennial."),
    "sorrel":             _p(PS,"medium",1,4,"spring",5.5,7.0,"🌿",2,4,True,"Lemony leaves. Perennial. One of the first spring greens."),
    "purslane":           _p(FS,"low",1,5,"summer",5.5,7.5,"💚",4,6,False,"Succulent, omega-3 rich. Considered a weed by many."),
    "watercress":         _p(PS,"high",1,5,"spring",6.5,7.5,"💧",1,4,False,"Needs cool running water or very wet soil."),
    "endive":             _p(PS,"medium",1,5,"fall",5.5,7.0,"🥬",2,4,False,"Bitter chicory-family leaves. Blanch for milder taste."),
    "escarole":           _p(PS,"medium",2,5,"fall",5.5,7.0,"🥬",2,4,False,"Broad-leaved chicory. Less bitter than curly endive."),
    "radicchio":          _p(FS,"medium",2,5,"fall",5.5,7.0,"🟣",2,4,False,"Striking red-and-white bitter chicory from Italy."),
    "chicory":            _p(FS,"low",1,4,"fall",5.5,7.0,"💙",3,5,False,"Roasted roots make coffee substitute. Very hardy."),

    # ── FRUITS ──────────────────────────────────────────────────────────────────
    "strawberry":         _p(FS,"medium",1,8,"spring",5.5,6.5,"🍓",2,4,True,"Great for containers. Runners spread to fill space.",category="fruit"),
    "alpine_strawberry":  _p(PS,"medium",1,7,"spring",5.5,6.5,"🍓",2,4,False,"Small fragrant fruits all season. No runners.",category="fruit"),
    "blueberry":          _p(PS,"medium",6,7,"summer",4.5,5.5,"🫐",3,8,True,"Acid-loving perennial shrub. Fruits for 30+ years.",category="fruit"),
    "highbush_blueberry": _p(PS,"medium",8,7,"summer",4.5,5.0,"🫐",3,8,True,"Tall shrub, needs cross-pollinator variety.",category="fruit"),
    "lowbush_blueberry":  _p(PS,"medium",3,6,"summer",4.5,5.5,"🫐",4,8,False,"Native wild blueberry, excellent ground cover.",category="fruit"),
    "raspberry":          _p(FS,"medium",4,8,"summer",5.5,6.5,"🫐",2,6,True,"Cane fruit. Prune old canes after fruiting.",category="fruit"),
    "golden_raspberry":   _p(FS,"medium",4,7,"summer",5.5,6.5,"🟡",2,6,True,"Sweeter and less tart than red raspberries.",category="fruit"),
    "blackberry":         _p(FS,"medium",6,8,"summer",5.5,7.0,"🫐",2,6,True,"Very thorny. Thornless varieties available.",category="fruit"),
    "boysenberry":        _p(FS,"medium",6,7,"summer",5.5,6.5,"🟣",2,6,True,"Hybrid of raspberry, blackberry and loganberry.",category="fruit"),
    "gooseberry":         _p(PS,"medium",4,6,"summer",6.0,7.0,"🟢",3,6,True,"Hardy thorny shrub. Tolerates partial shade well.",category="fruit"),
    "redcurrant":         _p(PS,"medium",3,6,"summer",5.5,7.0,"🔴",3,6,True,"Strings of jewel-like fruit. Great for jelly.",category="fruit"),
    "blackcurrant":       _p(PS,"medium",4,7,"summer",6.0,7.0,"🫐",3,6,True,"Very high vitamin C. Distinctive strong flavour.",category="fruit"),
    "whitecurrant":       _p(PS,"medium",3,5,"summer",5.5,7.0,"⬜",3,6,True,"Milder and sweeter than red currants.",category="fruit"),
    "elderberry":         _p(FS,"medium",12,6,"summer",5.5,6.5,"🟣",3,8,True,"Native shrub. Flowers and berries both edible.",category="fruit"),
    "mulberry":           _p(FS,"low",25,7,"summer",6.0,7.0,"🫐",4,8,True,"Large tree. Prolific fruiter, stains everything purple.",category="fruit"),
    "fig":                _p(FS,"low",16,7,"summer",6.0,7.0,"🫐",4,8,True,"Mediterranean fruit. Needs protection in cold winters.",category="fruit"),
    "grape":              _p(FS,"medium",9,7,"summer",5.5,6.5,"🍇",3,6,True,"Vines need firm support. Many varieties and uses.",category="fruit"),
    "kiwi":               _p(FS,"medium",36,7,"summer",5.0,6.5,"🥝",2,6,True,"Vigorous vine. Needs male and female plants.",category="fruit"),
    "hardy_kiwi":         _p(FS,"medium",16,7,"summer",5.0,6.5,"🥝",2,6,True,"Small grape-sized fruits, edible skin. Cold-hardy.",category="fruit"),
    "passion_fruit":      _p(FS,"medium",16,7,"summer",6.0,7.5,"💜",2,4,True,"Vigorous tropical climber. Exotic fragrant flowers.",category="fruit"),
    "watermelon":         _p(FS,"medium",16,8,"summer",6.0,7.0,"🍉",2,4,False,"Needs a long hot summer. Tap to hear a hollow thud.",category="fruit"),
    "cantaloupe":         _p(FS,"medium",9,7,"summer",6.0,7.0,"🍈",2,3,False,"Musky sweet orange-fleshed melon. Loves heat.",category="fruit"),
    "honeydew_melon":     _p(FS,"medium",9,7,"summer",6.0,7.0,"🍈",2,3,False,"Green-fleshed sweet melon. Harvest when fragrant.",category="fruit"),
    "lemon":              _p(FS,"medium",9,7,"perennial",5.5,6.5,"🍋",2,4,True,"Potted citrus for cold climates. Productive indoors.",category="fruit"),
    "lime":               _p(FS,"medium",9,6,"perennial",6.0,7.0,"🍋",2,4,True,"More cold-sensitive than lemon. Bright acidic fruit.",category="fruit"),
    "orange":             _p(FS,"medium",16,7,"perennial",6.0,7.5,"🍊",2,4,True,"Sweet citrus tree. Needs warm climate or container.",category="fruit"),
    "grapefruit":         _p(FS,"medium",25,6,"perennial",6.0,7.5,"🍊",2,5,True,"Large citrus tree. Needs truly hot summers to sweeten.",category="fruit"),
    "peach":              _p(FS,"medium",25,8,"summer",6.0,7.0,"🍑",3,4,True,"Stone fruit. Needs winter chill hours to fruit.",category="fruit"),
    "nectarine":          _p(FS,"medium",25,8,"summer",6.0,7.0,"🍑",3,4,True,"Smooth-skinned peach. Often sweeter than fuzzy peaches.",category="fruit"),
    "plum":               _p(FS,"medium",16,7,"summer",5.5,6.5,"🟣",4,5,True,"Many varieties. Japanese types sweeter, European tart.",category="fruit"),
    "cherry":             _p(FS,"medium",25,7,"summer",6.0,7.5,"🍒",4,6,True,"Needs cross-pollinator. Birds eat fruit quickly.",category="fruit"),
    "sour_cherry":        _p(FS,"medium",16,7,"summer",6.0,7.0,"🍒",4,6,True,"Self-fertile and cold-hardy. Great for preserves.",category="fruit"),
    "apricot":            _p(FS,"medium",16,7,"summer",6.0,7.0,"🍑",4,6,True,"Early bloomer, frost risk. Magnificent flavour.",category="fruit"),
    "apple":              _p(FS,"medium",25,8,"fall",6.0,7.0,"🍎",4,6,True,"Most need two varieties for cross-pollination.",category="fruit"),
    "pear":               _p(FS,"medium",25,7,"fall",6.0,7.0,"🍐",4,6,True,"Harvest before fully ripe. Ripen indoors.",category="fruit"),
    "quince":             _p(FS,"medium",16,5,"fall",6.0,7.0,"🍐",4,6,True,"Too astringent raw but magnificent when cooked.",category="fruit"),
    "medlar":             _p(FS,"medium",16,4,"fall",6.0,7.0,"🍂",5,7,True,"Ancient fruit. Must blet (over-ripen) before eating.",category="fruit"),
    "loquat":             _p(FS,"medium",16,6,"spring",6.0,7.5,"🟡",4,6,True,"Small orange fruits in spring. Beautiful glossy leaves.",category="fruit"),
    "pomegranate":        _p(FS,"low",12,6,"fall",5.5,7.0,"🔴",5,7,True,"Drought-tolerant shrub. Stunning red flowers.",category="fruit"),
    "feijoa":             _p(FS,"medium",9,6,"fall",6.0,7.5,"🟢",4,6,True,"Pineapple-guava. Hardy and very productive.",category="fruit"),
    "persimmon":          _p(FS,"low",25,7,"fall",6.0,7.0,"🟠",5,8,True,"Stunning autumn colour. Astringent until fully ripe.",category="fruit"),
    "pawpaw":             _p(PS,"medium",25,6,"fall",5.5,7.0,"🟡",4,7,False,"Native North American fruit. Custard apple flavour.",category="fruit"),
    "serviceberry":       _p(FS,"medium",9,6,"summer",6.0,7.5,"🫐",4,7,False,"Native shrub-tree. Early-season berries, wildlife magnet.",category="fruit"),
    "autumn_olive":       _p(FS,"low",9,7,"fall",5.5,7.0,"🔴",5,8,False,"Nitrogen-fixing. Invasive in some regions — check first.",category="fruit"),
    "sea_buckthorn":      _p(FS,"low",9,8,"fall",5.5,7.5,"🟠",5,8,True,"Incredibly nutritious berries. Very thorny.",category="fruit"),
    "goji_berry":         _p(FS,"low",4,7,"summer",6.5,8.5,"🔴",4,6,True,"Superfood berries. Tolerates poor soil and drought.",category="fruit"),
    "honeyberry":         _p(FS,"medium",4,6,"spring",5.0,7.0,"🫐",3,6,False,"Edible honeysuckle. Among the first fruits of spring.",category="fruit"),
    "aronia":             _p(FS,"medium",6,7,"fall",5.0,7.0,"🟣",4,7,False,"Chokeberry. Rich in antioxidants. Very cold-hardy.",category="fruit"),
    "cape_gooseberry":    _p(FS,"medium",3,6,"summer",6.0,7.5,"🟡",2,4,False,"Husked tomatillo-relative with caramel sweet fruit.",category="fruit"),
    "lychee":             _p(FS,"medium",25,7,"summer",5.5,7.0,"🔴",2,5,True,"Tropical tree. Needs subtropical or warm climate.",category="fruit"),
    "dragon_fruit":       _p(FS,"low",4,6,"summer",6.0,7.0,"🌵",3,6,True,"Cactus fruit. Very easy, just needs a hot summer.",category="fruit"),
    "guava":              _p(FS,"medium",16,7,"summer",5.0,7.0,"💚",2,4,True,"Tropical fruit, can fruit in a container.",category="fruit"),
    "papaya":             _p(FS,"high",9,8,"summer",6.0,6.5,"🍈",2,3,True,"Fast-growing tropical. Needs frost-free climate.",category="fruit"),
    "banana":             _p(FS,"high",16,8,"summer",5.5,7.0,"🍌",2,3,True,"Large tropical plant. Can grow in warm temperate zones.",category="fruit"),

    # ── HERBS ───────────────────────────────────────────────────────────────────
    "basil":              _p(FS,"medium",1,5,"summer",6.0,7.5,"🌿",2,4,True,"Perfect companion for tomatoes. Pinch flowers regularly.",category="herb"),
    "sweet_basil":        _p(FS,"medium",1,5,"summer",6.0,7.5,"🌿",2,4,True,"Classic Genovese type. Best for fresh use and pesto.",category="herb"),
    "thai_basil":         _p(FS,"medium",1,5,"summer",6.0,7.5,"🌿",2,4,True,"Anise-flavoured. More heat-tolerant than sweet basil.",category="herb"),
    "purple_basil":       _p(FS,"medium",1,4,"summer",6.0,7.5,"💜",2,4,True,"Deep purple leaves. Decorative as well as tasty.",category="herb"),
    "lemon_basil":        _p(FS,"medium",1,4,"summer",6.0,7.5,"🍋",2,4,True,"Citrus-scented, beautiful in teas and Asian dishes.",category="herb"),
    "mint":               _p(PS,"high",2,5,"perennial",6.0,7.5,"🌱",2,5,True,"Vigorous spreader. Keep in containers to control.",category="herb"),
    "spearmint":          _p(PS,"high",2,5,"perennial",6.0,7.5,"🌿",2,5,True,"Mild and sweet. Classic for mint tea and mojitos.",category="herb"),
    "peppermint":         _p(PS,"high",2,5,"perennial",6.0,7.5,"🌿",2,5,True,"Intense menthol flavour. Stronger than spearmint.",category="herb"),
    "chocolate_mint":     _p(PS,"high",2,4,"perennial",6.0,7.5,"🍫",2,5,True,"Chocolate-mint scent. Lovely in desserts.",category="herb"),
    "apple_mint":         _p(PS,"high",2,4,"perennial",6.0,7.5,"🍏",2,5,True,"Fruity mint with fuzzy leaves. Great for herbal tea.",category="herb"),
    "parsley":            _p(PS,"medium",1,4,"spring",5.5,7.0,"🌿",2,4,False,"Biennial. Curly for garnish, flat-leaf for cooking.",category="herb"),
    "curly_parsley":      _p(PS,"medium",1,4,"spring",5.5,7.0,"🌀",2,4,False,"Decorative curled leaves. Classic garnish herb.",category="herb"),
    "flat_leaf_parsley":  _p(PS,"medium",1,5,"spring",5.5,7.0,"🌿",2,4,False,"Italian parsley. Stronger flavour, preferred for cooking.",category="herb"),
    "cilantro":           _p(FS,"medium",1,5,"spring",6.0,7.0,"🌿",2,4,False,"Bolts quickly. Succession sow every 3 weeks.",category="herb"),
    "chervil":            _p(PS,"medium",1,4,"spring",6.0,7.0,"🌿",2,5,False,"Anise-flavoured. Prefers cool weather and some shade.",category="herb"),
    "dill":               _p(FS,"medium",1,5,"summer",5.5,6.5,"🌾",3,5,False,"Ferny fronds. Self-seeds prolifically.",category="herb"),
    "fennel_herb":        _p(FS,"medium",2,5,"summer",5.5,7.0,"🌾",3,4,False,"Feathery anise-scented fronds. Keep away from most veg.",category="herb"),
    "oregano":            _p(FS,"low",1,5,"perennial",6.0,8.0,"🌿",4,6,True,"Mediterranean. Dry conditions enhance flavour intensity.",category="herb"),
    "greek_oregano":      _p(FS,"low",1,5,"perennial",6.0,8.0,"🌿",4,6,True,"Most pungent type. Essential for Greek and Italian cooking.",category="herb"),
    "thyme":              _p(FS,"low",1,4,"perennial",6.0,8.0,"🌿",4,6,True,"Woody perennial. Excellent ground cover between paths.",category="herb"),
    "lemon_thyme":        _p(FS,"low",1,4,"perennial",6.0,8.0,"🍋",4,6,True,"Golden-edged leaves. Lovely citrus-thyme fragrance.",category="herb"),
    "rosemary":           _p(FS,"low",3,4,"perennial",6.0,8.0,"🌿",5,8,True,"Drought-tolerant Mediterranean shrub. Very long-lived.",category="herb"),
    "sage":               _p(FS,"low",2,4,"perennial",6.0,7.0,"🩶",5,7,True,"Velvety silver-green leaves. Rub chicken under skin.",category="herb"),
    "purple_sage":        _p(FS,"low",2,4,"perennial",6.0,7.0,"💜",5,7,True,"Purple-tinged leaves. Equally culinary and ornamental.",category="herb"),
    "pineapple_sage":     _p(FS,"medium",2,3,"perennial",6.0,7.0,"🍍",3,5,True,"Scarlet flowers, fruity fragrance. Half-hardy.",category="herb"),
    "tarragon":           _p(FS,"low",2,4,"perennial",6.0,7.5,"🌿",4,6,True,"French tarragon has best flavour. Propagate by division.",category="herb"),
    "bay_laurel":         _p(FS,"low",9,3,"perennial",6.0,7.0,"🌿",5,8,True,"Slow-growing aromatic tree. Pot in cold climates.",category="herb"),
    "marjoram":           _p(FS,"low",1,4,"perennial",6.5,7.5,"🌿",4,6,True,"Sweeter than oregano. Annual in cold climates.",category="herb"),
    "savory":             _p(FS,"medium",1,4,"summer",6.0,7.5,"🌿",3,5,True,"Summer savory is annual; winter savory is perennial.",category="herb"),
    "borage":             _p(FS,"medium",2,4,"summer",6.0,7.0,"💙",3,5,False,"Star-shaped blue flowers, edible. Attracts bees.",category="herb"),
    "lemon_balm":         _p(PS,"medium",2,4,"perennial",6.0,7.5,"🍋",2,5,True,"Lemon-scented mint relative. Self-seeds everywhere.",category="herb"),
    "lovage":             _p(FS,"medium",4,4,"perennial",6.0,7.5,"🌿",2,4,True,"Celery-like. Very tall and imposing. Long-lived.",category="herb"),
    "stevia":             _p(FS,"medium",1,4,"summer",6.5,7.5,"🍃",2,4,True,"Natural sweetener, 200x sweeter than sugar.",category="herb"),
    "anise":              _p(FS,"medium",1,4,"summer",6.0,7.5,"⭐",3,5,False,"Liquorice flavoured seeds and fronds.",category="herb"),
    "caraway":            _p(FS,"medium",1,4,"spring",6.0,7.5,"⭐",3,5,False,"Biennial. Seeds have distinctive anise-carrot flavour.",category="herb"),
    "coriander_seed":     _p(FS,"medium",1,4,"summer",6.0,7.0,"🌰",3,5,False,"Let cilantro bolt to harvest the spice seeds.",category="herb"),
    "fenugreek":          _p(FS,"medium",1,4,"spring",6.0,7.0,"🟡",2,4,False,"Maple-scented seeds. Both seeds and leaves used in cooking.",category="herb"),
    "hyssop":             _p(FS,"low",2,3,"perennial",7.0,8.0,"💜",4,7,True,"Aromatic medicinal herb. Very attractive to bees.",category="herb"),
    "catnip":             _p(FS,"low",2,3,"perennial",6.0,7.5,"😺",5,7,True,"Cats love it. Repels aphids and whitefly.",category="herb"),
    "chamomile":          _p(FS,"medium",1,4,"spring",5.6,7.5,"🌼",3,5,False,"Apple-scented flowers for calming tea. Self-seeds.",category="herb"),
    "echinacea":          _p(FS,"low",2,4,"perennial",6.0,7.0,"🌸",4,7,True,"Immune-boosting medicinal. Beautiful pink coneflower.",category="herb"),
    "valerian":           _p(PS,"medium",2,3,"perennial",5.5,7.0,"🌸",2,5,True,"Tall ornamental. Roots are the medicinal part.",category="herb"),
    "elecampane":         _p(PS,"medium",4,3,"perennial",5.5,7.0,"🌻",3,6,False,"Giant sunflower-like plant. Medicinal roots.",category="herb"),
    "comfrey":            _p(PS,"medium",4,4,"perennial",6.0,7.5,"🌿",3,6,False,"Deep roots mine nutrients. Excellent liquid fertiliser.",category="herb"),
    "horseradish":        _p(FS,"medium",4,5,"perennial",6.0,7.5,"⬜",3,5,False,"Invasive but incredibly productive. Grate fresh roots.",category="herb"),
    "wasabi":             _p(SH,"high",1,5,"perennial",6.0,7.0,"💚",1,4,False,"Needs cool running water or mist. Very challenging.",category="herb"),
    "turmeric":           _p(PS,"high",2,6,"summer",5.5,7.0,"🟡",2,3,False,"Tropical rhizome. Can grow in pots in warm areas.",category="herb"),
    "ginger":             _p(PS,"high",2,6,"summer",5.5,6.5,"🫚",2,3,False,"Tropical rhizome. Beautiful and edible. Good in pots.",category="herb"),
    "galangal":           _p(PS,"high",2,5,"summer",5.5,6.5,"🫚",2,3,False,"Thai ginger. Hot spicy rhizome, very ornamental.",category="herb"),
    "lemongrass":         _p(FS,"medium",3,5,"perennial",6.0,7.0,"🌾",2,4,True,"Tropical grass. Magnificent in pots in cool climates.",category="herb"),
    "kaffir_lime":        _p(FS,"medium",9,4,"perennial",6.0,7.0,"🍋",2,4,True,"Double leaves essential in Southeast Asian cooking.",category="herb"),
    "curry_leaf":         _p(FS,"medium",6,5,"perennial",6.0,7.0,"🌿",2,4,True,"Irreplaceable South Indian cooking ingredient.",category="herb"),
    "shiso":              _p(PS,"medium",2,5,"summer",5.5,7.0,"🍃",2,4,False,"Japanese herb. Red or green. Sushi and pickles.",category="herb"),
    "vietnamese_coriander":_p(PS,"medium",2,5,"perennial",6.0,7.0,"🌿",2,4,True,"Hot spicy alternative to cilantro. Very vigorous.",category="herb"),
    "mexican_tarragon":   _p(FS,"low",2,4,"perennial",6.0,7.5,"🌼",4,6,True,"Anise-flavoured marigold relative. Heat-tolerant.",category="herb"),
    "summer_savory":      _p(FS,"medium",1,4,"summer",6.0,7.5,"🌿",3,5,False,"Classic bean herb. Annual, easy from seed.",category="herb"),
    "winter_savory":      _p(FS,"low",2,4,"perennial",6.5,8.0,"🌿",4,6,True,"Perennial peppery herb. Good with beans and game.",category="herb"),
    "sweet_cicely":       _p(PS,"medium",4,3,"perennial",5.0,7.0,"🌿",2,5,False,"Anise flavour. One of the first herbs up in spring.",category="herb"),
    "elderflower":        _p(FS,"medium",16,5,"summer",5.5,6.5,"🌸",3,7,True,"Flowers for cordial; berries for syrup and wine.",category="herb"),
    "nasturtium_herb":    _p(FS,"low",2,4,"summer",6.0,8.0,"🌸",4,6,False,"Peppery leaves and flowers, both edible. Easy to grow.",category="herb"),
    "wood_sorrel":        _p(PS,"medium",1,3,"perennial",5.0,6.5,"🌿",2,5,False,"Lemony clover-like leaves. Edible and delicate.",category="herb"),

    # ── FLOWERS ─────────────────────────────────────────────────────────────────
    "marigold":           _p(FS,"low",1,2,"summer",5.5,7.5,"🌼",4,6,True,"Excellent pest repellent. Plant throughout veg beds.",category="flower"),
    "french_marigold":    _p(FS,"low",1,2,"summer",5.5,7.5,"🌼",4,6,True,"Compact type, best for nematode suppression.",category="flower"),
    "african_marigold":   _p(FS,"low",2,2,"summer",5.5,7.5,"🌼",4,6,True,"Tall bold flowers. Very effective pest deterrent.",category="flower"),
    "sunflower":          _p(FS,"low",4,3,"summer",6.0,7.5,"🌻",4,6,True,"Attract pollinators and birds. Use as trellises for beans.",category="flower"),
    "dwarf_sunflower":    _p(FS,"low",2,3,"summer",6.0,7.5,"🌻",4,6,False,"Compact branching sunflower, great in containers.",category="flower"),
    "rose":               _p(FS,"medium",6,3,"summer",6.0,7.0,"🌹",3,4,True,"Classic garden shrub. Many varieties for all conditions.",category="flower"),
    "climbing_rose":      _p(FS,"medium",16,3,"summer",6.0,7.0,"🌹",3,4,True,"Spectacular on walls. Old roses often more fragrant.",category="flower"),
    "lavender":           _p(FS,"low",2,3,"perennial",6.5,8.0,"💜",5,8,True,"Mediterranean. Drought-tolerant. Bees adore it.",category="flower"),
    "english_lavender":   _p(FS,"low",2,3,"perennial",6.5,8.0,"💜",5,8,True,"Hardiest lavender. Best for sachets and culinary use.",category="flower"),
    "french_lavender":    _p(FS,"low",2,3,"summer",6.5,8.0,"💜",5,8,True,"Showy pineapple bracts. Less hardy than English.",category="flower"),
    "zinnia":             _p(FS,"medium",1,3,"summer",5.5,7.5,"🌸",3,5,True,"Easy from seed. Blooms all summer. Cutting prolongs flowering.",category="flower"),
    "dahlia":             _p(FS,"medium",4,3,"summer",6.5,7.0,"🌺",3,4,True,"Spectacular blooms. Dig tubers before frost.",category="flower"),
    "cosmos":             _p(FS,"low",2,3,"summer",6.0,8.0,"🌸",4,5,False,"Feathery and delicate. Self-seeds reliably.",category="flower"),
    "nasturtium":         _p(FS,"low",2,4,"summer",6.0,8.0,"🌸",4,6,False,"Edible flowers and leaves. Thrives in poor soil.",category="flower"),
    "sweet_pea":          _p(FS,"high",1,3,"spring",7.0,7.5,"🌸",2,4,True,"Intoxicating fragrance. Cool season only.",category="flower"),
    "sweet_alyssum":      _p(FS,"medium",1,3,"spring",6.0,7.5,"⬜",3,5,False,"Honey-scented tiny flowers. Excellent ground cover.",category="flower"),
    "lobelia":            _p(PS,"high",1,3,"spring",6.0,7.5,"💙",2,4,False,"Brilliant blue colour. Trailing varieties for baskets.",category="flower"),
    "pansy":              _p(PS,"medium",1,3,"spring",5.5,7.0,"🌸",2,4,False,"Cool-season colour. Edible flowers.",category="flower"),
    "viola":              _p(PS,"medium",1,3,"spring",5.5,7.0,"💜",2,4,False,"Dainty little pansies. Edible, frost-hardy.",category="flower"),
    "calendula":          _p(FS,"medium",1,4,"spring",5.5,7.0,"🌼",3,5,True,"Pot marigold. Edible flowers. Companion planting star.",category="flower"),
    "petunia":            _p(FS,"medium",1,3,"summer",6.0,7.5,"🌸",2,3,True,"Cascading colour all summer. Deadhead regularly.",category="flower"),
    "impatiens":          _p(SH,"high",1,2,"summer",6.0,7.0,"🌸",1,3,False,"Best shade annual. Brilliant colour without sun.",category="flower"),
    "begonia":            _p(PS,"medium",1,2,"summer",5.5,7.0,"🌸",2,3,False,"Shade-tolerant with long-season blooms.",category="flower"),
    "fuchsia":            _p(PS,"medium",2,2,"summer",6.0,7.0,"🌺",2,3,True,"Dangling jewel-like flowers. Great in hanging baskets.",category="flower"),
    "geranium_pelargonium":_p(FS,"low",2,3,"summer",6.0,7.5,"🌺",4,5,True,"Pelargonium. Easy container plant. Many scented types.",category="flower"),
    "hardy_geranium":     _p(PS,"medium",2,3,"perennial",6.0,7.5,"💜",4,6,False,"True geranium. Excellent ground cover. Very tough.",category="flower"),
    "coneflower":         _p(FS,"low",2,4,"perennial",6.0,7.0,"🌸",4,7,False,"Echinacea. Medicinal and beautiful. Loved by goldfinches.",category="flower"),
    "black_eyed_susan":   _p(FS,"low",2,4,"perennial",6.0,7.5,"🌼",4,7,False,"Rudbeckia. Golden daisy. Tough prairie flower.",category="flower"),
    "yarrow":             _p(FS,"low",2,3,"perennial",5.5,7.0,"🌸",5,8,False,"Flat flower heads in many colours. Very drought-tolerant.",category="flower"),
    "achillea":           _p(FS,"low",2,3,"perennial",5.5,7.0,"⬜",5,8,False,"White flat flower heads. Excellent for cutting.",category="flower"),
    "delphinium":         _p(FS,"medium",2,3,"perennial",6.5,7.0,"💙",3,4,True,"Towering spikes of vivid blue. Needs staking.",category="flower"),
    "lupine":             _p(FS,"medium",2,4,"perennial",5.5,7.0,"🌸",4,6,True,"Tall spires of colour. Fixes nitrogen like legumes.",category="flower"),
    "foxglove":           _p(PS,"medium",2,3,"perennial",5.5,6.5,"💜",3,5,False,"Biennial. Bumblebee favourite. Poisonous to touch.",category="flower"),
    "hollyhock":          _p(FS,"medium",4,3,"summer",6.0,8.0,"🌸",3,5,False,"Old cottage favourite. Tall biennial or short perennial.",category="flower"),
    "stock":              _p(FS,"medium",1,3,"spring",7.0,7.5,"🌸",2,4,False,"Intensely clove-fragrant evening flowers.",category="flower"),
    "wallflower":         _p(FS,"medium",2,3,"spring",6.0,7.0,"🌼",3,5,False,"Rich fragrance. Excellent with spring bulbs.",category="flower"),
    "snapdragon":         _p(FS,"medium",1,3,"spring",6.0,7.0,"🌸",2,4,True,"Cool-season. Kids love squeezing the 'dragon mouth'.",category="flower"),
    "cornflower":         _p(FS,"low",1,3,"spring",6.0,7.5,"💙",4,6,False,"Brilliant blue. Edible flowers. Excellent for cutting.",category="flower"),
    "poppy":              _p(FS,"low",1,3,"spring",7.0,8.0,"🌺",4,6,False,"Self-seeds freely. Oriental poppies most dramatic.",category="flower"),
    "nigella":            _p(FS,"medium",1,3,"spring",6.0,7.0,"💙",3,5,False,"Love-in-a-mist. Beautiful blue flowers and decorative pods.",category="flower"),
    "larkspur":           _p(FS,"medium",2,3,"spring",6.0,7.5,"💙",3,5,False,"Annual delphinium relative. Vivid blue spires.",category="flower"),
    "scabiosa":           _p(FS,"medium",2,3,"perennial",6.5,8.0,"💜",3,5,True,"Pincushion flowers. Long-blooming pollinator magnet.",category="flower"),
    "verbena":            _p(FS,"low",2,3,"perennial",6.0,7.5,"🌸",4,6,True,"Flat-topped clusters of flowers on spreading mats.",category="flower"),
    "salvia":             _p(FS,"low",2,3,"summer",6.0,8.0,"💙",4,6,True,"Huge family. All types attract bees and hummingbirds.",category="flower"),
    "agastache":          _p(FS,"low",2,4,"perennial",6.0,7.0,"💜",4,7,True,"Anise hyssop. Incredibly fragrant, bee magnet.",category="flower"),
    "catmint":            _p(FS,"low",3,3,"perennial",6.0,7.5,"💜",5,7,True,"Nepeta. Cloud of lavender-blue. Cats are fans.",category="flower"),
    "allium":             _p(FS,"low",1,4,"spring",6.0,7.0,"💜",5,8,False,"Ornamental onion. Globe flowers repel aphids.",category="flower"),
    "hyacinth":           _p(FS,"medium",1,3,"spring",6.0,7.5,"💜",3,6,False,"Powerfully fragrant spring bulb. Forces well indoors.",category="flower"),
    "tulip":              _p(FS,"medium",1,3,"spring",6.0,7.0,"🌷",4,7,False,"Spring bulb. Huge variety of colours and forms.",category="flower"),
    "daffodil":           _p(FS,"medium",1,3,"spring",6.0,7.0,"🌼",4,7,False,"Naturalises beautifully. Deer and rodent resistant.",category="flower"),
    "crocus":             _p(FS,"low",0,3,"spring",6.0,7.5,"💜",5,8,False,"Among the first spring flowers. Corms naturalise well.",category="flower"),
    "snowdrop":           _p(PS,"medium",0,3,"spring",6.0,7.0,"⬜",4,7,False,"Earliest bulb of all. Best moved in the green.",category="flower"),
    "freesia":            _p(FS,"medium",1,3,"spring",6.0,7.0,"🌸",3,6,False,"Intensely fragrant. Corms planted in spring for summer flowers.",category="flower"),
    "gladiolus":          _p(FS,"medium",1,3,"summer",6.0,7.0,"🌸",3,5,False,"Tall dramatic spikes. Lift corms before frost.",category="flower"),
    "canna":              _p(FS,"medium",4,3,"summer",6.0,8.0,"🌺",2,4,False,"Tropical look. Bold foliage and vivid flowers.",category="flower"),
    "lily":               _p(FS,"medium",2,3,"summer",6.0,7.0,"🌷",3,5,False,"Oriental lilies are the most fragrant.",category="flower"),
    "asiatic_lily":       _p(FS,"medium",2,3,"summer",6.0,7.0,"🌸",3,5,False,"Unscented but earliest and widest colour range.",category="flower"),
    "crocosmia":          _p(FS,"medium",2,4,"summer",6.0,7.0,"🔶",3,6,False,"Arching stems of fiery orange-red. Spreads to fill space.",category="flower"),
    "agapanthus":         _p(FS,"medium",3,3,"summer",6.0,8.0,"💙",3,6,False,"Blue globes on tall stems. Stunning in large pots.",category="flower"),
    "astilbe":            _p(PS,"high",3,3,"summer",5.5,7.0,"🌸",2,5,False,"Feathery plumes. Outstanding in shady damp spots.",category="flower"),
    "bleeding_heart":     _p(SH,"high",2,3,"spring",6.0,8.0,"🩷",2,5,False,"Dangling pink hearts. Spring ephemeral, disappears by summer.",category="flower"),
    "hellebore":          _p(SH,"medium",2,4,"spring",6.0,7.5,"🌸",3,6,False,"Christmas rose. Flowers in winter or very early spring.",category="flower"),
    "aquilegia":          _p(PS,"medium",2,4,"spring",6.0,7.0,"💜",3,5,False,"Columbine. Intricate spurred flowers. Self-seeds freely.",category="flower"),
    "phlox":              _p(FS,"medium",2,3,"summer",6.0,7.0,"🌸",2,4,True,"Tall perennial type is very fragrant. Mildew susceptible.",category="flower"),
    "dianthus":           _p(FS,"medium",1,3,"spring",6.5,7.5,"🌸",3,5,True,"Pinks and carnations. Clove-scented. Many varieties.",category="flower"),
    "gypsophila":         _p(FS,"low",2,3,"summer",7.0,8.5,"⬜",4,6,False,"Baby's breath. Clouds of tiny white flowers. Loves chalk.",category="flower"),
    "sweet_william":      _p(FS,"medium",1,3,"spring",6.0,7.5,"🌸",3,5,False,"Biennial dianthus. Spicy fragrance. Vivid colour combinations.",category="flower"),
    "chrysanthemum":      _p(FS,"medium",3,3,"fall",6.0,7.5,"🌼",3,4,True,"Autumn's flower. Huge range of forms and colours.",category="flower"),
    "aster":              _p(FS,"medium",3,4,"fall",5.5,7.5,"🌸",3,5,True,"Late-season daisy flowers when pollinators need it most.",category="flower"),
    "gaillardia":         _p(FS,"low",2,4,"perennial",6.0,8.0,"🌺",4,6,True,"Blanket flower. Very drought-tolerant. Red and yellow rings.",category="flower"),
    "rudbeckia":          _p(FS,"medium",2,4,"perennial",5.5,7.5,"🌼",3,6,False,"Black-eyed Susan. Self-seeds and spreads reliably.",category="flower"),
    "echinops":           _p(FS,"low",3,3,"perennial",6.0,8.0,"💙",5,8,False,"Globe thistle. Metallic blue spheres on tall stems.",category="flower"),
    "eryngium":           _p(FS,"low",2,3,"perennial",6.0,8.0,"💙",5,8,False,"Sea holly. Spiky steel-blue. Very architectural and tactile.",category="flower"),
    "verbascum":          _p(FS,"low",4,3,"perennial",6.0,8.0,"🌼",5,8,False,"Mullein. Tall yellow spires. Very drought-tolerant.",category="flower"),
    "kniphofia":          _p(FS,"low",3,3,"perennial",6.0,7.0,"🔥",5,7,True,"Red-hot poker. Hummingbird favourite. Architectural.",category="flower"),
    "heuchera":           _p(PS,"medium",2,3,"perennial",6.0,7.0,"💜",3,6,False,"Coral bells. Stunning foliage in bronze, plum, silver.",category="flower"),
    "heucherella":        _p(PS,"medium",2,3,"perennial",6.0,7.0,"🌸",3,6,False,"Hybrid of heuchera and tiarella. Long season interest.",category="flower"),
    "fern":               _p(SH,"high",2,1,"perennial",5.0,6.5,"🌿",2,6,False,"Thrives in shady damp corners. Many beautiful species.",category="flower"),
    "hosta":              _p(SH,"high",3,1,"perennial",6.0,7.0,"🍃",2,6,False,"Bold foliage perennial. Slugs are the main enemy.",category="flower"),
    "tiarella":           _p(SH,"medium",2,3,"perennial",5.5,7.0,"🌸",3,6,False,"Foam flower. Dainty spring flowers. Excellent ground cover.",category="flower"),
    "brunnera":           _p(SH,"medium",2,3,"perennial",6.0,7.0,"💙",2,5,False,"Forget-me-not flowers and stunning silver-marked leaves.",category="flower"),
    "pulmonaria":         _p(SH,"medium",2,3,"spring",6.0,7.0,"💙",2,5,False,"Lungwort. Spotted leaves, spring flowers. Good ground cover.",category="flower"),
    "primrose":           _p(PS,"medium",1,3,"spring",5.5,6.5,"🌸",2,4,False,"Woodland edge plant. Brilliant spring colour.",category="flower"),
    "primula":            _p(PS,"medium",1,3,"spring",5.5,7.0,"🌸",2,4,False,"Huge genus from dainty to bold. Many for garden use.",category="flower"),
    "cyclamen":           _p(SH,"medium",1,3,"fall",6.0,7.5,"🌸",3,6,False,"Hardy cyclamen naturalises under trees beautifully.",category="flower"),
    "muscari":            _p(FS,"low",1,3,"spring",6.0,7.0,"💙",5,8,False,"Grape hyacinth. Vivid cobalt blue. Naturalises freely.",category="flower"),
    "camassia":           _p(PS,"medium",1,3,"spring",6.0,7.5,"💙",3,6,False,"Star-shaped flowers. Wet meadow bulb, very underused.",category="flower"),
    "fritillaria":        _p(FS,"medium",1,3,"spring",6.0,7.5,"💜",4,7,False,"Crown imperial is most striking. Snake's head for meadows.",category="flower"),
    "wisteria":           _p(FS,"medium",36,3,"spring",6.0,7.0,"💜",3,6,True,"Spectacular climber. Takes years but worth every moment.",category="flower"),
    "clematis":           _p(FS,"medium",16,3,"summer",6.0,7.5,"💜",3,5,True,"Roots in shade, head in sun. Huge variety of types.",category="flower"),
    "honeysuckle":        _p(PS,"medium",25,3,"summer",6.0,7.5,"🌼",3,5,True,"Intoxicatingly fragrant. Attracts hummingbirds and moths.",category="flower"),
    "jasmine":            _p(FS,"medium",16,3,"summer",6.0,7.5,"⬜",3,5,True,"Star-like white flowers. Extraordinary perfume at night.",category="flower"),
    "hydrangea":          _p(PS,"high",9,3,"summer",6.0,7.5,"🌸",2,4,True,"Mopheads and lacecaps. Blue in acid, pink in alkaline soil.",category="flower"),
    "viburnum":           _p(PS,"medium",16,3,"spring",5.5,8.0,"⬜",4,7,False,"Fragrant spring flowers, autumn berries. Wildlife shrub.",category="flower"),
    "buddleia":           _p(FS,"low",9,3,"summer",6.0,7.5,"💜",4,6,True,"Butterfly bush. Prune hard in spring for best flowers.",category="flower"),
    "ceanothus":          _p(FS,"low",9,3,"spring",6.0,8.0,"💙",5,7,False,"California lilac. Vivid blue, fast-growing. Frost tender.",category="flower"),
    "euphorbia":          _p(FS,"low",3,3,"spring",6.0,7.5,"💚",5,8,False,"Acid-green bracts in spring. Very drought-tolerant.",category="flower"),
    "nepeta":             _p(FS,"low",3,3,"perennial",6.0,8.0,"💙",5,7,True,"Catmint. Cut back after flowering for second flush.",category="flower"),
    "stachys":            _p(FS,"low",2,3,"perennial",6.0,7.5,"🩶",5,8,False,"Lamb's ears. Silver-woolly leaves. Drought-tolerant.",category="flower"),
    "campanula":          _p(PS,"medium",2,3,"perennial",6.0,7.5,"💙",3,5,False,"Bellflower. Huge range from rockery to tall border.",category="flower"),
    "geum":               _p(FS,"medium",2,4,"perennial",5.5,7.5,"🔶",3,5,True,"Bowl-shaped flowers in vivid orange, red and yellow.",category="flower"),
    "potentilla":         _p(FS,"low",2,4,"perennial",5.5,7.5,"🌼",4,7,True,"Cinquefoil. Long-blooming, very tough. Shrub and perennial types.",category="flower"),
    "alchemilla":         _p(PS,"medium",2,3,"perennial",5.5,7.0,"💚",3,6,False,"Lady's mantle. Chartreuse froth. Perfect edging plant.",category="flower"),
    "bergenia":           _p(PS,"medium",3,3,"spring",5.5,8.0,"🌸",3,6,False,"Elephant ears. Pink spring flowers, big bold winter leaves.",category="flower"),
    "liriope":            _p(SH,"medium",2,3,"perennial",6.0,7.0,"💜",3,6,False,"Lily turf. Tough ground cover. Flowers and berries.",category="flower"),
    "ophiopogon":         _p(SH,"medium",1,2,"perennial",5.5,6.5,"⬛",3,6,False,"Black mondo grass. Dramatic dark foliage. Very shade-tolerant.",category="flower"),
    "miscanthus":         _p(FS,"medium",4,3,"perennial",5.5,7.5,"🌾",4,7,False,"Silver grass. Architectural. Beautiful in autumn light.",category="flower"),
    "pennisetum":         _p(FS,"medium",3,3,"perennial",5.5,7.5,"🌾",4,7,False,"Fountain grass. Arching bottlebrush plumes.",category="flower"),
    "stipa":              _p(FS,"low",3,3,"perennial",6.0,8.0,"🌾",5,8,False,"Feather grass. Silky plumes shimmer in the breeze.",category="flower"),
    "anemone":            _p(PS,"medium",2,3,"spring",6.0,7.5,"🌸",3,6,False,"Japanese anemone for autumn, wood anemone for spring.",category="flower"),
    "ranunculus":         _p(FS,"medium",1,3,"spring",6.0,7.5,"🌸",2,5,False,"Persian buttercup. Tissue-paper flowers in vivid colours.",category="flower"),
    "lisianthus":         _p(FS,"medium",1,3,"summer",6.5,7.5,"💜",2,4,False,"Eustoma. Looks like roses. Long-lasting cut flower.",category="flower"),
    "statice":            _p(FS,"low",1,3,"summer",6.5,7.5,"💜",4,6,False,"Sea lavender. Papery everlasting flowers for drying.",category="flower"),
    "strawflower":        _p(FS,"low",1,3,"summer",6.0,7.5,"🌼",4,6,False,"Helichrysum. Papery petals retain colour when dried.",category="flower"),
    "craspedia":          _p(FS,"low",1,3,"summer",6.0,8.0,"🟡",4,6,False,"Billy buttons. Perfect yellow spheres on wire stems.",category="flower"),
    "liatris":            _p(FS,"low",2,4,"summer",6.0,7.5,"💜",4,7,False,"Blazing star. Fluffy purple wands, opens top to bottom.",category="flower"),
    "rudbeckia_hirta":    _p(FS,"low",2,4,"summer",5.5,7.5,"🌻",4,6,False,"Black-eyed Susan annual form. Bright and cheerful.",category="flower"),
    "scaevola":           _p(FS,"low",2,3,"summer",6.0,7.5,"💜",3,5,False,"Fan flower. Trailing habit for baskets. Heat-tolerant.",category="flower"),
    "bidens":             _p(FS,"low",2,3,"summer",6.0,7.5,"🌼",3,5,False,"Tickseed. Tiny daisy flowers. Excellent filler plant.",category="flower"),
    "bacopa":             _p(PS,"high",1,3,"summer",6.0,7.5,"⬜",2,4,False,"Water hyssop. Tiny white flowers. Perfect basket trailer.",category="flower"),
    "nemesia":            _p(PS,"medium",1,3,"spring",6.0,7.0,"🌸",2,4,False,"Jewel-box flowers. Cool-season. Excellent colour range.",category="flower"),
    "diascia":            _p(FS,"medium",1,3,"spring",6.0,7.5,"🌸",3,4,True,"Twinspur. Long-blooming small pink flowers.",category="flower"),
    "osteospermum":       _p(FS,"low",2,3,"summer",6.0,7.5,"🌸",4,5,True,"African daisy. Iridescent petals. Heat-tolerant.",category="flower"),
    "dimorphotheca":      _p(FS,"low",2,3,"spring",6.0,7.5,"🟠",4,5,False,"Cape marigold. Orange. Excellent in hot dry spots.",category="flower"),
    "gazania":            _p(FS,"low",1,3,"summer",6.0,7.5,"🌼",5,6,False,"Treasure flower. Brilliant in arid sunny conditions.",category="flower"),
    "portulaca":          _p(FS,"low",1,3,"summer",5.5,7.5,"🌸",5,7,False,"Moss rose. Succulent annual. Thrives in poor dry soil.",category="flower"),
    "mesembryanthemum":   _p(FS,"low",1,3,"summer",6.0,8.0,"🌸",5,7,False,"Ice plant. Brilliant daisy flowers close at night.",category="flower"),
    "phacelia":           _p(FS,"medium",1,4,"spring",6.0,7.5,"💙",3,5,False,"Blue scorpion weed. Excellent cover crop and bee plant.",category="flower"),
    "celosia":            _p(FS,"medium",1,3,"summer",6.0,7.0,"🔴",2,4,False,"Cockscomb or plume. Velvet brainy flowers. Very bold.",category="flower"),
    "amaranth":           _p(FS,"medium",2,5,"summer",6.0,7.5,"🔴",3,5,False,"Edible grain and ornamental. Stunning red plumes.",category="flower"),
    "cleome":             _p(FS,"medium",2,3,"summer",6.0,7.5,"🌸",3,5,False,"Spider flower. Tall and dramatic. Self-seeds freely.",category="flower"),
    "tithonia":           _p(FS,"medium",4,3,"summer",6.0,7.5,"🟠",3,5,False,"Mexican sunflower. Vivid orange. Very tall, hummingbird magnet.",category="flower"),
    "nicotiana":          _p(PS,"medium",2,3,"summer",6.0,7.5,"⬜",2,4,False,"Flowering tobacco. Fragrant white tubes at night.",category="flower"),
    "torenia":            _p(PS,"medium",1,3,"summer",6.0,7.0,"💜",2,3,False,"Wishbone flower. Shade-tolerant annual with vivid flowers.",category="flower"),
    "mimulus":            _p(PS,"high",1,3,"spring",6.0,7.5,"🌼",1,4,False,"Monkey flower. Very wet conditions. Jewel-bright colours.",category="flower"),
    "isotoma":            _p(FS,"medium",2,3,"summer",6.0,7.5,"⭐",3,5,False,"Blue star creeper. Star-shaped pale blue flowers.",category="flower"),
    "lamium":             _p(SH,"medium",3,3,"spring",6.0,7.5,"🌸",3,6,False,"Deadnettle. Excellent shade ground cover. Silver leaves.",category="flower"),
    "vinca":              _p(SH,"medium",3,3,"perennial",6.0,7.5,"💙",3,6,False,"Periwinkle. Glossy ground cover. Purple or white flowers.",category="flower"),
    "pachysandra":        _p(SH,"medium",3,2,"perennial",5.0,6.0,"⬜",3,7,False,"Japanese spurge. Dense weed-suppressing ground cover.",category="flower"),
    "lily_of_the_valley": _p(PS,"medium",2,3,"spring",6.0,7.5,"⬜",3,6,False,"Powerfully fragrant tiny white bells in spring.",category="flower"),
    "trillium":           _p(SH,"medium",1,3,"spring",5.5,7.0,"⬜",3,7,False,"Woodland wake-robin. Three-petalled spring ephemeral.",category="flower"),
    "solomon_seal":       _p(SH,"medium",3,3,"spring",5.5,7.0,"⬜",3,6,False,"Arching stems with dangling white bells. Woodland gem.",category="flower"),
    "digitalis_lutea":    _p(PS,"medium",2,3,"spring",5.5,6.5,"🌼",3,5,False,"Yellow foxglove. More refined than common foxglove.",category="flower"),
    "verbena_bonariensis":_p(FS,"low",2,4,"summer",6.0,8.0,"💜",4,6,False,"Tall airy verbena. Butterflies adore it. Self-seeds.",category="flower"),
    "persicaria":         _p(PS,"medium",3,4,"summer",5.5,7.5,"🌸",2,5,False,"Knotweed genus. Long-season pink bottle-brush spikes.",category="flower"),
    "filipendula":        _p(PS,"high",4,3,"summer",5.5,7.0,"🌸",2,5,False,"Meadowsweet. Frothy cream flowers. Needs moist soil.",category="flower"),
    "lobelia_cardinalis": _p(PS,"high",2,4,"summer",5.5,7.0,"🔴",1,4,False,"Cardinal flower. Hummingbird magnet. Needs boggy soil.",category="flower"),
    "monarda":            _p(FS,"medium",3,4,"perennial",6.0,7.0,"🔴",3,5,True,"Bee balm. Shaggy red/pink flowers. Mint family.",category="flower"),
    "penstemon":          _p(FS,"low",2,4,"perennial",5.5,7.5,"🌸",4,6,True,"Beardtongue. Foxglove-like. Hummingbirds love it.",category="flower"),
    "agave":              _p(FS,"low",9,2,"perennial",6.0,8.0,"🌵",7,12,False,"Dramatic succulent rosette. Flowers once then dies.",category="flower"),
    "aloe":               _p(FS,"low",3,3,"perennial",7.0,8.5,"🌵",6,8,False,"Medicinal gel. Easy indoor/outdoor succulent.",category="flower"),
    "sedum":              _p(FS,"low",2,3,"perennial",6.0,8.0,"🌸",5,8,False,"Ice plant/stonecrop. Succulent perennial. Bee magnet in autumn.",category="flower"),
    "sempervivum":        _p(FS,"low",0,2,"perennial",6.0,7.5,"🌸",7,10,False,"Houseleek. Hardy rosette succulent for walls and crevices.",category="flower"),
    "echeveria":          _p(FS,"low",1,2,"perennial",6.0,7.5,"🌸",5,9,False,"Beautiful rosette succulent. Many stunning forms.",category="flower"),
    "pelargonium_scented":_p(FS,"low",2,3,"perennial",6.0,7.5,"🌸",4,5,True,"Scented geranium. Rose, lemon, mint, nutmeg fragrances.",category="flower"),
    "helenium":           _p(FS,"medium",3,4,"perennial",6.0,7.5,"🌼",3,5,True,"Sneezeweed. Rich warm tones in late summer.",category="flower"),
    "inula":              _p(FS,"medium",4,3,"perennial",5.5,7.5,"🌻",3,6,False,"Elecampane relative. Ragged yellow daisies.",category="flower"),
    "lysimachia":         _p(PS,"high",3,3,"perennial",5.5,7.0,"🌼",2,5,False,"Loosestrife. Yellow or white. Spreads in moist soil.",category="flower"),
    "primula_vialii":     _p(PS,"medium",1,3,"spring",5.5,7.0,"🔴",2,5,False,"Orchid primrose. Extraordinary bicolour pokers.",category="flower"),
    "iris":               _p(FS,"medium",2,3,"spring",6.0,7.5,"💜",4,7,True,"Bearded iris needs well-drained soil and sun on rhizomes.",category="flower"),
    "siberian_iris":      _p(FS,"high",2,3,"spring",5.5,7.0,"💙",3,6,False,"Elegant grassy clumps. Needs moist acidic soil.",category="flower"),
    "day_lily":           _p(FS,"medium",3,4,"summer",6.0,7.0,"🌸",3,6,False,"Hemerocallis. Each flower lasts one day. Edible flowers.",category="flower"),
    "knautia":            _p(FS,"low",2,3,"perennial",6.5,8.0,"🔴",4,7,False,"Field scabious relative. Deep red pincushions.",category="flower"),
    "centaurea":          _p(FS,"low",2,3,"perennial",6.5,8.0,"💙",4,6,False,"Knapweed. Wild-look flowers. Very long-blooming.",category="flower"),
    "cirsium":            _p(FS,"low",2,3,"perennial",6.0,8.0,"🌸",5,8,False,"Ornamental thistle. Bees and butterflies feast on it.",category="flower"),
    "silene":             _p(FS,"medium",1,3,"spring",6.0,7.5,"🌸",3,6,False,"Campion. Pink or white. Good for wildflower meadows.",category="flower"),
    "nierembergia":       _p(PS,"medium",1,3,"summer",6.0,7.5,"💜",2,4,False,"Cupflower. Masses of small saucer-shaped blooms.",category="flower"),
    "tweedia":            _p(FS,"medium",2,3,"summer",6.0,7.5,"💙",3,5,True,"True sky-blue rare in flowers. Twining climber.",category="flower"),
    "calibrachoa":        _p(FS,"medium",2,3,"summer",5.5,7.0,"🌸",2,4,True,"Million bells. Tiny petunia-like. Superb in baskets.",category="flower"),
    "angelonia":          _p(FS,"low",2,3,"summer",5.5,7.0,"💜",3,5,True,"Summer snapdragon. Heat-tolerant, long-blooming.",category="flower"),
    "trachelium":         _p(PS,"medium",2,3,"summer",6.0,7.5,"💙",3,4,False,"Throatwort. Clusters of tiny star flowers. Good for cutting.",category="flower"),
    "didiscus":           _p(FS,"medium",2,3,"spring",6.0,7.5,"💙",3,5,False,"Blue lace flower. Delicate Ammi-like umbels.",category="flower"),
    "ammi_majus":         _p(FS,"medium",2,3,"summer",6.0,7.5,"⬜",3,5,False,"Bishop's flower. White lacy umbels. Elegant cut flower.",category="flower"),
    "orlaya":             _p(FS,"medium",2,3,"spring",6.0,7.5,"⬜",3,5,False,"White laceflower. Umbels with enlarged outer petals.",category="flower"),
    "bupleurum":          _p(FS,"medium",2,3,"summer",6.0,7.5,"💚",3,5,False,"Thorow-wax. Chartreuse flowers, excellent as filler.",category="flower"),
    "atriplex":           _p(FS,"low",2,3,"summer",6.0,8.0,"🔴",4,6,False,"Orach. Red/gold annual. Edible and ornamental.",category="flower"),

    # More vegetables
    "pak_choi":           _p(PS,"high",1,7,"spring",6.0,7.0,"🥦",1,3,False,"Similar to bok choy, very fast-maturing in cool weather.",category="vegetable"),
    "mizuna":             _p(PS,"medium",1,6,"spring",6.0,7.0,"🌿",1,3,False,"Japanese mustard green. Finely cut, mild and slightly peppery.",category="vegetable"),
    "mibuna":             _p(PS,"medium",1,6,"spring",6.0,7.0,"🌿",1,3,False,"Similar to mizuna but with rounder leaves.",category="vegetable"),
    "tatsoi":             _p(SH,"high",1,6,"spring",6.0,7.0,"🥬",1,3,False,"Spoon-mustard. Very shade-tolerant, spreads flat.",category="vegetable"),
    "mustard_greens":     _p(FS,"medium",2,6,"spring",5.5,7.0,"🌿",2,3,False,"Pungent leaves. Very fast-growing cool-season crop.",category="vegetable"),
    "cress":              _p(PS,"high",0,6,"spring",5.5,7.0,"💚",1,4,False,"Garden cress. Ready in days from seed. Peppery.",category="vegetable"),
    "land_cress":         _p(PS,"medium",1,5,"fall",5.5,7.5,"💚",1,4,False,"American cress. Winter-hardy substitute for watercress.",category="vegetable"),
    "claytonia":          _p(SH,"medium",1,5,"spring",6.0,7.5,"🌸",1,4,False,"Miner's lettuce. Cool-season, self-seeds. Edible flowers.",category="vegetable"),
    "samphire":           _p(FS,"low",2,5,"summer",7.5,8.5,"🌿",4,6,False,"Rock samphire or marsh samphire. Coastal vegetable.",category="vegetable"),
    "sea_beet":           _p(FS,"medium",2,5,"summer",6.5,8.0,"🌿",2,4,False,"Wild ancestor of beetroot and chard. Coastal areas.",category="vegetable"),
    "orach":              _p(FS,"medium",2,5,"summer",6.5,8.0,"🌿",3,5,False,"Mountain spinach. Salt-tolerant, use like spinach.",category="vegetable"),
    "good_king_henry":    _p(PS,"medium",2,4,"spring",6.0,7.5,"🌿",2,5,False,"Old vegetable, leaves and shoots edible. Perennial.",category="vegetable"),
    "alexanders":         _p(PS,"medium",4,4,"spring",6.0,7.5,"🌿",2,5,False,"Ancient coastal herb-vegetable. Pre-dates celery.",category="vegetable"),
    "rampion":            _p(PS,"medium",1,4,"spring",6.0,7.0,"💜",2,5,False,"Root and leaves both edible. As in Rapunzel.",category="vegetable"),
    "globe_artichoke":    _p(FS,"medium",9,5,"summer",6.0,7.0,"🌸",3,4,True,"Perennial thistle. Harvest buds before they open.",category="vegetable"),
    "cardoon":            _p(FS,"medium",9,4,"perennial",6.0,7.5,"🌸",3,5,True,"Artichoke relative. Stems blanched and eaten. Very large.",category="vegetable"),
    "celturkey":          _p(FS,"medium",3,5,"summer",6.0,7.0,"🌿",2,4,False,"Celtuce/stem lettuce. Leaves and stem both edible.",category="vegetable"),
    "yacon":              _p(FS,"medium",4,7,"fall",6.0,7.0,"🌻",3,5,False,"Peruvian ground apple. Sweet crunchy tubers.",category="vegetable"),
    "oca":                _p(FS,"medium",2,6,"fall",5.5,7.0,"🟡",3,5,False,"New Zealand yam. Tangy lemony tubers.",category="vegetable"),
    "mashua":             _p(PS,"medium",4,6,"fall",6.0,7.5,"🔶",2,5,False,"Andean tuber. Peppery. Easy to grow.",category="vegetable"),
    "ulluco":             _p(PS,"medium",2,6,"fall",5.5,7.0,"🟡",2,5,False,"Andean tuber. Waxy colourful flesh.",category="vegetable"),
    "skirret":            _p(PS,"medium",2,5,"fall",6.0,7.0,"⬜",3,5,False,"Ancient root vegetable. Clusters of sweet roots.",category="vegetable"),
    "sunchoke_red":       _p(FS,"low",4,6,"fall",5.5,7.5,"🔴",5,6,False,"Red-skinned Jerusalem artichoke. Less invasive type.",category="vegetable"),
    "breadfruit":         _p(FS,"medium",36,8,"summer",5.5,7.5,"💚",2,4,False,"Tropical tree. One tree can feed a family.",category="vegetable"),
    "jicama":             _p(FS,"medium",4,7,"summer",5.5,7.5,"⬜",2,4,False,"Mexican yam bean. Sweet crunchy white flesh.",category="vegetable"),
    "chayote":            _p(FS,"high",16,8,"summer",6.0,7.5,"💚",2,3,False,"Tropical squash. Fruit, shoots, and roots all edible.",category="vegetable"),
    "calabash":           _p(FS,"medium",16,5,"summer",6.0,7.5,"🫙",2,4,False,"Bottle gourd. Dried shells used as containers.",category="vegetable"),
    "luffa":              _p(FS,"medium",9,6,"summer",6.0,7.0,"🪴",2,4,False,"Sponge gourd. Eat young; dry for bathroom sponge.",category="vegetable"),
    "winged_bean":        _p(FS,"medium",4,8,"summer",5.5,6.5,"💚",2,3,False,"Tropical bean. Every part edible: pods, seeds, leaves, root.",category="vegetable"),
    "hyacinth_bean":      _p(FS,"medium",4,6,"summer",5.5,7.0,"💜",2,4,False,"Ornamental and edible. Cook thoroughly before eating.",category="vegetable"),
    "moringa":            _p(FS,"low",16,8,"perennial",6.0,7.5,"🌿",3,6,True,"Miracle tree. Most nutritious plant known. Fast-growing.",category="vegetable"),
    "pigeon_pea":         _p(FS,"low",4,7,"summer",5.5,7.0,"🫘",4,6,False,"Tropical perennial legume. Nitrogen-fixer, drought-resistant.",category="vegetable"),
    "cowpea":             _p(FS,"low",2,8,"summer",5.5,7.5,"🫘",4,5,False,"Black-eyed pea. Very heat and drought-tolerant.",category="vegetable"),
    "mung_bean":          _p(FS,"medium",2,7,"summer",6.0,7.5,"💚",3,5,False,"Sprout or cook. Very nutritious fast-growing legume.",category="vegetable"),
    "adzuki_bean":        _p(FS,"medium",2,6,"summer",5.5,7.0,"🔴",3,5,False,"Small red bean. Japanese desserts and cooking.",category="vegetable"),
    "tepary_bean":        _p(FS,"low",2,6,"summer",6.0,7.5,"⬜",5,7,False,"Native American drought-tolerant bean.",category="vegetable"),
    "garbanzo":           _p(FS,"low",2,5,"spring",6.0,7.5,"⚪",4,6,False,"Chickpea. Long cool season, drought-tolerant.",category="vegetable"),
    "black_bean":         _p(FS,"medium",2,7,"summer",6.0,7.0,"🖤",3,4,False,"Latin American staple bean. Very nutritious.",category="vegetable"),
    "kidney_bean":        _p(FS,"medium",2,7,"summer",6.0,7.0,"🫘",3,4,False,"Large red bean. Needs cooking thoroughly.",category="vegetable"),
    "navy_bean":          _p(FS,"medium",2,6,"summer",6.0,7.0,"⬜",3,4,False,"Small white bean for baked beans.",category="vegetable"),
    "pinto_bean":         _p(FS,"medium",2,7,"summer",6.0,7.0,"🫘",3,4,False,"Speckled bean. Most popular bean in USA.",category="vegetable"),
    "lima_bean":          _p(FS,"medium",2,6,"summer",6.0,7.0,"💚",3,4,False,"Butter bean. Warm season, very productive.",category="vegetable"),
    "fava_bean":          _p(FS,"medium",2,7,"spring",6.0,7.5,"💚",3,5,False,"Broad bean. Sow in autumn for early spring harvest.",category="vegetable"),
    "scarlet_runner":     _p(FS,"high",2,7,"summer",6.0,7.0,"🌺",2,3,False,"Decorative beans with beautiful red flowers.",category="vegetable"),
    "tepee_bean":         _p(FS,"medium",2,7,"summer",6.0,7.0,"🫘",3,4,False,"Climbing bean for easy picking. Good yield.",category="vegetable"),
    "shelling_pea":       _p(FS,"medium",1,7,"spring",6.0,7.5,"🫛",2,4,False,"Traditional garden pea. Shell fresh for best flavour.",category="vegetable"),
    "purple_podded_pea":  _p(FS,"medium",1,6,"spring",6.0,7.5,"💜",2,4,False,"Beautiful purple pods turn green when cooked.",category="vegetable"),

    # More fruits
    "jostaberry":         _p(FS,"medium",6,7,"summer",5.5,7.0,"🟣",3,6,True,"Gooseberry-blackcurrant cross. Disease-resistant and productive.",category="fruit"),
    "worcesterberry":     _p(FS,"medium",4,6,"summer",5.5,7.0,"🟣",3,6,True,"Crossing between gooseberry and black currant.",category="fruit"),
    "huckleberry":        _p(PS,"medium",4,6,"summer",4.5,6.0,"🫐",3,7,False,"Wild berry related to blueberry. Richer flavour.",category="fruit"),
    "lingonberry":        _p(PS,"medium",2,6,"summer",4.5,5.5,"🔴",3,7,False,"Nordic berry. Cranberry relative. Very hardy.",category="fruit"),
    "cranberry":          _p(FS,"high",4,6,"fall",4.0,5.0,"🔴",2,6,False,"Bog-loving. Needs acid soil and very moist conditions.",category="fruit"),
    "ground_plum":        _p(FS,"low",4,5,"spring",6.0,7.5,"🟢",4,7,False,"Astragalus. Native American edible. Very hardy.",category="fruit"),
    "beach_plum":         _p(FS,"low",9,6,"summer",5.5,7.0,"🟣",4,7,False,"Coastal native. Small tart plums for jelly.",category="fruit"),
    "nanking_cherry":     _p(FS,"medium",6,7,"spring",5.5,7.0,"🍒",4,6,False,"Ornamental edible bush cherry. Very cold-hardy.",category="fruit"),
    "cornelian_cherry":   _p(PS,"medium",16,6,"spring",5.5,7.5,"🔴",4,7,False,"Cornus mas. Early-spring olive-like red fruits.",category="fruit"),
    "buffalo_berry":      _p(FS,"low",9,6,"summer",6.0,8.0,"🔴",5,8,False,"Nitrogen-fixing. Tart red berries, good for jelly.",category="fruit"),
    "hackberry":          _p(FS,"low",36,5,"fall",6.0,8.0,"🟤",5,8,False,"Native tree. Small sweet berries, very nutritious.",category="fruit"),
    "juneberry":          _p(FS,"medium",9,7,"spring",5.5,7.5,"🫐",4,7,False,"Amelanchier. First tree fruit of season. Birds compete for it.",category="fruit"),
    "crabapple":          _p(FS,"medium",16,5,"fall",6.0,7.0,"🔴",4,6,True,"Excellent pollinator for apple trees. Tart fruits for jelly.",category="fruit"),
    "pineapple":          _p(FS,"low",3,7,"summer",4.5,6.5,"🍍",4,8,True,"Bromeliad. Long season but easy in warm climates.",category="fruit"),
    "mango":              _p(FS,"low",25,9,"summer",5.5,7.5,"🥭",4,8,True,"Tropical tree. Needs long hot season. Prolific fruiter.",category="fruit"),
    "avocado":            _p(FS,"medium",25,8,"perennial",6.0,7.0,"🥑",3,6,True,"Subtropical tree. Sensitive to frost. Rich in nutrients.",category="fruit"),
    "coconut":            _p(FS,"high",25,7,"perennial",5.5,8.0,"🥥",2,5,False,"Tropical palm. Needs truly tropical conditions.",category="fruit"),
    "jackfruit":          _p(FS,"medium",36,8,"summer",6.0,7.5,"💚",3,6,False,"Giant tropical fruit tree. Can replace meat texture.",category="fruit"),
    "durian":             _p(FS,"high",36,7,"summer",5.5,7.0,"💛",2,5,False,"King of tropical fruits. Controversial smell, divine taste.",category="fruit"),
    "rambutan":           _p(FS,"high",25,7,"summer",5.5,7.0,"🔴",2,5,False,"Spiky red tropical fruit. Related to lychee.",category="fruit"),
    "star_fruit":         _p(FS,"medium",16,7,"summer",5.5,7.5,"⭐",2,4,True,"Carambola. Star-shaped slices, sweet-tart flavour.",category="fruit"),
    "tamarind":           _p(FS,"low",36,7,"perennial",6.0,7.5,"🟤",5,8,False,"Tropical tree. Sour pods used in cooking worldwide.",category="fruit"),
    "sapodilla":          _p(FS,"low",25,7,"summer",6.0,8.0,"🟤",4,7,False,"Brown sugar pear fruit. Caramel-sweet.",category="fruit"),
    "soursop":            _p(FS,"medium",16,7,"summer",5.5,7.0,"💚",2,4,True,"Tropical custard fruit. Distinctive spiny green skin.",category="fruit"),
    "cherimoya":          _p(FS,"medium",16,7,"summer",6.0,7.5,"💚",3,5,True,"Custard apple. Mark Twain called it 'most delicious fruit'.",category="fruit"),
    "carob":              _p(FS,"low",36,6,"perennial",6.5,8.5,"🟤",5,8,False,"Mediterranean tree. Pods are chocolate substitute.",category="fruit"),
    "jujube":             _p(FS,"low",16,7,"fall",6.0,8.0,"🔴",5,7,True,"Chinese date. Very drought-tolerant. Sweet dates.",category="fruit"),
    "mulberry_white":     _p(FS,"medium",25,7,"summer",6.0,7.5,"⬜",4,8,True,"Sweeter than black mulberry. Silkworms also love it.",category="fruit"),
    "black_mulberry":     _p(FS,"medium",16,8,"summer",6.0,7.5,"🫐",4,8,True,"Richest flavour. Stains everything. Very long-lived tree.",category="fruit"),
    "olive":              _p(FS,"low",16,7,"perennial",6.5,8.5,"🫒",5,8,True,"Mediterranean tree. Oil or cured fruits. Very long-lived.",category="fruit"),
    "date_palm":          _p(FS,"low",25,8,"perennial",7.0,8.0,"🌴",5,10,True,"Desert palm. Needs very hot dry summers.",category="fruit"),

    # More herbs
    "nigella_sativa":     _p(FS,"medium",1,4,"spring",6.0,7.5,"💙",3,5,False,"Black seed/cumin. Seeds have warming spicy flavour.",category="herb"),
    "black_cumin":        _p(FS,"medium",1,4,"spring",6.0,7.5,"💙",3,5,False,"Nigella sativa seeds. Used in Indian and Middle Eastern cooking.",category="herb"),
    "white_mustard":      _p(FS,"medium",1,5,"spring",6.0,7.5,"🌼",3,5,False,"Cover crop and condiment. Fast-growing.",category="herb"),
    "brown_mustard":      _p(FS,"medium",1,5,"spring",6.0,7.5,"🌼",3,5,False,"Spicier than white mustard. Used in English mustard.",category="herb"),
    "epazote":            _p(FS,"low",2,4,"summer",6.0,7.0,"🌿",4,6,True,"Mexican herb. Essential with black beans. Strong flavour.",category="herb"),
    "culantro":           _p(PS,"medium",1,5,"summer",6.0,7.0,"🌿",2,4,True,"Spiny coriander. Stronger than cilantro. Tropical.",category="herb"),
    "perilla":            _p(PS,"medium",2,4,"summer",5.5,7.0,"🍃",2,4,False,"Shiso. Japanese herb, red or green. Self-seeds freely.",category="herb"),
    "african_basil":      _p(FS,"low",3,5,"perennial",6.0,7.5,"🌿",3,5,True,"Perennial tree basil. Much larger than annual basil.",category="herb"),
    "holy_basil":         _p(FS,"medium",2,5,"summer",6.0,7.5,"🙏",2,4,True,"Tulsi. Sacred in India. Medicinal and culinary.",category="herb"),
    "clary_sage":         _p(FS,"low",2,4,"perennial",6.5,7.5,"💜",4,7,False,"Biennial. Ornamental and medicinal sage.",category="herb"),
    "meadow_sage":        _p(FS,"low",2,3,"perennial",6.0,8.0,"💙",4,7,False,"Salvia pratensis. Beautiful wild-look sage.",category="herb"),
    "pineapple_weed":     _p(FS,"low",1,3,"spring",5.5,7.5,"💛",4,6,False,"Wild chamomile. Pineapple-scented. Edible flowers.",category="herb"),
    "spearmint_moroccan": _p(PS,"high",2,5,"perennial",6.0,7.5,"🌿",2,5,True,"Best mint for traditional Moroccan tea.",category="herb"),
    "watermint":          _p(PS,"high",3,4,"perennial",5.5,7.5,"💧",1,5,True,"Native wild mint. Spreads rapidly in wet areas.",category="herb"),
    "pennyroyal":         _p(FS,"medium",2,4,"perennial",5.5,7.5,"🌿",2,5,True,"Flea-repelling mint. Use with caution medicinally.",category="herb"),
    "bergamot_mint":      _p(PS,"high",2,4,"perennial",6.0,7.5,"💜",2,5,True,"Eau de Cologne mint. Perfumed citrussy scent.",category="herb"),
    "apple_mint_variegated":_p(PS,"high",2,4,"perennial",6.0,7.5,"🍏",2,5,True,"Green and white variegated apple mint. Ornamental.",category="herb"),
    "sweet_marjoram":     _p(FS,"low",1,4,"summer",6.0,8.0,"🌿",4,6,True,"Sweeter more delicate than oregano. Best in salads.",category="herb"),
    "pot_marjoram":       _p(FS,"low",1,4,"perennial",6.5,8.0,"🌿",4,6,True,"Hardy perennial marjoram. Good for pots.",category="herb"),
    "za_atar":            _p(FS,"low",2,4,"perennial",6.5,8.5,"🌿",5,8,True,"Middle Eastern wild thyme/oregano blend plant.",category="herb"),
    "ephedra":            _p(FS,"low",4,2,"perennial",7.0,8.5,"🌿",6,10,False,"Jointed rush. Stimulant compound. Use carefully.",category="herb"),
    "astragalus":         _p(FS,"low",3,3,"perennial",6.5,7.5,"💜",5,8,False,"Milkvetch. Immune-boosting roots. Nitrogen-fixer.",category="herb"),
    "motherwort":         _p(PS,"medium",2,3,"perennial",6.0,7.5,"🌸",3,6,False,"Leonurus. Heart herb. Self-seeds readily.",category="herb"),
    "wood_betony":        _p(PS,"medium",2,3,"perennial",5.5,7.0,"🌸",3,6,False,"Stachys betonica. Traditional medicinal herb.",category="herb"),
    "skullcap":           _p(PS,"medium",2,3,"perennial",6.0,7.5,"💙",2,5,False,"Scutellaria. Blue flowers. Nervine herb.",category="herb"),
    "holy_thistle":       _p(FS,"medium",2,3,"annual",6.0,7.5,"🌸",3,5,False,"Blessed thistle. Medicinal. Prickly but worth growing.",category="herb"),
    "milk_thistle":       _p(FS,"low",3,3,"annual",6.0,7.5,"💜",4,6,False,"Silymarin-rich liver herb. Large ornamental plant.",category="herb"),
    "arnica":             _p(FS,"medium",2,4,"perennial",5.0,6.5,"🌼",3,6,False,"Mountain daisy. Medicinal anti-inflammatory. Acid soil.",category="herb"),
    "boneset":            _p(PS,"high",3,3,"perennial",5.5,7.0,"⬜",2,5,False,"Eupatorium. White flowers. Medicinal and wildlife plant.",category="herb"),
    "black_cohosh":       _p(SH,"medium",4,3,"perennial",5.0,6.5,"⬜",2,6,False,"Cimicifuga. Tall white spires. Medicinal root.",category="herb"),
    "blue_cohosh":        _p(PS,"medium",3,3,"perennial",5.5,7.0,"🔵",2,5,False,"Caulophyllum. Native woodland medicinal plant.",category="herb"),
    "licorice":           _p(FS,"medium",4,5,"perennial",6.0,8.0,"🌿",3,6,True,"Glycyrrhiza. Roots are the flavouring. Impressive plant.",category="herb"),
    "marshmallow":        _p(FS,"high",4,4,"perennial",6.0,8.0,"🌸",2,5,False,"Althaea. Marshmallow root is the original sweet.",category="herb"),
    "soapwort":           _p(FS,"medium",3,3,"perennial",5.5,7.5,"🌸",3,6,True,"Saponaria. Makes natural soap. Pink flowers.",category="herb"),
    "sweet_woodruff":     _p(SH,"medium",2,3,"perennial",5.0,6.5,"⬜",2,5,False,"Galium odoratum. Hay-scented. Ground cover for shade.",category="herb"),
    "self_heal":          _p(PS,"medium",1,3,"perennial",5.5,7.5,"💜",2,5,False,"Prunella vulgaris. Medicinal weed. Lawn-tolerant.",category="herb"),
    "ribwort_plantain":   _p(FS,"medium",1,3,"perennial",5.5,7.5,"🌿",3,5,False,"Plantago. Medicinal and edible. Young leaves in salads.",category="herb"),
    "greater_plantain":   _p(FS,"medium",1,3,"perennial",5.5,7.5,"🌿",3,5,False,"Plantago major. Healing leaves for insect stings.",category="herb"),
    "meadowsweet":        _p(PS,"high",3,4,"perennial",5.5,7.0,"⬜",1,5,False,"Filipendula. Almond-vanilla scent. Aspirin precursor.",category="herb"),
    "st_johns_wort":      _p(FS,"medium",2,4,"perennial",5.5,7.0,"🌼",3,6,True,"Hypericum. Antidepressant herb. Golden flowers.",category="herb"),
    "witch_hazel":        _p(PS,"medium",16,3,"perennial",5.5,6.5,"🌼",4,8,True,"Hamamelis. Winter flowers. Astringent medicinal bark.",category="herb"),
    "evening_primrose":   _p(FS,"medium",2,4,"perennial",5.5,7.0,"🌼",3,5,False,"Oenothera. Opens at dusk. Oil from seeds is medicinal.",category="herb"),
    "mullein":            _p(FS,"low",4,3,"perennial",6.0,8.0,"🌼",5,8,False,"Verbascum. Giant candelabra. Lung herb, striking plant.",category="herb"),
    "plantain_herb":      _p(FS,"medium",1,4,"perennial",5.5,8.0,"🌿",3,5,False,"Plantago. One of the most useful healing herbs.",category="herb"),
    "dandelion":          _p(FS,"medium",1,5,"perennial",5.5,7.5,"🌼",3,5,False,"Nutrition powerhouse. Leaves, flowers, and root all edible.",category="herb"),
    "nettle":             _p(PS,"medium",3,5,"perennial",5.5,7.0,"🌿",2,5,False,"Stinging nettle. Rich in iron. Excellent liquid fertiliser.",category="herb"),
    "red_clover":         _p(FS,"medium",2,4,"perennial",6.0,7.5,"🌸",3,5,False,"Nitrogen-fixer. Fodder and herbal tea.",category="herb"),
    "white_clover":       _p(FS,"medium",1,4,"perennial",6.0,7.5,"⬜",3,5,False,"Excellent lawn plant. Nitrogen-fixer. Bee magnet.",category="herb"),
}


# ==========================================================================================
# COMPANION_RULES — comprehensive companion-planting compatibility
# Extensive research-based pairs covering beneficial and antagonistic relationships
# ==========================================================================================

COMPANION_RULES = {
    "good": [
        # Tomato companions
        ("tomato","basil"),("tomato","sweet_basil"),("tomato","marigold"),
        ("tomato","french_marigold"),("tomato","african_marigold"),
        ("tomato","carrot"),("tomato","garlic"),("tomato","chives"),
        ("tomato","nasturtium"),("tomato","borage"),("tomato","calendula"),
        ("cherry_tomato","basil"),("cherry_tomato","marigold"),
        ("roma_tomato","basil"),("heirloom_tomato","basil"),
        # Pepper companions
        ("pepper","basil"),("pepper","carrot"),("pepper","marigold"),
        ("pepper","calendula"),("chili_pepper","basil"),
        ("bell_pepper","basil"),("bell_pepper","carrot"),
        # Cucumber companions
        ("cucumber","dill"),("cucumber","sunflower"),("cucumber","radish"),
        ("cucumber","nasturtium"),("cucumber","marigold"),("cucumber","borage"),
        ("cucumber","bean"),("cucumber","pea"),
        # Squash/Zucchini - Three Sisters
        ("squash","corn"),("squash","bean"),("squash","nasturtium"),
        ("squash","marigold"),("squash","borage"),("squash","radish"),
        ("zucchini","corn"),("zucchini","bean"),("zucchini","nasturtium"),
        ("zucchini","marigold"),("zucchini","borage"),
        ("pumpkin","corn"),("pumpkin","bean"),("pumpkin","nasturtium"),
        # Corn companions
        ("corn","bean"),("corn","squash"),("corn","zucchini"),
        ("corn","cucumber"),("corn","pea"),("corn","sunflower"),
        # Carrot companions
        ("carrot","lettuce"),("carrot","sage"),("carrot","rosemary"),
        ("carrot","leek"),("carrot","onion"),("carrot","chives"),
        # Onion/Garlic companions
        ("onion","carrot"),("onion","tomato"),("onion","lettuce"),
        ("onion","beet"),("onion","strawberry"),("onion","chamomile"),
        ("garlic","tomato"),("garlic","rose"),("garlic","raspberry"),
        ("garlic","beet"),("garlic","strawberry"),("garlic","carrot"),
        ("garlic","apple"),("garlic","peach"),
        # Brassica companions
        ("cabbage","thyme"),("cabbage","sage"),("cabbage","rosemary"),
        ("cabbage","dill"),("cabbage","chamomile"),("cabbage","marigold"),
        ("cabbage","nasturtium"),("broccoli","marigold"),("broccoli","dill"),
        ("cauliflower","celery"),("kale","garlic"),("kale","dill"),
        ("kale","marigold"),
        # Leafy green companions
        ("lettuce","spinach"),("lettuce","radish"),("lettuce","carrot"),
        ("lettuce","strawberry"),("lettuce","chives"),("lettuce","garlic"),
        ("spinach","strawberry"),("spinach","pea"),("spinach","bean"),
        ("swiss_chard","bean"),("swiss_chard","onion"),
        # Herb companions
        ("basil","oregano"),("basil","thyme"),
        ("dill","lettuce"),("dill","cucumber"),("dill","onion"),
        ("mint","cabbage"),("mint","pea"),("mint","tomato"),
        ("rosemary","cabbage"),("rosemary","carrot"),("rosemary","bean"),
        ("rosemary","sage"),("rosemary","thyme"),
        ("thyme","tomato"),("thyme","eggplant"),("thyme","cabbage"),
        ("sage","rosemary"),("sage","carrot"),("sage","cabbage"),
        ("chamomile","cabbage"),("chamomile","onion"),("chamomile","cucumber"),
        ("chamomile","beet"),
        ("borage","tomato"),("borage","squash"),("borage","strawberry"),
        ("borage","cucumber"),("borage","bean"),
        ("calendula","tomato"),("calendula","asparagus"),("calendula","carrot"),
        ("nasturtium","cucumber"),("nasturtium","squash"),("nasturtium","tomato"),
        ("nasturtium","broccoli"),("nasturtium","cabbage"),
        ("yarrow","tomato"),("yarrow","cucumber"),("yarrow","corn"),
        # Fruit companions
        ("strawberry","garlic"),("strawberry","onion"),("strawberry","spinach"),
        ("strawberry","lettuce"),("strawberry","borage"),
        ("raspberry","garlic"),("raspberry","chives"),
        ("blueberry","fern"),("blueberry","hosta"),("blueberry","sage"),
        ("apple","chives"),("apple","garlic"),("apple","nasturtium"),
        # Allium companions
        ("chives","apple"),("chives","carrot"),("chives","tomato"),
        ("chives","rose"),("chives","parsley"),
        ("leek","carrot"),("leek","onion"),("leek","celery"),
        # Legume companions
        ("bean","rosemary"),("bean","marigold"),("bean","summer_savory"),
        ("bean","carrot"),("bean","corn"),("bean","cucumber"),
        ("pea","carrot"),("pea","radish"),("pea","mint"),
        ("pea","turnip"),("pea","bean"),("pea","corn"),
        # Flower companions
        ("sunflower","cucumber"),("sunflower","corn"),("sunflower","bean"),
        ("marigold","tomato"),("marigold","pepper"),("marigold","bean"),
        ("lavender","rose"),("lavender","thyme"),("lavender","rosemary"),
        ("allium","rose"),("allium","carrot"),
        ("salvia","tomato"),("salvia","bean"),
        ("echinacea","tomato"),("echinacea","bean"),
        # Shade companions
        ("fern","hosta"),("hosta","bleeding_heart"),("fern","cyclamen"),
        ("hosta","hellebore"),("fern","brunnera"),("hosta","tiarella"),
        # Nitrogen fixers + heavy feeders
        ("lupine","corn"),("lupine","cucumber"),("lupine","squash"),
        # Pest-repelling combos
        ("lavender","cabbage"),("lavender","carrot"),("lavender","bean"),
        ("catnip","carrot"),("catnip","aphid_trap",""),
        ("rue","raspberry"),
        # Root companions
        ("radish","cucumber"),("radish","carrot"),("radish","lettuce"),
        ("beet","onion"),("beet","kohlrabi"),("beet","garlic"),
        # Asparagus companions
        ("asparagus","tomato"),("asparagus","parsley"),("asparagus","basil"),
        ("asparagus","marigold"),
        # Special beneficial pairs
        ("lemon_balm","tomato"),("lemon_balm","squash"),("lemon_balm","pepper"),
        ("hyssop","cabbage"),("hyssop","grape"),
        ("eggplant","bean"),("eggplant","marigold"),("eggplant","thyme"),
        ("okra","pepper"),("okra","eggplant"),("okra","basil"),
        ("sweet_potato","thyme"),("sweet_potato","oregano"),
        ("celery","tomato"),("celery","bean"),("celery","leek"),
        ("artichoke","tarragon"),
        ("fennel_herb","dill"),
        ("corn","amaranth"),
        ("winter_savory","bean"),("summer_savory","bean"),
        ("marjoram","vegetable"),
        ("comfrey","tomato"),("comfrey","fruit"),
    ],
    "bad": [
        # Classic antagonists
        ("tomato","fennel_herb"),("tomato","brassica"),("tomato","corn"),
        ("tomato","potato"),("tomato","blueberry"),
        ("tomato","rosemary"),
        # Fennel is allelopathic - incompatible with most things
        ("fennel_herb","tomato"),("fennel_herb","pepper"),("fennel_herb","basil"),
        ("fennel_herb","bean"),("fennel_herb","carrot"),("fennel_herb","potato"),
        ("fennel_herb","cucumber"),("fennel_herb","squash"),
        # Mint spreads and inhibits
        ("mint","basil"),("mint","parsley"),("mint","oregano"),
        # Brassica incompatibilities
        ("broccoli","strawberry"),("cabbage","strawberry"),
        ("cabbage","tomato"),("cabbage","pepper"),
        ("kale","tomato"),("cauliflower","strawberry"),
        # Allium antagonists
        ("garlic","bean"),("garlic","pea"),("garlic","strawberry"),
        ("onion","bean"),("onion","pea"),("onion","asparagus"),
        ("leek","bean"),("leek","pea"),
        # Potato incompatibilities
        ("potato","tomato"),("potato","cucumber"),("potato","pumpkin"),
        ("potato","sunflower"),("potato","apple"),
        # Squash incompatibilities
        ("squash","potato"),("squash","fennel_herb"),("squash","pumpkin"),
        ("zucchini","potato"),("zucchini","fennel_herb"),
        # Cucumber incompatibilities
        ("cucumber","potato"),("cucumber","fennel_herb"),("cucumber","sage"),
        # Blueberry incompatibilities
        ("blueberry","tomato"),("blueberry","pepper"),("blueberry","garlic"),
        # Carrot/mint
        ("carrot","mint"),("carrot","dill"),
        # Sunflower inhibits some plants
        ("sunflower","potato"),("sunflower","bean"),
        # Walnut is strongly allelopathic (if someone has a walnut tree nearby)
        ("walnut","tomato"),("walnut","potato"),("walnut","apple"),
        # Dill matures/bolts and can cross with carrots
        ("dill","carrot"),("dill","lavender"),
        # Runner bean vs onion
        ("runner_bean","onion"),("bean","garlic"),
        # Asparagus incompatibilities
        ("asparagus","garlic"),("asparagus","onion"),
        # Eggplant
        ("eggplant","fennel_herb"),
        # Rue is toxic to some
        ("rue","basil"),("rue","cabbage"),
    ],
}


# ==========================================================================================
# GARDEN_THEMES — keyword-driven garden style profiles
# ==========================================================================================

GARDEN_THEMES = {
    "shady_woodland": {
        "label": "Shady Woodland Garden",
        "preferred_sun": ["shade", "deep_shade", "partial_shade"],
        "keywords": ["shade", "shady", "woodland", "damp", "moist", "forest", "low light",
                     "north-facing", "under tree", "fern", "hosta"],
    },
    "sunny_vegetable": {
        "label": "Sunny Vegetable Patch",
        "preferred_sun": ["full_sun"],
        "keywords": ["vegetable", "veggie", "yield", "sunny", "sun", "harvest",
                     "productive", "crop", "food", "edible", "grow food"],
    },
    "pollinator": {
        "label": "Pollinator & Flower Garden",
        "preferred_sun": ["full_sun", "partial_shade"],
        "keywords": ["pollinator", "bee", "butterfly", "flower", "bloom", "colourful",
                     "wildlife", "native", "cottage", "meadow", "cutting"],
    },
    "herb_garden": {
        "label": "Herb & Kitchen Garden",
        "preferred_sun": ["full_sun", "partial_shade"],
        "keywords": ["herb", "kitchen", "cook", "culinary", "aromatic", "medicinal",
                     "mint", "basil", "thyme", "rosemary", "parsley"],
    },
    "low_water": {
        "label": "Drought-Tolerant Garden",
        "preferred_sun": ["full_sun"],
        "keywords": ["drought", "dry", "low water", "xeriscape", "arid", "mediterranean",
                     "gravel", "stone", "hot", "dry summer"],
    },
    "fruit_garden": {
        "label": "Fruit & Berry Garden",
        "preferred_sun": ["full_sun", "partial_shade"],
        "keywords": ["fruit", "berry", "orchard", "apple", "strawberry", "blueberry",
                     "raspberry", "jam", "preserve"],
    },
    "cottage_garden": {
        "label": "Romantic Cottage Garden",
        "preferred_sun": ["full_sun", "partial_shade"],
        "keywords": ["cottage", "romantic", "wild", "informal", "old fashioned",
                     "rose", "hollyhock", "foxglove", "sweet pea", "informal"],
    },
    "container_garden": {
        "label": "Patio & Container Garden",
        "preferred_sun": ["full_sun", "partial_shade"],
        "keywords": ["container", "pot", "balcony", "patio", "small space",
                     "windowsill", "terrace", "deck"],
    },
}


# ==========================================================================================
# ONBOARDING FORM CHOICES
# ==========================================================================================

GARDEN_TYPES = ["Balcony", "Backyard", "Raised Bed", "Indoor Windowsill",
                 "Community Plot", "Front Garden", "Rooftop", "Allotment"]
SUNLIGHT_OPTIONS = ["Less than 3 hours (Deep Shade)", "3-4 hours (Partial Shade)",
                    "5-6 hours (Light)", "7+ hours (Full Sun)"]

DEFAULT_GRID_SIZE = (6, 4)

# Maps an onboarding sunlight answer onto the sun-tier vocabulary used by
# PLANT_DATABASE / GARDEN_THEMES (full_sun, partial_shade, shade, deep_shade),
# so the Custom Builder (pages/3_Garden_Design.py) can score a user's manual
# plant picks against their real site condition via tools/calculate_sunlight_needs.
SUNLIGHT_TO_TIER = {
    "Less than 3 hours (Deep Shade)": ["deep_shade", "shade"],
    "3-4 hours (Partial Shade)":      ["shade", "partial_shade"],
    "5-6 hours (Light)":              ["partial_shade", "full_sun"],
    "7+ hours (Full Sun)":            ["full_sun"],
}

# Plant names grouped by category, used to power the Custom Builder's
# category filter without re-scanning PLANT_DATABASE on every rerun.
PLANTS_BY_CATEGORY: dict[str, list[str]] = {}
for _name, _info in PLANT_DATABASE.items():
    PLANTS_BY_CATEGORY.setdefault(_info.get("category", "other"), []).append(_name)
for _cat in PLANTS_BY_CATEGORY:
    PLANTS_BY_CATEGORY[_cat].sort()