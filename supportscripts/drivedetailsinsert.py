# Define "drive_details_insert" Function
def drive_details_insert(database_file_path: str, scan_folder_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import hashlib
        from datetime import datetime, timezone
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path And Scan Folder Path Objects:S2
    try:
        database_file_path_object = Path(database_file_path)
        scan_folder_path_object = Path(scan_folder_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '2', 'message' : str(error)}

    # Validate Scan Folder Path:S3
    try:
        if not scan_folder_path_object.exists():
            raise FileNotFoundError(f"Scan folder path does not exist: {scan_folder_path}")
        if not scan_folder_path_object.is_dir():
            raise NotADirectoryError(f"Scan folder path is not a directory: {scan_folder_path}")
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '3', 'message' : str(error)}

    # Scanning Files In Given Folder:S4
    try:
        drive_files_path_list = []
        for file_path in scan_folder_path_object.rglob('*'):
            try:
                if file_path.is_file():
                    drive_files_path_list.append(file_path)
            except (OSError, PermissionError):
                continue
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '4', 'message' : str(error)}

    # Inserting File Details Into Database:S5
    try:
        drive_details_insert_db_connection = sqlite3.connect(database_file_path_object)
        drive_details_insert_db_cursor = drive_details_insert_db_connection.cursor()
        for file_path in drive_files_path_list:
            try:
                file_size_in_bytes = file_path.stat().st_size
            except (OSError, PermissionError):
                file_size_in_bytes = 0

            try:
                file_name = file_path.name
            except Exception:
                file_name = 'N/A'

            try:
                file_path_string = str(file_path)
            except Exception:
                file_path_string = 'N/A'

            try:
                file_extension = file_path.suffix
                if file_extension == '':
                    file_extension = 'N/A'
            except Exception:
                file_extension = 'N/A'

            try:
                file_hash_md5 = hashlib.md5()
                with open(file_path, 'rb') as file_object:
                    for chunk in iter(lambda: file_object.read(8192), b''):
                        file_hash_md5.update(chunk)
                file_hash = file_hash_md5.hexdigest()
            except (OSError, PermissionError):
                file_hash = 'N/A'

            drive_details_insert_db_cursor.execute('''
                INSERT OR IGNORE INTO files_hash_details
                (file_path, file_name, file_extension, file_size_in_bytes, file_hash, row_inserted_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (file_path_string, file_name, file_extension, file_size_in_bytes, file_hash, datetime.now(timezone.utc).isoformat()))
        drive_details_insert_db_connection.commit()
        drive_details_insert_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '5', 'message' : str(error)}

    # Return Success:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Drive-Details-Insert', 'step' : '6', 'message' : 'Drive Details Inserted Successfully'}
