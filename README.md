# Lead Automatisierung

Dieses Projekt enthält einen Beispiel-Workflow zur Verarbeitung von eingehenden Lead-E-Mails aus einem Cloud-Ordner.

## Struktur

- `run.py` - Projekt-Entrypoint für das Lead-Automation-Skript.
- `src/lead_automation/` - Python-Paket mit Konfiguration, Access-Datenbank und E-Mail-Parser.
- `.vscode/` - VS Code-Konfiguration für Start und Tasks.
- `.gitignore` - Ausschluss von lokalen Artefakten.
- `requirements.txt` - Python-Abhängigkeiten.

## Voraussetzungen

- Python 3.10 oder neuer
- `pyodbc` installiert (`pip install pyodbc`)
- Microsoft Access ODBC-Treiber installiert
- Vorhandene Access-Dateien für Leads und Keywords oder manuell erstellte leere `.accdb`-Dateien

## Verwendung

1. Öffne das Projekt in VS Code.
2. Erstelle eine virtuelle Umgebung (optional, aber empfohlen):
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Passe die Pfade in `config.ini` an:
   - `input_folder`
   - `archive_folder`
   - `lead_database_file`
   - `keyword_database_file`
4. Starte das Skript:
   ```bash
   python run.py
   ```

## Nächste Schritte

- Integration mit OneDrive / SharePoint / Google Drive
- Erweiterung der Datenerfassung für Social-Media-Kanäle
- Speicherung in einer zentralen Datenbank wie PostgreSQL oder MySQL

## Access-Datenbanken

Das Projekt verwendet jetzt Access als Speicher:

- `lead_database_file` ist die Access-Datei für die Lead-Datensätze.
- `keyword_database_file` ist die Access-Datei für die Schlüsselwörter zur Datenerfassung.

Stelle sicher, dass beide `.accdb`-Dateien existieren, bevor du das Skript startest. Das Skript erzeugt die benötigten Tabellen automatisch.

Wenn der Treiber auf deinem System anders heißt, passe den Wert `driver` im Abschnitt `[access]` in `config.ini` an.

## Keyword-Datenbank

Das Skript liest die Schlüsselwörter zur E-Mail-Entschlüsselung aus der zweiten SQLite-Datenbank, die in `config.ini` als `keyword_database_file` angegeben ist.

- Die Datenbank wird beim ersten Start automatisch angelegt.
- Standardmäßig enthält sie Begriffe wie `Instagram`, `LinkedIn`, `Name:` oder `E-Mail:`.
- Du kannst die Tabelle `extraction_keywords` in `keywords.db` anpassen, um zusätzliche Felder und Schlüsselwörter hinzuzufügen.

Beispiel zum Hinzufügen eines neuen Kanals:

```sql
INSERT INTO extraction_keywords (field, keyword, extract_type, normalize)
VALUES ('channel', 'TikTok', 'contains', 'TikTok');
```
