
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Zippto | Night Owl",
    page_icon="🌙",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #10151F;
    color: #E5E7EB;
}
[data-testid="stSidebar"] {
    background-color: #171F2C;
}
[data-testid="stMetric"] {
    background-color: #1C2635;
    border: 1px solid #344054;
    padding: 16px;
    border-radius: 12px;
}
[data-testid="stMetricValue"] {
    color: #A7E5D2;
}
h1, h2, h3 {
    color: #C4B5FD !important;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    return pd.read_csv(
        ROOT / "dashboard_data.csv.gz"
    )

df = load_data()

colors = {
    "Day": "#53B6A6",
    "Night": "#A78BFA",
    "control": "#53B6A6",
    "free_delivery": "#A78BFA"
}

st.title("🌙 Zippto | Night Owl")
st.caption(
    "Midnight Delivery Intelligence • "
    "28 September – 22 November 2026"
)

st.sidebar.title("Explore the data")

cities = st.sidebar.multiselect(
    "City",
    sorted(df["city"].unique()),
    default=sorted(df["city"].unique())
)

bands = st.sidebar.multiselect(
    "Hour band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

weeks = st.sidebar.multiselect(
    "Week",
    sorted(df["week"].unique()),
    default=sorted(df["week"].unique())
)

groups = st.sidebar.multiselect(
    "Experiment group",
    sorted(df["experiment_group"].unique()),
    default=sorted(df["experiment_group"].unique())
)

hours = st.sidebar.slider(
    "IST hour range", 0, 23, (0, 23)
)

f = df[
    df["city"].isin(cities)
    & df["hour_band"].isin(bands)
    & df["week"].isin(weeks)
    & df["experiment_group"].isin(groups)
    & df["hour"].between(hours[0], hours[1])
].copy()

st.sidebar.caption(
    "All filters apply to operational charts. "
    "Experiment tests use the full study population."
)

if f.empty:
    st.warning("No orders match these filters.")
    st.stop()

def money(value):
    return f"₹{value:,.2f}"

def repeat_rate(data):
    counts = data.groupby(
        "customer_token"
    ).size()
    return 100 * counts.ge(2).mean()

def show_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#10151F",
        plot_bgcolor="#10151F",
        font_color="#E5E7EB",
        margin=dict(l=15, r=15, t=45, b=15)
    )
    st.plotly_chart(
        fig, use_container_width=True
    )

a, b, c = st.columns(3)

a.metric("Delivered orders", f"{len(f):,}")
b.metric("Gross GMV", money(f["gmv"].sum()))
c.metric("Average order value",
         money(f["gmv"].mean()))

d, e, g = st.columns(3)

d.metric("Contribution / order",
         money(f["contribution_margin"].mean()))

e.metric("Customer repeat rate",
         f"{repeat_rate(f):.2f}%")

g.metric("On-time delivery",
         f"{100 * f['on_time'].mean():.2f}%")

st.caption(
    "Repeat rate = share of customers with at least "
    "two orders within the selected filters."
)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Executive overview",
    "Profitability",
    "Customer behaviour",
    "A/B experiment",
    "Store drill-down"
])

with tab1:

    st.subheader("Operational overview")

    x, y = st.columns(2)

    hourly = (
        f.groupby(["hour", "hour_band"])
        .size().reset_index(name="orders")
    )

    with x:
        show_chart(px.bar(
            hourly,
            x="hour", y="orders",
            color="hour_band",
            color_discrete_map=colors,
            title="Hourly demand (IST)"
        ))

    city_gmv = (
        f.groupby("city")["net_gmv"]
        .sum().reset_index()
        .sort_values("net_gmv")
    )

    with y:
        show_chart(px.bar(
            city_gmv,
            x="net_gmv", y="city",
            orientation="h",
            title="Net GMV by city",
            color_discrete_sequence=["#A78BFA"]
        ))

    weekly = (
        f.groupby(["week", "hour_band"])
        .size().reset_index(name="orders")
    )

    show_chart(px.line(
        weekly,
        x="week", y="orders",
        color="hour_band",
        markers=True,
        color_discrete_map=colors,
        title="Weekly demand trend"
    ))

with tab2:

    st.subheader("Unit economics")

    x, y = st.columns(2)

    margin_city = (
        f.groupby(["city", "hour_band"])
        ["contribution_margin"]
        .mean().reset_index()
    )

    with x:
        fig = px.bar(
            margin_city,
            x="city",
            y="contribution_margin",
            color="hour_band",
            barmode="group",
            color_discrete_map=colors,
            title="Contribution per order by city"
        )
        fig.add_hline(y=0, line_dash="dash")
        show_chart(fig)

    hourly_margin = (
        f.groupby("hour")["contribution_margin"]
        .mean().reset_index()
    )

    with y:
        fig = px.bar(
            hourly_margin,
            x="hour", y="contribution_margin",
            title="Margin per order by IST hour",
            color_discrete_sequence=["#A78BFA"]
        )
        fig.add_hline(y=0, line_dash="dash")
        show_chart(fig)

    st.subheader("Financial waterfall")

    import plotly.graph_objects as go

    revenue = f["net_revenue"].sum()
    rider = f["rider_cost_per_order"].sum()
    packaging = f["packaging_cost"].sum()
    store = f["store_cost"].sum()

    fig = go.Figure(go.Waterfall(
        measure=[
            "absolute", "relative",
            "relative", "relative", "total"
        ],
        x=[
            "Net revenue", "Rider costs",
            "Packaging", "Night store costs",
            "Contribution"
        ],
        y=[
            revenue, -rider,
            -packaging, -store, 0
        ],
        increasing={
            "marker": {"color": "#53B6A6"}
        },
        decreasing={
            "marker": {"color": "#E87983"}
        },
        totals={
            "marker": {"color": "#A78BFA"}
        }
    ))

    show_chart(fig)

    st.caption(
        "Fixed night store costs are allocated across "
        "orders at each store-night. All 896 eligible "
        "store-nights had orders in the observed data."
    )

with tab3:

    st.subheader("Customer and service quality")

    rows = []

    for band, data in f.groupby("hour_band"):
        rows.append({
            "Hour band": band,
            "Orders": len(data),
            "AOV": data["gmv"].mean(),
            "Repeat rate (%)": repeat_rate(data),
            "On-time (%)":
                100 * data["on_time"].mean(),
            "Refund rate (%)":
                100 * data["refund_amount"].sum()
                / data["gmv"].sum()
        })

    behaviour = pd.DataFrame(rows)

    st.dataframe(
        behaviour.round(2),
        use_container_width=True,
        hide_index=True
    )

    x, y = st.columns(2)

    with x:
        show_chart(px.bar(
            behaviour,
            x="Hour band",
            y="On-time (%)",
            color="Hour band",
            color_discrete_map=colors,
            title="On-time delivery rate"
        ))

    with y:
        show_chart(px.bar(
            behaviour,
            x="Hour band",
            y="Refund rate (%)",
            color="Hour band",
            color_discrete_map=colors,
            title="Refund rate"
        ))

with tab4:

    st.subheader("Free delivery vs control")

    st.caption(
        "Full experiment population, including "
        "assigned customers with zero night orders. "
        "Sidebar filters do not change statistical tests."
    )

    summary = pd.read_csv(
        ROOT / "experiment_summary.csv"
    )

    tests = pd.read_csv(
        ROOT / "experiment_statistical_tests.csv"
    )

    weekly_ab = pd.read_csv(
        ROOT / "weekly_experiment.csv"
    )

    st.dataframe(
        summary.round(4),
        use_container_width=True,
        hide_index=True
    )

    show_chart(px.line(
        weekly_ab,
        x="week",
        y="lift_pct",
        markers=True,
        title="Weekly frequency lift (%)",
        color_discrete_sequence=["#A78BFA"]
    ))

    st.subheader("Statistical significance")

    st.dataframe(
        tests,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "95% confidence intervals use customer-level "
        "variance estimates. AOV and margin/order "
        "are ratio metrics."
    )

with tab5:

    st.subheader("Store-level drill-down")

    selected_city = st.selectbox(
        "Drill down into a city",
        sorted(f["city"].unique())
    )

    local = f[f["city"] == selected_city]

    store_metrics = (
        local.groupby(["store_id", "hour_band"])
        .agg(
            orders=("gmv", "size"),
            net_gmv=("net_gmv", "sum"),
            margin_per_order=(
                "contribution_margin", "mean"
            ),
            on_time=("on_time", "mean")
        )
        .reset_index()
    )

    store_metrics["on_time"] *= 100

    st.dataframe(
        store_metrics.round(2),
        use_container_width=True,
        hide_index=True
    )

    show_chart(px.bar(
        store_metrics,
        x="store_id",
        y="margin_per_order",
        color="hour_band",
        barmode="group",
        color_discrete_map=colors,
        title="Store contribution per order"
    ))

    selected_store = st.selectbox(
        "Drill down into a store",
        sorted(local["store_id"].unique())
    )

    selected = local[
        local["store_id"] == selected_store
    ]

    hourly_store = (
        selected.groupby("hour")
        .agg(
            orders=("gmv", "size"),
            margin_per_order=(
                "contribution_margin", "mean"
            )
        )
        .reset_index()
    )

    show_chart(px.line(
        hourly_store,
        x="hour",
        y="orders",
        markers=True,
        title="Selected store — hourly demand"
    ))

    st.download_button(
        "Download store summary",
        store_metrics.to_csv(index=False),
        file_name="store_summary.csv",
        mime="text/csv"
    )

st.divider()

st.caption(
    "India AI Open | Data Analyst (Gen AI) | "
    "Zippto Night Owl v1.1 | "
    "All operational timestamps are in IST."
)
