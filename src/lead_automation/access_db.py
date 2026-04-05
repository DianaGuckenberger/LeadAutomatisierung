from __future__ import annotations

from pathlib import Path

import pyodbc

from .config import get_access_driver


def get_access_connection(path: Path) -> pyodbc.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        raise FileNotFoundError(
            f"""
            Access-Datenbankdatei nicht gefunden: {path}

            Bitte erstelle eine leere Access-Datenbank (.accdb) mit einem der folgenden Verfahren:
            1. Öffne Access und erstelle eine neue, leere Datenbank
            2. Speichere sie unter dem Pfad: {path}
            3. Für Umlaut-Unterstützung: Stelle sicher, dass die Datenbank als Unicode-Datenbank erstellt wurde
            4. Starte das Skript neu

            Die LeadDatensatz-Tabelle wird dann automatisch erstellt.
            """
        )

    # Einfache Unicode-Verbindung ohne spezielle Kodierung
    connection_string = f"DRIVER={{{get_access_driver()}}};DBQ={path};"

    try:
        # Standard-Verbindung ohne spezielle Unicode-Einstellungen
        connection = pyodbc.connect(connection_string)
        connection.autocommit = False
        return connection
    except pyodbc.Error as e:
        raise pyodbc.Error(f"Verbindungsfehler zur Access-Datenbank: {e}")


def table_exists(connection: pyodbc.Connection, table_name: str) -> bool:
    cursor = connection.cursor()
    result = cursor.tables(table=table_name, tableType="TABLE")
    return any(True for _ in result)


def ensure_access_table(connection: pyodbc.Connection, table_name: str, create_sql: str) -> None:
    if not table_exists(connection, table_name):
        cursor = connection.cursor()
        try:
            cursor.execute(create_sql)
            connection.commit()
        finally:
            cursor.close()
