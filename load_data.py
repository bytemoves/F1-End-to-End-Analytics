import os
import psycopg2
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

DATABASE_URL = os.getenv("DATABASE_URL")

CSV_FOLDER_PATH = r"C:\Users\Hp\Downloads\archive\data"


def upload_data():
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
            table_name = (
                os.path.splitext(filename)[0]
                .strip()
                .replace(" ", "_")
                .replace("-", "_")
                .lower()
            )
            file_path = os.path.join(CSV_FOLDER_PATH, filename)

            logging.info(f"Processing file: {filename} for table: {table_name}")

            try:
                # --- Check if Table Exists ---
                cur.execute(
                    "SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_name = %s);",
                    (table_name,),
                )
                if not cur.fetchone()[0]:
                    logging.warning(
                        f"Table '{table_name}' does not exist. Skipping file {filename}."
                    )
                    continue  # Skip to the next file

                # --- Uploading Data ---
                with open(file_path, "r", encoding="utf-8") as f:
                    next(f)  # Skip header
                    sql_command = f'COPY "{table_name}" FROM STDIN WITH CSV'
                    logging.info(f"Executing COPY command for table '{table_name}'...")
                    cur.copy_expert(sql=sql_command, file=f)

                # Commit the transaction for the current file
                conn.commit()
                logging.info(
                    f"Successfully uploaded and committed data from {filename} to table {table_name}."
                )

            except Exception as e:
                logging.error(
                    f"Failed to process file {filename}. Rolling back transaction. Error: {e}"
                )
                if conn:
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
    upload_data()
