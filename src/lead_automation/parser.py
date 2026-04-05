from __future__ import annotations

import re
from email import policy
from email.parser import BytesParser
from pathlib import Path

EMAIL_PATTERN = re.compile(r"[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}")
NAME_PATTERN = re.compile(r"(?:Name|Vorname|Nachname)[:\s]+([A-Za-zÄÖÜäöüß\- ]+)", re.IGNORECASE)
CHANNEL_PATTERN = re.compile(r"(Instagram|LinkedIn|Facebook|X|Whatsapp|E-Mail)", re.IGNORECASE)


def extract_email(text: str) -> str | None:
    match = EMAIL_PATTERN.search(text)
    return match.group(0).strip() if match else None


def extract_name(text: str) -> str | None:
    match = NAME_PATTERN.search(text)
    return match.group(1).strip() if match else None


def extract_channel(text: str) -> str | None:
    match = CHANNEL_PATTERN.search(text)
    return match.group(1).strip() if match else None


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
