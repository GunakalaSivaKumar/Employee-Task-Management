
from database import get_connection
from password import verify_password


def login():

    username = input("Enter username: ").strip()
    password = input("Enter password: ")

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                u.user_id,
                u.username,
                u.full_name,
                u.password_hash,
                u.is_active,
                r.role_name
            FROM users u
            JOIN roles r
                ON u.role_id = r.role_id
            WHERE u.username = %s
        """

        cursor.execute(query, (username,))

        user = cursor.fetchone()

        if user is None:
            print("Invalid username or password!")
            return None

        if not verify_password(password, user["password_hash"]):
            print("Invalid username or password!")
            return None

        if not user["is_active"]:
            print("Your account is inactive!")
            return None

        print("\nLogin successful!")
        print("Welcome,", user["full_name"])
        print("Role:", user["role_name"])

        return user

    except Exception as error:
        print("Login error:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
