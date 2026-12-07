# Define "db_table_create" Function
def db_table_create(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '2', 'message' : str(error)}

    # Create SQLite Database And "files_hash_details" Table:S3
    try:
        drive_files_details_table_create_db_connection = sqlite3.connect(database_file_path_object)
        drive_files_details_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS files_hash_details (
                file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL UNIQUE,
                file_name TEXT NOT NULL,
                file_extension TEXT NOT NULL DEFAULT 'unknown',
                file_size_in_bytes INTEGER NOT NULL DEFAULT 0,
                file_hash TEXT NOT NULL DEFAULT 'N/A',
                file_created_at TEXT NOT NULL,
                row_inserted_at TEXT NOT NULL
            )
        ''')
        drive_files_details_table_create_db_connection.commit()
        drive_files_details_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '3', 'message' : str(error)}

    # Return Success:S4
    return {'status' : 'SUCCESS', 'file_name' : 'DB-Table-Create', 'step' : '4', 'message' : 'Table Created Successfully'}