import admin_dashboard
print("ADMIN FILE LOADED FROM:", admin_dashboard.__file__)

from login import login
from admin_dashboard import admin_dashboard
from employee_dashboard import employee_dashboard


def main():

    print("\n======================================")
    print("     EMPLOYEE TASK MANAGEMENT")
    print("======================================")

    while True:

        print("\n1. Login")
        print("2. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            user = login()

            if user:

                if user["role_name"] == "Admin":
                    admin_dashboard(user)

                elif user["role_name"] == "Employee":
                    employee_dashboard(user)

        elif choice == "2":

            print("\nThank you for using our application!")
            break

        else:
            print("\nInvalid choice!")


if __name__ == "__main__":
    main()
