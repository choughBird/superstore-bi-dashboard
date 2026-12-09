"""Superstore Executive BI Dashboard - BIDM Assignment 3."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# 1. Page setup (must be the first Streamlit command)
st.set_page_config(page_title="Superstore BI Dashboard", page_icon="📊", layout="wide")


# 2. Load data once (cached) using a relative path
@st.cache_data
def load_data():
    path = Path(__file__).parent / "data" / "Sample - Superstore.csv"
    df = pd.read_csv(path, encoding="windows-1252")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    df["Year"] = df["Order Date"].dt.year
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Ship_Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    return df


df = load_data()

st.title("📊 Superstore Sales & Profit Dashboard")
st.caption("BIDM Assignment 3 — Kaggle Sample Superstore Dataset (2014–2017)")

# 3. Sidebar filters (Slice / Dice)
st.sidebar.header("🔎 Filters")
years = sorted(df["Year"].unique())
regions = sorted(df["Region"].unique())
categories = sorted(df["Category"].unique())
segments = sorted(df["Segment"].unique())

sel_years = st.sidebar.multiselect("Year", years, default=years)
sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
sel_cats = st.sidebar.multiselect("Category", categories, default=categories)
sel_segments = st.sidebar.multiselect("Segment", segments, default=segments)

# base = every filter EXCEPT year (needed to compare a year with the previous one)
base = df[
    df["Region"].isin(sel_regions)
    & df["Category"].isin(sel_cats)
    & df["Segment"].isin(sel_segments)
]
# filtered = every filter (charts and insights use this)
filtered = base[base["Year"].isin(sel_years)]

# 4. Empty-state guard: no Python traceback for the user
if filtered.empty:
    st.warning("⚠️ No data for these filters. Please select at least one value in each filter.")
    st.stop()


# 5. KPI cards: latest year in the selection vs the year before
def calc_kpis(d):
    sales, profit = d["Sales"].sum(), d["Profit"].sum()
    return {
        "sales": sales,
        "profit": profit,
        "margin": profit / sales * 100 if sales else 0.0,
        "orders": d["Order ID"].nunique(),
        "ship_days": d["Ship_Days"].mean(),
    }


def pct_delta(cur, prev):
    if not prev:
        return None
    return f"{(cur - prev) / abs(prev) * 100:+.1f}% vs {latest - 1}"


latest = int(filtered["Year"].max())
cur = calc_kpis(filtered[filtered["Year"] == latest])
prev_df = base[base["Year"] == latest - 1]
prev = calc_kpis(prev_df) if not prev_df.empty else None

st.subheader(f"Key Performance Indicators — {latest}")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${cur['sales']:,.0f}", pct_delta(cur["sales"], prev["sales"]) if prev else None)
k2.metric("Net Profit", f"${cur['profit']:,.0f}", pct_delta(cur["profit"], prev["profit"]) if prev else None)
k3.metric("Profit Margin", f"{cur['margin']:.1f}%",
          f"{cur['margin'] - prev['margin']:+.1f} pts vs {latest - 1}" if prev else None)
k4.metric("Orders", f"{cur['orders']:,}", pct_delta(cur["orders"], prev["orders"]) if prev else None)
k5.metric("Avg Ship Days", f"{cur['ship_days']:.1f}",
          f"{cur['ship_days'] - prev['ship_days']:+.1f} days" if prev else None,
          delta_color="inverse")  # fewer days = better

st.divider()

# 6. Chart 1 (Trend): monthly sales bars + margin % line
monthly = filtered.groupby("YearMonth", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
monthly["Margin_Pct"] = monthly["Profit"] / monthly["Sales"] * 100

fig1 = make_subplots(specs=[[{"secondary_y": True}]])
fig1.add_trace(go.Bar(x=monthly["YearMonth"], y=monthly["Sales"], name="Sales ($)",
                      marker_color="#3B82F6"), secondary_y=False)
fig1.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Margin_Pct"], name="Margin %",
                          mode="lines+markers", line=dict(color="#10B981", width=3)), secondary_y=True)
fig1.update_layout(title="Monthly Sales vs Profit Margin %", hovermode="x unified", template="plotly_dark")
fig1.update_yaxes(title_text="Sales ($)", secondary_y=False)
fig1.update_yaxes(title_text="Margin %", secondary_y=True)
st.plotly_chart(fig1)

# 7. Chart 2 (Comparison) and Chart 3 (Relationship)
sub = filtered.groupby(["Sub-Category", "Category"], as_index=False).agg(
    Sales=("Sales", "sum"), Profit=("Profit", "sum"), Avg_Discount=("Discount", "mean"))
sub["Margin_Pct"] = sub["Profit"] / sub["Sales"] * 100

c1, c2 = st.columns(2)
fig2 = px.bar(sub.sort_values("Sales"), x="Sales", y="Sub-Category", orientation="h",
              color="Margin_Pct", color_continuous_scale="RdYlGn", color_continuous_midpoint=0,
              text_auto=".2s", title="Sales by Sub-Category (color = Margin %)", template="plotly_dark")
c1.plotly_chart(fig2)

fig3 = px.scatter(sub, x="Avg_Discount", y="Margin_Pct", size="Sales", color="Category",
                  hover_name="Sub-Category",
                  trendline="ols" if len(sub) >= 3 else None, trendline_scope="overall",
                  title="Average Discount vs Profit Margin", template="plotly_dark")
c2.plotly_chart(fig3)

# 8. Automated insights (conditional logic). "\\$" keeps Streamlit from reading $ as math
st.subheader("💡 Automated Insights")
worst = sub.loc[sub["Margin_Pct"].idxmin()]
if worst["Profit"] < 0:
    st.warning(
        f"⚠️ Action needed: **{worst['Sub-Category']}** is losing money — "
        f"-\\${abs(worst['Profit']):,.0f} profit on \\${worst['Sales']:,.0f} sales "
        f"({worst['Margin_Pct']:.1f}% margin). Review its discounts."
    )
else:
    st.success("✅ All sub-categories are profitable for the selected filters.")

best = sub.loc[sub["Profit"].idxmax()]
st.info(f"🏆 Top profit driver: **{best['Sub-Category']}** with \\${best['Profit']:,.0f} profit "
        f"({best['Margin_Pct']:.1f}% margin).")

region_sales = filtered.groupby("Region")["Sales"].sum().sort_values(ascending=False)
st.info(f"🌍 Top region: **{region_sales.index[0]}** with \\${region_sales.iloc[0]:,.0f} "
        f"({region_sales.iloc[0] / region_sales.sum() * 100:.1f}% of sales).")

high, low = filtered[filtered["Discount"] >= 0.3], filtered[filtered["Discount"] < 0.3]
if not high.empty and not low.empty:
    st.info(
        f"🏷️ Order lines with discount ≥ 30% have a margin of "
        f"**{high['Profit'].sum() / high['Sales'].sum() * 100:.1f}%** "
        f"vs **{low['Profit'].sum() / low['Sales'].sum() * 100:.1f}%** for smaller discounts."
    )

# 9. Drill-down table + CSV download
with st.expander("🔍 Drill-down: view filtered rows"):
    st.dataframe(filtered.head(500))

st.download_button("⬇️ Download filtered data (CSV)",
                   data=filtered.to_csv(index=False).encode("utf-8"),
                   file_name="superstore_filtered.csv", mime="text/csv")
