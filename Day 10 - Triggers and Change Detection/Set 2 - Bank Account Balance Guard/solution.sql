/* Day 10 - Set 2: Bank Account Balance Guard */

IF OBJECT_ID('dbo.trg_v_accounts_balance_guard', 'TR') IS NOT NULL DROP TRIGGER dbo.trg_v_accounts_balance_guard;
IF OBJECT_ID('dbo.trg_account_transaction_audit', 'TR') IS NOT NULL DROP TRIGGER dbo.trg_account_transaction_audit;
DROP VIEW IF EXISTS dbo.v_accounts;
DROP TABLE IF EXISTS dbo.account_transaction_audit;
DROP TABLE IF EXISTS dbo.account_transaction;
DROP TABLE IF EXISTS dbo.accounts;
GO

CREATE TABLE dbo.accounts (
    account_id INT NOT NULL PRIMARY KEY,
    account_holder NVARCHAR(100) NOT NULL,
    account_type VARCHAR(20) NOT NULL CHECK (account_type IN ('savings', 'current')),
    balance DECIMAL(12,2) NOT NULL
);

CREATE TABLE dbo.account_transaction (
    transaction_id INT IDENTITY(1,1) PRIMARY KEY,
    account_id INT NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    transaction_type VARCHAR(10) NOT NULL CHECK (transaction_type IN ('CREDIT', 'DEBIT')),
    description NVARCHAR(200) NULL
);

CREATE TABLE dbo.account_transaction_audit (
    audit_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    transaction_id INT NOT NULL,
    action_type VARCHAR(10) NOT NULL,
    old_account_id INT NULL,
    new_account_id INT NULL,
    old_amount DECIMAL(12,2) NULL,
    new_amount DECIMAL(12,2) NULL,
    old_transaction_type VARCHAR(10) NULL,
    new_transaction_type VARCHAR(10) NULL,
    changed_by SYSNAME NOT NULL,
    changed_at DATETIME2(3) NOT NULL
);
GO

INSERT INTO dbo.accounts (account_id, account_holder, account_type, balance)
VALUES (1, N'Asha', 'savings', 1000.00),
       (2, N'Bala', 'savings', 1500.00),
       (3, N'Charan', 'savings', 2000.00),
       (4, N'Diya', 'savings', 2500.00),
       (5, N'Eshan', 'savings', 3000.00);
GO

/* One trigger handles INSERT, UPDATE and DELETE using inserted/deleted.
   FULL OUTER JOIN lets it identify rows present in either transition table. */
CREATE TRIGGER dbo.trg_account_transaction_audit
ON dbo.account_transaction
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.account_transaction_audit
    (
        transaction_id, action_type,
        old_account_id, new_account_id,
        old_amount, new_amount,
        old_transaction_type, new_transaction_type,
        changed_by, changed_at
    )
    SELECT
        COALESCE(i.transaction_id, d.transaction_id),
        CASE
            WHEN d.transaction_id IS NULL THEN 'INSERT'
            WHEN i.transaction_id IS NULL THEN 'DELETE'
            ELSE 'UPDATE'
        END,
        d.account_id, i.account_id,
        d.amount, i.amount,
        d.transaction_type, i.transaction_type,
        SUSER_SNAME(), SYSUTCDATETIME()
    FROM inserted AS i
    FULL OUTER JOIN deleted AS d
      ON d.transaction_id = i.transaction_id;
END;
GO

/* Simple updatable view. The INSTEAD OF trigger validates the entire batch
   before applying any update to the base table. */
CREATE VIEW dbo.v_accounts
AS
    SELECT account_id, account_holder, account_type, balance
    FROM dbo.accounts;
GO

CREATE TRIGGER dbo.trg_v_accounts_balance_guard
ON dbo.v_accounts
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted AS i
        WHERE i.account_type = 'savings'
          AND i.balance < 0
    )
    BEGIN
        THROW 51001, 'Update rejected: a savings account balance cannot be negative.', 1;
    END;

    UPDATE a
       SET a.account_holder = i.account_holder,
           a.account_type = i.account_type,
           a.balance = i.balance
    FROM dbo.accounts AS a
    INNER JOIN inserted AS i ON i.account_id = a.account_id;
END;
GO

/* ================================================================
   TEST EVIDENCE / DEMONSTRATIONS
   Run this section after the setup and trigger definitions above.
   ================================================================ */

/* Run after triggers.sql. */

-- A. INSERT audit test.
INSERT INTO dbo.account_transaction (account_id, amount, transaction_type, description)
VALUES (1, 250.00, 'CREDIT', N'Cash deposit');
SELECT * FROM dbo.account_transaction_audit ORDER BY audit_id;
GO

-- B. UPDATE audit test.
UPDATE dbo.account_transaction SET amount = 300.00 WHERE transaction_id = 1;
SELECT * FROM dbo.account_transaction_audit ORDER BY audit_id;
GO

-- C. DELETE audit test.
DELETE FROM dbo.account_transaction WHERE transaction_id = 1;
SELECT * FROM dbo.account_transaction_audit ORDER BY audit_id;
GO

-- D. Batch update of five savings accounts; account 3 would become negative.
-- The trigger checks the complete inserted set and THROWs before applying rows.
-- SQL Server rolls back the entire UPDATE statement: none of the five changes persist.
BEGIN TRY
    UPDATE dbo.v_accounts
       SET balance = CASE account_id
                       WHEN 1 THEN 1100.00
                       WHEN 2 THEN 1600.00
                       WHEN 3 THEN -50.00
                       WHEN 4 THEN 2600.00
                       WHEN 5 THEN 3100.00
                     END
    WHERE account_id BETWEEN 1 AND 5;
    PRINT 'Unexpected: batch update succeeded.';
END TRY
BEGIN CATCH
    PRINT CONCAT('Expected error: ', ERROR_MESSAGE());
END CATCH;

SELECT account_id, account_holder, account_type, balance
FROM dbo.accounts ORDER BY account_id;
GO

-- E. Valid batch update: all five balances remain non-negative.
UPDATE dbo.v_accounts
SET balance = balance + 100.00
WHERE account_id BETWEEN 1 AND 5;
SELECT * FROM dbo.accounts ORDER BY account_id;
GO

-- F. Nested/recursive trigger settings and a guarded trigger example.
-- Nested triggers controls whether an AFTER trigger can cause another trigger
-- to fire. RECURSIVE_TRIGGERS controls direct recursion of AFTER triggers.
SELECT name, value_in_use
FROM sys.configurations
WHERE name = 'nested triggers';

SELECT is_recursive_triggers_on
FROM sys.databases
WHERE database_id = DB_ID();

-- To disable direct recursive AFTER-trigger firing for this database:
-- ALTER DATABASE CURRENT SET RECURSIVE_TRIGGERS OFF;
-- To disable nested trigger execution at server level (affects all databases):
-- EXEC sys.sp_configure 'nested triggers', 0;
-- RECONFIGURE;

-- In a trigger that intentionally performs a write, add a guard such as:
-- IF TRIGGER_NESTLEVEL() > 1 RETURN;
-- Use this only when skipping nested execution is correct for the business rule.
GO
