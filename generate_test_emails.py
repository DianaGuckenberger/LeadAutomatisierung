#!/usr/bin/env python3
"""Generate 30 test emails with Umlauts for lead automation testing"""

import os
from pathlib import Path
from datetime import datetime
import random

# Ensure the input folder exists
input_folder = Path(r"D:\Automatisierungen\TestAutomatisierung\EmailIn")
input_folder.mkdir(parents=True, exist_ok=True)

# Sample data for generating emails
first_names = ["Anna", "Michael", "Jürgen", "Thomas", "Sarah", "Daniel", "Lisa", "Markus", "Nina", "Stefan",
               "Katrin", "Andreas", "Melanie", "Christian", "Sandra", "Oliver", "Petra", "Alexander", "Claudia", "Florian",
               "Björk", "François", "José", "Günther", "Häuser", "König", "Möller", "Schüler", "Zürich", "Åke",
               "Björn", "François", "José", "Günther", "Häuser", "König", "Möller", "Schüler", "Zürich", "Åke"]

last_names = ["Müller", "Schmidt", "Bauer", "Wagner", "Becker", "Hoffmann", "Schäfer", "Koch", "Richter", "Klein",
              "Wolf", "Schröder", "Neumann", "Schwarz", "Zimmermann", "Braun", "Krüger", "Hofmann", "Hartmann", "Lange",
              "Björk", "François", "José", "Günther", "Häuser", "König", "Möller", "Schüler", "Zürich", "Åke",
              "Köhl", "März", "Süss", "Grüner", "Blüm", "Rössler", "Füss", "Strässer", "Büss", "Hüss"]

cities = ["München", "Berlin", "Hamburg", "Köln", "Frankfurt", "Stuttgart", "Düsseldorf", "Dortmund", "Essen", "Leipzig",
          "Dresden", "Hannover", "Nürnberg", "Duisburg", "Bochum", "Wuppertal", "Bielefeld", "Bonn", "Münster", "Karlsruhe",
          "Göttingen", "Freiburg", "Heidelberg", "Ulm", "Paderborn", "Kassel", "Oldenburg", "Osnabrück", "Lübeck", "Bremen"]

platforms = ["LinkedIn", "Instagram", "TikTok"]

# Email templates for different platforms
email_templates = {
    "LinkedIn": """From: {sender_email}
To: kontakt@agentur.de
Subject: Kontaktanfrage von LinkedIn
Date: {date}

Guten Tag,

ich habe euch auf LinkedIn gefunden und bin an euren Leistungen interessiert.

Personenname: {full_name}
First Name: {vorname}
Last Name: {name}
Adresse: {anschrift}
PLZ-Code: {plz}
Gemeinde: {ort}
Phone: {telefon}
Mobile: {mobil}
Kontakt-E-Mail: {email}
Versicherungswunsch: {versicherung}
Quellkanal: LinkedIn

Könnt ihr mir mehr Informationen zukommen lassen?

Beste Grüße
{vorname}
""",

    "Instagram": """From: {sender_email}
To: kontakt@agentur.de
Subject: Kontaktanfrage von Instagram
Date: {date}

Hallo,

ich folge euch auf Instagram und eure Posts haben mich überzeugt.

Personenname: {full_name}
First Name: {vorname}
Last Name: {name}
Adresse: {anschrift}
PLZ-Code: {plz}
Gemeinde: {ort}
Phone: {telefon}
Mobile: {mobil}
Kontakt-E-Mail: {email}
Versicherungswunsch: {versicherung}
Quellkanal: Instagram

Ich würde gerne mehr über eure Dienstleistungen erfahren.

Viele Grüße
{vorname}
""",

    "TikTok": """From: {sender_email}
To: kontakt@agentur.de
Subject: Kontaktanfrage von TikTok
Date: {date}

Hey,

eure TikToks sind super! Ich bin interessiert.

Personenname: {full_name}
First Name: {vorname}
Last Name: {name}
Adresse: {anschrift}
PLZ-Code: {plz}
Gemeinde: {ort}
Phone: {telefon}
Mobile: {mobil}
Kontakt-E-Mail: {email}
Versicherungswunsch: {versicherung}
Quellkanal: TikTok

Schreibt mir bitte mehr Infos!

LG
{vorname}
"""
}

def generate_random_data():
    """Generate random lead data with Umlauts"""
    vorname = random.choice(first_names)
    name = random.choice(last_names)
    full_name = f"{vorname} {name}"
    anschrift = f"Musterstraße {random.randint(1, 100)}"
    plz = f"{random.randint(10000, 99999)}"
    ort = random.choice(cities)
    telefon = f"0{random.randint(100, 999)} {random.randint(100000, 999999)}"
    mobil = f"017{random.randint(10000000, 99999999)}"
    email = f"{vorname.lower()}.{name.lower()}@example.com"
    versicherung = random.choice([
        "Kfz-Versicherung",
        "Haftpflichtversicherung",
        "Berufshaftpflicht",
        "Betriebshaftpflicht",
        "Rechtsschutzversicherung",
        "Unfallversicherung"
    ])

    return {
        'vorname': vorname,
        'name': name,
        'full_name': full_name,
        'anschrift': anschrift,
        'plz': plz,
        'ort': ort,
        'telefon': telefon,
        'mobil': mobil,
        'email': email,
        'versicherung': versicherung
    }

def create_email_file(index, platform):
    """Create a single email file"""
    data = generate_random_data()
    template = email_templates[platform]

    # Generate sender email
    sender_email = f"{data['vorname'].lower()}.{data['name'].lower()}@{platform.lower()}.com"

    # Format the email content
    email_content = template.format(
        date=datetime.now().strftime("Sat, %d %b %Y %H:%M:%S +0200"),
        sender_email=sender_email,
        **data
    )

    # Create filename
    filename = f"test_lead_{index:02d}_{platform.lower()}.eml"
    filepath = input_folder / filename

    # Write the email file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(email_content)

    print(f"Created: {filename}")

def main():
    """Generate 30 test emails"""
    print(f"Generating 30 test emails in {input_folder}")

    for i in range(1, 31):
        # Rotate through platforms
        platform = platforms[(i-1) % len(platforms)]
        create_email_file(i, platform)

    print(f"\n✅ Successfully created 30 test emails with Umlauts!")
    print(f"📁 Location: {input_folder}")

if __name__ == "__main__":
    main()