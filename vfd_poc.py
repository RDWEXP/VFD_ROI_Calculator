
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="VFD Savings (POC)", layout="wide")
st.title("VFD Energy Savings — Proof of Concept")

with st.sidebar:
    st.markdown("### Inputs")
    hp = st.number_input("Motor Horsepower (HP)", min_value=0.0, value=75.0, step=1.0)
    hours = st.number_input("Annual Run Hours", min_value=0, value=4000, step=50)
    rate = st.number_input("Electricity Cost ($/kWh)", min_value=0.0, value=0.10, step=0.01, format="%.3f")
    avg_speed_pct = st.slider("Average Operating Speed (%)", min_value=40, max_value=100, value=70, step=1)
    vfd_cost = st.number_input("VFD Installed Cost ($)", min_value=0.0, value=3000.0, step=100.0)
    eff = st.slider("Motor Efficiency (%)", min_value=70, max_value=98, value=92, step=1) / 100.0
    n_exp = st.selectbox("Control Profile (Exponent n)", options=[("Constant Pressure (n≈3.0)", 3.0), ("Constant Flow (n≈2.7)", 2.7)], index=0)[1]
    years = st.slider("Projection Horizon (years)", min_value=1, max_value=10, value=5, step=1)

st.caption("Affinity Law reminder: For pumps/fans, power roughly scales with speed^n (n≈3 for pressure control).")

# --- Core calc ---
KW_PER_HP = 0.746
speed = avg_speed_pct / 100.0

kw_no_vfd = (hp * KW_PER_HP) / max(eff, 0.01)
kw_with_vfd = kw_no_vfd * (speed ** n_exp)

annual_kwh_no_vfd = kw_no_vfd * hours
annual_kwh_with_vfd = kw_with_vfd * hours

savings_kwh = max(0.0, annual_kwh_no_vfd - annual_kwh_with_vfd)
savings_dollars = savings_kwh * rate

annual_cost_no_vfd = annual_kwh_no_vfd * rate
annual_cost_with_vfd = annual_kwh_with_vfd * rate

payback_months = (vfd_cost / savings_dollars * 12.0) if savings_dollars > 0 else float("inf")

# --- Output cards ---
c1, c2, c3 = st.columns(3)
c1.metric("Annual Cost — Without VFD", f"${annual_cost_no_vfd:,.0f}")
c2.metric("Annual Cost — With VFD", f"${annual_cost_with_vfd:,.0f}")
c3.metric("Annual Savings", f"${savings_dollars:,.0f}")

c4, c5 = st.columns(2)
c4.metric("Annual Savings (kWh)", f"{savings_kwh:,.0f}")
c5.metric("Payback (months)", "∞" if np.isinf(payback_months) else f"{payback_months:,.1f}")

st.markdown("---")

# --- Cumulative savings chart (net of initial VFD cost) ---
years_axis = np.arange(0, years + 1)  # include year 0
cum_net = savings_dollars * years_axis - vfd_cost  # year 0 shows -cost

fig, ax = plt.subplots()
ax.plot(years_axis, cum_net, marker="o")
ax.axhline(0, linewidth=1)
ax.set_xlabel("Years")
ax.set_ylabel("Cumulative Net Savings ($)\n(negative at start due to VFD cost)")
ax.grid(True, linestyle="--", linewidth=0.5)

# Mark break-even if it occurs within horizon
if savings_dollars > 0:
    break_even_year = vfd_cost / savings_dollars
    if 0 <= break_even_year <= years:
        ax.plot(break_even_year, 0, marker="x", markersize=8)
        ax.annotate(f"Break-even ≈ {break_even_year:.1f} yrs", (break_even_year, 0),
                    xytext=(5, 10), textcoords="offset points")

st.subheader("Cumulative Net Savings (includes initial VFD cost)")
st.pyplot(fig, clear_figure=True)

st.caption("Assumes constant annual savings and energy price. For time-of-use or demand charges, see the upcoming Pro version.")
