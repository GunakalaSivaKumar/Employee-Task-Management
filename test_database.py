
from database import get_connection

try:
    connection = get_connection()

    if connection.is_connected():
        print("Database connection successful!")
        print("Connected database:", connection.database)

    connection.close()

except Exception as error:
    print("Database connection failed:", error)
