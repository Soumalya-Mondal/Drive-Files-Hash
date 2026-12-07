# Drive Files Hash

**A lightweight Python utility for cataloging local files and their MD5 hashes in SQLite.**

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Storage: SQLite](https://img.shields.io/badge/Storage-SQLite-003B57?logo=sqlite&logoColor=white)
![Dependencies: Python standard library](https://img.shields.io/badge/Dependencies-Standard%20library-2E7D32)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Drive Files Hash recursively scans a directory, collects file metadata, computes content hashes, and saves the results to a local database. Use the inventory to explore disk contents, find large files, or identify potential duplicates with SQL.

This project works with local files and mounted drives; it is not a Google Drive integration.

> [!WARNING]
> **Choose your scan folder before running.** `main.py` currently scans `/`, the filesystem root on Unix-like systems. This can traverse a large number of files, including mounted drives and system directories. Start with a small directory you own, and keep the output database outside that directory.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Database schema](#database-schema)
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
- **SQLite storage:** creates `data/DriveFilesDetail.db` and the inventory table automatically when using `main.py`.
- **Batched writes:** commits records in batches of up to 1,000 files.
- **Unique paths:** uses `INSERT OR IGNORE` to avoid duplicate database rows for the same stored path.
- **UTC timestamps:** records when each row was inserted in ISO 8601 format.
- **Console feedback:** reports the discovered file count, batch progress, and success or error messages.
- **No third-party runtime dependencies:** uses Python's standard library.

## Requirements

- **Python 3.11 or newer**, with the standard-library `sqlite3` module available.
- Read access to the files you want to scan and write access to the database directory.
- Optionally, [uv](https://docs.astral.sh/uv/getting-started/installation/) for environment management.
- Optionally, the `sqlite3` command-line tool or a SQLite database viewer for exploring results.

The project's `.python-version` file pins **Python 3.15**, while `pyproject.toml` declares **Python >= 3.11**. `uv` uses the pinned version by default; a manually created environment can use another version satisfying the declared requirement.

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

The following commands are for Linux and macOS. Ensure `python3` is Python 3.11 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No additional packages need to be installed.

## Usage

### 1. Select a directory

In `main.py`, replace the default scan root:

```python
drive_root_folder_path = Path('/')
```

For example, to scan your Documents folder:

```python
drive_root_folder_path = Path.home() / 'Documents'
```

Or choose an explicit absolute path to an existing directory:

```python
drive_root_folder_path = Path('/path/to/your/folder')
```

The scan directory is configured in the script; there are currently **no command-line options** for changing it. On Windows, replace `/` with an appropriate local path before running.

### 2. Run from the repository root

With `uv`:

```bash
uv run main.py
```

With your virtual environment activated:

```bash
python main.py
```

The output database is created at:

```text
data/DriveFilesDetail.db
```

Paths for the data directory and database are based on the **current working directory**, so run the commands from the repository root.

### 3. Review the result

An illustrative run that discovers 1,250 files prints:

```text
SUCCESS - Table Created Successfully
INFO - Total "1250" Files Present
[00001/00002] - "1000" Files Details Inserted
[00002/00002] - "250" Files Details Inserted
SUCCESS - Drive Details Inserted Successfully
```

Batch counts describe records submitted for insertion, not necessarily newly added rows: existing paths are silently ignored by SQLite.

### Use the helper functions directly

To choose a scan folder without editing `main.py`, call the helpers from your own script or a Python session started in the repository root:

```python
from pathlib import Path

from supportscripts.dbtablecreate import db_table_create
from supportscripts.drivedetailsinsert import drive_details_insert

database_path = Path.cwd() / 'data' / 'DriveFilesDetail.db'
database_path.parent.mkdir(parents=True, exist_ok=True)

result = db_table_create(database_file_path=str(database_path))
if result['status'] == 'ERROR':
    raise RuntimeError(result['message'])

result = drive_details_insert(
    database_file_path=str(database_path),
    scan_folder_path=str(Path.home() / 'Documents'),
)
if result['status'] == 'ERROR':
    raise RuntimeError(result['message'])

print(result['message'])
```

Both helpers return a dictionary containing `status`, `file_name`, `step`, and `message`. Create the database table before calling the scanner, and use an absolute scan path for consistent stored paths.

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
| `row_inserted_at` | `TEXT` | UTC insertion timestamp in ISO 8601 format. |

For a name such as `archive.tar.gz`, only `.gz` is stored as the extension. The timestamp is the time the inventory row was prepared, not the file's creation or modification time.

## Querying the inventory

If the optional SQLite CLI is installed, open the database with:

```bash
sqlite3 data/DriveFilesDetail.db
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
├── main.py                          # Entry point and scan-path configuration
├── supportscripts/
│   ├── dbtablecreate.py              # Creates the SQLite database table
│   └── drivedetailsinsert.py         # Discovers, hashes, and inserts file records
├── data/                            # Local output directory, ignored by Git
│   └── DriveFilesDetail.db           # Generated when the program runs
├── .gitignore                       # Excludes data and generated Python files
├── .python-version                  # Project Python version pin
├── pyproject.toml                   # Project metadata and Python requirement
├── uv.lock                          # uv dependency lockfile
├── LICENSE                          # MIT license
└── README.md
```

## How it works

1. **Initialize storage:** `main.py` creates the local data directory and calls `db_table_create()` to ensure the table exists.
2. **Discover files:** `drive_details_insert()` recursively enumerates the selected folder and builds a list of file paths.
3. **Collect metadata and hashes:** each discovered file is inspected, then read in 8 KiB chunks to calculate its MD5 digest.
4. **Write batches:** records are submitted in groups of up to 1,000 and committed to SQLite; any final partial batch is also committed.
5. **Report the outcome:** the helpers return structured status dictionaries, and `main.py` prints the result.

## Limitations and safety

- **Existing records are not refreshed.** The table enforces uniqueness on `file_path`, and inserts use `INSERT OR IGNORE`. If a file changes at an already-recorded path, its stored size, hash, and timestamp remain unchanged. Deleted files are not removed from the inventory. Use a separate database for a fresh snapshot.
- **MD5 is not suitable for security-sensitive verification.** It is collision-prone; do not use this inventory to establish authenticity or defend against deliberate tampering.
- **Discovery stores all file paths in memory.** Chunked hashing limits memory usage for each file's contents, but the scanner is not fully streaming and large directory trees can consume substantial memory.
- **There are no configured exclusions.** System folders, hidden files, virtual environments, and the output database can be included if they fall beneath the selected scan root. Keep the database outside the scanned directory to avoid hashing it while it is being updated.
- **Access failures can produce incomplete records.** Some file checks skip inaccessible entries; metadata or read failures can produce a size of `0` or a hash of `N/A`. Other scan or database errors are returned as error statuses. A successful run is not a guarantee that every file was readable.
- **The scan is not an atomic snapshot.** Files may change or disappear between discovery, metadata collection, and hashing. Already-committed batches can remain in the database if a later step fails.
- **Inventory data can be sensitive.** The database stores file paths and names. The `data/` directory is ignored by Git, but verify that databases have not already been tracked before publishing the repository.
- **No elevated privileges are required for folders you can read.** Prefer scanning your own directories rather than running the program as an administrator to bypass permissions.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| A scan takes much longer than expected | Check whether the scan root is still `/`. Select a smaller directory; large files also take longer to hash. |
| No files are discovered | Confirm the configured directory exists and contains accessible files. The scanner does not explicitly validate that the directory exists before discovery. |
| Some hashes are `N/A` | The file may be unreadable, inaccessible, or removed during the scan. |
| A repeat scan does not update file details | Existing paths are ignored by design. Choose a separate database if you need current values. |
| SQLite reports it cannot open the database | Confirm the database's parent directory exists and is writable. `main.py` creates `data/`; direct helper calls must create their own parent directory. |
| `uv` selects an unexpected Python version | `.python-version` pins 3.15. To explicitly use the declared minimum, pass `--python 3.11` to both `uv sync` and `uv run main.py`. |

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the full license text.
