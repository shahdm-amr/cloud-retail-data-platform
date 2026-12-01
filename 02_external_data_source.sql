/* =====================================================================
   File     : sql/02_external_data_source.sql
   Purpose  : Point serverless SQL at the Gold layer (03-curated) in ADLS Gen2.
   Database : retail_dw
   Source   : stretaildatalake01 / retail-data  (Silver Data Contract v1.5)
   ===================================================================== */

IF NOT EXISTS (SELECT 1 FROM sys.external_data_sources WHERE name = 'ds_gold_curated')
    CREATE EXTERNAL DATA SOURCE ds_gold_curated
    WITH (
        LOCATION   = 'https://stretaildatalake01.dfs.core.windows.net/retail-data/03-curated',
        CREDENTIAL = cred_workspace_identity
    );
GO

/* ---------------------------------------------------------------------
   Testing against Member 5's smoke-test output instead of production?
   The notebook first writes to 06-tmp/gold_smoke_test/. To test against it:
     1) drop in this order:  views (05)  ->  external tables (04)  ->  data source
          DROP EXTERNAL DATA SOURCE ds_gold_curated;
     2) re-create it with
          LOCATION = 'https://stretaildatalake01.dfs.core.windows.net/retail-data/06-tmp/gold_smoke_test'
     3) re-run 04 and 05.
   Switch back to 03-curated the same way once reconciliation passes.
   --------------------------------------------------------------------- */
