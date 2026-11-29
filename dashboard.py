import streamlit as st
import pandas as pd
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Sales & Operations Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("Sales & Operations Dashboard")
st.caption("A basic interactive Python dashboard built with Streamlit.")


@st.cache_data
def load_sample_data() -> pd.DataFrame:
    dates = pd.date_range(start="2026-01-01", periods=90, freq="D")
    rng = np.random.default_rng(42)
    regions = ["Dhaka", "Chattogram", "Sylhet", "Rajshahi"]
    categories = ["Electronics", "Apparel", "Home & Living"]

    rows = []
    for date in dates:
        for region in regions:
            category = rng.choice(categories)
            revenue = int(rng.integers(800, 4500))
            orders = int(rng.integers(5, 40))
            rows.append(
                {
                    "Date": date,
                    "Region": region,
                    "Category": category,
                    "Revenue": revenue,
                    "Orders": orders,
                }
            )
    return pd.DataFrame(rows)


df = load_sample_data()

# Sidebar filters
st.sidebar.header("Filters")
selected_regions = st.sidebar.multiselect(
    "Select Region(s)",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique()),
)
selected_categories = st.sidebar.multiselect(
    "Select Category(ies)",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique()),
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# Apply filters
filtered_df = df[
    df["Region"].isin(selected_regions) & df["Category"].isin(selected_categories)
]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date)
        & (filtered_df["Date"].dt.date <= end_date)
    ]

# KPI Row
total_revenue = filtered_df["Revenue"].sum()
total_orders = filtered_df["Orders"].sum()
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"${total_revenue:,.0f}")
col2.metric("Total Orders", f"{total_orders:,}")
col3.metric("Avg. Order Value", f"${avg_order_value:,.2f}")

st.divider()

# Charts Row
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Daily Revenue Trend")
    daily_rev = filtered_df.groupby("Date")["Revenue"].sum()
    st.line_chart(daily_rev)

with chart_col2:
    st.subheader("Revenue by Region")
    region_rev = filtered_df.groupby("Region")["Revenue"].sum()
    st.bar_chart(region_rev)

# Data Table
st.subheader("Filtered Data")
st.dataframe(
    filtered_df.sort_values("Date", ascending=False),
    use_container_width=True,
    hide_index=True,
)
