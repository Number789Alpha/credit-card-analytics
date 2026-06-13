# 💳 Credit Card Transaction Analytics

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat&logo=python)
![SQL Server](https://img.shields.io/badge/SQL%20Server-2019-red?style=flat&logo=microsoftsqlserver)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-ff4b4b?style=flat&logo=streamlit)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

## 📌 Project Overview
An end-to-end data analytics project analyzing **100,000+ credit card transactions** across Indian cities from **2013 to 2024**.

The project covers the full data pipeline:
- ✅ Database design & data ingestion (SQL Server)
- ✅ Synthetic data extension (Python)
- ✅ 14 advanced SQL queries (Window Functions, CTEs, LAG, RANK)
- ✅ Python analysis report (pandas, matplotlib, seaborn)
- ✅ Interactive Streamlit dashboard

---

## 🗂️ Project Structure
credit_card_analytics/
│
├── data/
│   └── Credit card transactions - India - Simple.csv
│
├── sql/
│   ├── 01_schema_setup.sql        # Database & table creation
│   └── 03_analysis_queries.sql    # 14 business analysis queries
│
├── python/
│   ├── import_data.py             # CSV → SQL Server ingestion
│   ├── extend_dataset.py          # Synthetic data generation
│   ├── analysis_report.ipynb      # Python EDA & visualizations
│   └── dashboard.py               # Streamlit dashboard
│
├── outputs/                       # 14 saved chart PNGs
└── README.md
---

## 📊 Dataset

| Property | Details |
|----------|---------|
| Original Rows | 26,052 |
| Extended Rows | 74,000 (synthetic) |
| **Total Rows** | **100,052** |
| Date Range | 2013 – 2024 |
| Cities | 987 unique |
| Card Types | Gold, Platinum, Silver, Signature |
| Expense Types | Bills, Food, Fuel, Grocery, Entertainment, Travel |

---

## 🔍 SQL Analysis — 14 Business Questions

### Original 9 Questions
| # | Question | Concepts Used |
|---|----------|--------------|
| Q1 | Top 5 cities by spend & % contribution | CTE, Aggregation |
| Q2 | Highest spend month per card type | RANK, DATEPART |
| Q3 | Transaction at ₹10L cumulative milestone | Cumulative SUM, RANK |
| Q4 | City with lowest Gold card spend % | CASE, HAVING |
| Q5 | City → highest & lowest expense type | Double RANK, PIVOT |
| Q6 | Female % contribution per expense type | CASE, Gender filter |
| Q7 | Card+expense with highest MoM growth Jan 2014 | LAG, MoM |
| Q8 | Weekend city with highest spend/txn ratio | WEEKDAY filter |
| Q9 | City that reached 500th transaction fastest | ROW_NUMBER, DATEDIFF |

### 5 New Upgraded Questions
| # | Question | Concepts Used |
|---|----------|--------------|
| Q10 | Months with >20% MoM spend drop | LAG, % change |
| Q11 | Most consistent cities (low std deviation) | STDEV window |
| Q12 | Gender spend dominance per city | PIVOT-style CASE |
| Q13 | Cities where one card type dominates >60% | CTE + ratio |
| Q14 | Year-over-year growth per expense type | LAG over years |

---

## 🚀 How to Run

### Prerequisites
```bash
pip install pandas pyodbc sqlalchemy matplotlib seaborn plotly streamlit
```

### 1. Setup Database
```sql
-- Run sql/01_schema_setup.sql in SSMS
```

### 2. Import Data
```bash
python python/import_data.py
python python/extend_dataset.py
```

### 3. Run Analysis Notebook
```bash
jupyter notebook python/analysis_report.ipynb
```

### 4. Launch Dashboard
```bash
streamlit run python/dashboard.py
```

---

## 📈 Key Insights

- 🏙️ **Kolkata** leads with **10.2%** of total credit card spend
- 💳 **Platinum + Grocery** saw highest MoM growth in Jan 2014 (₹4.5M)
- 👩 **Female** cardholders dominate spending across all expense types
- 🏃 **Bengaluru** reached its 500th transaction in just **81 days**
- 📉 **Silver card** saw a massive **-73% drop** in Jan 2016
- 🏆 All top cities show **Female dominant** spending patterns

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Database | Microsoft SQL Server 2019 |
| Query Language | T-SQL (CTEs, Window Functions) |
| Data Processing | Python, pandas, numpy |
| Visualization | matplotlib, seaborn, plotly |
| Dashboard | Streamlit |
| IDE | PyCharm, SSMS |

---

## 👨‍💻 Author

**Priyank Mishra**
- GitHub: [@Number789Alpha](https://github.com/Number789Alpha)
- Dataset: [Kaggle — Credit Card Spending Habits in India](https://www.kaggle.com/datasets/thedevastator/analyzing-credit-card-spending-habits-in-india)
