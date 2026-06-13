import pandas as pd
import pyodbc

# ── Load CSV ──────────────────────────────────────────────
df = pd.read_csv(
    r'C:\Users\WELCOME\Downloads\archive (9)\Credit card transactions - India - Simple.csv'
)

# ── Clean column names ────────────────────────────────────
df.columns = (
    df.columns.str.strip()
              .str.lower()
              .str.replace(' ', '_')
)

# ── Rename columns to match table ────────────────────────
df = df.rename(columns={
    'index': 'transaction_id',
    'date' : 'transaction_date'
})

# ── Fix date column ───────────────────────────────────────
df['transaction_date'] = pd.to_datetime(
    df['transaction_date'], format='%d-%b-%y'
)

# ── Clean city column (remove ', India') ──────────────────
df['city'] = df['city'].str.replace(', India', '', regex=False).str.strip()

# ── Fix gender column ─────────────────────────────────────
df['gender'] = df['gender'].str.strip()

# ── Fix transaction_id (start from 1 not 0) ───────────────
df['transaction_id'] = df['transaction_id'] + 1

# ── Preview cleaned data ──────────────────────────────────
print("Columns:", df.columns.tolist())
print("Shape:",   df.shape)
print(df.head(3).to_string())
print("\nDate range:", df['transaction_date'].min(), "→", df['transaction_date'].max())
print("Cities sample:", df['city'].unique()[:5])

# ── Connect to SQL Server ─────────────────────────────────
conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=localhost\\SQLEXPRESS;'
    'DATABASE=credit_card_analytics;'
    'Trusted_Connection=yes;'
)
cursor = conn.cursor()

# ── Insert rows in batches of 1000 ───────────────────────
insert_query = """
    INSERT INTO credit_card_transcations
        (transaction_id, city, transaction_date, card_type, exp_type, gender, amount)
    VALUES (?, ?, ?, ?, ?, ?, ?)
"""

rows = [
    (
        int(row.transaction_id),
        row.city,
        row.transaction_date.date(),
        row.card_type,
        row.exp_type,
        row.gender,
        int(row.amount)
    )
    for row in df.itertuples(index=False)
]

# Insert in batches
batch_size = 1000
for i in range(0, len(rows), batch_size):
    batch = rows[i:i + batch_size]
    cursor.executemany(insert_query, batch)
    conn.commit()
    print(f"  Inserted rows {i+1} to {min(i+batch_size, len(rows))}...")

print(f"\n✅ Successfully inserted {len(rows)} rows!")

# ── Final verification ────────────────────────────────────
cursor.execute("SELECT COUNT(*) FROM credit_card_transcations")
count = cursor.fetchone()[0]
print(f"✅ Verified in DB: {count} rows")

cursor.close()
conn.close()