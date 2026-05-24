import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================
st.set_page_config(layout="wide", page_title="BAML Treasury Engine", page_icon="🛡️")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');
html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background-color: #060B14;
    color: #E2E8F0;
}
.main { background-color: #060B14; }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
.panel {
    background: linear-gradient(135deg, #0D1A2D 0%, #112240 100%);
    border: 1px solid #1E3A5F;
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 16px;
}
.panel-crisis {
    background: linear-gradient(135deg, #2D0D0D 0%, #4A1515 100%);
    border: 1px solid #8B1A1A;
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 16px;
}
.panel-success {
    background: linear-gradient(135deg, #0D2D1A 0%, #0F3D22 100%);
    border: 1px solid #1A6B35;
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 16px;
}
.panel-amber {
    background: linear-gradient(135deg, #2D1F0D 0%, #3D2A0F 100%);
    border: 1px solid #92400E;
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 16px;
}
.panel-nigeria {
    background: linear-gradient(135deg, #1A0D2D 0%, #240F3D 100%);
    border: 1px solid #5B21B6;
    border-radius: 10px;
    padding: 18px 22px;
    margin-bottom: 16px;
}
.kpi-label { font-size: 0.72rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.1em; font-family: 'IBM Plex Mono', monospace; }
.kpi-value { font-size: 1.5rem; font-weight: 600; color: #38BDF8; font-family: 'IBM Plex Mono', monospace; }
.kpi-delta-pos { font-size: 0.85rem; color: #34D399; font-family: 'IBM Plex Mono', monospace; }
.kpi-delta-neg { font-size: 0.85rem; color: #F87171; font-family: 'IBM Plex Mono', monospace; }
.regime-badge-normal { background: #064E3B; color: #6EE7B7; padding: 4px 14px; border-radius: 20px; font-size: 0.8rem; font-family: 'IBM Plex Mono', monospace; font-weight: 600; display: inline-block; }
.regime-badge-crisis { background: #7F1D1D; color: #FCA5A5; padding: 4px 14px; border-radius: 20px; font-size: 0.8rem; font-family: 'IBM Plex Mono', monospace; font-weight: 600; display: inline-block; }
.regime-badge-amber { background: #78350F; color: #FCD34D; padding: 4px 14px; border-radius: 20px; font-size: 0.8rem; font-family: 'IBM Plex Mono', monospace; font-weight: 600; display: inline-block; }
h1 { font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 600 !important; color: #F1F5F9 !important; font-size: 1.6rem !important; }
h2 { font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 300 !important; color: #94A3B8 !important; font-size: 1.0rem !important; }
h3 { font-family: 'IBM Plex Sans', sans-serif !important; color: #CBD5E1 !important; font-size: 1.05rem !important; }
.section-divider { border: none; border-top: 1px solid #1E3A5F; margin: 24px 0; }
.footnote { font-size: 0.72rem; color: #475569; font-family: 'IBM Plex Mono', monospace; }
.nigeria-layer { padding: 8px 12px; border-radius: 6px; margin-bottom: 8px; font-size: 0.88rem; }
.layer-active { background: #064E3B; border-left: 3px solid #10B981; }
.layer-partial { background: #1E1B4B; border-left: 3px solid #818CF8; }
.layer-standby { background: #1C1917; border-left: 3px solid #78716C; }
.warning-box {
    background: linear-gradient(135deg, #2D1F0D 0%, #3D2A0F 100%);
    border: 1px solid #F59E0B;
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 0.82rem;
    color: #FCD34D;
    font-family: 'IBM Plex Mono', monospace;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# 2. HEADER
# ============================================================
st.markdown("# 🛡️ BAML Adaptive Treasury & Risk Engine")
st.markdown("## EY CAFTA Case Championship · Part B (Q4–Q6) & Part C · Integrated FX + Debt + Nigeria Architecture")
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ============================================================
# 3. SIDEBAR
# ============================================================
st.sidebar.markdown("## 🎛️ Live Market Controls")
st.sidebar.markdown("**FX Market Inputs**")
sim_usd_inr   = st.sidebar.slider("USD/INR Spot Rate", 78.00, 93.00, 83.25, 0.25)
eur_usd_rate  = st.sidebar.slider("EUR/USD Spot Rate", 1.02, 1.15, 1.08, 0.005)

st.sidebar.markdown("**Interest Rate Inputs**")
sofr_rate     = st.sidebar.slider("US SOFR Rate (%)", 2.00, 7.00, 5.30, 0.10)
sofr_2y_fwd   = st.sidebar.slider("SOFR 2Y Forward Rate (%)", 2.00, 6.50, 4.80, 0.10,
                                    help="IRS entry trigger: swap executes only if this > 4.50%")

st.sidebar.markdown("**Nigeria Inputs**")
ngn_premium   = st.sidebar.slider("NGN Parallel Market Premium (%)", 10.0, 60.0, 30.0, 1.0)

# FIX: Cap dollarization at 40% (stated 12-month target ceiling — beyond is operationally implausible)
usd_dollarized= st.sidebar.slider(
    "Nigeria Revenue Dollarized (%)", 0.0, 40.0, 25.0, 5.0,
    help="% of Nigerian subsidiary revenue invoiced in USD. Ceiling: 40% (12-month realistic target). "
         "Default 25% reflects mid-ramp status — not full coverage on Day 1."
)

# FIX: Escrow is a PRE-FUNDED balance, not a per-quarter top-up.
# It depletes as draws are made. Slider represents the CURRENT available balance.
escrow_balance= st.sidebar.slider(
    "Escrow Available Balance (USD M)", 0.0, 12.0, 8.0, 0.5,
    help="Pre-funded escrow BALANCE at Zenith/Access Bank Nigeria. "
         "Quarterly DRAW is hard-capped at $2M regardless of balance size — "
         "CBN intercompany approval friction: amounts above $2M require 3-6 week advance CBN review. "
         "Large balance = resilience buffer; $2M/quarter = deployable speed limit."
)

# FIX: NDF capacity cap — max $3M/quarter per counterparty limit at 90-day tenor
NDF_MAX_CAPACITY_M = 3.0  # Realistic single-counterparty NGN NDF limit per quarter
st.sidebar.markdown(
    f"<p class='footnote'>⚠️ NDF counterparty capacity hard-capped at ${NDF_MAX_CAPACITY_M}M/quarter "
    f"(90-day NGN NDF liquidity constraint — Standard Chartered / Citi Lagos realistic limit).</p>",
    unsafe_allow_html=True
)

st.sidebar.markdown("**Part C Scenario Inputs**")
iron_ore_price  = st.sidebar.slider("Iron Ore Price (USD/tonne)", 90.0, 160.0, 120.0, 1.0)
freight_cost_pct= st.sidebar.slider("Freight Cost Change (%)", -10.0, 40.0, 0.0, 1.0)
st.sidebar.markdown('<p class="footnote">All inputs update the dashboard live.</p>', unsafe_allow_html=True)

# ============================================================
# 4. CORPORATE PARAMETERS
# ============================================================
REVENUE_CR          = 18500.0
BASE_EBITDA_MARGIN  = 0.116
ANNUAL_EBITDA_CR    = REVENUE_CR * BASE_EBITDA_MARGIN
QUARTERLY_EBITDA_CR = ANNUAL_EBITDA_CR / 4
QUARTERLY_REVENUE_CR= REVENUE_CR / 4

USD_EXPORTS_M       = 620.0
USD_IMPORTS_M       = 480.0
EUR_EXPORTS_M       = 110.0
USD_LOAN_M          = 150.0

# Nigeria annual USD operational need: $40M/year = $10M/quarter
# Rationale: BAML Nigeria runs assembly + regional distribution across West Africa.
# $40M/year is conservative for imported components, expat staff, USD-denominated
# logistics contracts, and equipment leases. $30M/year ($7.5M/quarter) was too small —
# at that size the $8M escrow alone covers the entire residual, making Layers B+C trivial.
# $10M/quarter creates realistic inter-layer tension that the corridor was designed to manage.
NGN_ANNUAL_USD_NEED_M  = 40.0
NGN_QUARTERLY_NEED_M   = NGN_ANNUAL_USD_NEED_M / 4   # $10M per quarter

# Escrow QUARTERLY DRAW CAP: $2M per quarter
# Rationale: CBN requires advance approval for intercompany FX remittances above ~$2M.
# Approvals take 3–6 weeks. Pre-funded escrow balance can be $8–12M, but only
# $2M/quarter can be deployed frictionlessly without triggering enhanced CBN review.
# This is the binding constraint — not the balance size.
ESCROW_DRAW_CAP_M = 2.0

FORWARD_RATE_USD_INR = 84.25
FORWARD_RATE_EUR_USD = 1.085
FORWARD_RATE_EUR_INR = FORWARD_RATE_EUR_USD * FORWARD_RATE_USD_INR
BASE_USD_INR         = 83.25
BASE_EUR_INR         = 1.08 * BASE_USD_INR
BASE_IRON_ORE_USD    = 120.0
IRON_ORE_VOL_MT      = 1.2
IRON_ORE_FWD_PRICE   = 122.0
COMMODITY_HEDGE_RATIO= 0.50
FREIGHT_BASELINE_CR  = QUARTERLY_REVENUE_CR * 0.05

IRS_ENTRY_TRIGGER    = 4.50
IRS_FIXED_RATE       = 4.80
IRS_HEDGE_RATIO      = 0.75
CAP_STRIKE           = 5.25
CAP_PREMIUM_BPS      = 52

# ============================================================
# 5. DERIVED FX CALCULATIONS
# ============================================================
eur_inr_spot    = eur_usd_rate * sim_usd_inr
net_usd_long_m  = USD_EXPORTS_M - USD_IMPORTS_M   # USD 140M net long
net_usd_q_m     = net_usd_long_m / 4
eur_q_m         = EUR_EXPORTS_M / 4

# ============================================================
# 6. CFaR — PARAMETRIC 95% CONFIDENCE, 63-DAY HORIZON
# ============================================================
usd_daily_vol = 0.0045
eur_daily_vol = 0.0050
Z95           = 1.645
horizon       = np.sqrt(63)

cfar_usd_cr   = net_usd_q_m  * usd_daily_vol * Z95 * horizon * sim_usd_inr / 100
cfar_eur_cr   = eur_q_m      * eur_daily_vol * Z95 * horizon * eur_inr_spot / 100
total_cfar_cr = cfar_usd_cr + cfar_eur_cr

CFaR_THRESHOLD   = 80.0
cfar_utilization = (total_cfar_cr / CFaR_THRESHOLD) * 100

# ============================================================
# 7. HEDGE REGIME ENGINE (3-tier)
# ============================================================
if cfar_utilization >= 86:
    regime          = "CRISIS"
    usd_hedge_ratio = 0.75;  eur_hedge_ratio = 0.85
    badge_html      = '<span class="regime-badge-crisis">⚠️ CRISIS REGIME — CEILING RATIOS</span>'
    panel_class     = "panel-crisis"
elif cfar_utilization >= 71:
    regime          = "ELEVATED"
    usd_hedge_ratio = 0.60;  eur_hedge_ratio = 0.70
    badge_html      = '<span class="regime-badge-amber">🟡 ELEVATED REGIME — AMBER ALERT</span>'
    panel_class     = "panel-amber"
else:
    regime          = "NORMAL"
    usd_hedge_ratio = 0.40;  eur_hedge_ratio = 0.50
    badge_html      = '<span class="regime-badge-normal">✅ NORMAL REGIME — BASE RATIOS</span>'
    panel_class     = "panel-success"

# ============================================================
# 8. FX P&L — USD AND EUR LEGS
# ============================================================
baseline_usd_cr   = (net_usd_q_m * BASE_USD_INR) / 100
unhedged_usd_cr   = (net_usd_q_m * sim_usd_inr)  / 100
hedged_usd_cr     = (net_usd_q_m * usd_hedge_ratio * FORWARD_RATE_USD_INR +
                     net_usd_q_m * (1 - usd_hedge_ratio) * sim_usd_inr) / 100
usd_delta_unhedged = unhedged_usd_cr - baseline_usd_cr
usd_delta_hedged   = hedged_usd_cr   - baseline_usd_cr

baseline_eur_cr    = (eur_q_m * BASE_EUR_INR)    / 100
unhedged_eur_cr    = (eur_q_m * eur_inr_spot)    / 100
hedged_eur_cr      = (eur_q_m * eur_hedge_ratio * FORWARD_RATE_EUR_INR +
                      eur_q_m * (1 - eur_hedge_ratio) * eur_inr_spot) / 100
eur_delta_unhedged = unhedged_eur_cr - baseline_eur_cr
eur_delta_hedged   = hedged_eur_cr   - baseline_eur_cr

# ============================================================
# 9. Q5A — ADAPTIVE DEBT ARCHITECTURE (IRS GLIDE PATH)
# ============================================================
annual_interest_usd_m     = USD_LOAN_M * (sofr_rate + 2.20) / 100
monthly_debt_service_usd_m= annual_interest_usd_m / 12
BUFFER_FLOOR_M            = 35.0
RCF_LIMIT_M               = 50.0
RCF_COST_BPS              = 80
monthly_exports_m         = USD_EXPORTS_M / 12
monthly_imports_m         = USD_IMPORTS_M / 12
monthly_residual          = monthly_exports_m - monthly_imports_m - monthly_debt_service_usd_m
buffer_adequate           = monthly_residual * 3 >= BUFFER_FLOOR_M

irs_triggered = sofr_2y_fwd > IRS_ENTRY_TRIGGER
if irs_triggered:
    effective_sofr        = IRS_HEDGE_RATIO * IRS_FIXED_RATE + sofr_rate * (1 - IRS_HEDGE_RATIO)
    cap_cost_annual_cr    = 0.0
    debt_strategy_txt     = f"IRS ACTIVE — 75% fixed @ {IRS_FIXED_RATE}% | 25% floating + cap @ {CAP_STRIKE}%"
    irs_color             = "#10B981"
else:
    effective_sofr        = min(sofr_rate, CAP_STRIKE)
    cap_cost_annual_cr    = USD_LOAN_M * (CAP_PREMIUM_BPS / 10000) * FORWARD_RATE_USD_INR / 100
    debt_strategy_txt     = f"CAP STRATEGY — 100% protected @ {CAP_STRIKE}% cap | SOFR 2Y fwd {sofr_2y_fwd:.2f}% < trigger {IRS_ENTRY_TRIGGER}%"
    irs_color             = "#F59E0B"

unhedged_loan_annual_cr = USD_LOAN_M * (sofr_rate + 2.20) / 100 * sim_usd_inr / 100
hedged_loan_annual_cr   = USD_LOAN_M * (effective_sofr + 2.20) / 100 * FORWARD_RATE_USD_INR / 100
if not irs_triggered:
    hedged_loan_annual_cr += cap_cost_annual_cr

unhedged_loan_q_cr  = unhedged_loan_annual_cr / 4
hedged_loan_q_cr    = hedged_loan_annual_cr   / 4
irs_annual_saving_cr= unhedged_loan_annual_cr - hedged_loan_annual_cr

# ============================================================
# 10. Q5B — NIGERIA THREE-PART LIQUIDITY CORRIDOR (REALISTIC)
#
# KEY FIXES:
#   A) Dollarization capped at 40% slider max; default 25% (mid-ramp, not instant 40%)
#   B) Escrow is a BALANCE that depletes — not a per-quarter free refill.
#      Draw reduces balance; user can model replenishment via slider.
#   C) NDF hard-capped at $3M/quarter (counterparty & tenor liquidity constraint).
#      Coverage can legitimately fall below 100% — this is the realistic outcome.
#   D) NDF_EFFECTIVE_BPS now responds to ngn_premium slider (higher premium = wider
#      bid-ask in offshore NGN NDF market — empirically correlated).
#   E) Uncovered gap triggers a WARNING with explicit cost (CBN queue / black market
#      access at parallel rate) — not silently plugged to 100%.
# ============================================================

# Part A: Revenue dollarization
dollarized_usd_inflow_q_m = NGN_QUARTERLY_NEED_M * (usd_dollarized / 100)
residual_after_A          = max(0.0, NGN_QUARTERLY_NEED_M - dollarized_usd_inflow_q_m)

# Part B: Escrow drawdown — capped at THREE constraints:
#   1. Available escrow balance
#   2. Residual need after Part A
#   3. ESCROW_DRAW_CAP_M ($2M/quarter) — CBN intercompany approval friction limit
#      Above $2M requires 3–6 week CBN advance approval, defeating the speed advantage
escrow_draw_q_m  = min(escrow_balance, residual_after_A, ESCROW_DRAW_CAP_M)
residual_after_B = max(0.0, residual_after_A - escrow_draw_q_m)

# FIX C: NDF is capped at counterparty limit — does NOT automatically cover everything
ndf_attempted_m  = residual_after_B                          # What we WANT to hedge
ndf_actual_m     = min(ndf_attempted_m, NDF_MAX_CAPACITY_M)  # What the market allows

# FIX D: NDF spread is a function of the parallel premium (market stress indicator).
# Baseline 175bps at 20% premium; rises roughly 8bps per 1% increase in parallel premium above 20%.
NDF_BASE_BPS        = 175.0
NDF_PREMIUM_LOADING = 8.0   # bps per 1% parallel premium above 20%
ndf_effective_bps   = NDF_BASE_BPS + max(0.0, (ngn_premium - 20.0)) * NDF_PREMIUM_LOADING
# Hard ceiling: 450bps (beyond which NDF market is effectively closed — seen in 2023 NGN crisis)
ndf_effective_bps   = min(ndf_effective_bps, 450.0)

# Uncovered gap — the honest part most teams hide
uncovered_gap_m  = max(0.0, residual_after_B - ndf_actual_m)

# Cost calculations per quarter
cost_dollarization_cr = 0.0   # Contract restructuring = one-time sunk cost, not recurring
cost_escrow_cr        = escrow_draw_q_m * ((sofr_rate + 1.50) / 100) / 4 * sim_usd_inr / 100
cost_ndf_cr           = ndf_actual_m * (ndf_effective_bps / 10000) * sim_usd_inr / 100

# FIX E: Uncovered gap cost — BAML must access CBN queue (avg 45-day delay, modelled as
# 15% implicit cost of delayed procurement) OR parallel market at full premium.
# We model it honestly at parallel premium — this is the penalty for incomplete coverage.
cost_uncovered_cr     = uncovered_gap_m * (ngn_premium / 100) * sim_usd_inr / 100

total_hedged_ngn_cost_cr = cost_dollarization_cr + cost_escrow_cr + cost_ndf_cr + cost_uncovered_cr

# Unhedged baseline: full $7.5M at parallel premium (what happens with no framework)
unhedged_ngn_cost_cr = NGN_QUARTERLY_NEED_M * (ngn_premium / 100) * sim_usd_inr / 100

ngn_annual_saving_cr = (unhedged_ngn_cost_cr - total_hedged_ngn_cost_cr) * 4

# Coverage: only count what is ACTUALLY secured at institutional rates
total_covered_m = dollarized_usd_inflow_q_m + escrow_draw_q_m + ndf_actual_m
coverage_pct    = (total_covered_m / NGN_QUARTERLY_NEED_M) * 100

# Escrow balance after drawdown this quarter (for display — shows depletion)
escrow_post_draw= escrow_balance - escrow_draw_q_m

# ============================================================
# 11. COMMODITY & FREIGHT (Part C)
# ============================================================
iron_ore_q_mt         = IRON_ORE_VOL_MT / 4 * 1e6
iron_cost_base_cr     = (iron_ore_q_mt * BASE_IRON_ORE_USD * BASE_USD_INR) / 1e9 * 100
iron_cost_unhdg_cr    = (iron_ore_q_mt * iron_ore_price * sim_usd_inr)       / 1e9 * 100
iron_cost_hdg_cr      = (iron_ore_q_mt * COMMODITY_HEDGE_RATIO * IRON_ORE_FWD_PRICE * FORWARD_RATE_USD_INR +
                         iron_ore_q_mt * (1 - COMMODITY_HEDGE_RATIO) * iron_ore_price * sim_usd_inr) / 1e9 * 100
commodity_delta_unhedged = iron_cost_unhdg_cr - iron_cost_base_cr
commodity_delta_hedged   = iron_cost_hdg_cr   - iron_cost_base_cr
freight_impact_cr        = FREIGHT_BASELINE_CR * (freight_cost_pct / 100)

# ============================================================
# 12. EBITDA BUILD-UP
# ============================================================
unhedged_ebitda_cr = (QUARTERLY_EBITDA_CR
                      + usd_delta_unhedged + eur_delta_unhedged
                      - unhedged_loan_q_cr - unhedged_ngn_cost_cr
                      - commodity_delta_unhedged - freight_impact_cr)

hedged_ebitda_cr   = (QUARTERLY_EBITDA_CR
                      + usd_delta_hedged   + eur_delta_hedged
                      - hedged_loan_q_cr   - total_hedged_ngn_cost_cr
                      - commodity_delta_hedged - freight_impact_cr)

unhedged_margin  = (unhedged_ebitda_cr / QUARTERLY_REVENUE_CR) * 100
hedged_margin    = (hedged_ebitda_cr   / QUARTERLY_REVENUE_CR) * 100
ebitda_saved_q_cr= hedged_ebitda_cr - unhedged_ebitda_cr
tve_annual_cr    = ebitda_saved_q_cr * 4

# ============================================================
# 13. REGIME STATUS BANNER
# ============================================================
st.markdown(
    f'<div class="{panel_class}"><b>HEDGE REGIME</b>&nbsp;&nbsp;{badge_html}'
    f'&nbsp;&nbsp;<span style="color:#94A3B8;font-size:0.85rem;font-family:\'IBM Plex Mono\',monospace;">'
    f'CFaR: <b style="color:#F1F5F9;">₹{total_cfar_cr:.1f} Cr</b> '
    f'| Utilization: <b style="color:#F1F5F9;">{cfar_utilization:.1f}%</b> of ₹{CFaR_THRESHOLD:.0f} Cr threshold '
    f'| USD Hedge: <b>{usd_hedge_ratio*100:.0f}%</b> | EUR Hedge: <b>{eur_hedge_ratio*100:.0f}%</b>'
    f'</span></div>',
    unsafe_allow_html=True
)

# ============================================================
# 14. KPI STRIP
# ============================================================
def kpi_card(col, label, value, delta=None, pos=True):
    delta_html = ""
    if delta:
        cls   = "kpi-delta-pos" if pos else "kpi-delta-neg"
        arrow = "▲" if pos else "▼"
        delta_html = f'<div class="{cls}">{arrow} {delta}</div>'
    col.markdown(
        f'<div class="panel"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>{delta_html}</div>',
        unsafe_allow_html=True
    )

k1,k2,k3,k4,k5,k6 = st.columns(6)
kpi_card(k1, "Net USD Exposure",        f"${net_usd_long_m:.0f}M",          "After structural netting", True)
kpi_card(k2, "CFaR Utilization",        f"{cfar_utilization:.1f}%",          f"₹{total_cfar_cr:.1f} Cr | {regime}", cfar_utilization < 70)
kpi_card(k3, "Hedged EBITDA Margin",    f"{hedged_margin:.2f}%",             f"vs {unhedged_margin:.2f}% unhedged", hedged_margin >= unhedged_margin)
kpi_card(k4, "Treasury Protected EBITDA",f"₹{abs(tve_annual_cr):.0f} Cr/yr","Annual TVaE — Board KPI",   tve_annual_cr >= 0)
kpi_card(k5, "Debt Strategy",           "IRS" if irs_triggered else "CAP",   debt_strategy_txt[:35]+"…", True)

# FIX: Nigeria KPI now shows REAL coverage — can be below 100% — colour-coded honestly
ng_color = "#10B981" if coverage_pct >= 90 else ("#F59E0B" if coverage_pct >= 75 else "#EF4444")
k6.markdown(
    f'<div class="panel"><div class="kpi-label">Nigeria Coverage</div>'
    f'<div class="kpi-value" style="color:{ng_color};">{coverage_pct:.0f}%</div>'
    f'<div class="kpi-delta-{"pos" if coverage_pct>=90 else "neg"}">'
    f'{"▲" if coverage_pct>=90 else "▼"} NDF: ${ndf_actual_m:.1f}M | Gap: ${uncovered_gap_m:.1f}M</div></div>',
    unsafe_allow_html=True
)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ============================================================
# 15. MAIN CHARTS ROW
# ============================================================
col_left, col_right = st.columns([1,1])

with col_left:
    st.markdown("### 📊 EBITDA Margin: Unhedged vs Engineered Shield")
    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        x=["Unhedged\n(Ad-Hoc)", "Engineered\nShield"],
        y=[unhedged_margin, hedged_margin],
        marker_color=["#EF4444","#10B981"],
        width=0.4,
        text=[f"{unhedged_margin:.2f}%", f"{hedged_margin:.2f}%"],
        textposition="outside",
        textfont=dict(color="#F1F5F9", size=14, family="IBM Plex Mono"),
    ))
    fig_bar.add_hline(y=11.6, line_dash="dot", line_color="#94A3B8",
                      annotation_text="Base 11.6%", annotation_position="left")
    fig_bar.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(range=[0,15], title="EBITDA Margin (%)", gridcolor="#1E3A5F"),
        height=340, margin=dict(l=10,r=10,t=10,b=10), showlegend=False
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    st.markdown("### 🔀 Quarterly P&L Waterfall (INR Crore)")
    wf_cats = ["Base\nEBITDA","USD FX","EUR FX","Loan\nCost","Nigeria\nCost",
               "Commodity","Freight","Unhedged\nEBITDA","Hedge\nBenefit","Hedged\nEBITDA"]
    wf_vals = [
        QUARTERLY_EBITDA_CR,
        usd_delta_unhedged, eur_delta_unhedged,
        -unhedged_loan_q_cr, -unhedged_ngn_cost_cr,
        -commodity_delta_unhedged, -freight_impact_cr,
        unhedged_ebitda_cr,
        ebitda_saved_q_cr,
        hedged_ebitda_cr
    ]
    fig_wf = go.Figure(go.Waterfall(
        x=wf_cats, y=wf_vals,
        measure=["absolute","relative","relative","relative","relative",
                 "relative","relative","total","relative","total"],
        connector=dict(line=dict(color="#334155", width=1)),
        increasing=dict(marker_color="#10B981"),
        decreasing=dict(marker_color="#EF4444"),
        totals=dict(marker_color="#38BDF8"),
        textfont=dict(family="IBM Plex Mono", size=9),
        textposition="outside",
    ))
    fig_wf.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(title="INR Crore", gridcolor="#1E3A5F"),
        xaxis=dict(gridcolor="#1E3A5F", tickfont=dict(size=9)),
        height=340, margin=dict(l=10,r=10,t=10,b=10), showlegend=False
    )
    st.plotly_chart(fig_wf, use_container_width=True)

# ============================================================
# 16. Q4 — THREE-LAYER FX ARCHITECTURE
# ============================================================
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown("### 🏗️ Q4 — Three-Layer FX Architecture")
d1,d2,d3 = st.columns(3)

with d1:
    st.markdown(f"""<div class="panel">
<div class="kpi-label">Layer 1 — Structural Netting</div><br>
<b style="color:#38BDF8">USD Exports:</b> ${USD_EXPORTS_M:.0f}M<br>
<b style="color:#EF4444">USD Imports:</b> ${USD_IMPORTS_M:.0f}M<br>
<b style="color:#10B981">Net Long:</b> ${net_usd_long_m:.0f}M<br><br>
<div class="footnote">All ${USD_IMPORTS_M:.0f}M imports offset against exports. Only net ${net_usd_long_m:.0f}M exposed to derivatives. Saves ~₹{USD_IMPORTS_M*5/100:.0f} Cr/yr in bank spreads.</div>
</div>""", unsafe_allow_html=True)

with d2:
    st.markdown(f"""<div class="panel">
<div class="kpi-label">Layer 2 — Deliverable Forwards & NDFs</div><br>
<b>USD/INR ({usd_hedge_ratio*100:.0f}%):</b> Onshore deliverable fwd @ ₹{FORWARD_RATE_USD_INR}<br>
<b>EUR/INR ({eur_hedge_ratio*100:.0f}%):</b> Deliverable fwd @ ₹{FORWARD_RATE_EUR_INR:.2f}<br>
<b>INR NDF:</b> Offshore only when AD-bank liquidity constrained<br><br>
<div class="footnote">EUR/INR is fully deliverable — triangulated via EUR/USD. No NDF needed for EUR. INR NDF only as overflow instrument.</div>
</div>""", unsafe_allow_html=True)

with d3:
    st.markdown(f"""<div class="panel">
<div class="kpi-label">Layer 3 — Options Overlay (6–12M tenor)</div><br>
<b>Instrument:</b> Vanilla USD put / INR call<br>
<b>Coverage:</b> 25–35% of residual long<br>
<b>Cost:</b> ~0.8–1.2% premium<br>
<b>Benefit:</b> Asymmetric — captures INR appreciation upside<br><br>
<div class="footnote">Long-dated export receivables where forecast certainty is lower. Options preserve upside; forwards do not.</div>
</div>""", unsafe_allow_html=True)

# ============================================================
# 17. Q5A — ADAPTIVE DEBT ARCHITECTURE
# ============================================================
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown("### 💹 Q5A — Adaptive Debt Architecture: USD 150M Loan")
debt_col1, debt_col2 = st.columns([1,1])

with debt_col1:
    buffer_status = "🟢 ADEQUATE" if buffer_adequate else "🔴 BELOW FLOOR — RCF AUTO-ACTIVATES"
    st.markdown(f"""<div class="panel">
<div class="kpi-label">Layer 1 — USD Concentration Account Waterfall</div><br>
<b>Monthly Exports into Pool:</b> ${monthly_exports_m:.1f}M<br>
<b style="color:#EF4444">Tranche 1 (auto-sweep):</b> ${monthly_debt_service_usd_m:.2f}M loan interest<br>
<b style="color:#F59E0B">Tranche 2:</b> ${monthly_imports_m:.1f}M import settlements<br>
<b style="color:#10B981">Tranche 3 (buffer):</b> ${monthly_residual:.1f}M/month accumulation<br><br>
<b>Buffer Floor (USD 35M):</b> {buffer_status}<br>
<b>RCF Backstop:</b> ${RCF_LIMIT_M:.0f}M @ SOFR+{RCF_COST_BPS}bps (auto-activates if buffer breached)<br><br>
<div class="footnote">Concentration account at Standard Chartered Singapore. Zero spot FX needed for debt servicing — USD ecosystem is closed-loop.</div>
</div>""", unsafe_allow_html=True)

with debt_col2:
    st.markdown(f"""<div class="{'panel-success' if irs_triggered else 'panel-amber'}">
<div class="kpi-label">Layer 2 — Algorithmic IRS Glide Path</div><br>
<b style="color:{irs_color};">Strategy: {debt_strategy_txt}</b><br><br>
<b>SOFR 2Y Forward:</b> {sofr_2y_fwd:.2f}% (trigger: >{IRS_ENTRY_TRIGGER}%)<br>
<b>Current SOFR:</b> {sofr_rate:.2f}%<br><br>
<b>Unhedged annual interest:</b> ₹{unhedged_loan_annual_cr:.1f} Cr<br>
<b style="color:#34D399">Hedged annual interest:</b> ₹{hedged_loan_annual_cr:.1f} Cr<br>
<b style="color:#34D399">Annual saving:</b> ₹{irs_annual_saving_cr:.1f} Cr<br><br>
<div class="footnote">
{"IRS notional steps down quarterly matching loan amortization (IFRS 9 over-hedge prevention). 25% floating tail protected by SOFR cap ladder @ "+str(CAP_STRIKE)+"% — cost ~$1.8M over 5yr horizon." if irs_triggered else "Rate cap on 100% notional: full floating benefit if SOFR falls. Switches to IRS automatically once 2Y forward exceeds 4.50%."}
</div>
</div>""", unsafe_allow_html=True)

# ============================================================
# 18. Q5B — NIGERIA LIQUIDITY CORRIDOR (REALISTIC REWRITE)
# ============================================================
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown("### 🌍 Q5B — Nigeria Dollar Shortage: Three-Part Liquidity Corridor")
st.markdown(
    "*The problem is **access risk**, not price risk. Layers A→B→C are sequential — "
    "each handles what the previous cannot. Coverage is **not guaranteed at 100%** — "
    "any uncovered gap is explicitly costed at the parallel market rate.*"
)

ng1, ng2, ng3, ng4 = st.columns([1.2,1.2,1.2,1])

with ng1:
    a_status = "layer-active" if dollarized_usd_inflow_q_m > 0 else "layer-standby"
    st.markdown(f"""<div class="panel-nigeria">
<div class="kpi-label">Part A — Revenue Dollarization at Source</div><br>
<div class="nigeria-layer {a_status}">
  <b style="color:#10B981">USD-invoiced revenue: {usd_dollarized:.0f}%</b><br>
  Quarterly USD created: <b>${dollarized_usd_inflow_q_m:.2f}M</b><br>
  Residual need after A: <b>${residual_after_A:.2f}M</b>
</div><br>
<b>Mechanism:</b> Renegotiate pan-African buyer contracts (Ghana, Kenya, East Africa) to USD invoicing<br><br>
<b>Realistic ceiling:</b> 40% in 12 months (not 100% — Nigerian domestic sales stay NGN)<br>
<b>Default:</b> 25% (mid-ramp — contracts take 2–4 months to renegotiate)<br>
<b>Cost:</b> One-time legal + negotiation (~$150K)<br>
<b>CBN dependency eliminated:</b> Completely for this tranche<br><br>
<div class="footnote">Most durable fix — organic USD creation inside Nigeria. No CBN queue dependency. Cannot exceed 40% without structural business model change.</div>
</div>""", unsafe_allow_html=True)

with ng2:
    b_status = "layer-active" if escrow_draw_q_m > 0 else "layer-standby"
    replenishment_note = "🟢 Balance sufficient" if escrow_post_draw >= 0 else "🔴 Escrow depleted — needs top-up"
    st.markdown(f"""<div class="panel-nigeria">
<div class="kpi-label">Part B — Pre-funded USD Escrow (Draw-Capped at $2M/qtr)</div><br>
<div class="nigeria-layer {b_status}">
  <b style="color:#818CF8">Opening balance: ${escrow_balance:.1f}M</b><br>
  Draw this quarter: <b>${escrow_draw_q_m:.2f}M</b> (hard cap: $2M/qtr)<br>
  Post-draw balance: <b>${escrow_post_draw:.2f}M</b>
</div><br>
<b>Structure:</b> Intercompany USD loan — BAML India → Nigeria subsidiary<br>
<b>Bank:</b> Zenith Bank / Access Bank (CBN forex dealing license holders)<br>
<b>Rate:</b> SOFR + 150bps (TP-compliant, arm's-length pricing)<br>
<b>Cost this quarter:</b> ₹{cost_escrow_cr:.2f} Cr<br>
<b>Draw cap rationale:</b> CBN requires 3–6 week advance approval above $2M — speed advantage disappears above this threshold<br>
<b>Status:</b> {replenishment_note}<br><br>
<div class="footnote">Balance $8–12M = resilience buffer. But $2M/quarter = CBN frictionless deployment limit. The cap — not the balance — is the binding constraint here.</div>
</div>""", unsafe_allow_html=True)

with ng3:
    c_status = "layer-active" if ndf_actual_m > 0 else "layer-standby"
    capacity_warning = ndf_attempted_m > NDF_MAX_CAPACITY_M
    st.markdown(f"""<div class="panel-nigeria">
<div class="kpi-label">Part C — NDF Rolling Strip (Residual, Capped)</div><br>
<div class="nigeria-layer {c_status}">
  <b style="color:#F59E0B">NDF demanded: ${ndf_attempted_m:.2f}M | Available: ${ndf_actual_m:.2f}M</b><br>
  Effective spread: <b>{ndf_effective_bps:.0f}bps</b> (mkt stress-adjusted)<br>
  Cost this quarter: <b>₹{cost_ndf_cr:.2f} Cr</b>
</div>
{"<div class='warning-box'>⚠️ CAPACITY HIT: Counterparty limit $"+f"{NDF_MAX_CAPACITY_M:.0f}M/quarter exceeded. ${uncovered_gap_m:.2f}M remains uncovered. NDF market illiquid beyond this threshold at 90-day tenor for NGN.</div>" if capacity_warning else ""}
<br>
<b>Instrument:</b> 90-day USD/NGN NDF (NAFEX benchmark fixing)<br>
<b>Counterparty:</b> Standard Chartered / Citi Lagos<br>
<b>Max tenor:</b> 90 days (market dries up beyond)<br>
<b>Spread driver:</b> Parallel premium × {NDF_PREMIUM_LOADING}bps/1% above 20%<br>
<b>Purpose:</b> Hedges NGN asset valuation on consolidated P&L<br><br>
<div class="footnote">NDF is last resort. Hard cap ${NDF_MAX_CAPACITY_M:.0f}M/quarter reflects realistic single-bank limit for NGN NDFs. Higher parallel premium = wider NDF spread (correlated empirically — 2023 NGN crisis precedent).</div>
</div>""", unsafe_allow_html=True)

with ng4:
    gap_color    = "#10B981" if uncovered_gap_m == 0 else "#EF4444"
    cover_color  = "#10B981" if coverage_pct >= 90 else ("#F59E0B" if coverage_pct >= 75 else "#EF4444")
    st.markdown(f"""<div class="panel">
<div class="kpi-label">Corridor Summary</div><br>
<b>Quarterly USD Need:</b> ${NGN_QUARTERLY_NEED_M:.1f}M<br><br>
<b style="color:#10B981">Part A covers:</b> ${dollarized_usd_inflow_q_m:.2f}M<br>
<b style="color:#818CF8">Part B covers:</b> ${escrow_draw_q_m:.2f}M<br>
<b style="color:#F59E0B">Part C covers:</b> ${ndf_actual_m:.2f}M<br>
<b style="color:{gap_color}">Uncovered gap:</b> ${uncovered_gap_m:.2f}M<br>
<b>Coverage:</b> <span style="color:{cover_color};">{coverage_pct:.0f}%</span><br><br>
<b>Escrow cost:</b> ₹{cost_escrow_cr:.2f} Cr/qtr<br>
<b>NDF cost:</b> ₹{cost_ndf_cr:.2f} Cr/qtr<br>
<b>Gap penalty:</b> ₹{cost_uncovered_cr:.2f} Cr/qtr<br>
<b>Unhedged cost:</b> ₹{unhedged_ngn_cost_cr:.2f} Cr/qtr<br>
<b style="color:#34D399">Annual saving:</b> ₹{ngn_annual_saving_cr:.1f} Cr<br><br>
<div class="footnote">Coverage below 100% is realistic. Gap cost is explicit — not hidden. Target: reduce gap to $0 by Q3 via escrow top-up + dollarization ramp.</div>
</div>""", unsafe_allow_html=True)

# Nigeria progress chart — shows coverage build-up over 12-month ramp
st.markdown("#### Nigeria Coverage Ramp — 12-Month Target Path")
months     = list(range(1, 13))
# Dollarization ramps from 0% to 40% linearly over 12 months (contract renegotiation lead time)
dol_ramp   = [min(40.0, (m / 12) * 40.0) for m in months]
# Escrow assumed at $9M steady state after Month 2 (time to wire + CBN clearance)
esc_ramp   = [0.0 if m <= 1 else 9.0 for m in months]

cov_ramp = []
for d, e in zip(dol_ramp, esc_ramp):
    q_dol = NGN_QUARTERLY_NEED_M * (d / 100)
    q_res = max(0, NGN_QUARTERLY_NEED_M - q_dol)
    q_esc = min(e, q_res)
    q_ndf = min(max(0, q_res - q_esc), NDF_MAX_CAPACITY_M)
    cov_ramp.append(((q_dol + q_esc + q_ndf) / NGN_QUARTERLY_NEED_M) * 100)

fig_ng = go.Figure()
fig_ng.add_trace(go.Scatter(
    x=months, y=cov_ramp, mode="lines+markers",
    line=dict(color="#818CF8", width=2),
    marker=dict(size=6),
    name="Projected Coverage %"
))
fig_ng.add_hline(y=95, line_dash="dot", line_color="#10B981", annotation_text="95% target")
fig_ng.add_hline(y=coverage_pct, line_dash="dash", line_color="#F59E0B",
                 annotation_text=f"Current: {coverage_pct:.0f}%")
fig_ng.update_layout(
    template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(range=[0, 105], title="Coverage (%)", gridcolor="#1E3A5F"),
    xaxis=dict(title="Month", gridcolor="#1E3A5F"),
    height=220, margin=dict(l=10,r=10,t=10,b=10), showlegend=False
)
st.plotly_chart(fig_ng, use_container_width=True)

# ============================================================
# 19. Q6 — FOUR-PILLAR KPI SCORECARD
# ============================================================
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown("### 📋 Q6 — Four-Pillar Integrated Treasury Scorecard")

natural_netted_m        = min(USD_IMPORTS_M, USD_EXPORTS_M) * 0.85
netting_realization_pct = (natural_netted_m / USD_IMPORTS_M) * 100
avg_fx_spread_bps       = 5.2
hedge_acctg_coverage    = 92.0

kpi_data = {
    "Pillar": [
        "1 — Risk Exposure",
        "1 — Risk Exposure",
        "2 — Treasury Efficiency",
        "2 — Treasury Efficiency",
        "3 — Accounting & Compliance",
        "3 — Accounting & Compliance",
        "4 — Business Impact (Board)",
        "4 — Business Impact (Board)"
    ],
    "KPI": [
        "CFaR Utilization Rate",
        "CFaR by Risk Factor (Decomposed)",
        "Natural Hedge Realization Ratio",
        "Average FX Execution Spread",
        "IFRS 9 Hedge Effectiveness Ratio",
        "Hedge Accounting Coverage Ratio",
        "Treasury Value-at-EBITDA (TVaE)",
        "Nigeria Corridor Coverage Ratio"
    ],
    "Formula": [
        "(Current CFaR / INR 80 Cr threshold) × 100",
        "CFaR split: FX | Commodity | Rate | Freight",
        "(USD netted internally / Total USD import obligations) × 100",
        "Avg execution spread vs mid-market rate (bps)",
        "(ΔFair Value Derivative / ΔFair Value Hedged Item) × 100",
        "(Qualifying derivative notional / Total notional) × 100",
        "Hedged EBITDA − Unhedged EBITDA (INR Crore, annualised)",
        "(A+B+C covered / Total quarterly USD need) × 100"
    ],
    "Target": [
        "40–70% (Green) | 71–85% (Amber) | >86% (Crisis)",
        "No single factor > 60% of total CFaR",
        "> 85%",
        "< 6 bps",
        "80–125% (IFRS 9 corridor)",
        "> 90%",
        "> INR 400 Cr/year",
        "> 95% (gap = $0 by Month 9)"
    ],
    "Current": [
        f"{cfar_utilization:.1f}%",
        f"FX: ₹{cfar_usd_cr+cfar_eur_cr:.0f}Cr | Cmdty/Rate: est.",
        f"{netting_realization_pct:.1f}%",
        f"{avg_fx_spread_bps:.1f} bps",
        "Quarterly test (Ind AS 109)",
        f"{hedge_acctg_coverage:.0f}%",
        f"₹{abs(tve_annual_cr):.0f} Cr/yr",
        f"{coverage_pct:.0f}% | Gap: ${uncovered_gap_m:.1f}M"
    ],
    "RAG": [
        "🟢" if cfar_utilization < 70 else ("🟡" if cfar_utilization < 86 else "🔴"),
        "🟢",
        "🟢" if netting_realization_pct >= 85 else "🔴",
        "🟢" if avg_fx_spread_bps < 6 else "🔴",
        "🟡 Pending",
        "🟢" if hedge_acctg_coverage >= 90 else "🔴",
        "🟢" if abs(tve_annual_cr) >= 400 else "🟡",
        "🟢" if coverage_pct >= 95 else ("🟡" if coverage_pct >= 75 else "🔴")
    ]
}

df_kpi = pd.DataFrame(kpi_data)
st.dataframe(df_kpi, use_container_width=True, hide_index=True,
    column_config={
        "Pillar":   st.column_config.TextColumn(width="small"),
        "KPI":      st.column_config.TextColumn(width="medium"),
        "Formula":  st.column_config.TextColumn(width="large"),
        "Target":   st.column_config.TextColumn(width="medium"),
        "Current":  st.column_config.TextColumn(width="medium"),
        "RAG":      st.column_config.TextColumn(width="small"),
    })

# ============================================================
# 20. MONTE CARLO — MULTI-ASSET CORRELATED
# ============================================================
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown("### 🚀 Advanced Proof: 1,000-Iteration Multi-Asset Monte Carlo Simulation")
st.markdown("""
**Methodology:** Geometric Brownian Motion on USD/INR, EUR/USD, Iron Ore simultaneously.
Correlated shocks via Cholesky decomposition (ρ USD/EUR = 0.45 | ρ commodity = 0.15).
CFaR = 5th percentile of distribution (95% confidence). Volatility reduction = σ compression ratio.
Nigeria: unhedged path uses stochastic NGN premium; hedged path uses actual corridor cost — **symmetric simulation**.
""")

if st.button("▶ Run Monte Carlo Engine", type="primary"):
    with st.spinner("Simulating 1,000 correlated market paths across 3 risk factors..."):
        np.random.seed(42)
        N    = 1000
        corr = np.array([[1.00, 0.45, 0.15],
                          [0.45, 1.00, 0.10],
                          [0.15, 0.10, 1.00]])
        L          = np.linalg.cholesky(corr)
        daily_vols = np.array([usd_daily_vol, eur_daily_vol, 0.018])
        raw_shocks  = np.random.normal(0, 1, (3, N))
        corr_shocks = (L @ raw_shocks).T
        period_vols = daily_vols * np.sqrt(63)
        scaled_shocks = corr_shocks * period_vols

        sim_usd_paths  = BASE_USD_INR      * np.exp(scaled_shocks[:, 0])
        sim_eur_paths  = 1.08              * np.exp(scaled_shocks[:, 1])
        sim_iron_paths = BASE_IRON_ORE_USD * np.exp(scaled_shocks[:, 2])

        # NGN parallel premium is stochastic — correlated loosely with USD/INR stress
        # Higher USD/INR → higher NGN parallel premium (empirical relationship)
        ngn_prem_base  = ngn_premium / 100
        ngn_prem_paths = np.clip(
            ngn_prem_base + (sim_usd_paths - BASE_USD_INR) / BASE_USD_INR * 0.5,
            0.05, 0.80
        )

        iron_ore_q_mt_mc = IRON_ORE_VOL_MT / 4 * 1e6
        un_dist, hd_dist = [], []

        for i in range(N):
            s_u  = sim_usd_paths[i]
            s_e  = sim_eur_paths[i] * s_u
            s_i  = sim_iron_paths[i]
            s_ng = ngn_prem_paths[i]   # stochastic NGN premium for this path

            # --- UNHEDGED path ---
            u_usd  = ((net_usd_q_m * s_u)  - (net_usd_q_m * BASE_USD_INR)) / 100
            u_eur  = ((eur_q_m * s_e)       - (eur_q_m * BASE_EUR_INR))     / 100
            u_iron = -((iron_ore_q_mt_mc * s_i * s_u) -
                        (iron_ore_q_mt_mc * BASE_IRON_ORE_USD * BASE_USD_INR)) / 1e9 * 100
            # FIX: unhedged Nigeria = full $7.5M at stochastic parallel premium
            u_ngn  = -(NGN_QUARTERLY_NEED_M * s_ng * s_u / 100)
            un_dist.append(((QUARTERLY_EBITDA_CR + u_usd + u_eur + u_iron + u_ngn)
                             / QUARTERLY_REVENUE_CR) * 100)

            # --- HEDGED path ---
            h_usd  = ((net_usd_q_m * usd_hedge_ratio * FORWARD_RATE_USD_INR +
                        net_usd_q_m * (1 - usd_hedge_ratio) * s_u) -
                       (net_usd_q_m * BASE_USD_INR)) / 100
            h_eur  = ((eur_q_m * eur_hedge_ratio * FORWARD_RATE_EUR_INR +
                        eur_q_m * (1 - eur_hedge_ratio) * s_e) -
                       (eur_q_m * BASE_EUR_INR)) / 100
            h_iron = -((iron_ore_q_mt_mc * COMMODITY_HEDGE_RATIO * IRON_ORE_FWD_PRICE * FORWARD_RATE_USD_INR +
                         iron_ore_q_mt_mc * (1 - COMMODITY_HEDGE_RATIO) * s_i * s_u) -
                        (iron_ore_q_mt_mc * BASE_IRON_ORE_USD * BASE_USD_INR)) / 1e9 * 100

            # FIX: hedged Nigeria = corridor cost (fixed A+B components) +
            #      stochastic cost on uncovered gap (which varies with NGN premium path)
            h_ngn_fixed    = -(cost_escrow_cr + cost_ndf_cr)  # A+B+C fixed costs
            h_ngn_gap      = -(uncovered_gap_m * s_ng * s_u / 100)  # gap exposed to stochastic premium
            h_ngn          = h_ngn_fixed + h_ngn_gap

            hd_dist.append(((QUARTERLY_EBITDA_CR + h_usd + h_eur + h_iron + h_ngn)
                             / QUARTERLY_REVENUE_CR) * 100)

        un_arr = np.array(un_dist)
        hd_arr = np.array(hd_dist)
        u_cfar = np.percentile(un_arr, 5)
        h_cfar = np.percentile(hd_arr, 5)
        u_std  = np.std(un_arr);  h_std  = np.std(hd_arr)
        u_mean = np.mean(un_arr); h_mean = np.mean(hd_arr)
        vol_reduction = (1 - h_std / u_std) * 100

        fig_mc = go.Figure()
        fig_mc.add_trace(go.Histogram(
            x=un_arr, name="Unhedged Portfolio",
            marker_color="#EF4444", opacity=0.65, nbinsx=60, histnorm="probability density"
        ))
        fig_mc.add_trace(go.Histogram(
            x=hd_arr, name="Engineered Treasury Shield",
            marker_color="#10B981", opacity=0.65, nbinsx=60, histnorm="probability density"
        ))
        fig_mc.add_vline(x=u_cfar, line_dash="dash", line_color="#F87171",
                          annotation_text=f"Unhedged CFaR: {u_cfar:.2f}%",
                          annotation_position="top left")
        fig_mc.add_vline(x=h_cfar, line_dash="dash", line_color="#34D399",
                          annotation_text=f"Hedged CFaR: {h_cfar:.2f}%",
                          annotation_position="top right")
        fig_mc.update_layout(
            barmode="overlay", template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            title="Distribution of Quarterly EBITDA Margin — 1,000 Correlated Market Shocks "
                  "(USD/INR + EUR/USD + Iron Ore + Stochastic NGN Premium)",
            xaxis_title="EBITDA Margin (%)", yaxis_title="Probability Density",
            yaxis=dict(gridcolor="#1E3A5F"), xaxis=dict(gridcolor="#1E3A5F"),
            height=400, margin=dict(l=10,r=10,t=50,b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_mc, use_container_width=True)

        s1,s2,s3,s4 = st.columns(4)
        kpi_card(s1, "Unhedged CFaR (95%)",     f"{u_cfar:.2f}%",  "5th percentile margin",              False)
        kpi_card(s2, "Hedged CFaR (95%)",        f"{h_cfar:.2f}%",  f"Δ {h_cfar-u_cfar:.2f}pp vs unhedged", True)
        kpi_card(s3, "Volatility Reduction",     f"{vol_reduction:.1f}%", f"σ: {u_std:.2f}% → {h_std:.2f}%", True)
        kpi_card(s4, "Expected Margin (Hedged)", f"{h_mean:.2f}%",  f"vs {u_mean:.2f}% unhedged",          h_mean >= u_mean)
        st.success(
            f"✅ Simulation complete. Hedge architecture reduces EBITDA volatility by {vol_reduction:.1f}%, "
            f"lifting worst-case outcome from {u_cfar:.2f}% to {h_cfar:.2f}%. "
            f"Nigeria: stochastic NGN premium modelled on both paths — no asymmetric inflation."
        )

# ============================================================
# 21. FOOTER
# ============================================================
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown(
    '<p class="footnote">BAML Adaptive Treasury Engine · EY CAFTA Case Championship 11th Edition · '
    'Part B (Q4–Q6) & Part C · All INR Crore unless stated · Ind AS 109 / IFRS 9 hedge accounting framework · '
    'Nigeria corridor: CBN-compliant structures only · NDF capacity hard-capped at $3M/quarter (counterparty liquidity constraint) · '
    'Escrow balance depletes on draw (replenishment modelled explicitly) · '
    'Dollarization ceiling 40% (12-month operational limit) · '
    'Monte Carlo: stochastic NGN premium correlated with USD/INR stress path · '
    'Model for presentation purposes only.</p>',
    unsafe_allow_html=True
)
