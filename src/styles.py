"""
Design system for Social Media Performance Analyser.
Single source of truth for all CSS tokens, components and helpers.
"""
import streamlit as st

# ── Design tokens ──────────────────────────────────────────────────────────────
PRIMARY      = "#6C4CF1"
PRIMARY_LITE = "#EDE9FE"
SECONDARY    = "#A78BFA"
BG           = "#F8F9FC"
CARD         = "#FFFFFF"
TEXT         = "#1F2937"
TEXT2        = "#6B7280"
SUCCESS      = "#10B981"
WARNING      = "#F59E0B"
ERROR        = "#EF4444"
INFO         = "#3B82F6"
BORDER       = "#E5E7EB"

CT_COLORS = {
    "Reel":     PRIMARY,
    "Image":    SUCCESS,
    "Carousel": WARNING,
    "Video":    ERROR,
}

CHART_COLORS = [PRIMARY, SUCCESS, WARNING, ERROR, SECONDARY, INFO, "#F97316", "#14B8A6"]

GLOBAL_CSS = """<style>
/* ── Google Font ─────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── Force light mode at root level ──────────────────────────────── */
:root {
  color-scheme: light !important;
  --primary:      #6C4CF1;
  --primary-lite: #EDE9FE;
  --secondary:    #A78BFA;
  --bg:           #F8F9FC;
  --card:         #FFFFFF;
  --text:         #1F2937;
  --text2:        #6B7280;
  --success:      #10B981;
  --warning:      #F59E0B;
  --error:        #EF4444;
  --info:         #3B82F6;
  --border:       #E5E7EB;
  --radius:       12px;
  --radius-lg:    16px;
  --shadow:       0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(108,76,241,0.07);
  --shadow-sm:    0 1px 2px rgba(0,0,0,0.05);
}

/* ── Base ────────────────────────────────────────────────────────── */
html, body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
  background: #F8F9FC !important;
  color: #1F2937 !important;
  color-scheme: light !important;
}
[class*="css"] {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
#MainMenu, footer, header { visibility: hidden; }

/* Force light mode on entire app — overrides OS dark theme */
.stApp, [data-testid="stAppViewContainer"],
[data-testid="stMain"], .main {
  background: #F8F9FC !important;
  color: #1F2937 !important;
  color-scheme: light !important;
}
.main .block-container,
[data-testid="stMain"] .block-container {
  padding: 1.5rem 2rem 2rem !important;
  max-width: 1300px !important;
  background: #F8F9FC !important;
  color: #1F2937 !important;
}
/* Force ALL text in main content area to be dark — !important needed */
[data-testid="stMain"] p,
[data-testid="stMain"] span,
[data-testid="stMain"] div,
[data-testid="stMain"] label,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4,
[data-testid="stMain"] li,
[data-testid="stMain"] code,
[data-testid="stMain"] small {
  color: #1F2937 !important;
}
/* Soften secondary text back */
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] small {
  color: #6B7280 !important;
}

/* Ensure all sidebar text visible */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] input {
  color: #1F2937 !important;
}
[data-testid="stSidebar"] input {
  background: #F9FAFB !important;
  border: 1px solid #E5E7EB !important;
  color: #1F2937 !important;
}
[data-testid="stSidebar"] input::placeholder { color: #9CA3AF !important; }

/* ── Sidebar — force light mode regardless of OS theme ──────────── */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebar"] > div > div {
  background: #FFFFFF !important;
  color: #1F2937 !important;
  color-scheme: light !important;
}
[data-testid="stSidebar"] {
  border-right: 1px solid #E5E7EB !important;
  min-width: 260px !important;
}
[data-testid="stSidebar"] .block-container { padding: 0 !important; }

/* sidebar nav container */
[data-testid="stSidebarNav"] {
  padding: 0 8px 8px !important;
  background: #FFFFFF !important;
}
[data-testid="stSidebarNavItems"] { padding: 0 !important; }

/* nav section header labels */
[data-testid="stSidebarNavSeparator"],
[data-testid="stSidebarNavSeparatorLabel"] {
  font-size: 0.68rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  color: #9CA3AF !important;
  padding: 10px 10px 2px !important;
  margin: 0 !important;
}

/* individual nav links */
[data-testid="stSidebarNavLink"] {
  border-radius: 8px !important;
  padding: 7px 10px !important;
  margin: 1px 0 !important;
  font-size: 0.85rem !important;
  font-weight: 500 !important;
  color: #374151 !important;
  background: transparent !important;
  transition: background 0.12s, color 0.12s !important;
  display: flex !important;
  align-items: center !important;
  gap: 8px !important;
}
[data-testid="stSidebarNavLink"] span {
  color: inherit !important;
}
[data-testid="stSidebarNavLink"]:hover {
  background: #EDE9FE !important;
  color: #6C4CF1 !important;
}
[data-testid="stSidebarNavLink"][aria-current="page"] {
  background: #EDE9FE !important;
  color: #6C4CF1 !important;
  font-weight: 700 !important;
  border-left: 3px solid #6C4CF1 !important;
}

/* ── Sidebar brand ───────────────────────────────────────────────── */
.sidebar-brand {
  padding: 16px 14px 14px;
  border-bottom: 1px solid #E5E7EB;
  margin-bottom: 4px;
  background: #FFFFFF;
  display: flex;
  align-items: center;
  gap: 10px;
}
.sidebar-brand-logo {
  width: 32px; height: 32px;
  background: linear-gradient(135deg, #6C4CF1, #A78BFA);
  border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  font-size: 0.9rem; color: white; font-weight: 800;
}
.sidebar-brand-text {}
.sidebar-brand-name {
  font-size: 0.9rem;
  font-weight: 800;
  color: #1F2937;
  line-height: 1.2;
}
.sidebar-brand-sub {
  font-size: 0.7rem;
  color: #6B7280;
  margin-top: 1px;
}
.sidebar-profile {
  margin: 8px 10px;
  padding: 9px 11px;
  background: #EDE9FE;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 9px;
}
.sidebar-profile-icon { font-size: 1.2rem; line-height: 1; }
.sidebar-profile-name { font-size: 0.82rem; font-weight: 700; color: #6C4CF1; }
.sidebar-profile-handle { font-size: 0.7rem; color: #6B7280; }

/* ── Buttons ─────────────────────────────────────────────────────── */
.stButton > button {
  border-radius: 8px !important;
  font-weight: 600 !important;
  font-size: 0.875rem !important;
  transition: all 0.15s !important;
}
.stButton > button[kind="primary"] {
  background: var(--primary) !important;
  border: none !important;
  color: white !important;
}
.stButton > button[kind="primary"]:hover {
  background: #5a3dd4 !important;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(108,76,241,0.3) !important;
}
.stButton > button:not([kind="primary"]) {
  border: 1.5px solid var(--border) !important;
  background: white !important;
  color: var(--text) !important;
}
.stButton > button:not([kind="primary"]):hover {
  border-color: var(--primary) !important;
  color: var(--primary) !important;
}

/* ── Inputs / selects ────────────────────────────────────────────── */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSlider"] {
  border-radius: 8px !important;
  font-size: 0.875rem !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus {
  border-color: var(--primary) !important;
  box-shadow: 0 0 0 3px rgba(108,76,241,0.12) !important;
}
[data-testid="stSlider"] [data-testid="stThumbValue"] {
  background: var(--primary) !important;
}

/* ── Metric containers ───────────────────────────────────────────── */
[data-testid="metric-container"] {
  background: #FFFFFF !important;
  border-radius: 12px !important;
  padding: 1.1rem 1.3rem !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
  border: 1px solid #E5E7EB !important;
  border-top: 3px solid #6C4CF1 !important;
  transition: transform 0.15s, box-shadow 0.15s !important;
}
[data-testid="metric-container"]:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 4px 16px rgba(108,76,241,0.1) !important;
}
[data-testid="metric-container"] label {
  font-size: 0.75rem !important;
  font-weight: 600 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.05em !important;
  color: #6B7280 !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
  font-weight: 800 !important;
  color: #1F2937 !important;
}
[data-testid="metric-container"] [data-testid="metric-delta-icon-up"]   { color: #10B981 !important; }
[data-testid="metric-container"] [data-testid="metric-delta-icon-down"] { color: #EF4444 !important; }

/* ── Tabs ────────────────────────────────────────────────────────── */
[data-testid="stTabs"] [role="tab"] {
  font-size: 0.875rem !important;
  font-weight: 600 !important;
  color: #6B7280 !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color: #6C4CF1 !important;
  border-bottom-color: #6C4CF1 !important;
}

/* ── Expander ────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
  border: 1px solid #E5E7EB !important;
  border-radius: 12px !important;
  background: #FFFFFF !important;
}
[data-testid="stExpander"] summary {
  font-weight: 600 !important;
  font-size: 0.875rem !important;
  color: #1F2937 !important;
}

/* ── Dataframe ───────────────────────────────────────────────────── */
[data-testid="stDataFrame"] {
  border-radius: var(--radius) !important;
  border: 1px solid var(--border) !important;
  overflow: hidden !important;
}

/* ── Divider ─────────────────────────────────────────────────────── */
hr { border-color: var(--border) !important; }

/* ═══════════════════════════════════════════════════════════════════
   CUSTOM COMPONENTS
   ═══════════════════════════════════════════════════════════════════ */

/* ── Page header ─────────────────────────────────────────────────── */
.ph { margin-bottom: 1.5rem; }
.ph-title {
  font-size: 1.6rem;
  font-weight: 800;
  color: #1F2937 !important;
  margin: 0 0 4px;
  letter-spacing: -0.02em;
}
.ph-sub {
  font-size: 0.875rem;
  color: #6B7280 !important;
  margin: 0;
}

/* ── KPI card ────────────────────────────────────────────────────── */
.kpi-card {
  background: #FFFFFF !important;
  border-radius: 16px;
  padding: 20px 22px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(108,76,241,0.07);
  border: 1px solid #E5E7EB !important;
  transition: transform 0.15s, box-shadow 0.15s;
  height: 100%;
}
.kpi-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(108,76,241,0.14);
}
.kpi-icon {
  width: 40px; height: 40px;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.1rem;
  margin-bottom: 14px;
}
.kpi-icon.purple { background: #EDE9FE; color: #6C4CF1; }
.kpi-icon.green  { background: #D1FAE5; color: #10B981; }
.kpi-icon.amber  { background: #FEF3C7; color: #F59E0B; }
.kpi-icon.blue   { background: #DBEAFE; color: #3B82F6; }
.kpi-icon.red    { background: #FEE2E2; color: #EF4444; }
.kpi-label {
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #6B7280 !important;
  margin-bottom: 6px;
}
.kpi-value {
  font-size: 1.75rem;
  font-weight: 800;
  color: #1F2937 !important;
  line-height: 1.1;
  letter-spacing: -0.02em;
}
.kpi-delta {
  font-size: 0.78rem;
  font-weight: 600;
  margin-top: 6px;
  display: flex;
  align-items: center;
  gap: 4px;
}
.kpi-delta.up      { color: #10B981 !important; }
.kpi-delta.down    { color: #EF4444 !important; }
.kpi-delta.neutral { color: #6B7280 !important; }

/* ── Chart card ──────────────────────────────────────────────────── */
.chart-card {
  background: #FFFFFF !important;
  border-radius: 16px;
  padding: 20px 22px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
  border: 1px solid #E5E7EB !important;
  margin-bottom: 16px;
}
.chart-card-title {
  font-size: 0.95rem;
  font-weight: 700;
  color: #1F2937 !important;
  margin-bottom: 2px;
}
.chart-card-sub {
  font-size: 0.8rem;
  color: #6B7280 !important;
  margin-bottom: 14px;
}

/* ── Info / warning / success strips ────────────────────────────── */
.strip {
  border-radius: 10px;
  padding: 12px 16px;
  font-size: 0.875rem;
  font-weight: 500;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 12px;
}
.strip.info    { background: #EFF6FF; color: #1D4ED8; border-left: 3px solid var(--info); }
.strip.success { background: #ECFDF5; color: #065F46; border-left: 3px solid var(--success); }
.strip.warning { background: #FFFBEB; color: #92400E; border-left: 3px solid var(--warning); }
.strip.error   { background: #FEF2F2; color: #991B1B; border-left: 3px solid var(--error); }
.strip.purple  { background: var(--primary-lite); color: #4C1D95; border-left: 3px solid var(--primary); }

/* ── Badge / tag ─────────────────────────────────────────────────── */
.badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 600;
}
.badge.purple  { background: var(--primary-lite); color: var(--primary); }
.badge.green   { background: #D1FAE5; color: #065F46; }
.badge.amber   { background: #FEF3C7; color: #92400E; }
.badge.red     { background: #FEE2E2; color: #991B1B; }
.badge.blue    { background: #DBEAFE; color: #1D4ED8; }
.badge.grey    { background: #F3F4F6; color: var(--text2); }

/* ── Recommendation card ─────────────────────────────────────────── */
.rec-card {
  background: #FFFFFF !important;
  border-radius: 16px;
  padding: 20px;
  border: 1px solid #E5E7EB !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
  transition: transform 0.15s, box-shadow 0.15s;
  height: 100%;
}
.rec-card:hover { transform: translateY(-2px); box-shadow: 0 4px 20px rgba(108,76,241,0.14); }
.rec-card-icon {
  font-size: 1.5rem;
  margin-bottom: 10px;
}
.rec-card-label {
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #6B7280 !important;
  margin-bottom: 4px;
}
.rec-card-value {
  font-size: 1.3rem;
  font-weight: 800;
  color: #1F2937 !important;
  margin-bottom: 4px;
  letter-spacing: -0.01em;
}
.rec-card-sub {
  font-size: 0.8rem;
  color: #6B7280 !important;
}

/* ── Now banner ──────────────────────────────────────────────────── */
.now-banner {
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  border-radius: var(--radius-lg);
  padding: 16px 20px;
  color: white;
  font-size: 0.9rem;
  font-weight: 500;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.now-dot {
  width: 8px; height: 8px;
  background: white;
  border-radius: 50%;
  animation: pulse 1.5s infinite;
  flex-shrink: 0;
}
@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50%       { opacity: 0.5; transform: scale(0.85); }
}

/* ── Prediction result card ──────────────────────────────────────── */
.pred-result {
  background: linear-gradient(135deg, var(--primary), #9333EA);
  border-radius: var(--radius-lg);
  padding: 32px;
  text-align: center;
  color: white;
}
.pred-result-label {
  font-size: 0.8rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  opacity: 0.8;
  margin-bottom: 8px;
}
.pred-result-value {
  font-size: 3.5rem;
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.03em;
}
.pred-result-unit {
  font-size: 1rem;
  font-weight: 500;
  opacity: 0.75;
  margin-top: 6px;
}
.pred-label-badge {
  display: inline-block;
  padding: 6px 20px;
  border-radius: 100px;
  font-size: 0.85rem;
  font-weight: 700;
  margin-top: 14px;
  border: 2px solid rgba(255,255,255,0.4);
  background: rgba(255,255,255,0.15);
}

/* ── Progress bar ────────────────────────────────────────────────── */
.prog-row { margin-bottom: 10px; }
.prog-label {
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
  font-weight: 600;
  color: #1F2937 !important;
  margin-bottom: 4px;
}
.prog-track {
  background: #F3F4F6;
  border-radius: 100px;
  height: 7px;
  overflow: hidden;
}
.prog-fill {
  height: 100%;
  border-radius: 100px;
  transition: width 0.4s ease;
}

/* ── Top posts row ───────────────────────────────────────────────── */
.top-post-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #E5E7EB !important;
  font-size: 0.85rem;
  color: #1F2937 !important;
}
.top-post-row:last-child { border-bottom: none !important; }
.top-post-rank {
  width: 26px; height: 26px;
  border-radius: 8px;
  background: #EDE9FE;
  color: #6C4CF1 !important;
  font-weight: 800;
  font-size: 0.75rem;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.top-post-rank.gold   { background: #FEF3C7; color: #92400E; }
.top-post-rank.silver { background: #F3F4F6; color: var(--text2); }
.top-post-rank.bronze { background: #FEF9C3; color: #A16207; }

/* ── Form card ───────────────────────────────────────────────────── */
.form-card {
  background: #FFFFFF !important;
  border-radius: 16px;
  padding: 24px;
  border: 1px solid #E5E7EB !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
  margin-bottom: 16px;
}
.form-card-title {
  font-size: 1rem;
  font-weight: 700;
  color: #1F2937 !important;
  margin-bottom: 2px;
}
.form-card-sub {
  font-size: 0.8rem;
  color: #6B7280 !important;
  margin-bottom: 16px;
}

/* ── Divider with label ──────────────────────────────────────────── */
.section-title {
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #6B7280 !important;
  margin: 20px 0 12px;
}

/* ── Empty state ─────────────────────────────────────────────────── */
.empty-state {
  text-align: center;
  padding: 48px 24px;
  color: #6B7280 !important;
}
.empty-state-icon { font-size: 2.5rem; margin-bottom: 12px; }
.empty-state-title { font-size: 1rem; font-weight: 700; color: #1F2937 !important; margin-bottom: 6px; }
.empty-state-sub   { font-size: 0.875rem; color: #6B7280 !important; }

/* ── Model metric card ───────────────────────────────────────────── */
.model-card {
  background: #FFFFFF !important;
  border-radius: 16px;
  padding: 20px;
  border: 1px solid #E5E7EB !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}
.model-card.best {
  border-top: 3px solid #6C4CF1 !important;
}
.model-card-name {
  font-size: 1rem;
  font-weight: 700;
  color: #1F2937 !important;
  margin-bottom: 4px;
}
.model-metric {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #E5E7EB !important;
  font-size: 0.85rem;
}
.model-metric:last-child { border-bottom: none !important; }
.model-metric-label { color: #6B7280 !important; font-weight: 500; }
.model-metric-value { font-weight: 700; color: #1F2937 !important; }

/* ── Combo highlight card ────────────────────────────────────────── */
.combo-card {
  background: linear-gradient(135deg, #EDE9FE, #F5F3FF) !important;
  border-radius: 16px;
  padding: 20px 24px;
  border: 1px solid #DDD6FE !important;
  margin-bottom: 16px;
}
.combo-card-title {
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #6C4CF1 !important;
  margin-bottom: 8px;
}
.combo-card-value {
  font-size: 1.2rem;
  font-weight: 800;
  color: #1F2937 !important;
  margin-bottom: 4px;
}
.combo-card-sub { font-size: 0.8rem; color: #6B7280 !important; }

/* ── Heatmap legend (Time Analytics) ────────────────────────────── */
.legend-row {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  font-size: 0.8rem;
  color: #6B7280 !important;
  margin-top: 8px;
}
.legend-swatch {
  display: inline-block;
  width: 12px; height: 12px;
  border-radius: 3px;
  margin-right: 4px;
  vertical-align: middle;
}
</style>"""


def inject() -> None:
    """Inject the design system CSS into the current Streamlit page."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "") -> None:
    sub_html = f"<p class='ph-sub'>{subtitle}</p>" if subtitle else ""
    st.markdown(f"<div class='ph'><h1 class='ph-title'>{title}</h1>{sub_html}</div>",
                unsafe_allow_html=True)


def kpi_card(value: str, label: str, icon: str, color: str = "purple",
             delta: str = "", delta_up: bool = True) -> str:
    delta_html = ""
    if delta:
        cls  = "up" if delta_up else "down"
        sign = "▲" if delta_up else "▼"
        delta_html = f"<div class='kpi-delta {cls}'>{sign} {delta}</div>"
    return (
        "<div class='kpi-card'>"
        f"<div class='kpi-icon {color}'>{icon}</div>"
        f"<div class='kpi-label'>{label}</div>"
        f"<div class='kpi-value'>{value}</div>"
        f"{delta_html}"
        "</div>"
    )


def chart_card_start(title: str, subtitle: str = "") -> None:
    sub = f"<div class='chart-card-sub'>{subtitle}</div>" if subtitle else ""
    st.markdown(
        f"<div class='chart-card'>"
        f"<div class='chart-card-title'>{title}</div>{sub}",
        unsafe_allow_html=True,
    )


def chart_card_end() -> None:
    st.markdown("</div>", unsafe_allow_html=True)


def strip(text: str, kind: str = "info") -> None:
    icons = {"info": "ℹ", "success": "✓", "warning": "⚠", "error": "✕", "purple": "✦"}
    st.markdown(
        f"<div class='strip {kind}'><span>{icons.get(kind,'ℹ')}</span><span>{text}</span></div>",
        unsafe_allow_html=True,
    )


def badge(text: str, color: str = "purple") -> str:
    return f"<span class='badge {color}'>{text}</span>"


def plotly_layout(fig, height: int = 300):
    """Apply consistent Plotly layout."""
    fig.update_layout(
        height=height,
        margin=dict(t=20, b=20, l=0, r=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", size=12, color="#6B7280"),
        xaxis=dict(showgrid=False, linecolor="#E5E7EB", tickfont=dict(size=11)),
        yaxis=dict(gridcolor="#F3F4F6", linecolor="rgba(0,0,0,0)", tickfont=dict(size=11)),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="right", x=1,
            font=dict(size=11),
        ),
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="#E5E7EB",
            font=dict(family="Inter", size=12),
        ),
    )
    return fig
