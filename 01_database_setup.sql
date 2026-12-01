/* =====================================================================
   File     : sql/01_database_setup.sql
   Owner    : Member 6 (6A) - Serverless SQL / Data Serving
   Purpose  : Create the serverless SQL database, security objects, schemas.
   Runs on  : Synapse Studio > Develop > SQL script > "Built-in" (serverless pool)
   Re-runnable (idempotent): yes
   ---------------------------------------------------------------------
   The master-key password is generated at run time (NEWID), so there is nothing
   to type and no secret in this file (team rule + CI secret scan).
   ===================================================================== */

/* ---------- STEP 1 : run while "Use database" = master ---------- */
-- BIN2_UTF8 collation = best performance for Parquet string columns + correct Unicode (city names).
IF DB_ID('retail_dw') IS NULL
    CREATE DATABASE retail_dw COLLATE Latin1_General_100_BIN2_UTF8;
GO

/* ---------- STEP 2 : switch "Use database" dropdown to retail_dw, then run the rest ---------- */

-- Master key: required before creating a database scoped credential.
IF NOT EXISTS (SELECT 1 FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##')
BEGIN
    DECLARE @pwd nvarchar(128) = CONCAT(CONVERT(nvarchar(36), NEWID()), N'-Aa1!');
    DECLARE @sql nvarchar(400) = N'CREATE MASTER KEY ENCRYPTION BY PASSWORD = ' + QUOTENAME(@pwd, '''');
    EXEC (@sql);
END
GO

-- Credential = Managed Identity of workspace synapse-retail-mwd (ADR 0002: no secrets).
-- It already holds Storage Blob Data Contributor on stretaildatalake01 (docs/security.md).
IF NOT EXISTS (SELECT 1 FROM sys.database_scoped_credentials WHERE name = 'cred_workspace_identity')
    CREATE DATABASE SCOPED CREDENTIAL cred_workspace_identity
    WITH IDENTITY = 'Managed Identity';
GO

-- Schemas
--   ext : external tables  (1:1 with the Gold Parquet folders - not for end users)
--   bi  : clean views      (what Power BI and analysts query)
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'ext') EXEC('CREATE SCHEMA ext');
GO
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'bi')  EXEC('CREATE SCHEMA bi');
GO

/* ---------- OPTIONAL : give Power BI / analysts read access (fill in the real user) ----------
-- CREATE USER [analyst@yourdomain.com] FROM EXTERNAL PROVIDER;
-- GRANT SELECT ON SCHEMA::bi TO [analyst@yourdomain.com];
-- GRANT REFERENCES ON DATABASE SCOPED CREDENTIAL::cred_workspace_identity TO [analyst@yourdomain.com];
-----------------------------------------------------------------------------------------------*/
