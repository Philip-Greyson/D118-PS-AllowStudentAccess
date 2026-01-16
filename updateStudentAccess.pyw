"""Enable web access for all active students who currently have it disabled.

https://github.com/Philip-Greyson/D118-PS-AllowStudentAccess

Queries for students with student_allowwebaccess = 0 then updates it to 1.

Needs oracledb: pip install oracledb --upgrade
"""

import datetime
import os

import oracledb

# Database credentials
DB_UN = os.environ.get('POWERSCHOOL_WRITE_USER')
DB_PW = os.environ.get('POWERSCHOOL_DB_PASSWORD')
DB_CS = os.environ.get('POWERSCHOOL_PROD_DB')

print(f'DBUG: DB Username: {DB_UN} | DB Password: {DB_PW} | DB Server: {DB_CS}')

if __name__ == '__main__':
    with open('EnableWebAccessLog.txt', 'w') as log:
        startTime = datetime.datetime.now()
        startTime = startTime.strftime('%H:%M:%S')
        print(f'INFO: Execution started at {startTime}')
        print(f'INFO: Execution started at {startTime}', file=log)
        # Connect to PowerSchool database
        try:
            with oracledb.connect(user=DB_UN, password=DB_PW, dsn=DB_CS) as con:
                with con.cursor() as cur:
                    print('INFO: Database connection established')
                    print('INFO: Database connection established', file=log)
       
                    # Query for active students without web access
                    cur.execute('SELECT dcid, student_number, first_name, last_name FROM students WHERE enroll_status = 0 AND student_allowwebaccess = 0 ORDER BY student_number')

                    # Process the results in a more Pythonic way by using a row factory to get dictionaries instead of just tuples, so we can more easily reference columns by name
                    columns = [col[0].lower() for col in cur.description]  # Create a list of just the column names, converted to lowercase, by iterating over the cursor description
                    # print(f'DBUG: Columns: {columns}')
                    # Define a function to convert each row that we get back as a result from a tuple into a dictionary, this function will be called automatically by oracledb for each row
                    def make_row_dict(*results):
                        # results is a tuple containing the values for the current row from the database
                        paired_data = zip(columns, results)  # zip() pairs each column name with its corresponding value
                        row_dict = dict(paired_data)  # Convert the pairs into a dictionary
                        return row_dict

                    cur.rowfactory = make_row_dict # Tell oracledb to use our function to format each row, see https://python-oracledb.readthedocs.io/en/latest/user_guide/sql_execution.html#rowfactories
                    students_to_update = cur.fetchall()  # Now fetch the results - each row will be a dictionary instead of a tuple

                    print(f'INFO: Found {len(students_to_update)} active students with web access disabled')
                    print(f'INFO: Found {len(students_to_update)} active students with web access disabled', file=log)
                    # Update each student to enable web access
                    if students_to_update:
                        for student in students_to_update:
                            try:
                                print(f"INFO: Student {str(int(student['student_number']))} - {student['first_name']} {student['last_name']} will have their web access enabled")
                                print(f"INFO: Student {str(int(student['student_number']))} - {student['first_name']} {student['last_name']} will have their web access enabled", file=log)
                                updateSQL = 'UPDATE students SET student_allowwebaccess = 1 WHERE dcid = :dcid'  # create string with SQL update and bind variables to pass the values safely
                                cur.execute(updateSQL, dcid=student['dcid'])  # execute the update, however this does not actually commit yet and will be rolled back if not explicitly committed
                                if cur.rowcount != 1:
                                    print(f'WARN: Update affected {cur.rowcount} rows for student {str(int(student["student_number"]))}, expected 1')
                                    print(f'WARN: Update affected {cur.rowcount} rows for student {str(int(student["student_number"]))}, expected 1', file=log)
                            except Exception as er:
                                print(f'ERROR updating student {str(int(student['student_number']))}: {er}')
                                print(f'ERROR updating student {str(int(student['student_number']))}: {er}', file=log)
                        try:
                            con.commit()  # commit all changes at once
                            print(f'INFO: {len(students_to_update)} database changes committed')
                            print(f'INFO: {len(students_to_update)} database changes committed', file=log)
                        except Exception as er:
                            print(f'ERROR committing changes to database: {er}')
                            print(f'ERROR committing changes to database: {er}', file=log)

        except Exception as er:
            print(f'ERROR while connecting to or querying database, ending execution: {er}')
            print(f'ERROR while connecting to or querying database, ending execution: {er}', file=log)
            exit(1)

        endTime = datetime.datetime.now()
        endTime = endTime.strftime('%H:%M:%S')
        print(f'INFO: Execution ended at {endTime}')
        print(f'INFO: Execution ended at {endTime}', file=log)