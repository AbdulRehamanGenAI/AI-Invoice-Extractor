from app.db.oracle_connection import get_oracle_connection
connection = None
try:
    # Connect to Oracle
    connection = get_oracle_connection()
    print("Oracle connection successful!")

    # Create cursor
    cursor = connection.cursor()

    # Execute SQL
    cursor.execute("""
        SELECT
            USER,
            SYS_CONTEXT('USERENV', 'CON_NAME')
        FROM DUAL
    """)

    # Fetch result
    result = cursor.fetchone()

    print("Database User:", result[0])
    print("Container:", result[1])

    cursor.close()

except Exception as e:

    print("Oracle connection failed!")
    print("Error:", str(e))

finally:

    if connection:
        connection.close()
        print("Oracle connection closed.")