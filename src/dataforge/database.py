from pathlib import Path
import sqlite3
import json


def connect_database(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database(db_path):
    connection = connect_database(db_path)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_file TEXT NOT NULL,
                imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                record_count INTEGER NOT NULL
                    CHECK (record_count >= 0)
            );

            CREATE TABLE IF NOT EXISTS records (
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_id INTEGER NOT NULL,
                row_number INTEGER NOT NULL,
                data_json TEXT NOT NULL,

                FOREIGN KEY (dataset_id)
                    REFERENCES datasets(id)
                    ON DELETE CASCADE,
                
                UNIQUE (dataset_id, row_number)
            );

            CREATE INDEX IF NOT EXISTS idx_records_dataset
            ON records(dataset_id);
        """)
    finally:
        connection.close()


def save_dataset(db_path, source_file, records):
    if not isinstance(source_file, (str, Path)):
        raise TypeError("source_file must be a string or Path.")

    if not str(source_file).strip():
        raise ValueError("source_file cannot be empty.")

    if not isinstance(records, list):
        raise TypeError("records must be a list.")

    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise TypeError(
                f"Record at row {index} must be a dictionary."
            )

    try:
        serialized_records = [
            json.dumps(record, allow_nan=False)
            for record in records
        ]
    except (TypeError, ValueError) as error:
        raise ValueError(
            "Records contain values that cannot be serialized to JSON."
        ) from error

    initialize_database(db_path)
    connection = connect_database(db_path)

    try:
        cursor = connection.execute(
            """
            INSERT INTO datasets (source_file, record_count)
            VALUES (?, ?)
            """,
            (str(source_file), len(records))
        )

        dataset_id = cursor.lastrowid

        connection.executemany(
            """
            INSERT INTO records (
                dataset_id,
                row_number,
                data_json
            )
            VALUES (?, ?, ?)
            """,
            [
                (dataset_id, index, serialized_record)
                for index, serialized_record
                in enumerate(serialized_records, start=1)
            ]
        )

        connection.commit()
        return dataset_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_dataset_records(db_path, dataset_id):
    if isinstance(dataset_id, bool) or not isinstance(dataset_id, int):
        raise TypeError("dataset_id must be an integer.")

    if dataset_id <= 0:
        raise ValueError("dataset_id must be positive.")

    connection = connect_database(db_path)

    try:
        rows = connection.execute(
            """
            SELECT data_json
            FROM records
            WHERE dataset_id = ?
            ORDER BY row_number
            """,
            (dataset_id,)
        ).fetchall()

        records = []

        for row_number, row in enumerate(rows, start=1):
            try:
                record = json.loads(row[0])
            except (json.JSONDecodeError, TypeError) as error:
                raise ValueError(
                    f"Corrupted JSON in dataset {dataset_id}, "
                    f"record {row_number}."
                ) from error

            if not isinstance(record, dict):
                raise ValueError(
                    f"Invalid record format in dataset {dataset_id}, "
                    f"record {row_number}."
                )

            records.append(record)

        return records

    finally:
        connection.close()


def list_datasets(db_path):
    connection = connect_database(db_path)

    try:
        rows = connection.execute(
            """
            SELECT id, source_file, imported_at, record_count
            FROM datasets
            ORDER BY id DESC
            """
        ).fetchall()

        return [
            {
                "id": row[0],
                "source_file": row[1],
                "imported_at": row[2],
                "record_count": row[3]
            }
            for row in rows
        ]

    finally:
        connection.close()


def get_dataset(db_path, dataset_id):
    connection = connect_database(db_path)

    try:
        row = connection.execute(
            """
            SELECT id, source_file, imported_at, record_count
            FROM datasets
            WHERE id = ?
            """,
            (dataset_id,)
        ).fetchone()

        if row is None:
            return None

        return {
            "id": row[0],
            "source_file": row[1],
            "imported_at": row[2],
            "record_count": row[3]
        }

    finally:
        connection.close()


def delete_dataset(db_path, dataset_id):
    connection = connect_database(db_path)

    try:
        cursor = connection.execute(
            """
            DELETE FROM datasets
            WHERE id = ?
            """,
            (dataset_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_numeric_summary(db_path, dataset_id, column):
    """Calculate summary statistics for a numeric dataset column."""

    connection = connect_database(db_path)

    try:
        json_path = f"$.{json.dumps(column)}"

        result = connection.execute(
            """
            SELECT
                COUNT(json_extract(data_json, ?)),
                AVG(json_extract(data_json, ?)),
                MIN(json_extract(data_json, ?)),
                MAX(json_extract(data_json, ?))
            FROM records
            WHERE dataset_id = ?
            """,
            (
                json_path,
                json_path,
                json_path,
                json_path,
                dataset_id
            )
        ).fetchone()

        return {
            "count": result[0],
            "average": result[1],
            "minimum": result[2],
            "maximum": result[3]
        }

    finally:
        connection.close()


def get_value_counts(db_path, dataset_id, column):
    """Count occurrences of each non-null value in a column."""

    json_path = f"$.{json.dumps(column)}"

    connection = connect_database(db_path)

    try:
        rows = connection.execute(
            """
            SELECT
                json_extract(data_json, ?) AS value,
                COUNT(*) AS record_count
            FROM records
            WHERE dataset_id = ?
              AND json_type(data_json, ?) IS NOT NULL
              AND json_type(data_json, ?) != 'null'
            GROUP BY value
            ORDER BY record_count DESC, value ASC
            """,
            (json_path, dataset_id, json_path, json_path)
        ).fetchall()

        return [
            {
                "value": row[0],
                "count": row[1]
            }
            for row in rows
        ]

    finally:
        connection.close()


def is_numeric_value(value):
    """Return True if a value represents a finite number."""

    import math

    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def summarize_dataset(db_path, dataset_id):
    """Generate a summary of every column in a dataset."""

    records = get_dataset_records(db_path, dataset_id)

    if not records:
        return {
            "dataset_id": dataset_id,
            "record_count": 0,
            "columns": {}
        }

    columns = {}

    for column in records[0].keys():
        values = [
            record.get(column)
            for record in records
            if record.get(column) is not None
        ]

        column_summary = {
            "non_null_count": len(values),
            "missing_count": len(records) - len(values),
            "unique_count": len(set(str(value) for value in values))
        }

        if values and all(
            not isinstance(value, bool)
            and is_numeric_value(value)
            for value in values
        ):
            column_summary["type"] = "numeric"
            column_summary["numeric_summary"] = get_numeric_summary(
                db_path,
                dataset_id,
                column
            )
        else:
            column_summary["type"] = "categorical"
            column_summary["value_counts"] = get_value_counts(
                db_path,
                dataset_id,
                column
            )

        columns[column] = column_summary

    return {
        "dataset_id": dataset_id,
        "record_count": len(records),
        "columns": columns
    }