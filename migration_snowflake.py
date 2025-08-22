import os
import pandas as pd
import psycopg2
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from dotenv import load_dotenv
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# ========== Load environment variables ==========
load_dotenv()

NEON_DB_URL = os.getenv("NEON_DB_URL")
SNOWFLAKE_CONFIG = {
    "user": os.getenv("SNOWFLAKE_USER"),
    "password": os.getenv("SNOWFLAKE_PASSWORD"),
    "account": os.getenv("SNOWFLAKE_ACCOUNT"),
    "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
    "database": os.getenv("SNOWFLAKE_DATABASE"),
    "schema": os.getenv("SNOWFLAKE_SCHEMA")
}

# ========== Data Type Mapper ==========
def map_dtype(dtype):
    if pd.api.types.is_integer_dtype(dtype):
        return "NUMBER"
    elif pd.api.types.is_float_dtype(dtype):
        return "FLOAT"
    elif pd.api.types.is_datetime64_any_dtype(dtype):
        return "TIMESTAMP_NTZ"
    else:
        return "TEXT"

# ========== Table Migrator ==========
def migrate_table(neon_cursor, sf_conn, table_name):
    logging.info(f"Migrating table: {table_name}")

    try:
        # Fetch from Neon
        neon_cursor.execute(f'SELECT * FROM "{table_name}"')
        col_names = [desc[0] for desc in neon_cursor.description]
        rows = neon_cursor.fetchall()
        df = pd.DataFrame(rows, columns=col_names)

        # Build DDL
        col_defs = [f'"{col}" {map_dtype(dtype)}' for col, dtype in zip(df.columns, df.dtypes)]
        ddl = f'CREATE OR REPLACE TABLE "{table_name.upper()}" ({", ".join(col_defs)});'

        with sf_conn.cursor() as sf_cursor:
            sf_cursor.execute(ddl)

        # Upload
        success, nchunks, nrows, _ = write_pandas(
            conn=sf_conn,
            df=df,
            table_name=table_name.upper(),
            schema=SNOWFLAKE_CONFIG['schema']
        )

        logging.info(f"Uploaded {nrows} rows into {table_name.upper()}")

    except Exception as e:
        logging.error(f"Failed to migrate table '{table_name}': {e}")

# ========== Main ==========
def main():
    logging.info("Starting Neon to Snowflake migration...")

    try:
        neon_conn = psycopg2.connect(NEON_DB_URL)
        neon_cursor = neon_conn.cursor()
        neon_cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public' AND table_type='BASE TABLE';
        """)
        tables = [row[0] for row in neon_cursor.fetchall()]
        logging.info(f"Found {len(tables)} tables: {tables}")

    except Exception as e:
        logging.critical(f"Failed to connect to Neon: {e}")
        return

    try:
        sf_conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    except Exception as e:
        logging.critical(f"Failed to connect to Snowflake: {e}")
        neon_cursor.close()
        neon_conn.close()
        return

    # Migrate all tables
    for table in tables:
        migrate_table(neon_cursor, sf_conn, table)

    # Cleanup
    neon_cursor.close()
    neon_conn.close()
    sf_conn.close()
    logging.info("Migration complete. All connections closed.")

# Entry point
if __name__ == "__main__":
    main()
