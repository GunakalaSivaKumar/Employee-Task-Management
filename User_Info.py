
import os
import mysql.connector
import bcrypt
from dotenv import load_dotenv

# Load database credentials
load_dotenv()

# Connect to MySQL
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    use_pure=True
)

cursor = connection.cursor()

# Common temporary password
temporary_password = "Demo@12345"

# 18 user details: 3 Admins + 15 Employees
users = [
    # Admins
    ("admin_ravi", "Ravi Kumar", "ravi.admin@example.com", "9876500001", "Admin"),
    ("admin_priya", "Priya Sharma", "priya.admin@example.com", "9876500002", "Admin"),
    ("admin_kiran", "Kiran Reddy", "kiran.admin@example.com", "9876500003", "Admin"),

    # Employees
    ("emp_arun", "Arun Kumar", "arun@example.com", "9876500004", "Employee"),
    ("emp_suresh", "Suresh Reddy", "suresh@example.com", "9876500005", "Employee"),
    ("emp_meena", "Meena Sharma", "meena@example.com", "9876500006", "Employee"),
    ("emp_divya", "Divya Rao", "divya@example.com", "9876500007", "Employee"),
    ("emp_rahul", "Rahul Verma", "rahul@example.com", "9876500008", "Employee"),
    ("emp_anusha", "Anusha Reddy", "anusha@example.com", "9876500009", "Employee"),
    ("emp_vijay", "Vijay Kumar", "vijay@example.com", "9876500010", "Employee"),
    ("emp_sneha", "Sneha Patel", "sneha@example.com", "9876500011", "Employee"),
    ("emp_rohit", "Rohit Sharma", "rohit@example.com", "9876500012", "Employee"),
    ("emp_kavya", "Kavya Rao", "kavya@example.com", "9876500013", "Employee"),
    ("emp_mahesh", "Mahesh Kumar", "mahesh@example.com", "9876500014", "Employee"),
    ("emp_pavan", "Pavan Reddy", "pavan@example.com", "9876500015", "Employee"),
    ("emp_neha", "Neha Singh", "neha@example.com", "9876500016", "Employee"),
    ("emp_ajay", "Ajay Kumar", "ajay@example.com", "9876500017", "Employee"),
    ("emp_sravya", "Sravya Reddy", "sravya@example.com", "9876500018", "Employee")
]

try:
    # Get role IDs from database
    cursor.execute("SELECT role_id, role_name FROM roles")
    role_records = cursor.fetchall()

    role_ids = {}
    for role_id, role_name in role_records:
        role_ids[role_name] = role_id

    if "Admin" not in role_ids or "Employee" not in role_ids:
        raise Exception("Required roles are missing!")

    inserted_count = 0
    skipped_count = 0

    for username, full_name, email, phone, role_name in users:

        # Avoid duplicate usernames or emails
        cursor.execute(
            "SELECT user_id FROM users WHERE username = %s OR email = %s",
            (username, email)
        )

        if cursor.fetchone():
            print(username, "- already exists, skipped")
            skipped_count += 1
            continue

        # Hash password
        password_hash = bcrypt.hashpw(
            temporary_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Insert account
        query = """
            INSERT INTO users
            (role_id, username, full_name, email, password_hash, phone)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            role_ids[role_name],
            username,
            full_name,
            email,
            password_hash,
            phone
        )

        cursor.execute(query, values)
        inserted_count += 1

    connection.commit()

    print("\nUser insertion completed!")
    print("New accounts inserted:", inserted_count)
    print("Existing accounts skipped:", skipped_count)

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    cursor.close()
    connection.close()
