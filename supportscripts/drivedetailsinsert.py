# Define "drive_details_insert" Function
def drive_details_insert(database_file_path: str, scan_folder_path: str) -> dict[str, str]:
    # Define Constant
    batch_wise_files_details = []
    CURRENT_BATCH_NUMBER = 0
    BATCH_SIZE = 1000

    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import hashlib
        import gc
        from datetime import datetime, timezone
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path And Scan Folder Path Objects:S2
    try:
        database_file_path_object = Path(database_file_path)
        scan_folder_path_object = Path(scan_folder_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '2', 'message' : str(error)}

    # Scanning Files In Given Folder:S3
    try:
        drive_files_path_list = []
        for file_path in scan_folder_path_object.rglob('*'):
            try:
                if file_path.is_file():
                    drive_files_path_list.append(file_path)
            except (OSError, PermissionError):
                continue
        total_files_count = len(drive_files_path_list)
        total_batches_count = max(1, (total_files_count + BATCH_SIZE - 1) // BATCH_SIZE) if total_files_count > 0 else 0
        print(f'INFO - Total "{total_files_count}" Files Present')
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '3', 'message' : str(error)}

    # Inserting File Details Into Database:S4
    try:
        drive_details_insert_db_connection = sqlite3.connect(database_file_path_object)
        drive_details_insert_db_cursor = drive_details_insert_db_connection.cursor()
        for file_path in drive_files_path_list:
            # Fetching File Size In Bytes
            try:
                file_size_in_bytes = file_path.stat().st_size
            except (OSError, PermissionError):
                file_size_in_bytes = 0

            # Fetching File Extensions
            try:
                file_extension = file_path.suffix
                if file_extension == '':
                    file_extension = 'unknown'
            except Exception:
                file_extension = 'unknown'

            # Fetching File Created At
            try:
                file_created_at = datetime.fromtimestamp(file_path.stat().st_ctime, tz = timezone.utc).isoformat()
            except (OSError, PermissionError):
                file_created_at = 'N/A'

            # Fetching File MD5-Hash
            try:
                file_hash_md5 = hashlib.md5()
                with open(file_path, 'rb') as file_object:
                    for chunk in iter(lambda: file_object.read(8192), b''):
                        file_hash_md5.update(chunk)
                file_hash = file_hash_md5.hexdigest()
            except (OSError, PermissionError):
                file_hash = 'N/A'

            batch_wise_files_details.append((
                str(file_path),
                file_path.name,
                file_extension,
                file_size_in_bytes,
                file_hash,
                file_created_at,
                datetime.now(timezone.utc).isoformat()
            ))

            if len(batch_wise_files_details) >= BATCH_SIZE:
                CURRENT_BATCH_NUMBER += 1
                drive_details_insert_db_cursor.executemany('''
                    INSERT OR IGNORE INTO files_hash_details
                    (file_path, file_name, file_extension, file_size_in_bytes, file_hash, file_created_at, row_inserted_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', batch_wise_files_details)
                drive_details_insert_db_connection.commit()
                print(f'[{str(CURRENT_BATCH_NUMBER).zfill(4)}/{str(total_batches_count).zfill(4)}] - "{BATCH_SIZE}" Files Details Inserted')
                del batch_wise_files_details[:]
                del batch_wise_files_details
                gc.collect()
                batch_wise_files_details = []

        if batch_wise_files_details:
            CURRENT_BATCH_NUMBER += 1
            drive_details_insert_db_cursor.executemany('''
                INSERT OR IGNORE INTO files_hash_details
                (file_path, file_name, file_extension, file_size_in_bytes, file_hash, file_created_at, row_inserted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', batch_wise_files_details)
            drive_details_insert_db_connection.commit()
            print(f'[{str(CURRENT_BATCH_NUMBER).zfill(4)}/{str(total_batches_count).zfill(4)}] - "{len(batch_wise_files_details)}" Files Details Inserted')
            del batch_wise_files_details[:]
            del batch_wise_files_details
            gc.collect()
        drive_details_insert_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Drive-Details-Insert', 'step' : '4', 'message' : str(error)}

    # Return Success:S5
    return {'status' : 'SUCCESS', 'file_name' : 'Drive-Details-Insert', 'step' : '5', 'message' : 'Drive Files Details Inserted Successfully'}