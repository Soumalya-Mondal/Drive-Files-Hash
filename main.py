# Define Main Function
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import hashlib
        from datetime import datetime, timezone
        import gc
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S1] - {str(error)}')

    # Define Folder And File Path:S2
    try:
        parent_folder_path = Path.cwd()
        data_folder_path = Path(parent_folder_path) / 'data'
        data_folder_path.mkdir(parents = True, exist_ok = True)
        file_details_database_file_path = Path(data_folder_path) / 'FileDetails.db'
        drive_root_folder_path = Path('/')
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S2] - {str(error)}')

    # Create SQLite Database And "files_hash_details" Table:S3
    try:
        files_hash_details_table_create_db_connection = sqlite3.connect(file_details_database_file_path)
        files_hash_details_table_create_db_cursor = files_hash_details_table_create_db_connection.cursor()
        files_hash_details_table_create_db_cursor.execute('''
            CREATE TABLE IF NOT EXISTS files_hash_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL UNIQUE,
                file_size_in_bytes BIGINT NOT NULL,
                file_type TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                row_updated_at TEXT NOT NULL
            )
        ''')
        files_hash_details_table_create_db_connection.commit()
        files_hash_details_table_create_db_connection.close()
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S3] - {str(error)}')

    # Scan All Files In Drive Root "/" Folder:S4
    try:
        drive_files_path_list = []
        for file_path in drive_root_folder_path.rglob('*'):
            try:
                if file_path.is_file():
                    drive_files_path_list.append(file_path)
            except (OSError, PermissionError):
                continue
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S4] - {str(error)}')

    # Insert File Details And MD5 Hash Into Database:S5
    try:
        files_hash_details_table_insert_db_connection = sqlite3.connect(file_details_database_file_path)
        files_hash_details_table_insert_db_cursor = files_hash_details_table_insert_db_connection.cursor()
        for file_path in drive_files_path_list:
            try:
                file_size_in_bytes = file_path.stat().st_size
            except (OSError, PermissionError):
                file_size_in_bytes = 0

            try:
                file_type = file_path.suffix
                if file_type == '':
                    file_type = 'N/A'
            except Exception:
                file_type = 'N/A'

            try:
                file_hash_md5 = hashlib.md5()
                with open(file_path, 'rb') as file_object:
                    for chunk in iter(lambda: file_object.read(8192), b''):
                        file_hash_md5.update(chunk)
                file_hash = file_hash_md5.hexdigest()
            except (OSError, PermissionError):
                file_hash = 'N/A'

            files_hash_details_table_insert_db_cursor.execute('''
                INSERT OR IGNORE INTO files_hash_details
                (file_name, file_path, file_size_in_bytes, file_type, file_hash, row_updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (file_path.name, str(file_path), file_size_in_bytes, file_type, file_hash, datetime.now(timezone.utc).isoformat()))
        files_hash_details_table_insert_db_connection.commit()
        files_hash_details_table_insert_db_connection.close()
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S5] - {str(error)}')

    # Cleanup Drive Files Path List From Memory:S6
    try:
        del drive_files_path_list
        gc.collect()
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S6] - {str(error)}')