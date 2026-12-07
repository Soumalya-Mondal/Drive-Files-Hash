# Define Main Function
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from pathlib import Path
        import sqlite3
        import hashlib
        from datetime import datetime, timezone
        import gc
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S1] - {str(error)}')

    # Appedning System Path And Import User-Define Modules:S2
    try:
        sys.path.append(str(Path.cwd()))
        from supportscripts.dbtablecreate import db_table_create
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S2] - {str(error)}')

    # Define Folder And File Path:S2
    try:
        parent_folder_path = Path.cwd()
        data_folder_path = Path(parent_folder_path) / 'data'
        data_folder_path.mkdir(parents = True, exist_ok = True)
        database_file_path = Path(data_folder_path) / 'DriveFilesDetail.db'
        drive_root_folder_path = Path('/')
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S2] - {str(error)}')

    # Calling "db_table_create" Function:S3
    try:
        db_table_create_backend_response = db_table_create(database_file_path = str(database_file_path))
        if db_table_create_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{db_table_create_backend_response['file_name']}:{db_table_create_backend_response['step']}] - {db_table_create_backend_response['message']}")
            sys.exit(1)
        elif db_table_create_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {db_table_create_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S3] - {str(error)}')

    # # Scan All Files In Drive Root "/" Folder:S3
    # try:
    #     drive_files_path_list = []
    #     for file_path in drive_root_folder_path.rglob('*'):
    #         try:
    #             if file_path.is_file():
    #                 drive_files_path_list.append(file_path)
    #         except (OSError, PermissionError):
    #             continue
    # except Exception as error:
    #     print(f'ERROR - [Drive-Files-Hash:S3] - {str(error)}')

    # # Insert File Details And MD5 Hash Into Database:S4
    # try:
    #     files_hash_details_table_insert_db_connection = sqlite3.connect(file_details_database_file_path)
    #     files_hash_details_table_insert_db_cursor = files_hash_details_table_insert_db_connection.cursor()
    #     for file_path in drive_files_path_list:
    #         try:
    #             file_size_in_bytes = file_path.stat().st_size
    #         except (OSError, PermissionError):
    #             file_size_in_bytes = 0

    #         try:
    #             file_type = file_path.suffix
    #             if file_type == '':
    #                 file_type = 'N/A'
    #         except Exception:
    #             file_type = 'N/A'

    #         try:
    #             file_hash_md5 = hashlib.md5()
    #             with open(file_path, 'rb') as file_object:
    #                 for chunk in iter(lambda: file_object.read(8192), b''):
    #                     file_hash_md5.update(chunk)
    #             file_hash = file_hash_md5.hexdigest()
    #         except (OSError, PermissionError):
    #             file_hash = 'N/A'

    #         files_hash_details_table_insert_db_cursor.execute('''
    #             INSERT OR IGNORE INTO files_hash_details
    #             (file_name, file_path, file_size_in_bytes, file_type, file_hash, row_updated_at)
    #             VALUES (?, ?, ?, ?, ?, ?)
    #         ''', (file_path.name, str(file_path), file_size_in_bytes, file_type, file_hash, datetime.now(timezone.utc).isoformat()))
    #     files_hash_details_table_insert_db_connection.commit()
    #     files_hash_details_table_insert_db_connection.close()
    # except Exception as error:
    #     print(f'ERROR - [Drive-Files-Hash:S4] - {str(error)}')

    # # Cleanup Drive Files Path List From Memory:S5
    # try:
    #     del drive_files_path_list
    #     gc.collect()
    # except Exception as error:
    #     print(f'ERROR - [Drive-Files-Hash:S5] - {str(error)}')