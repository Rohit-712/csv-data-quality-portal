# Fieldcheck · CSV Data Quality Portal

A Django full-stack project for uploading, reviewing and correcting tabular data. Each browser session gets a private workspace. Keep the same browser and cookies to revisit datasets. SQLite works out of the box. PostgreSQL configuration is included.

## Run locally on Windows

Install Python 3.12 or later supported by Django 5.2. Extract the ZIP, open PowerShell in the folder containing manage.py, and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/. On macOS or Linux, create the environment with python3 and use .venv/bin/python for the remaining commands.

## Try the sample

Choose **Open sample**. Eight records load with four flagged records and a 50% quality score. Choose **Flagged**. Change Leena's employee ID to E-105. Both duplicate warnings disappear. Correct Mira's email to mira@example.com and set Kabir's department to Operations. The score reaches 100%. Open **Correction history**, then **Export clean CSV**. **Original CSV** always downloads the exact uploaded bytes.

## Behavior

- Accepts UTF-8 comma-separated files, including a UTF-8 BOM, quoted commas, and quoted multiline fields. The app sets no size, record-count, column-count, or field-length quota. Uploads are parsed in memory, and the dataset is stored as one database record. Available memory, database limits and host request limits still apply. Blank lines are skipped. Record numbers count data records starting at one.
- New uploads require a value in every column by default. Enable or disable Required, Unique, Email, and Number independently. Optional blanks pass the other checks. Unique comparisons are case-sensitive and ignore surrounding whitespace. Numbers must be finite.
- The quality score is the percentage of records passing every active rule. Saving any correction revalidates the entire table. Clean export requires all records to pass the selected rules. Exports preserve cell text, including leading zeros.
- The browser UI uses Django templates, CSS, and vanilla JavaScript. The server parses CSV with Python's standard csv module. Rows and rules use JSON fields. The original bytes and correction history are stored in the database.
- Each edit checks the dataset version and writes the updated rows and history within one transaction. Stale submissions receive HTTP 409.
- Designed for small datasets and local portfolio demos. Workspace ownership is tied to the Django session, with no account registration. History retains each saved cell change and displays the latest 50.

## Optional PostgreSQL database

Create a PostgreSQL database and a user with permission to create tables in it. In the same PowerShell window as the run commands:

```powershell
.\.venv\Scripts\python.exe -m pip install "psycopg[binary]>=3.1.8,<4"
$env:POSTGRES_DB = "fieldcheck"
$env:POSTGRES_USER = "fieldcheck"
$env:POSTGRES_PASSWORD = "your-local-password"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

## Tests

Run `.\.venv\Scripts\python.exe manage.py test` on Windows or `.venv/bin/python manage.py test` on macOS/Linux. Tests cover duplicate revalidation, export fidelity, workspace isolation, malformed inputs, sample metrics, and stale edits.
