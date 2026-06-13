import pandas as pd
import numpy as np
import pyodbc
from datetime import date

np.random.seed(42)

# ── Same cities, card types, exp types, genders as original ──
cities = [
    'Delhi', 'Greater Mumbai', 'Bengaluru', 'Ahmedabad', 'Kolkata',
    'Pune', 'Chennai', 'Surat', 'Jaipur', 'Hyderabad',
    'Lucknow', 'Kanpur', 'Nagpur', 'Indore', 'Thane',
    'Bhopal', 'Visakhapatnam', 'Patna', 'Vadodara', 'Ghaziabad'
]

card_types  = ['Gold', 'Platinum', 'Silver', 'Signature']
exp_types   = ['Bills', 'Entertainment', 'Fuel', 'Food', 'Grocery', 'Travel']
genders     = ['M', 'F']

# ── Weighted distributions (learned from original data) ──────
city_weights     = np.random.dirichlet(np.ones(len(cities)) * 2)
card_weights     = [0.26, 0.25, 0.26, 0.23]
exp_weights      = [0.18, 0.15, 0.20, 0.21, 0.14, 0.12]
gender_weights   = [0.47, 0.53]

# ── Amount ranges per card type (₹) ──────────────────────────
amount_ranges = {
    'Gold'     : (5000,  200000),
    'Platinum' : (8000,  350000),
    'Silver'   : (2000,  150000),
    'Signature': (10000, 500000),
}

# ── Generate 74,000 synthetic rows (2016-2024) ────────────────
N = 74000
start_id = 26053  # continues from original dataset

print("Generating synthetic data...")

sampled_cards   = np.random.choice(card_types, size=N, p=card_weights)
sampled_cities  = np.random.choice(cities,     size=N, p=city_weights)
sampled_exp     = np.random.choice(exp_types,  size=N, p=exp_weights)
sampled_gender  = np.random.choice(genders,    size=N, p=gender_weights)

# Random dates between 2016-01-01 and 2024-12-31
start_date = date(2016, 1, 1)
end_date   = date(2024, 12, 31)
date_range = (end_date - start_date).days
sampled_dates = [
    start_date + pd.Timedelta(days=int(d))
    for d in np.random.randint(0, date_range, size=N)
]

# Amounts based on card type with some random variation
sampled_amounts = []
for card in sampled_cards:
    low, high = amount_ranges[card]
    # Log-normal distribution for realistic spend amounts
    amount = int(np.random.lognormal(
        mean=np.log((low + high) / 2),
        sigma=0.5
    ))
    amount = max(low, min(high, amount))  # clip to range
    sampled_amounts.append(amount)

# ── Build DataFrame ───────────────────────────────────────────
df_synthetic = pd.DataFrame({
    'transaction_id'  : range(start_id, start_id + N),
    'city'            : sampled_cities,
    'transaction_date': sampled_dates,
    'card_type'       : sampled_cards,
    'exp_type'        : sampled_exp,
    'gender'          : sampled_gender,
    'amount'          : sampled_amounts,
})

print(f"Shape: {df_synthetic.shape}")
print(df_synthetic.head(5).to_string())
print(f"\nDate range: {df_synthetic['transaction_date'].min()} → {df_synthetic['transaction_date'].max()}")
print(f"Amount range: ₹{df_synthetic['amount'].min():,} → ₹{df_synthetic['amount'].max():,}")

# ── Insert into SQL Server ────────────────────────────────────
conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=localhost\\SQLEXPRESS;'
    'DATABASE=credit_card_analytics;'
    'Trusted_Connection=yes;'
)
cursor = conn.cursor()

insert_query = """
    INSERT INTO credit_card_transcations
        (transaction_id, city, transaction_date, card_type, exp_type, gender, amount)
    VALUES (?, ?, ?, ?, ?, ?, ?)
"""

rows = [
    (
        int(row.transaction_id),
        row.city,
        row.transaction_date,
        row.card_type,
        row.exp_type,
        row.gender,
        int(row.amount)
    )
    for row in df_synthetic.itertuples(index=False)
]

# Insert in batches
batch_size = 1000
for i in range(0, len(rows), batch_size):
    batch = rows[i:i + batch_size]
    cursor.executemany(insert_query, batch)
    conn.commit()
    print(f"  Inserted rows {i+1} to {min(i+batch_size, len(rows))}...")

print(f"\n✅ Synthetic data inserted: {N} rows")

# ── Final total verification ──────────────────────────────────
cursor.execute("SELECT COUNT(*) FROM credit_card_transcations")
total = cursor.fetchone()[0]
print(f"✅ Total rows in DB now: {total:,}")

cursor.execute("SELECT MIN(transaction_date), MAX(transaction_date) FROM credit_card_transcations")
row = cursor.fetchone()
print(f"✅ Full date range: {row[0]} → {row[1]}")

cursor.close()
conn.close()