/* Day 10 - Set 1: Retail Price Change Audit
   Target: SQL Server 2025
   Run this file in a dedicated practice database.
*/

IF OBJECT_ID('dbo.trg_product_price_instead_of_update', 'TR') IS NOT NULL DROP TRIGGER dbo.trg_product_price_instead_of_update;
IF OBJECT_ID('dbo.trg_product_price_after_update', 'TR') IS NOT NULL DROP TRIGGER dbo.trg_product_price_after_update;
DROP TABLE IF EXISTS dbo.price_rejection_log;
DROP TABLE IF EXISTS dbo.price_audit;
DROP TABLE IF EXISTS dbo.product_price;
GO

CREATE TABLE dbo.product_price (
    product_id INT NOT NULL PRIMARY KEY,
    product_name NVARCHAR(100) NOT NULL,
    cost DECIMAL(10,2) NOT NULL CHECK (cost >= 0),
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0)
);

CREATE TABLE dbo.price_audit (
    audit_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    product_id INT NOT NULL,
    old_price DECIMAL(10,2) NOT NULL,
    new_price DECIMAL(10,2) NOT NULL,
    changed_by SYSNAME NOT NULL,
    changed_at DATETIME2(3) NOT NULL
);

CREATE TABLE dbo.price_rejection_log (
    rejection_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    product_id INT NOT NULL,
    attempted_price DECIMAL(10,2) NOT NULL,
    cost_at_attempt DECIMAL(10,2) NOT NULL,
    attempted_by SYSNAME NOT NULL,
    attempted_at DATETIME2(3) NOT NULL,
    reason NVARCHAR(200) NOT NULL
);
GO

/* INSTEAD OF trigger: valid rows are applied; invalid rows are logged and skipped.
   Skipping (rather than THROW) allows the rejection log to commit with the statement. */
CREATE TRIGGER dbo.trg_product_price_instead_of_update
ON dbo.product_price
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.price_rejection_log
        (product_id, attempted_price, cost_at_attempt, attempted_by, attempted_at, reason)
    SELECT i.product_id, i.price, i.cost, SUSER_SNAME(), SYSUTCDATETIME(),
           N'Price cannot be lower than product cost.'
    FROM inserted AS i
    WHERE i.price < i.cost;

    /* Apply only permitted rows. The UPDATE performed here is the underlying
       operation; SQL Server then invokes the AFTER UPDATE trigger. */
    UPDATE p
       SET p.product_name = i.product_name,
           p.cost = i.cost,
           p.price = i.price
    FROM dbo.product_price AS p
    INNER JOIN inserted AS i ON i.product_id = p.product_id
    WHERE i.price >= i.cost;
END;
GO

/* Set-based AFTER trigger: handles one row or many rows in one statement. */
CREATE TRIGGER dbo.trg_product_price_after_update
ON dbo.product_price
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.price_audit
        (product_id, old_price, new_price, changed_by, changed_at)
    SELECT d.product_id, d.price, i.price, SUSER_SNAME(), SYSUTCDATETIME()
    FROM deleted AS d
    INNER JOIN inserted AS i ON i.product_id = d.product_id
    WHERE d.price <> i.price;
END;
GO

INSERT INTO dbo.product_price (product_id, product_name, cost, price)
VALUES (1, N'Keyboard', 500.00, 750.00),
       (2, N'Mouse',   200.00, 350.00),
       (3, N'Monitor', 5000.00, 6500.00),
       (4, N'Headset', 800.00, 1200.00);
GO

/* ================================================================
   TEST EVIDENCE / DEMONSTRATIONS
   Run this section after the setup and trigger definitions above.
   ================================================================ */

/* Run after triggers.sql. Each section shows expected evidence. */

-- 1. Single-row valid update: product 1 should change from 750 to 800.
UPDATE dbo.product_price SET price = 800.00 WHERE product_id = 1;
SELECT * FROM dbo.price_audit ORDER BY audit_id;
GO

-- 2. Multi-row update: products 2 and 3 are both updated by one statement.
UPDATE dbo.product_price
SET price = CASE product_id
              WHEN 2 THEN 400.00
              WHEN 3 THEN 6800.00
            END
WHERE product_id IN (2, 3);
SELECT * FROM dbo.price_audit ORDER BY audit_id;
GO

-- 3. Rejected single-row attempt: price 450 is below keyboard cost 500.
-- The stored price remains 800 and the attempt is recorded.
UPDATE dbo.product_price SET price = 450.00 WHERE product_id = 1;
SELECT * FROM dbo.product_price WHERE product_id = 1;
SELECT * FROM dbo.price_rejection_log ORDER BY rejection_id;
GO

-- 4. Mixed multi-row update: product 2 is valid; product 4 is invalid.
-- Product 2 changes, product 4 remains unchanged, and the rejected row is logged.
UPDATE dbo.product_price
SET price = CASE product_id
              WHEN 2 THEN 425.00
              WHEN 4 THEN 700.00
            END
WHERE product_id IN (2, 4);
SELECT * FROM dbo.product_price ORDER BY product_id;
SELECT * FROM dbo.price_audit ORDER BY audit_id;
SELECT * FROM dbo.price_rejection_log ORDER BY rejection_id;
GO
