import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "calculator.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

def init_db(db_path=DB_PATH, schema_path=SCHEMA_PATH):
    """Initializes the database using the schema.sql file."""
    conn = sqlite3.connect(db_path)
    try:
        with open(schema_path, 'r') as f:
            schema_ddl = f.read()
        conn.executescript(schema_ddl)
        conn.commit()
        print(f"Database successfully initialized at {db_path}.")
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise e
    finally:
        conn.close()

def insert_calculation(value_a, value_b, operation, result, db_path=DB_PATH):
    """Inserts a calculation record into the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO basic_calculations (value_a, value_b, operation, result)
            VALUES (?, ?, ?, ?)
            """,
            (float(value_a), float(value_b), operation, float(result) if result is not None else None)
        )
        conn.commit()
        print(f"Recorded in DB: {value_a} {operation} {value_b} = {result}")
    except Exception as e:
        print(f"Error inserting calculation: {e}")
        raise e
    finally:
        conn.close()

if __name__ == "__main__":
    # Can be run directly to initialize the database
    init_db()

