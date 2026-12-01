/* =====================================================================
   File     : sql/03_external_file_formats.sql
   Purpose  : Define the Parquet file format used by every external table.
   Database : retail_dw
   ===================================================================== */

-- Spark writes Parquet with Snappy compression by default.
IF NOT EXISTS (SELECT 1 FROM sys.external_file_formats WHERE name = 'ff_parquet_snappy')
    CREATE EXTERNAL FILE FORMAT ff_parquet_snappy
    WITH (
        FORMAT_TYPE      = PARQUET,
        DATA_COMPRESSION = 'org.apache.hadoop.io.compress.SnappyCodec'
    );
GO
