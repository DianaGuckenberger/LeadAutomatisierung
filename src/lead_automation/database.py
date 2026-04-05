#!/usr/bin/env python3
"""
Datenbank-Modul für Access-Datenbanken
"""

from pathlib import Path
import pyodbc
from .config import get_access_driver

def get_connection(path: Path) -> pyodbc.Connection:
    """Erstelle eine Access-Verbindung"""
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        raise FileNotFoundError(
            f"""
            Access-Datenbankdatei nicht gefunden: {path}

            Bitte erstelle eine leere Access-Datenbank (.accdb) mit einem der folgenden Verfahren:
            1. Öffne Access und erstelle eine neue, leere Datenbank
            2. Speichere sie unter dem Pfad: {path}
            3. Starte das Skript neu

            Die LeadDatensatz-Tabelle wird dann automatisch erstellt.
            """
        )

    connection_string = f"DRIVER={{{get_access_driver()}}};DBQ={path};"
    connection = pyodbc.connect(connection_string)
    connection.autocommit = False
    return connection

def table_exists(connection, table_name: str) -> bool:
    """Überprüfe, ob eine Tabelle existiert"""
    cursor = connection.cursor()
    try:
        cursor.tables(table=table_name, tableType="TABLE")
        return len(cursor.fetchall()) > 0
    except:
        return False

def ensure_table(connection, table_name: str, create_sql: str):
    """Erstelle eine Tabelle, falls sie nicht existiert"""
    if table_exists(connection, table_name):
        return  # Table already exists
    
    cursor = connection.cursor()
    cursor.execute(create_sql)
    connection.commit()
    cursor.close()