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


load_dotenv()

DB_URL = os.getenv("DB_URL")
SNOWFLAKE_CONFIG = {
    "user": os.getenv("SNOWFLAKE_USER"),
    "password": os.getenv("SNOWFLAKE_PASSWORD"),
    "account": os.getenv("SNOWFLAKE_ACCOUNT"),
    "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
    "database": os.getenv("SNOWFLAKE_DATABASE"),
    "schema": os.getenv("SNOWFLAKE_SCHEMA")
}


# def map_dtype(dtype):
#     if pd.api.types.is_integer_dtype(dtype):
#         return "NUMBER"
#     elif pd.api.types.is_float_dtype(dtype):
#         return "FLOAT"
#     elif pd.api.types.is_datetime64_any_dtype(dtype):
#         return "TIMESTAMP_NTZ"
#     else:
#         return "TEXT"


def migrate_table(db_cursor, sf_conn, table_name):
    logging.info(f"migrating table: {table_name}")

    try:
        
        db_cursor.execute(f'SELECT * FROM "{table_name}"')
        col_names = [desc[0] for desc in db_cursor.description]
        rows = db_cursor.fetchall()
        df = pd.DataFrame(rows, columns=col_names)

        col_defs = [f'"{col}" {map_dtype(dtype)}' for col, dtype in zip(df.columns, df.dtypes)]
        ddl = f'CREATE OR REPLACE TABLE "{table_name.upper()}" ({", ".join(col_defs)});'

        with sf_conn.cursor() as sf_cursor:
            sf_cursor.execute(ddl)

        success, nchunks, nrows, _ = write_pandas(
            conn=sf_conn,
            df=df,
            table_name=table_name.upper(),
            schema=SNOWFLAKE_CONFIG['schema']
        )

        logging.info(f"Uploaded {nrows} rows into {table_name.upper()}")

    except Exception as e:
        logging.error(f"Failed to migrate table '{table_name}': {e}")

def main():
    logging.info("Starting db to Snowflake migration...")

    try:
        db_conn = psycopg2.connect(DB_URL)
        db_cursor = db_conn.cursor()
        db_cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public' AND table_type='BASE TABLE';
        """)
        tables = [row[0] for row in db_cursor.fetchall()]
        logging.info(f"Found {len(tables)} tables: {tables}")

    except Exception as e:
        logging.critical(f"Failed to connect to db: {e}")
        return

    try:
        sf_conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    except Exception as e:
        logging.critical(f"Failed to connect to Snowflake: {e}")
        db_cursor.close()
        db_conn.close()
        return

    for table in tables:
        migrate_table(db_cursor, sf_conn, table)

    db_cursor.close()
    db_conn.close()
    sf_conn.close()
    logging.info("Migration complete. All connections closed.")

if __name__ == "__main__":
    main()
