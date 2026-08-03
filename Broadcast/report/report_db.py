"""
report/report_db.py
-------------------
Database helper functions for the Report feature.
Reads from the `basic_calculations` table to provide:
  - get_operation_counts()  → dict of operation → count
  - get_all_calculations()  → list of all row dicts (newest first)
"""

import os
import sqlite3

# Resolve the DB path relative to the project root (one level up from this file)
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(_PROJECT_ROOT, "calculator.db")


def get_operation_counts(db_path=DB_PATH):
    """Returns the count of each arithmetic operation performed (successful only).

    Returns:
        dict: e.g. {'+': 3, '-': 1, '*': 5, '/': 2}
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT operation, COUNT(*) AS count
            FROM basic_calculations
            WHERE result IS NOT NULL
            GROUP BY operation
            """
        )
        rows = cursor.fetchall()
        # Default all operations to 0
        counts = {'+': 0, '-': 0, '*': 0, '/': 0}
        for op, count in rows:
            if op in counts:
                counts[op] = count
        return counts
    except Exception as e:
        print(f"[report_db] Error fetching operation counts: {e}")
        raise
    finally:
        conn.close()


def get_all_calculations(db_path=DB_PATH):
    """Returns every row from basic_calculations, ordered newest first.

    Returns:
        list[dict]: Each dict has keys: id, value_a, value_b, operation, result, timestamp
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row   # allows column-name access
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT id, value_a, value_b, operation, result, timestamp
            FROM basic_calculations
            ORDER BY id DESC
            """
        )
        rows = cursor.fetchall()
        return [
            {
                'id':        row['id'],
                'value_a':   row['value_a'],
                'value_b':   row['value_b'],
                'operation': row['operation'],
                'result':    row['result'],
                'timestamp': row['timestamp'],
            }
            for row in rows
        ]
    except Exception as e:
        print(f"[report_db] Error fetching calculations: {e}")
        raise
    finally:
        conn.close()
