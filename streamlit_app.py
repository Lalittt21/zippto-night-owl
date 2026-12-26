"""Public Streamlit dashboard for the Zippto Night Owl analysis."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Zippto Night Owl", page_icon="🌙", layout="wide")


@st.cache_data
def load_data():
    metrics = pd.read_csv(ROOT / "dashboard" / "night_owl_metrics.csv")
    experiment = json.loads((ROOT / "dashboard" / "experiment_summary.json").read_text(encoding="utf-8"))
    return metrics, experiment


def rupees(value, digits=0):
    return "—" if value is None else f"₹{value:,.{digits}f}"


def ratio(frame, numerator):
    orders = frame.orders.sum()
    return float(frame[numerator].sum() / orders) if orders else None


metrics, experiment = load_data()
st.title("Zippto Night Owl")
st.caption("India AI Open · Launch economics and free delivery experiment · IST")
operations, experiment_tab, methods = st.tabs(["Operations", "Experiment", "Methodology"])

with operations:
    st.subheader("Explore performance")
    with st.sidebar:
        st.header("Filters")
        band = st.selectbox("Hour band", ["Night", "Day", "All hours"])
        city = st.selectbox("City", ["All cities", *sorted(metrics.city.unique())])
        week = st.selectbox("Launch week", ["All weeks", *sorted(metrics.week.unique())])
        hour = st.selectbox("Hour in IST", ["All hours", *sorted(map(int, metrics.hour.unique()))],
                            format_func=lambda h: h if isinstance(h, str) else "No orders" if h == -1 else f"{h:02d}:00")
        group = st.selectbox("Experiment group", ["All groups", *sorted(metrics.experiment_group.unique())])
    filtered = metrics.copy()
    for field, value, all_value in [
        ("band", band, "All hours"), ("city", city, "All cities"), ("week", week, "All weeks"),
        ("hour", hour, "All hours"), ("experiment_group", group, "All groups"),
    ]:
        if value != all_value:
            filtered = filtered[filtered[field].eq(value)]
    a, b, c, d = st.columns(4)
    a.metric("Delivered orders", f"{int(filtered.orders.sum()):,}")
    b.metric("Net GMV", rupees(float(filtered.net_gmv.sum())))
    c.metric("Average order value", rupees(ratio(filtered, "gmv"), 2))
    d.metric("Contribution / order", rupees(ratio(filtered, "contribution"), 2))
    if hour != "All hours" or group != "All groups":
        st.caption("Hour and group filters can exclude unallocated store costs.")
    if filtered.orders.sum() == 0:
        st.info("No delivered orders for this selection.")
    else:
        left, right = st.columns(2)
        with left:
            st.subheader("Contribution by city")
            city_data = filtered.groupby("city")[["contribution", "orders"]].sum()
            city_data["Contribution / order"] = city_data.contribution / city_data.orders.replace(0, float("nan"))
            st.bar_chart(city_data[["Contribution / order"]])
        with right:
            st.subheader("Contribution by hour")
            hour_data = filtered[filtered.hour.ge(0)].groupby("hour")[["contribution", "orders"]].sum()
            hour_data["Contribution / order"] = hour_data.contribution / hour_data.orders.replace(0, float("nan"))
            st.bar_chart(hour_data[["Contribution / order"]])
        st.caption(f"On-time deliveries  {100 * ratio(filtered, 'on_time_orders'):.2f}%")
    st.download_button("Download filtered aggregates", filtered.to_csv(index=False), "night-owl-selection.csv", "text/csv")

with experiment_tab:
    st.subheader("Free delivery impact")
    st.caption("All assigned customers, including those with zero night orders. These estimates do not use the operational filters.")
    frequency = experiment["night_orders_per_assigned_user"]
    conversion = experiment["conversion_to_at_least_one_night_order"]
    aov = experiment["night_order_gmv_aov"]
    margin = experiment["night_variable_contribution_margin_per_assigned_user"]
    a, b, c, d = st.columns(4)
    a.metric("Night order lift", f"{frequency['percent_lift']:.2f}%")
    b.metric("Conversion difference", f"{100 * conversion['difference']:+.2f} pp")
    c.metric("AOV difference", rupees(aov["difference"], 2))
    d.metric("Margin / user difference", rupees(margin["difference"], 2))
    weekly = pd.DataFrame(experiment["weekly_night_order_frequency_effect"]).set_index("week_index")
    st.subheader("Weekly frequency effect")
    st.line_chart(weekly[["difference", "ci95_low", "ci95_high"]])
    week_detail = st.select_slider("Inspect week", options=list(weekly.index))
    row = weekly.loc[week_detail]
    st.write(f"Week {week_detail} difference {row.difference:.4f} orders per user, 95% CI {row.ci95_low:.4f} to {row.ci95_high:.4f}.")
    st.caption("Weekly comparisons are exploratory. A fading effect does not establish novelty as the cause.")

with methods:
    st.subheader("Definitions")
    st.write("Night is 00:00 to 03:59 IST. Launch began 28 September 2026. Net GMV subtracts linked refunds. AOV uses gross GMV per delivered order.")
    st.write("Contribution subtracts rider, packaging and enabled night store costs from the supplied goods margin and delivery fees, with refund adjustments. Store nights without orders are included as unallocated costs.")
    st.write("The experiment compares all assigned users. The operational group filter describes orders and does not estimate causal effects.")
    st.link_button("SQL and project repository", "https://github.com/Lalittt21/zippto-night-owl")
