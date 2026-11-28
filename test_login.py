
from login import login

user = login()

if user:

    if user["role_name"] == "Admin":
        print("\nOpening Admin Dashboard...")

    elif user["role_name"] == "Employee":
        print("\nOpening Employee Dashboard...")
