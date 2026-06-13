-- ============================================================
-- PROJECT  : Credit Card Transaction Analytics (India)
-- AUTHOR   : Priyank
-- VERSION  : 2.0 | Dataset: 100K rows | 2013-2024
-- DATABASE : credit_card_analytics
-- ============================================================

USE credit_card_analytics;
GO

-- ============================================================
-- ORIGINAL 9 QUESTIONS
-- ============================================================

-- Q1: Top 5 cities with highest spends and their % contribution
WITH total_spent_cte AS (
    SELECT SUM(CAST(amount AS BIGINT)) AS total_spent 
    FROM credit_card_transcations
)
SELECT TOP 5
    city,
    SUM(amount)                                              AS total_expense,
    total_spent,
    CAST((SUM(amount) * 1.0 / total_spent) * 100 AS DECIMAL(5,2)) AS pct_contribution
FROM credit_card_transcations, total_spent_cte
GROUP BY city, total_spent
ORDER BY total_expense DESC;

-- ---------------------------------------------------------------
-- Q2: Highest spend month and amount for each card type
WITH monthly_cte AS (
    SELECT
        card_type,
        DATEPART(YEAR,  transaction_date) AS yr,
        DATENAME(MONTH, transaction_date) AS mo,
        SUM(amount)                        AS monthly_expense
    FROM credit_card_transcations
    GROUP BY card_type,
             DATEPART(YEAR,  transaction_date),
             DATENAME(MONTH, transaction_date)
)
SELECT * FROM (
    SELECT *,
           RANK() OVER (PARTITION BY card_type ORDER BY monthly_expense DESC) AS rn
    FROM monthly_cte
) A
WHERE rn = 1;

-- ---------------------------------------------------------------
-- Q3: Transaction details when each card type hits cumulative 1,000,000 spend
SELECT * FROM (
    SELECT *,
           RANK() OVER (PARTITION BY card_type ORDER BY cum_sum ASC) AS rn
    FROM (
        SELECT *,
               SUM(amount) OVER (
                   PARTITION BY card_type
                   ORDER BY transaction_date, transaction_id
               ) AS cum_sum
        FROM credit_card_transcations
    ) A
    WHERE cum_sum >= 1000000
) B
WHERE rn = 1;

-- ---------------------------------------------------------------
-- Q4: City with lowest % spend for Gold card type
SELECT TOP 1
    city,
    SUM(amount)                                                          AS total_spend,
    SUM(CASE WHEN card_type = 'Gold' THEN amount ELSE 0 END)            AS gold_spend,
    CAST(
        SUM(CASE WHEN card_type = 'Gold' THEN amount ELSE 0 END) * 1.0
        / SUM(amount) * 100
    AS DECIMAL(5,2))                                                     AS gold_pct
FROM credit_card_transcations
GROUP BY city
HAVING SUM(CASE WHEN card_type = 'Gold' THEN amount ELSE 0 END) > 0
ORDER BY gold_pct ASC;

-- ---------------------------------------------------------------
-- Q5: City | highest expense type | lowest expense type
WITH city_exp AS (
    SELECT city, exp_type, SUM(amount) AS total_spend
    FROM credit_card_transcations
    GROUP BY city, exp_type
),
ranked AS (
    SELECT *,
           RANK() OVER (PARTITION BY city ORDER BY total_spend DESC) AS rn_high,
           RANK() OVER (PARTITION BY city ORDER BY total_spend ASC)  AS rn_low
    FROM city_exp
)
SELECT
    city,
    MAX(CASE WHEN rn_high = 1 THEN exp_type END) AS highest_expense_type,
    MAX(CASE WHEN rn_low  = 1 THEN exp_type END) AS lowest_expense_type
FROM ranked
WHERE rn_high = 1 OR rn_low = 1
GROUP BY city;

-- ---------------------------------------------------------------
-- Q6: % contribution of spends by females for each expense type
SELECT
    exp_type,
    SUM(amount)                                                    AS total_spend,
    SUM(CASE WHEN gender = 'F' THEN amount ELSE 0 END)            AS female_spend,
    CAST(
        SUM(CASE WHEN gender = 'F' THEN amount ELSE 0 END) * 1.0
        / SUM(amount) * 100
    AS DECIMAL(5,2))                                               AS female_pct
FROM credit_card_transcations
GROUP BY exp_type
ORDER BY female_pct DESC;

-- ---------------------------------------------------------------
-- Q7: Card + expense type with highest MoM growth in Jan 2014
WITH monthly AS (
    SELECT
        card_type,
        exp_type,
        DATEPART(YEAR,  transaction_date) AS yr,
        DATEPART(MONTH, transaction_date) AS mo,
        SUM(amount)                        AS total_spend
    FROM credit_card_transcations
    GROUP BY card_type, exp_type,
             DATEPART(YEAR,  transaction_date),
             DATEPART(MONTH, transaction_date)
)
SELECT TOP 1
    card_type,
    exp_type,
    yr, mo,
    total_spend,
    prev_month_spend,
    (total_spend - prev_month_spend) AS mom_growth
FROM (
    SELECT *,
           LAG(total_spend, 1) OVER (
               PARTITION BY card_type, exp_type
               ORDER BY yr, mo
           ) AS prev_month_spend
    FROM monthly
) A
WHERE prev_month_spend IS NOT NULL
  AND yr = 2014 AND mo = 1
ORDER BY mom_growth DESC;

-- ---------------------------------------------------------------
-- Q8: Weekend city with highest spend-to-transaction ratio
SELECT TOP 5
    city,
    SUM(amount)              AS total_spend,
    COUNT(*)                 AS total_transactions,
    CAST(SUM(amount) * 1.0 / COUNT(*) AS DECIMAL(12,2)) AS spend_per_txn
FROM credit_card_transcations
WHERE DATEPART(WEEKDAY, transaction_date) IN (1, 7)
GROUP BY city
ORDER BY spend_per_txn DESC;

-- ---------------------------------------------------------------
-- Q9: City that took least days to reach its 500th transaction
WITH ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY city
               ORDER BY transaction_date, transaction_id
           ) AS rn
    FROM credit_card_transcations
)
SELECT TOP 5
    city,
    MIN(transaction_date)    AS first_txn_date,
    MAX(transaction_date)    AS txn_500_date,
    DATEDIFF(DAY, MIN(transaction_date), MAX(transaction_date)) AS days_to_500
FROM ranked
WHERE rn IN (1, 500)
GROUP BY city
HAVING COUNT(*) = 2
ORDER BY days_to_500 ASC;


-- ============================================================
-- 5 NEW UPGRADED QUERIES
-- ============================================================

-- Q10: Months where MoM spending dropped > 20% for any card type
WITH monthly AS (
    SELECT
        card_type,
        DATEPART(YEAR,  transaction_date) AS yr,
        DATEPART(MONTH, transaction_date) AS mo,
        SUM(amount)                        AS total_spend
    FROM credit_card_transcations
    GROUP BY card_type,
             DATEPART(YEAR,  transaction_date),
             DATEPART(MONTH, transaction_date)
),
with_lag AS (
    SELECT *,
           LAG(total_spend) OVER (
               PARTITION BY card_type ORDER BY yr, mo
           ) AS prev_spend
    FROM monthly
)
SELECT
    card_type, yr, mo,
    total_spend,
    prev_spend,
    CAST((total_spend - prev_spend) * 100.0 / prev_spend AS DECIMAL(5,2)) AS mom_change_pct
FROM with_lag
WHERE prev_spend IS NOT NULL
  AND (total_spend - prev_spend) * 1.0 / prev_spend < -0.20
ORDER BY mom_change_pct ASC;

-- ---------------------------------------------------------------
-- Q11: Top 5 most consistent cities (lowest spend std deviation)
SELECT TOP 5
    city,
    COUNT(*)                                         AS total_txns,
    CAST(AVG(amount * 1.0)   AS DECIMAL(12,2))      AS avg_spend,
    CAST(STDEV(amount * 1.0) AS DECIMAL(12,2))      AS std_deviation
FROM credit_card_transcations
GROUP BY city
HAVING COUNT(*) > 100
ORDER BY std_deviation ASC;

-- ---------------------------------------------------------------
-- Q12: Gender spend dominance per city (who spends more?)
WITH gender_spend AS (
    SELECT
        city,
        SUM(CASE WHEN gender = 'M' THEN amount ELSE 0 END) AS male_spend,
        SUM(CASE WHEN gender = 'F' THEN amount ELSE 0 END) AS female_spend,
        SUM(amount)                                         AS total_spend
    FROM credit_card_transcations
    GROUP BY city
)
SELECT
    city,
    CAST(male_spend   * 100.0 / total_spend AS DECIMAL(5,2)) AS male_pct,
    CAST(female_spend * 100.0 / total_spend AS DECIMAL(5,2)) AS female_pct,
    CASE
        WHEN male_spend > female_spend THEN 'Male Dominant'
        ELSE 'Female Dominant'
    END AS dominance
FROM gender_spend
ORDER BY female_pct DESC;

-- ---------------------------------------------------------------
-- Q13: Loyalty index — cities where one card type dominates > 60%
WITH card_city AS (
    SELECT
        city,
        card_type,
        SUM(amount)                          AS card_spend,
        SUM(SUM(amount)) OVER (PARTITION BY city) AS city_total
    FROM credit_card_transcations
    GROUP BY city, card_type
)
SELECT
    city,
    card_type,
    CAST(card_spend * 100.0 / city_total AS DECIMAL(5,2)) AS dominance_pct
FROM card_city
WHERE card_spend * 1.0 / city_total > 0.60
ORDER BY dominance_pct DESC;

-- ---------------------------------------------------------------
-- Q14: Year-over-year growth in total spend per expense type
WITH yearly AS (
    SELECT
        exp_type,
        DATEPART(YEAR, transaction_date) AS yr,
        SUM(amount)                       AS total_spend
    FROM credit_card_transcations
    GROUP BY exp_type, DATEPART(YEAR, transaction_date)
)
SELECT
    exp_type,
    yr,
    total_spend,
    LAG(total_spend) OVER (PARTITION BY exp_type ORDER BY yr) AS prev_year_spend,
    CAST(
        (total_spend - LAG(total_spend) OVER (PARTITION BY exp_type ORDER BY yr))
        * 100.0
        / NULLIF(LAG(total_spend) OVER (PARTITION BY exp_type ORDER BY yr), 0)
    AS DECIMAL(5,2))                                           AS yoy_growth_pct
FROM yearly
ORDER BY exp_type, yr;