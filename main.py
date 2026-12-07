# Define Main Function
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from pathlib import Path
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S1] - {str(error)}')

    # Appedning System Path And Import User-Define Modules:S2
    try:
        sys.path.append(str(Path.cwd()))
        from supportscripts.dbtablecreate import db_table_create
        from supportscripts.drivedetailsinsert import drive_details_insert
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

    # Calling "drive_details_insert" Function:S4
    try:
        drive_details_insert_backend_response = drive_details_insert(database_file_path = str(database_file_path), scan_folder_path = str(drive_folder_path))
        if drive_details_insert_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{drive_details_insert_backend_response['file_name']}:{drive_details_insert_backend_response['step']}] - {drive_details_insert_backend_response['message']}")
            sys.exit(1)
        elif drive_details_insert_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {drive_details_insert_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Drive-Files-Hash:S4] - {str(error)}')