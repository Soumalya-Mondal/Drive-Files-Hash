# Define "create_csv_files" Function
def create_csv_files(csv_file_path: str, database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import csv
        import gc
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-CSV-Files', 'step' : '1', 'message' : str(error)}

    # Creating CSV File Path And Database File Path Objects:S2
    try:
        csv_file_path_object = Path(csv_file_path)
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-CSV-Files', 'step' : '2', 'message' : str(error)}

    # Fetching File Details From Database:S3
    try:
        create_csv_files_db_connection = sqlite3.connect(database_file_path_object)
        create_csv_files_db_cursor = create_csv_files_db_connection.cursor()
        create_csv_files_db_cursor.execute('''
            SELECT file_id, file_name, file_path, file_size_in_bytes, file_hash, file_created_at
            FROM files_hash_details
        ''')
        csv_file_headers = [column_description[0] for column_description in create_csv_files_db_cursor.description]
        files_details_rows = create_csv_files_db_cursor.fetchall()
        create_csv_files_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-CSV-Files', 'step' : '3', 'message' : str(error)}

    # Writing File Details Into CSV File:S4
    try:
        exported_files_count = len(files_details_rows)
        with open(csv_file_path_object, 'w', newline = '') as csv_file_object:
            csv_file_writer = csv.writer(csv_file_object)
            csv_file_writer.writerow(csv_file_headers)
            csv_file_writer.writerows(files_details_rows)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-CSV-Files', 'step' : '4', 'message' : str(error)}

    # Freeing Up Memory:S5
    try:
        del files_details_rows
        gc.collect()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Create-CSV-Files', 'step' : '5', 'message' : str(error)}

    # Return Success:S6
    return {'status' : 'SUCCESS', 'file_name' : 'Create-CSV-Files', 'step' : '6', 'message' : f'"{exported_files_count}" File Details Exported To CSV Successfully'}