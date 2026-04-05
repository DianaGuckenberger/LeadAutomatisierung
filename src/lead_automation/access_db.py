from __future__ import annotations

from pathlib import Path

import pyodbc

from .config import get_access_driver


def get_access_connection(path: Path) -> pyodbc.Connection:
    if not path.exists():
        raise FileNotFoundError(
            f"Access-Datenbankdatei nicht gefunden: {path}. Bitte lege die Datei in Access an und aktualisiere config.ini."
        )

    connection_string = f"DRIVER={{{get_access_driver()}}};DBQ={path};"
    return pyodbc.connect(connection_string, autocommit=True)


def table_exists(connection: pyodbc.Connection, table_name: str) -> bool:
    cursor = connection.cursor()
    result = cursor.tables(table=table_name, tableType="TABLE")
    return any(True for _ in result)


def ensure_access_table(connection: pyodbc.Connection, table_name: str, create_sql: str) -> None:
    if not table_exists(connection, table_name):
        cursor = connection.cursor()
        cursor.execute(create_sql)
