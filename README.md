# Fieldcheck — CSV Data Quality Portal

Fieldcheck is a Django web app for finding and fixing errors in CSV files. Upload a dataset, choose validation rules for each column, correct flagged cells in the browser, and export the cleaned CSV. The original file stays available, and each correction is recorded in a change history.

## Features

- **Column validation** — Apply Required, Unique, Email, and Number checks independently to each column.
- **Record review** — View all records or filter the table to show only rows with validation errors. Each flagged cell shows the reason it failed.
- **Cell editing** — Select a cell, change its value, and save. The portal rechecks the dataset, so fixing a duplicate ID can clear warnings on two records at once.
- **Quality score** — See the percentage of records that pass every active rule.
- **Correction history** — Review the record number, column, previous value, new value, and time of each edit. The interface displays the latest 50 corrections.
- **CSV export** — Download the original file at any time. Export the cleaned version once every record passes the selected rules.

## Tech stack

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Database | SQLite by default, with optional PostgreSQL support |
| CSV processing | Python’s built-in `csv` module |
| Testing | Django test framework |

## Run locally

The following setup uses Python 3.12 and Git.

### 1. Clone the repository

```bash
git clone https://github.com/Rohit-712/csv-data-quality-portal.git
cd csv-data-quality-portal
```

### 2. Set up and start Django

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser. SQLite is created automatically during migration.

## Try the sample

Click **Open sample** to load eight employee records with validation rules already configured. Select **Flagged** to see the four records that need attention.

| Action | Flagged records | Quality score |
|---|---:|---:|
| Open the sample | 4 | 50% |
| Change Leena’s employee ID from `E-104` to `E-105` | 2 | 75% |
| Correct Mira’s email to `mira@example.com` | 1 | 87.5% |
| Set Kabir’s department to `Operations` | 0 | 100% |

The first edit fixes two records because Arjun and Leena originally share `E-104`. Once Leena has a unique ID, both records pass. Open **Correction history** to review the three edits, then choose **Export clean CSV**.

## Using your own CSV

1. Upload a UTF-8, comma-separated file with a header row. Each column needs a distinct, non-empty name.
2. Open **Validation rules**. New uploads start with the Required rule enabled for every column. Adjust the checks to fit your data.
3. Select **Flagged** and click a highlighted cell to correct its value.
4. Export the cleaned CSV when the quality score reaches 100%.

The score measures compliance with the rules you select. For example, the Email rule checks the format of an address. Unique checks are case-sensitive and ignore surrounding whitespace. To require a unique value in every row, enable both **Required** and **Unique**.

## Storage and file size

Each browser session has its own workspace. Use the same browser and keep its session cookie to revisit datasets while the session is active.

The application sets no fixed quota on upload size, row count, column count, or cell length. It processes uploads in memory and stores each dataset in one database record, so practical capacity depends on available memory, the database, and hosting limits. The current design is intended for small datasets and local demos.

## Run the tests

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe manage.py test
```

**macOS or Linux**

```bash
.venv/bin/python manage.py test
```

The six automated tests cover duplicate revalidation, CSV export, session isolation, stale edits, malformed files, sample scores, and a larger CSV upload-and-export workflow.

## Optional PostgreSQL setup

To use PostgreSQL, create a database and a user with permission to create tables in it. Stop the development server, then run the following in PowerShell with your database credentials:

```powershell
.\.venv\Scripts\python.exe -m pip install "psycopg[binary]>=3.1.8,<4"

$env:POSTGRES_DB = "fieldcheck"
$env:POSTGRES_USER = "your_database_user"
$env:POSTGRES_PASSWORD = "your_database_password"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"

.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

These environment variables apply to the current PowerShell session. Running migrations creates the application tables in PostgreSQL. Existing datasets remain in the SQLite database.
