# Drive Files Hash

**A lightweight Python utility for cataloging local files and their MD5 hashes in SQLite, with CSV export.**

![Python 3.15+](https://img.shields.io/badge/Python-3.15%2B-3776AB?logo=python&logoColor=white)
![Storage: SQLite](https://img.shields.io/badge/Storage-SQLite-003B57?logo=sqlite&logoColor=white)
![Dependencies: Python standard library](https://img.shields.io/badge/Dependencies-Standard%20library-2E7D32)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Drive Files Hash recursively scans a directory, collects file metadata, computes content hashes, saves the results to a local database, and exports selected fields to a dated CSV file. Use the inventory to explore disk contents, find large files, or identify potential duplicates with SQL.

This project works with local files and mounted drives; it is not a Google Drive integration.

> [!WARNING]
> **Choose your scan folder before running.** `main.py` currently scans `/home`, which can include multiple users' home directories and large directory trees on Linux. Start with a small directory you own, and keep both the database and CSV output outside that directory. There are no automatic exclusions.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Database schema](#database-schema)
- [CSV export](#csv-export)
- [Querying the inventory](#querying-the-inventory)
- [Project structure](#project-structure)
- [How it works](#how-it-works)
- [Limitations and safety](#limitations-and-safety)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Features

- **Recursive discovery:** finds files beneath the selected directory with `pathlib`.
- **File metadata:** records the path, name, extension, and size in bytes.
- **Chunked hashing:** computes MD5 hashes by reading files in 8 KiB chunks, rather than loading each file entirely into memory.
- **SQLite storage:** creates `database/DriveFilesDetails.db` and the inventory table automatically when using `main.py`.
- **Batched writes:** commits records in batches of up to 1,000 files.
- **Unique paths:** uses `INSERT OR IGNORE` to avoid duplicate database rows for the same stored path.
- **UTC timestamps:** records the file's `st_ctime` value and the time each inventory row was prepared, in ISO 8601 format.
- **CSV export:** writes six inventory fields to `Data/<DD-Mon-YYYY>_FileDetails.csv` after scanning.
- **Console feedback:** reports the discovered file count, batch progress, and success or error messages.
- **No third-party runtime dependencies:** uses Python's standard library.

## Requirements

- **Python 3.15 or newer**, with the standard-library `sqlite3` module available.
- Read access to the files you want to scan and write access to the database and CSV output directories.
- Optionally, [uv](https://docs.astral.sh/uv/getting-started/installation/) for environment management.
- Optionally, the `sqlite3` command-line tool or a SQLite database viewer for exploring results.

The project's `.python-version` file pins **Python 3.15**, and both `pyproject.toml` and `uv.lock` require **Python >= 3.15**. `uv` uses the pinned version by default.

## Installation

Clone the repository:

```bash
git clone https://github.com/Soumalya-Mondal/Drive-Files-Hash.git
cd Drive-Files-Hash
```

Choose one environment setup method.

### With uv

```bash
uv sync
```

This prepares the project environment using the Python version selected by `uv`.

### With Python's built-in venv

The following commands are for Linux and macOS. Ensure `python3` is Python 3.15 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No additional packages need to be installed.

## Usage

### 1. Select a directory

In `main.py`, replace the default scan root:

```python
drive_folder_path = Path('/home')
```

For example, to scan your Documents folder:

```python
drive_folder_path = Path.home() / 'Documents'
```

Or choose an explicit absolute path to an existing directory:

```python
drive_folder_path = Path('/path/to/your/folder')
```

The scan directory is configured in the script; there are currently **no command-line options** for changing it. On macOS or Windows, replace `/home` with an appropriate local path before running. Confirm that the selected folder exists, and keep both the database and CSV output directories outside its directory tree.

### 2. Run from the repository root

With `uv`:

```bash
uv run main.py
```

With your virtual environment activated:

```bash
python main.py
```

The output directories are created automatically, with these paths relative to the repository root:

```text
database/DriveFilesDetails.db
Data/<DD-Mon-YYYY>_FileDetails.csv
```

For example, a run on 8 December 2026 writes `Data/08-Dec-2026_FileDetails.csv` with an English month abbreviation. The filename uses the local date when `main.py` initializes its paths; the month abbreviation follows the active locale. Directory names are case-sensitive on Linux: `Data/` and `database/` are different directories.

All output paths are based on the **current working directory**, so run the commands from the repository root. To change the output locations, edit `database_folder_path` and `data_folder_path` in `main.py`.

### 3. Review the result

An illustrative run that discovers 1,250 files prints:

```text
SUCCESS - Table Created Successfully
INFO - Total "1250" Files Present
[0001/0002] - "1000" Files Details Inserted
[0002/0002] - "250" Files Details Inserted
SUCCESS - File Details Inserted Successfully
SUCCESS - "1250" File Details Exported To CSV Successfully
```

Batch counts describe records submitted for insertion, not necessarily newly added rows: existing paths are silently ignored by SQLite. The CSV export count includes every row currently in the database, so it can differ from the number discovered in this run.

### Use the helper functions directly

To choose a scan folder without editing `main.py`, call the helpers from your own script or a Python session started in the repository root:

```python
from datetime import datetime
from pathlib import Path

from supportscripts.createcsvfiles import create_csv_files
from supportscripts.dbtablecreate import db_table_create
from supportscripts.filedetailsinsert import file_details_insert

database_path = Path.cwd() / 'database' / 'DriveFilesDetails.db'
csv_path = Path.cwd() / 'Data' / f"{datetime.now():%d-%b-%Y}_FileDetails.csv"
database_path.parent.mkdir(parents=True, exist_ok=True)
csv_path.parent.mkdir(parents=True, exist_ok=True)

result = db_table_create(database_file_path=str(database_path))
if result['status'] == 'ERROR':
    raise RuntimeError(result['message'])

result = file_details_insert(
    database_file_path=str(database_path),
    scan_folder_path=str(Path.home() / 'Documents'),
)
if result['status'] == 'ERROR':
    raise RuntimeError(result['message'])

result = create_csv_files(
    csv_file_path=str(csv_path),
    database_file_path=str(database_path),
)
if result['status'] == 'ERROR':
    raise RuntimeError(result['message'])

print(result['message'])
```

All three helpers return a dictionary containing `status`, `file_name`, `step`, and `message`. Create the database table before calling the scanner, and create the CSV's parent directory before exporting. Use an absolute scan path for consistent stored paths. You can also call `create_csv_files()` independently to export an existing inventory without rescanning.

## Database schema

The database contains one table: `files_hash_details`.

| Column | Type | Description |
| --- | --- | --- |
| `file_id` | `INTEGER` | Auto-incrementing primary key. |
| `file_path` | `TEXT` | Unique file path, stored as discovered by the scanner. |
| `file_name` | `TEXT` | File name, including its extension. |
| `file_extension` | `TEXT` | Final suffix, including the leading dot, or `unknown` when absent or unavailable. |
| `file_size_in_bytes` | `INTEGER` | Size in bytes; falls back to `0` if the size cannot be read. |
| `file_hash` | `TEXT` | MD5 content hash; falls back to `N/A` if the file cannot be read. |
| `file_created_at` | `TEXT` | File's `stat().st_ctime` converted to a UTC ISO 8601 timestamp; falls back to `N/A` if unavailable. |
| `row_inserted_at` | `TEXT` | UTC timestamp in ISO 8601 format, captured when the inventory row is prepared. |

For a name such as `archive.tar.gz`, only `.gz` is stored as the extension. Despite the name `file_created_at`, `st_ctime` is the **last metadata-change time on Unix-like systems**, not necessarily the file's creation time. Neither timestamp records the file's modification time (`st_mtime`).

## CSV export

`create_csv_files()` reads all rows from `files_hash_details` and writes a header followed by the following columns, in this order:

```csv
file_id,file_name,file_path,file_size_in_bytes,file_hash,file_created_at
```

- `file_extension` and `row_inserted_at` remain available in SQLite but are **not exported**.
- The export includes the **entire stored inventory**, not just files inserted during the latest scan.
- Re-running on the same local date **overwrites** that day's CSV. A run on a different date creates a differently named file, but still exports the same persistent database unless its contents change.
- An empty inventory produces a CSV containing only the header.
- Rows have no explicitly specified sort order. The exporter loads the complete result set into memory before writing it.

## Querying the inventory

If the optional SQLite CLI is installed, open the database with:

```bash
sqlite3 database/DriveFilesDetails.db
```

Run the following queries in the SQLite shell or your preferred database viewer.

### Preview recorded files

```sql
SELECT file_name, file_extension, file_size_in_bytes, file_hash
FROM files_hash_details
ORDER BY file_id
LIMIT 20;
```

### Find the largest files

```sql
SELECT file_path, file_size_in_bytes
FROM files_hash_details
ORDER BY file_size_in_bytes DESC
LIMIT 10;
```

### Find potential duplicate-content groups

```sql
SELECT file_hash, COUNT(*) AS file_count
FROM files_hash_details
WHERE file_hash != 'N/A'
GROUP BY file_hash
HAVING COUNT(*) > 1
ORDER BY file_count DESC;
```

Matching MD5 hashes are useful for identifying candidates, but are not proof that files are identical. Compare the actual files before deleting or replacing anything. The scanner itself does not remove duplicates.

## Project structure

```text
Drive-Files-Hash/
├── main.py                          # Entry point, paths, and scan/export workflow
├── supportscripts/
│   ├── dbtablecreate.py              # Creates the SQLite database table
│   ├── filedetailsinsert.py          # Discovers, hashes, and inserts file records
│   └── createcsvfiles.py             # Exports selected database fields to CSV
├── database/                        # Generated database directory, ignored by Git
│   └── DriveFilesDetails.db
├── Data/                            # Generated CSV directory, not ignored by Git
│   └── <DD-Mon-YYYY>_FileDetails.csv
├── .gitignore                       # Excludes database/ and generated Python files
├── .python-version                  # Project Python version pin
├── pyproject.toml                   # Project metadata and Python requirement
├── uv.lock                          # uv dependency lockfile
├── LICENSE                          # MIT license
└── README.md
```

## How it works

1. **Initialize paths:** `main.py` creates `database/` and `Data/` in the current working directory and selects a date-based CSV filename.
2. **Initialize storage:** `db_table_create()` creates the SQLite database if needed and ensures `files_hash_details` exists.
3. **Discover files:** `file_details_insert()` recursively enumerates the selected folder and builds a list of file paths.
4. **Collect metadata and hashes:** each discovered file is inspected, then read in 8 KiB chunks to calculate its MD5 digest.
5. **Write batches:** records are submitted in groups of up to 1,000 and committed to SQLite; any final partial batch is also committed.
6. **Export the inventory:** `create_csv_files()` fetches selected fields from all stored rows and writes the CSV.

Each helper returns a structured status dictionary, and `main.py` prints success or error messages. A helper returning `ERROR` stops the main workflow with exit code `1`.

## Limitations and safety

- **Existing records are not refreshed.** The table enforces uniqueness on `file_path`, and inserts use `INSERT OR IGNORE`. If a file changes at an already-recorded path, its stored size, hash, and timestamp remain unchanged. Deleted files are not removed from the inventory. Use a separate database for a fresh snapshot.
- **Existing schemas are not migrated.** Table creation uses `CREATE TABLE IF NOT EXISTS`. An older database without `file_created_at` will not gain that column automatically; use a new database or migrate a backed-up copy before running the current scripts.
- **MD5 is not suitable for security-sensitive verification.** It is collision-prone; do not use this inventory to establish authenticity or defend against deliberate tampering.
- **Scanning and export are not fully streaming.** Discovery stores all file paths in memory, and CSV export fetches all database rows into memory. Chunked hashing limits memory usage for each file's contents, but large inventories can still consume substantial memory.
- **There are no configured exclusions.** Hidden files, virtual environments, mounted directories, and generated outputs can be included if they fall beneath the selected scan root. Keep the database and CSV files outside the scanned directory to avoid hashing changing outputs or including past exports in the inventory.
- **Access failures can produce incomplete records.** Some file checks skip inaccessible entries; metadata or read failures can produce a size of `0`, a hash of `N/A`, or a `file_created_at` value of `N/A`. Other scan or database errors are returned as error statuses. A successful run is not a guarantee that every file was readable.
- **The scan is not an atomic snapshot.** Files may change or disappear between discovery, metadata collection, and hashing. Already-committed batches can remain in the database if a later step fails.
- **Inventory data can be sensitive.** Both SQLite and CSV outputs contain file paths and names. The `database/` directory is ignored by Git, but **`Data/` and its CSV files are not currently ignored**. Review `git status` before committing, avoid publishing private inventories, and verify that databases have not already been tracked.
- **No elevated privileges are required for folders you can read.** Prefer scanning your own directories rather than running the program as an administrator to bypass permissions.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| A scan takes much longer than expected | Check whether the scan root is still `/home`. Select a smaller directory; large files also take longer to hash. |
| No files are discovered | Confirm the configured directory exists and contains accessible files. The scanner does not explicitly validate that the directory exists before discovery. |
| Some hashes are `N/A` | The file may be unreadable, inaccessible, or removed during the scan. |
| A repeat scan does not update file details | Existing paths are ignored by design. Choose a separate database if you need current values. |
| SQLite reports it cannot open the database | Confirm the database's parent directory exists and is writable. `main.py` creates `database/`; direct helper calls must create their own parent directory. |
| SQLite reports a missing `file_created_at` column | The database may use an older schema. Back it up, then configure a new database path or migrate the existing schema; rerunning table creation does not add columns. |
| CSV export fails | Confirm the CSV's parent directory exists and is writable. `main.py` creates `Data/`; direct helper calls must create it themselves. |
| The CSV contains old or deleted files | The exporter reads all stored rows, and scanning does not refresh or remove existing records. Use a separate database for a fresh snapshot. |
| A CSV from an earlier run today is gone | The date-based filename is reused and opened in write mode. Choose a different `csv_file_path` or copy the previous export before rerunning. |
| `uv` selects an unexpected Python version | `.python-version` pins 3.15 and the project requires Python >= 3.15. To select a compatible interpreter explicitly, pass `--python /path/to/python3.15` to both `uv sync` and `uv run main.py`. |

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the full license text.
