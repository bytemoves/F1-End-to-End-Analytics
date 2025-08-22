import os
import csv
import psycopg2
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

DATABASE_URL = os.getenv("DATABASE_URL")
CSV_FOLDER_PATH = r"C:\Users\Hp\Downloads\archive\data"


def sanitize_identifier(identifier):
    # Basic sanitization: remove spaces, force lowercase, replace dashes with underscores
    return identifier.strip().replace(" ", "_").replace("-", "_").lower()


def create_tables_from_csv():
    try:
        logging.info("Connecting to the database...")
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        logging.info("Connected to the database successfully")

        logging.info(f"Scanning for CSV files in folder: {CSV_FOLDER_PATH}")
        csv_files = [f for f in os.listdir(CSV_FOLDER_PATH) if f.endswith(".csv")]

        if not csv_files:
            logging.warning("No CSV files found in the specified directory.")
            return

        for filename in csv_files:
            table_name = sanitize_identifier(os.path.splitext(filename)[0])
            file_path = os.path.join(CSV_FOLDER_PATH, filename)
            logging.info(f"Processing file: {filename} for table: {table_name}")

            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader)
                columns = [sanitize_identifier(col) for col in header]

            # Build CREATE TABLE statement (all columns as TEXT)
            columns_sql = ", ".join([f'"{col}" TEXT' for col in columns])
            create_table_sql = (
                f'CREATE TABLE IF NOT EXISTS "{table_name}" ({columns_sql});'
            )

            try:
                cur.execute(create_table_sql)
                conn.commit()
                logging.info(f"Table '{table_name}' created or already exists.")
            except Exception as e:
                logging.error(f"Failed to create table {table_name}: {e}")
                conn.rollback()

    except psycopg2.DatabaseError as e:
        logging.critical(f"Database connection failed. Aborting script. Error: {e}")
    except Exception as e:
        logging.critical(f"An unexpected error occurred. Aborting script. Error: {e}")
    finally:
        if "cur" in locals():
            cur.close()
        if "conn" in locals():
            conn.close()
        logging.info("Database connection closed.")
        logging.info("Script finished.")


if __name__ == "__main__":
    create_tables_from_csv()
