# ============================================================
# Credit Card Transaction Analytics — Streamlit Dashboard
# Author  : Priyank
# Dataset : 100K rows | 2013-2024
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pyodbc

# ── Page Config ───────────────────────────────────────────
st.set_page_config(
    page_title="Credit Card Analytics",
    page_icon="💳",
    layout="wide"
)

# ── DB Connection ─────────────────────────────────────────
@st.cache_resource
def get_connection():
    return pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=localhost\\SQLEXPRESS;'
        'DATABASE=credit_card_analytics;'
        'Trusted_Connection=yes;'
    )

@st.cache_data
def load_data():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM credit_card_transcations", conn)
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    df['year']  = df['transaction_date'].dt.year
    df['month'] = df['transaction_date'].dt.month
    df['month_name'] = df['transaction_date'].dt.strftime('%b')
    df['is_weekend'] = df['transaction_date'].dt.dayofweek.isin([5,6])
    return df

df = load_data()

# ── Sidebar Filters ───────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/bank-card-front-side.png", width=80)
st.sidebar.title("🔍 Filters")

years = sorted(df['year'].unique())
selected_years = st.sidebar.slider(
    "Year Range",
    min_value=int(min(years)),
    max_value=int(max(years)),
    value=(2013, 2024)
)

card_types = ['All'] + sorted(df['card_type'].unique().tolist())
selected_card = st.sidebar.selectbox("Card Type", card_types)

exp_types = ['All'] + sorted(df['exp_type'].unique().tolist())
selected_exp = st.sidebar.selectbox("Expense Type", exp_types)

genders = ['All', 'Male (M)', 'Female (F)']
selected_gender = st.sidebar.selectbox("Gender", genders)

cities = ['All'] + sorted(df['city'].unique().tolist())
selected_city = st.sidebar.selectbox("City", cities)

# ── Apply Filters ─────────────────────────────────────────
filtered = df[
    (df['year'] >= selected_years[0]) &
    (df['year'] <= selected_years[1])
]
if selected_card != 'All':
    filtered = filtered[filtered['card_type'] == selected_card]
if selected_exp != 'All':
    filtered = filtered[filtered['exp_type'] == selected_exp]
if selected_gender == 'Male (M)':
    filtered = filtered[filtered['gender'] == 'M']
elif selected_gender == 'Female (F)':
    filtered = filtered[filtered['gender'] == 'F']
if selected_city != 'All':
    filtered = filtered[filtered['city'] == selected_city]

# ── Header ────────────────────────────────────────────────
st.title("💳 Credit Card Transaction Analytics")
st.markdown("**India | 2013–2024 | 100K+ Transactions**")
st.markdown("---")

# ── KPI Cards ─────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("💰 Total Spend",
          f"₹{filtered['amount'].sum()/1e9:.2f}B")
k2.metric("🔢 Total Transactions",
          f"{len(filtered):,}")
k3.metric("📊 Avg Transaction",
          f"₹{filtered['amount'].mean():,.0f}")
k4.metric("🏙️ Cities Covered",
          f"{filtered['city'].nunique()}")
k5.metric("📅 Date Range",
          f"{selected_years[0]}–{selected_years[1]}")

st.markdown("---")

# ── Row 1: Top Cities + Card Type Split ───────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏆 Top 10 Cities by Spend")
    top_cities = (filtered.groupby('city')['amount']
                  .sum().nlargest(10).reset_index())
    fig = px.bar(top_cities, x='amount', y='city',
                 orientation='h',
                 color='amount',
                 color_continuous_scale='Blues',
                 labels={'amount':'Total Spend (₹)','city':'City'})
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("💳 Spend by Card Type")
    card_spend = (filtered.groupby('card_type')['amount']
                  .sum().reset_index())
    fig = px.pie(card_spend, values='amount', names='card_type',
                 color_discrete_sequence=px.colors.qualitative.Set2,
                 hole=0.4)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 2: Monthly Trend + Expense Type ───────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("📈 Monthly Spend Trend")
    monthly = (filtered.groupby(['year','month'])['amount']
               .sum().reset_index())
    monthly['period'] = pd.to_datetime(
        monthly[['year','month']].assign(day=1))
    fig = px.line(monthly, x='period', y='amount',
                  labels={'amount':'Total Spend (₹)','period':'Month'},
                  color_discrete_sequence=['steelblue'])
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("🛍️ Spend by Expense Type")
    exp_spend = (filtered.groupby('exp_type')['amount']
                 .sum().reset_index())
    fig = px.bar(exp_spend.sort_values('amount', ascending=True),
                 x='amount', y='exp_type', orientation='h',
                 color='exp_type',
                 color_discrete_sequence=px.colors.qualitative.Set3,
                 labels={'amount':'Total Spend (₹)','exp_type':'Expense Type'})
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 3: Gender Split + Yearly Trend ───────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("👥 Gender Spend Split")
    gender_spend = (filtered.groupby('gender')['amount']
                    .sum().reset_index())
    gender_spend['gender'] = gender_spend['gender'].map(
        {'M':'Male','F':'Female'})
    fig = px.pie(gender_spend, values='amount', names='gender',
                 color_discrete_map={'Male':'#4A90D9','Female':'#FF6B9D'},
                 hole=0.4)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with col6:
    st.subheader("📅 Yearly Spend Trend")
    yearly = (filtered.groupby('year')['amount']
              .sum().reset_index())
    fig = px.bar(yearly, x='year', y='amount',
                 color='amount',
                 color_continuous_scale='Viridis',
                 labels={'amount':'Total Spend (₹)','year':'Year'})
    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 4: Raw Data Table ─────────────────────────────────
st.markdown("---")
st.subheader("📋 Raw Transaction Data")
st.dataframe(
    filtered.sort_values('transaction_date', ascending=False)
            .head(500)
            .reset_index(drop=True),
    use_container_width=True,
    height=400
)

st.markdown("---")
st.caption("Built by Priyank | Credit Card Analytics v2.0 | SQL Server + Python + Streamlit")