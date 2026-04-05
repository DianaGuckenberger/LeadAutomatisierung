from __future__ import annotations

from pathlib import Path
import shutil

from .access_db import get_access_connection, ensure_access_table
from .config import get_folder
from .parser import parse_email

DEFAULT_KEYWORDS = [
    ("channel", "Instagram", "contains", "Instagram"),
    ("channel", "LinkedIn", "contains", "LinkedIn"),
    ("channel", "Facebook", "contains", "Facebook"),
    ("channel", "X", "contains", "X"),
    ("channel", "Whatsapp", "contains", "Whatsapp"),
    ("channel", "E-Mail", "contains", "E-Mail"),
    ("name", "Name:", "after_keyword", ""),
    ("name", "Vorname:", "after_keyword", ""),
    ("name", "Nachname:", "after_keyword", ""),
    ("email", "E-Mail:", "after_keyword", ""),
    ("email", "Email:", "after_keyword", ""),
]


def ensure_keyword_database(path: Path) -> None:
    connection = get_access_connection(path)
    create_sql = """
        CREATE TABLE extraction_keywords (
            id AUTOINCREMENT PRIMARY KEY,
            field TEXT(255),
            keyword TEXT(255),
            extract_type TEXT(255),
            normalize TEXT(255)
        )
        """
    ensure_access_table(connection, "extraction_keywords", create_sql)
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM extraction_keywords")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO extraction_keywords (field, keyword, extract_type, normalize) VALUES (?, ?, ?, ?)",
            DEFAULT_KEYWORDS,
        )
    connection.close()


def load_keyword_definitions(path: Path) -> list[tuple[str, str, str, str]]:
    connection = get_access_connection(path)
    cursor = connection.cursor()
    cursor.execute("SELECT field, keyword, extract_type, normalize FROM extraction_keywords")
    definitions = cursor.fetchall()
    connection.close()
    return definitions


def ensure_database(path: Path) -> None:
    connection = get_access_connection(path)
    create_sql = """
        CREATE TABLE leads (
            id AUTOINCREMENT PRIMARY KEY,
            name TEXT(255),
            email TEXT(255),
            channel TEXT(255),
            subject TEXT(255),
            sender TEXT(255),
            body MEMO,
            raw_filename TEXT(255)
        )
        """
    ensure_access_table(connection, "leads", create_sql)
    connection.close()


def save_lead(path: Path, lead: dict[str, str]) -> None:
    connection = get_access_connection(path)
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO leads (name, email, channel, subject, sender, body, raw_filename) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            lead["name"],
            lead["email"],
            lead["channel"],
            lead["subject"],
            lead["sender"],
            lead["body"],
            lead.get("raw_filename", ""),
        ),
    )
    connection.close()


def process_folder() -> None:
    input_folder = get_folder(Path("config.ini"), "folders", "input_folder", r"C:\Cloud\Leads\Eingang")
    archive_folder = get_folder(Path("config.ini"), "folders", "archive_folder", r"C:\Cloud\Leads\Bearbeitet")
    lead_db_path = get_folder(Path("config.ini"), "folders", "lead_database_file", "leads.accdb")
    keyword_db_path = get_folder(Path("config.ini"), "folders", "keyword_database_file", "keywords.accdb")

    input_folder.mkdir(parents=True, exist_ok=True)
    archive_folder.mkdir(parents=True, exist_ok=True)

    ensure_database(lead_db_path)
    ensure_keyword_database(keyword_db_path)
    keyword_definitions = load_keyword_definitions(keyword_db_path)

    files_processed = 0
    for file_path in input_folder.iterdir():
        if file_path.is_file() and file_path.suffix.lower() == ".eml":
            print(f"Verarbeite: {file_path.name}")
            lead = parse_email(file_path, keyword_definitions)
            lead["raw_filename"] = file_path.name
            save_lead(lead_db_path, lead)
            shutil.move(str(file_path), archive_folder / file_path.name)
            files_processed += 1

    print(f"Fertig. {files_processed} Datei(en) verarbeitet.")
