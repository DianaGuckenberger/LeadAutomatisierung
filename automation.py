from src.lead_automation.main import process_folder


if __name__ == "__main__":
    process_folder()

EMAIL_PATTERN = re.compile(r"[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}")
NAME_PATTERN = re.compile(r"(?:Name|Vorname|Nachname)[:\s]+([A-Za-zÄÖÜäöüß\- ]+)", re.IGNORECASE)
CHANNEL_PATTERN = re.compile(r"(Instagram|LinkedIn|Facebook|X|Whatsapp|E-Mail)", re.IGNORECASE)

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


def get_access_connection(path: Path) -> pyodbc.Connection:
    if not path.exists():
        raise FileNotFoundError(
            f"Access-Datenbankdatei nicht gefunden: {path}. Bitte lege die Datei in Access an und aktualisiere config.ini."
        )

    connection_string = (
        f"DRIVER={{{ACCESS_DRIVER}}};DBQ={path};"
    )
    return pyodbc.connect(connection_string, autocommit=True)


def table_exists(connection: pyodbc.Connection, table_name: str) -> bool:
    cursor = connection.cursor()
    result = cursor.tables(table=table_name, tableType="TABLE")
    return any(True for _ in result)


def ensure_access_table(connection: pyodbc.Connection, table_name: str, create_sql: str) -> None:
    if not table_exists(connection, table_name):
        cursor = connection.cursor()
        cursor.execute(create_sql)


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


def extract_field_by_keyword(text: str, field: str, keyword_definitions: list[tuple[str, str, str, str]]) -> str | None:
    lower_text = text.lower()
    for keyword_field, keyword, extract_type, normalize in keyword_definitions:
        if keyword_field != field:
            continue
        lower_keyword = keyword.lower()
        if extract_type == "contains" and lower_keyword in lower_text:
            return normalize or keyword
        if extract_type == "after_keyword" and lower_keyword in lower_text:
            start = lower_text.find(lower_keyword) + len(lower_keyword)
            value = text[start:].strip()
            if value:
                value = value.splitlines()[0].strip()
                value = value.split(",")[0].split(";")[0].split(".")[0].strip()
                return value
    return None


def parse_email(path: Path, keyword_definitions: list[tuple[str, str, str, str]]) -> dict[str, str]:
    with path.open("rb") as fp:
        message = BytesParser(policy=policy.default).parse(fp)

    subject = message["subject"] or ""
    sender = message["from"] or ""
    body = ""

    if message.is_multipart():
        for part in message.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_content().strip()
                break
        if not body:
            body = message.get_body(preferencelist=("plain", "html")).get_content() or ""
    else:
        body = message.get_content() or ""

    email = (
        extract_email(body)
        or extract_email(sender)
        or extract_email(subject)
        or extract_field_by_keyword(body, "email", keyword_definitions)
    )
    name = (
        extract_field_by_keyword(body, "name", keyword_definitions)
        or extract_name(body)
        or extract_name(subject)
        or ""
    )
    channel = (
        extract_field_by_keyword(body, "channel", keyword_definitions)
        or extract_channel(body)
        or "Unbekannt"
    )

    return {
        "subject": subject,
        "sender": sender,
        "body": body,
        "email": email,
        "name": name,
        "channel": channel,
    }


def extract_email(text: str) -> str | None:
    match = EMAIL_PATTERN.search(text)
    return match.group(0).strip() if match else None


def extract_name(text: str) -> str | None:
    match = NAME_PATTERN.search(text)
    return match.group(1).strip() if match else None


def extract_channel(text: str) -> str | None:
    match = CHANNEL_PATTERN.search(text)
    return match.group(1).strip() if match else None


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
    INPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    ARCHIVE_FOLDER.mkdir(parents=True, exist_ok=True)
    ensure_database(LEAD_DB_PATH)
    ensure_keyword_database(KEYWORD_DB_PATH)
    keyword_definitions = load_keyword_definitions(KEYWORD_DB_PATH)

    files_processed = 0
    for file_path in INPUT_FOLDER.iterdir():
        if file_path.is_file() and file_path.suffix.lower() == ".eml":
            print(f"Verarbeite: {file_path.name}")
            lead = parse_email(file_path, keyword_definitions)
            lead["raw_filename"] = file_path.name
            save_lead(LEAD_DB_PATH, lead)
            shutil.move(str(file_path), ARCHIVE_FOLDER / file_path.name)
            files_processed += 1

    print(f"Fertig. {files_processed} Datei(en) verarbeitet.")


if __name__ == "__main__":
    process_folder()
