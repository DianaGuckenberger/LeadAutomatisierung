#!/usr/bin/env python3
"""Test script to check if Umlauts are stored correctly in SQLite database"""

import sqlite3
from pathlib import Path

def check_umlaute():
    """Überprüfe, ob Umlaute korrekt in der Datenbank gespeichert wurden"""
    db_path = Path(r"D:\Automatisierungen\TestAutomatisierung\LeadDatabase\leads.db")

    if not db_path.exists():
        print("❌ Datenbank existiert nicht!")
        return

    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    try:
        # Hole alle Einträge
        cursor.execute("SELECT id, Name, Vorname, Anschrift, PLZ, Ort, Telefonnummer, Mobilnummer, Emailadresse, Versicherungsfrage FROM LeadDatensatz")
        rows = cursor.fetchall()

        print(f"📋 Gefundene Datensätze: {len(rows)}")
        print()

        for i, row in enumerate(rows, 1):
            id_val, name, vorname, anschrift, plz, ort, telefon, mobil, email, versicherung = row
            print(f"Datensatz {i}:")
            print(f"   ID: {id_val}")
            print(f"   Name: {name}")
            print(f"   Vorname: {vorname}")
            print(f"   Anschrift: {anschrift}")
            print(f"   PLZ: {plz}")
            print(f"   Ort: {ort}")
            print(f"   Telefon: {telefon}")
            print(f"   Mobil: {mobil}")
            print(f"   Email: {email}")
            print(f"   Versicherung: {versicherung}")
            print()

            # Überprüfe auf Umlaute
            all_text = ' '.join(str(field) for field in row[1:] if field)  # Skip ID
            has_umlaute = any(char in all_text for char in ['ä', 'ö', 'ü', 'Ä', 'Ö', 'Ü', 'ß'])
            if has_umlaute:
                print("✅ Umlaute wurden erfolgreich gespeichert!")
            else:
                print("⚠️  Keine Umlaute im aktuellen Datensatz gefunden")
            print("-" * 50)

    except Exception as e:
        print(f"❌ Fehler beim Lesen der Datenbank: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    check_umlaute()