/* Day 10 - Set 3: Hospital Bed Capacity Control */

IF OBJECT_ID('dbo.trg_admissions_capacity_guard', 'TR') IS NOT NULL DROP TRIGGER dbo.trg_admissions_capacity_guard;
IF OBJECT_ID('dbo.trg_admission_audit', 'TR') IS NOT NULL DROP TRIGGER dbo.trg_admission_audit;
DROP TABLE IF EXISTS dbo.admission_audit;
DROP TABLE IF EXISTS dbo.admissions;
DROP TABLE IF EXISTS dbo.wards;
GO

CREATE TABLE dbo.wards (
    ward_id INT NOT NULL PRIMARY KEY,
    ward_name NVARCHAR(100) NOT NULL,
    bed_capacity INT NOT NULL CHECK (bed_capacity >= 0)
);

CREATE TABLE dbo.admissions (
    admission_id INT IDENTITY(1,1) PRIMARY KEY,
    patient_name NVARCHAR(100) NOT NULL,
    ward_id INT NOT NULL,
    admitted_at DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT FK_admissions_wards FOREIGN KEY (ward_id) REFERENCES dbo.wards(ward_id)
);

CREATE TABLE dbo.admission_audit (
    audit_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    admission_id INT NOT NULL,
    action_type VARCHAR(10) NOT NULL,
    old_patient_name NVARCHAR(100) NULL,
    new_patient_name NVARCHAR(100) NULL,
    old_ward_id INT NULL,
    new_ward_id INT NULL,
    old_admitted_at DATETIME2(0) NULL,
    new_admitted_at DATETIME2(0) NULL,
    changed_by SYSNAME NOT NULL,
    changed_at DATETIME2(3) NOT NULL
);
GO

INSERT INTO dbo.wards (ward_id, ward_name, bed_capacity)
VALUES (1, N'General Ward', 3),
       (2, N'ICU', 2),
       (3, N'Paediatric Ward', 2);

INSERT INTO dbo.admissions (patient_name, ward_id)
VALUES (N'Patient A', 1), (N'Patient B', 1), (N'Patient C', 1),
       (N'Patient D', 2);
GO

/* AFTER trigger checks the final occupancy for every affected ward.
   If any ward exceeds capacity, THROW rolls back the complete DML statement. */
CREATE TRIGGER dbo.trg_admissions_capacity_guard
ON dbo.admissions
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM dbo.wards AS w
        INNER JOIN (
            SELECT DISTINCT ward_id FROM inserted
        ) AS affected ON affected.ward_id = w.ward_id
        CROSS APPLY (
            SELECT COUNT_BIG(*) AS occupied_beds
            FROM dbo.admissions AS a
            WHERE a.ward_id = w.ward_id
        ) AS occupancy
        WHERE occupancy.occupied_beds > w.bed_capacity
    )
    BEGIN
        THROW 51002, 'Admission rejected: the selected ward has no available beds.', 1;
    END;
END;
GO

/* Audit all INSERT, UPDATE and DELETE statements. */
CREATE TRIGGER dbo.trg_admission_audit
ON dbo.admissions
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.admission_audit
    (
        admission_id, action_type,
        old_patient_name, new_patient_name,
        old_ward_id, new_ward_id,
        old_admitted_at, new_admitted_at,
        changed_by, changed_at
    )
    SELECT
        COALESCE(i.admission_id, d.admission_id),
        CASE
            WHEN d.admission_id IS NULL THEN 'INSERT'
            WHEN i.admission_id IS NULL THEN 'DELETE'
            ELSE 'UPDATE'
        END,
        d.patient_name, i.patient_name,
        d.ward_id, i.ward_id,
        d.admitted_at, i.admitted_at,
        SUSER_SNAME(), SYSUTCDATETIME()
    FROM inserted AS i
    FULL OUTER JOIN deleted AS d
      ON d.admission_id = i.admission_id;
END;
GO

/* ================================================================
   TEST EVIDENCE / DEMONSTRATIONS
   Run this section after the setup and trigger definitions above.
   ================================================================ */

/* Run after triggers.sql. */

-- 1. Successful admission: General Ward has 3 beds and 3 occupants initially,
-- so first discharge a patient, then admit another patient.
DELETE FROM dbo.admissions WHERE patient_name = N'Patient C';
INSERT INTO dbo.admissions (patient_name, ward_id)
VALUES (N'Patient E', 1);
SELECT * FROM dbo.admissions ORDER BY admission_id;
SELECT * FROM dbo.admission_audit ORDER BY audit_id;
GO

-- 2. Failing multi-row insert: General Ward is at capacity (3).
-- Both proposed rows are part of one statement. The statement is rejected
-- as a whole; neither proposed admission remains in the table.
BEGIN TRY
    INSERT INTO dbo.admissions (patient_name, ward_id)
    VALUES (N'Patient F', 1),
           (N'Patient G', 1);
    PRINT 'Unexpected: over-capacity insert succeeded.';
END TRY
BEGIN CATCH
    PRINT CONCAT('Expected error: ', ERROR_MESSAGE());
END CATCH;

SELECT ward_id, COUNT(*) AS occupied_beds
FROM dbo.admissions
GROUP BY ward_id
ORDER BY ward_id;

SELECT * FROM dbo.admissions
WHERE patient_name IN (N'Patient F', N'Patient G');
GO

-- 3. Update audit test: move an existing patient to another ward if capacity allows.
UPDATE dbo.admissions
SET ward_id = 3
WHERE patient_name = N'Patient D';
SELECT * FROM dbo.admission_audit ORDER BY audit_id;
GO

-- 4. Delete audit test.
DELETE FROM dbo.admissions WHERE patient_name = N'Patient E';
SELECT * FROM dbo.admission_audit ORDER BY audit_id;
GO
