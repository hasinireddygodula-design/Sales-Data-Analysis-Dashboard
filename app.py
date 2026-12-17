import pandas as pd
import streamlit as st
import plotly.express as px
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)
df = pd.read_csv("sales_data.csv")
df["Order_Date"] = pd.to_datetime(df["Order_Date"])
df["Revenue"] = df["Quantity"] * df["Unit_Price"]
df["Profit"] = df["Quantity"] * (
    df["Unit_Price"] - df["Unit_Cost"]
)
st.title("📊 Sales Analytics Dashboard")
st.caption("Analyze business performance, revenue, profit and sales trends.")
st.divider()
st.sidebar.title("Sales Filters")
categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=df["Category"].unique()
)
regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=df["Region"].unique()
)
start_date = st.sidebar.date_input(
    "Start Date",
    df["Order_Date"].min().date()
)
end_date = st.sidebar.date_input(
    "End Date",
    df["Order_Date"].max().date()
)
if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()
filtered_df = df[
    (df["Category"].isin(categories)) &
    (df["Region"].isin(regions)) &
    (df["Order_Date"].dt.date >= start_date) &
    (df["Order_Date"].dt.date <= end_date)
]
if filtered_df.empty:
    st.warning("No sales records found for the selected filters.")
    st.stop()
total_revenue = filtered_df["Revenue"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order_ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()
profit_margin = (
    total_profit / total_revenue * 100
    if total_revenue > 0 else 0
)
st.subheader("Business Performance")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
col2.metric("Total Profit", f"₹{total_profit:,.0f}")
col3.metric("Total Orders", total_orders)
col4.metric("Units Sold", total_quantity)
col5, col6 = st.columns(2)
col5.metric("Profit Margin", f"{profit_margin:.2f}%")
average_order_value = (
    total_revenue / total_orders if total_orders > 0 else 0
)
col6.metric("Average Order Value", f"₹{average_order_value:,.2f}")
st.divider()
st.subheader("📈 Monthly Revenue Trend")
monthly_sales = (
    filtered_df.groupby(
        filtered_df["Order_Date"].dt.to_period("M")
    )["Revenue"]
    .sum()
    .reset_index()
)
monthly_sales["Month"] = monthly_sales["Order_Date"].astype(str)
fig1 = px.line(
    monthly_sales,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend"
)
st.plotly_chart(fig1, use_container_width=True)
st.subheader("📦 Category-wise Revenue")
category_sales = (
    filtered_df.groupby("Category")["Revenue"]
    .sum()
    .reset_index()
)
fig2 = px.pie(
    category_sales,
    names="Category",
    values="Revenue",
    hole=0.4,
    title="Revenue Contribution by Category"
)
st.plotly_chart(fig2, use_container_width=True)
st.subheader("🏆 Product Performance")
product_sales = (
    filtered_df.groupby("Product")
    .agg(
        Quantity_Sold=("Quantity", "sum"),
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum")
    )
    .reset_index()
)
fig3 = px.bar(
    product_sales.sort_values("Revenue", ascending=False),
    x="Product",
    y="Revenue",
    color="Product",
    title="Product-wise Revenue"
)
st.plotly_chart(fig3, use_container_width=True)
st.subheader("🌍 Region-wise Profit")
region_profit = (
    filtered_df.groupby("Region")["Profit"]
    .sum()
    .reset_index()
)
fig4 = px.bar(
    region_profit,
    x="Region",
    y="Profit",
    color="Region",
    title="Profit by Region"
)
st.plotly_chart(fig4, use_container_width=True)
st.subheader("💡 Business Insights")
top_product = product_sales.loc[
    product_sales["Revenue"].idxmax(), "Product"
]
top_region = (
    filtered_df.groupby("Region")["Revenue"]
    .sum()
    .idxmax()
)
top_category = (
    filtered_df.groupby("Category")["Revenue"]
    .sum()
    .idxmax()
)
st.info(f"🏆 Top Revenue Product: {top_product}")
st.info(f"🌍 Highest Revenue Region: {top_region}")
st.info(f"📦 Highest Revenue Category: {top_category}")
st.info(f"💰 Overall Profit Margin: {profit_margin:.2f}%")
st.subheader("📋 Detailed Sales Report")
st.dataframe(
    filtered_df,
    use_container_width=True
)
csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="📥 Download Sales Report",
    data=csv,
    file_name="sales_analysis_report.csv",
    mime="text/csv"
)
st.success("Sales Analytics Dashboard loaded successfully!")