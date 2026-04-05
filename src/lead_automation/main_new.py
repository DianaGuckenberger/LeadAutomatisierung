from __future__ import annotations

from pathlib import Path
import shutil
from datetime import datetime
import sqlite3

from .database import get_connection, table_exists, ensure_table
from .config import get_folder
from .parser import parse_email


def ensure_keyword_database(path: Path) -> None:
    """Erstelle nur die Tabelle, verwende die vom Benutzer in der DB eingetragenen Keywords."""
    connection = get_connection(path)
    cursor = None
    try:
        create_sql = """
            CREATE TABLE extraction_keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                field TEXT,
                keyword TEXT,
                extract_type TEXT,
                normalize TEXT
            )
            """
        ensure_table(connection, "extraction_keywords", create_sql)
    finally:
        if cursor:
            cursor.close()
        connection.close()


def load_keyword_definitions(path: Path) -> list[tuple[str, str, str, str]]:
    connection = get_connection(path)
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT field, keyword, extract_type, normalize FROM extraction_keywords")
        definitions = cursor.fetchall()
        return definitions
    finally:
        if cursor:
            cursor.close()
        connection.close()


def ensure_database(path: Path) -> None:
    connection = get_connection(path)
    try:
        if not table_exists(connection, "LeadDatensatz"):
            create_sql = """
                CREATE TABLE LeadDatensatz (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    Name TEXT,
                    Vorname TEXT,
                    Anschrift TEXT,
                    PLZ TEXT,
                    Ort TEXT,
                    Telefonnummer TEXT,
                    Mobilnummer TEXT,
                    Emailadresse TEXT,
                    Versicherungsfrage TEXT,
                    Eingangsdatum DATETIME,
                    Bearbeiter TEXT,
                    Kommentar TEXT,
                    Anlagen BLOB
                )
                """
            ensure_table(connection, "LeadDatensatz", create_sql)
    finally:
        connection.close()


def save_lead(path: Path, lead: dict) -> None:
    connection = get_connection(path)
    cursor = connection.cursor()

    # Bestimme DB-Typ für korrekte Syntax
    is_sqlite = isinstance(connection, sqlite3.Connection)

    try:
        # Versuche INSERT mit allen Feldern
        if is_sqlite:
            cursor.execute(
                """INSERT INTO LeadDatensatz
                (Name, Vorname, Anschrift, PLZ, Ort, Telefonnummer, Mobilnummer, Emailadresse, Versicherungsfrage, Eingangsdatum)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    lead.get("name", ""),
                    lead.get("vorname", ""),
                    lead.get("anschrift", ""),
                    lead.get("plz", ""),
                    lead.get("ort", ""),
                    lead.get("telefonnummer", ""),
                    lead.get("mobilnummer", ""),
                    lead.get("email", ""),
                    lead.get("versicherungsfrage", ""),
                    datetime.now(),
                ),
            )
        else:  # Access
            cursor.execute(
                """INSERT INTO LeadDatensatz
                ([Name], [Vorname], [Anschrift], [PLZ], [Ort], [Telefonnummer], [Mobilnummer], [Emailadresse], [Versicherungsfrage], [Eingangsdatum])
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    lead.get("name", ""),
                    lead.get("vorname", ""),
                    lead.get("anschrift", ""),
                    lead.get("plz", ""),
                    lead.get("ort", ""),
                    lead.get("telefonnummer", ""),
                    lead.get("mobilnummer", ""),
                    lead.get("email", ""),
                    lead.get("versicherungsfrage", ""),
                    datetime.now(),
                ),
            )
        connection.commit()
    except Exception as e:
        print(f"Fehler beim Einfügen: {e}")
        # Fallback: Versuche mit minimalen Feldern
        try:
            if is_sqlite:
                cursor.execute(
                    """INSERT INTO LeadDatensatz (Name, Vorname, Emailadresse, Eingangsdatum)
                    VALUES (?, ?, ?, ?)""",
                    (
                        lead.get("name", ""),
                        lead.get("vorname", ""),
                        lead.get("email", ""),
                        datetime.now(),
                    ),
                )
            else:  # Access
                cursor.execute(
                    """INSERT INTO LeadDatensatz ([Name], [Vorname], [Emailadresse], [Eingangsdatum])
                    VALUES (?, ?, ?, ?)""",
                    (
                        lead.get("name", ""),
                        lead.get("vorname", ""),
                        lead.get("email", ""),
                        datetime.now(),
                    ),
                )
            connection.commit()
        except Exception as e2:
            print(f"Fallback-Fehler: {e2}")
    finally:
        cursor.close()
        connection.close()


def process_folder() -> None:
    input_folder = get_folder(Path("config.ini"), "folders", "input_folder", r"C:\Cloud\Leads\Eingang")
    archive_folder = get_folder(Path("config.ini"), "folders", "archive_folder", r"C:\Cloud\Leads\Bearbeitet")
    lead_db_path = get_folder(Path("config.ini"), "folders", "lead_database_file", "leads.db")
    keyword_db_path = get_folder(Path("config.ini"), "folders", "keyword_database_file", "keywords.db")

    input_folder.mkdir(parents=True, exist_ok=True)
    archive_folder.mkdir(parents=True, exist_ok=True)

    ensure_database(lead_db_path)
    ensure_keyword_database(keyword_db_path)
    keyword_definitions = load_keyword_definitions(keyword_db_path)

    print(f"\nGeladene Keywords: {len(keyword_definitions)} Definitionen")
    for field, keyword, extract_type, normalize in keyword_definitions:
        print(f"  - Feld: {field:20} | Keyword: {keyword:30} | Typ: {extract_type:20} | Norm: {normalize}")
    print()

    files_processed = 0
    for file_path in input_folder.iterdir():
        if file_path.is_file() and file_path.suffix.lower() == ".eml":
            print(f"Verarbeite: {file_path.name}")
            lead = parse_email(file_path, keyword_definitions)
            lead["dateiname"] = file_path.name

            with open(file_path, "rb") as f:
                lead["attachment"] = f.read()

            save_lead(lead_db_path, lead)
            shutil.move(str(file_path), archive_folder / file_path.name)
            files_processed += 1

    print(f"Fertig. {files_processed} Datei(en) verarbeitet.")