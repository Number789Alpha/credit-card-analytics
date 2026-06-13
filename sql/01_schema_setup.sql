
USE credit_card_analytics;
TRUNCATE TABLE credit_card_transcations;
GO
-- ============================================
-- PROJECT  : Credit Card Transaction Analytics
-- AUTHOR   : Priyank
-- VERSION  : 2.0 (2013-2024 Extended Dataset)
-- DATABASE : SQL Server 2019
-- ============================================

-- STEP 1: Create Database
CREATE DATABASE credit_card_analytics;
GO

-- STEP 2: Use the database
USE credit_card_analytics;
GO

-- STEP 3: Create Table
CREATE TABLE credit_card_transcations (
    transaction_id      INT             NOT NULL,
    city                VARCHAR(100)    NOT NULL,
    transaction_date    DATE            NOT NULL,
    card_type           VARCHAR(20)     NOT NULL,
    exp_type            VARCHAR(50)     NOT NULL,
    gender              CHAR(1)         NOT NULL,
    amount              BIGINT          NOT NULL,

    CONSTRAINT PK_transactions PRIMARY KEY (transaction_id)
);
GO

-- STEP 4: Verify table was created
SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'credit_card_transcations'
ORDER BY ORDINAL_POSITION;
GO
