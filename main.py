# Define Main Function
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from datetime import datetime
        from pathlib import Path
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S1] - {str(error)}')

    # Appedning System Path And Import User-Define Modules:S2
    try:
        sys.path.append(str(Path.cwd()))
        from supportscripts.dbtablecreate import db_table_create
        from supportscripts.filedetailsinsert import file_details_insert
        from supportscripts.createcsvfiles import create_csv_files
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S2] - {str(error)}')

    # Define Folder And File Path:S2
    try:
        parent_folder_path = Path.cwd()
        database_folder_path = Path(parent_folder_path) / 'database'
        database_folder_path.mkdir(parents = True, exist_ok = True)
        database_file_path = Path(database_folder_path) / 'DriveFilesDetails.db'
        data_folder_path = Path(parent_folder_path) / 'Data'
        data_folder_path.mkdir(parents = True, exist_ok = True)
        csv_file_path = Path(data_folder_path) / f"{datetime.now().strftime('%d-%b-%Y')}_FileDetails.csv"
        drive_folder_path = Path('/home')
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

    # Calling "file_details_insert" Function:S4
    try:
        file_details_insert_backend_response = file_details_insert(database_file_path = str(database_file_path), scan_folder_path = str(drive_folder_path))
        if file_details_insert_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{file_details_insert_backend_response['file_name']}:{file_details_insert_backend_response['step']}] - {file_details_insert_backend_response['message']}")
            sys.exit(1)
        elif file_details_insert_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {file_details_insert_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S4] - {str(error)}')

    # Calling "create_csv_files" Function:S5
    try:
        create_csv_files_backend_response = create_csv_files(csv_file_path = str(csv_file_path), database_file_path = str(database_file_path))
        if create_csv_files_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{create_csv_files_backend_response['file_name']}:{create_csv_files_backend_response['step']}] - {create_csv_files_backend_response['message']}")
            sys.exit(1)
        elif create_csv_files_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {create_csv_files_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S5] - {str(error)}')