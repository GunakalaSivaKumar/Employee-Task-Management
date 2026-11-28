
from database import get_connection
from datetime import datetime

def view_admins():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                u.user_id,
                u.username,
                u.full_name,
                u.email,
                u.phone,
                u.is_active
            FROM users u
            JOIN roles r
                ON u.role_id = r.role_id
            WHERE r.role_name = 'Admin'
            ORDER BY u.user_id
        """

        cursor.execute(query)
        admins = cursor.fetchall()

        print("\n================ ADMIN DETAILS ================")
        print("-" * 105)

        print(
            f"{'ID':<5}"
            f"{'USERNAME':<18}"
            f"{'FULL NAME':<20}"
            f"{'EMAIL':<30}"
            f"{'PHONE':<17}"
            f"{'STATUS'}"
        )

        print("-" * 105)

        for admin in admins:

            status = "Active" if admin[5] else "Inactive"

            print(
                f"{admin[0]:<5}"
                f"{admin[1]:<18}"
                f"{admin[2]:<20}"
                f"{admin[3]:<30}"
                f"{str(admin[4] or 'N/A'):<17}"
                f"{status}"
            )

        print("-" * 105)
        print("Total Admins:", len(admins))

    except Exception as error:
        print("Unable to display admins:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
#  VIEW EMPLOYEES
# ==========================================

def view_employees():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                u.user_id,
                u.username,
                u.full_name,
                u.email,
                d.department_name,
                ed.designation,
                ed.employment_status
            FROM users u
            JOIN employee_details ed
                ON u.user_id = ed.user_id
            JOIN departments d
                ON ed.department_id = d.department_id
            JOIN roles r
                ON u.role_id = r.role_id
            WHERE r.role_name = 'Employee'
            ORDER BY u.user_id
        """

        cursor.execute(query)
        employees = cursor.fetchall()

        print("\n========== EMPLOYEE DETAILS ==========")
        print("-" * 100)
        print(
            f"{'ID':<5}{'NAME':<22}"
            f"{'DEPARTMENT':<23}{'DESIGNATION':<30}{'STATUS'}"
        )
        print("-" * 100)

        for emp in employees:
            print(
                f"{emp[0]:<5}"
                f"{emp[2]:<22}"
                f"{emp[4]:<23}"
                f"{emp[5]:<30}"
                f"{emp[6]}"
            )

        print("-" * 100)
        print("Total Employees:", len(employees))

    except Exception as error:
        print("Unable to display employees:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
#  CREATE TASK
# ==========================================

def create_task(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        print("\n========== CREATE NEW TASK ==========")

        # Step 1: Get task title
        title = input("Enter task title: ").strip()

        if not title:
            print("Task title cannot be empty!")
            return

        if len(title) > 150:
            print("Task title cannot exceed 150 characters!")
            return

        # Step 2: Get task description
        description = input("Enter task description: ").strip()

        # Step 3: Display categories
        cursor.execute("""
            SELECT category_id, category_name
            FROM task_categories
            ORDER BY category_id
        """)

        categories = cursor.fetchall()

        print("\nAvailable Categories:")

        for category in categories:
            print(category[0], "-", category[1])

        category_id = int(input("\nEnter category ID: "))

        valid_categories = [category[0] for category in categories]

        if category_id not in valid_categories:
            print("Invalid category ID!")
            return

        # Step 4: Display priorities
        cursor.execute("""
            SELECT priority_id, priority_name
            FROM priorities
            ORDER BY priority_id
        """)

        priorities = cursor.fetchall()

        print("\nAvailable Priorities:")

        for priority in priorities:
            print(priority[0], "-", priority[1])

        priority_id = int(input("\nEnter priority ID: "))

        valid_priorities = [priority[0] for priority in priorities]

        if priority_id not in valid_priorities:
            print("Invalid priority ID!")
            return

        # Step 5: Get start date
        start_date = input(
            "\nEnter start date (YYYY-MM-DD): "
        ).strip()

        # Step 6: Get due date
        due_date = input(
            "Enter due date (YYYY-MM-DD): "
        ).strip()

        start = datetime.strptime(
            start_date, "%Y-%m-%d"
        ).date()

        due = datetime.strptime(
            due_date, "%Y-%m-%d"
        ).date()

        if due < start:
            print("Due date cannot be before start date!")
            return

        # Step 7: Get estimated hours
        estimated_hours = float(
            input("Enter estimated hours: ")
        )

        if estimated_hours < 0:
            print("Estimated hours cannot be negative!")
            return

        # Step 8: Insert task into MySQL
        query = """
            INSERT INTO tasks
            (
                task_title,
                task_description,
                created_by,
                category_id,
                priority_id,
                start_date,
                due_date,
                estimated_hours
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            title,
            description,
            user["user_id"],
            category_id,
            priority_id,
            start_date,
            due_date,
            estimated_hours
        )

        cursor.execute(query, values)

        # Step 9: Save changes permanently
        task_id = cursor.lastrowid
        connection.commit()

        print("\n================================")
        print("TASK CREATED SUCCESSFULLY!")
        print("================================")
        print("Task ID:", task_id)
        print("Task Title:", title)
        print("Created By:", user["full_name"])
        print("Estimated Hours:", estimated_hours)

    except ValueError:
        print("\nInvalid input!")
        print("Please enter valid numbers and dates.")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("\nTask creation failed:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

# ==========================================
#  ASSIGN TASK TO EMPLOYEE
# ==========================================

def assign_task(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        print("\n========== ASSIGN TASK TO EMPLOYEE ==========")

        # Step 1: Display available tasks
        cursor.execute("""
            SELECT
                t.task_id,
                t.task_title,
                p.priority_name,
                t.due_date
            FROM tasks t
            JOIN priorities p
                ON t.priority_id = p.priority_id
            ORDER BY t.task_id
        """)

        tasks = cursor.fetchall()

        if not tasks:
            print("\nNo tasks available. Create a task first!")
            return

        print("\nAVAILABLE TASKS")
        print("-" * 75)

        for task in tasks:
            print(
                "Task ID:", task[0],
                "| Title:", task[1],
                "| Priority:", task[2],
                "| Due Date:", task[3]
            )

        # Step 2: Select task
        task_id = int(input("\nEnter Task ID: "))

        valid_task_ids = [task[0] for task in tasks]

        if task_id not in valid_task_ids:
            print("Invalid Task ID!")
            return

        # Step 3: Display employees
        cursor.execute("""
            SELECT
                ed.employee_id,
                u.full_name,
                d.department_name,
                ed.designation
            FROM employee_details ed
            JOIN users u
                ON ed.user_id = u.user_id
            JOIN departments d
                ON ed.department_id = d.department_id
            WHERE ed.employment_status = 'Active'
            ORDER BY ed.employee_id
        """)

        employees = cursor.fetchall()

        if not employees:
            print("No active employees available!")
            return

        print("\nAVAILABLE EMPLOYEES")
        print("-" * 75)

        for emp in employees:
            print(
                "Employee ID:", emp[0],
                "| Name:", emp[1],
                "| Department:", emp[2],
                "| Designation:", emp[3]
            )

        # Step 4: Select employee
        employee_id = int(input("\nEnter Employee ID: "))

        valid_employee_ids = [emp[0] for emp in employees]

        if employee_id not in valid_employee_ids:
            print("Invalid Employee ID!")
            return

        # Step 5: Get Pending status ID
        cursor.execute("""
            SELECT status_id
            FROM task_statuses
            WHERE status_name = 'Pending'
        """)

        status = cursor.fetchone()

        if status is None:
            print("Pending status is missing in task_statuses!")
            return

        status_id = status[0]

        # Step 6: Insert assignment
        query = """
            INSERT INTO task_assignments
            (
                task_id,
                employee_id,
                status_id,
                progress_percent,
                assigned_by
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            task_id,
            employee_id,
            status_id,
            0,
            user["user_id"]
        )

        cursor.execute(query, values)

        assignment_id = cursor.lastrowid

        # Step 7: Record initial status history
        cursor.execute("""
            INSERT INTO task_status_history
            (
                assignment_id,
                old_status_id,
                new_status_id,
                changed_by,
                remarks
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (
            assignment_id,
            None,
            status_id,
            user["user_id"],
            "Task assigned"
        ))

        # Step 8: Save both database changes
        connection.commit()

        print("\n================================")
        print("TASK ASSIGNED SUCCESSFULLY!")
        print("================================")
        print("Assignment ID:", assignment_id)
        print("Task ID:", task_id)
        print("Employee ID:", employee_id)
        print("Initial Status: Pending")
        print("Initial Progress: 0%")

    except ValueError:
        if connection:
            connection.rollback()

        print("\nInvalid input! Please enter numeric IDs.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("\nTask assignment failed:", error)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ==========================================
# TASK SUMMARY REPORT
# ==========================================

def view_reports():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                COUNT(*) AS total_tasks,

                SUM(CASE
                    WHEN ts.status_name = 'Pending'
                    THEN 1 ELSE 0
                END) AS pending_tasks,

                SUM(CASE
                    WHEN ts.status_name = 'In Progress'
                    THEN 1 ELSE 0
                END) AS in_progress_tasks,

                SUM(CASE
                    WHEN ts.status_name = 'Completed'
                    THEN 1 ELSE 0
                END) AS completed_tasks,

                SUM(CASE
                    WHEN ts.status_name = 'On Hold'
                    THEN 1 ELSE 0
                END) AS on_hold_tasks

            FROM task_assignments ta

            JOIN task_statuses ts
                ON ta.status_id = ts.status_id
        """

        cursor.execute(query)
        report = cursor.fetchone()

        print("\n========== TASK SUMMARY REPORT ==========")

        print("Total Assigned Tasks :", report["total_tasks"])
        print("Pending Tasks        :", report["pending_tasks"])
        print("In Progress Tasks    :", report["in_progress_tasks"])
        print("Completed Tasks      :", report["completed_tasks"])
        print("On Hold Tasks        :", report["on_hold_tasks"])

    except Exception as error:
        print("Report Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

# ==========================================
# EMPLOYEE-WISE TASK REPORT
# ==========================================


def employee_task_report():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                u.full_name,
                d.department_name,

                COUNT(ta.assignment_id) AS total_tasks,

                SUM(
                    CASE
                        WHEN ts.status_name = 'Pending'
                        THEN 1 ELSE 0
                    END
                ) AS pending_tasks,

                SUM(
                    CASE
                        WHEN ts.status_name = 'In Progress'
                        THEN 1 ELSE 0
                    END
                ) AS in_progress_tasks,

                SUM(
                    CASE
                        WHEN ts.status_name = 'Completed'
                        THEN 1 ELSE 0
                    END
                ) AS completed_tasks

            FROM employee_details ed

            JOIN users u
                ON ed.user_id = u.user_id

            JOIN departments d
                ON ed.department_id = d.department_id

            LEFT JOIN task_assignments ta
                ON ed.employee_id = ta.employee_id

            LEFT JOIN task_statuses ts
                ON ta.status_id = ts.status_id

            GROUP BY
                ed.employee_id,
                u.full_name,
                d.department_name

            ORDER BY u.full_name
        """

        cursor.execute(query)
        employees = cursor.fetchall()

        print("\n========== EMPLOYEE-WISE TASK REPORT ==========\n")

        print(
            f"{'Employee Name':<20}"
            f"{'Department':<22}"
            f"{'Total':>7}"
            f"{'Pending':>9}"
            f"{'In Progress':>13}"
            f"{'Completed':>12}"
        )

        print("-" * 83)

        for row in employees:

            print(
                f"{row['full_name']:<20}"
                f"{row['department_name']:<22}"
                f"{row['total_tasks']:>7}"
                f"{row['pending_tasks']:>9}"
                f"{row['in_progress_tasks']:>13}"
                f"{row['completed_tasks']:>12}"
            )

        print("-" * 83)

    except Exception as error:
        print("Report Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()



def view_all_tasks():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                t.task_id,
                t.task_title,
                COALESCE(u.full_name, 'Not Assigned') AS employee_name,
                p.priority_name,
                COALESCE(ts.status_name, 'Not Assigned') AS task_status,
                COALESCE(ta.progress_percent, 0) AS progress,
                t.due_date

            FROM tasks t

            JOIN priorities p
                ON t.priority_id = p.priority_id

            LEFT JOIN task_assignments ta
                ON t.task_id = ta.task_id

            LEFT JOIN employee_details ed
                ON ta.employee_id = ed.employee_id

            LEFT JOIN users u
                ON ed.user_id = u.user_id

            LEFT JOIN task_statuses ts
                ON ta.status_id = ts.status_id

            ORDER BY t.task_id
        """

        cursor.execute(query)
        tasks = cursor.fetchall()

        print("\n========== ALL TASKS REPORT ==========\n")

        if not tasks:
            print("No tasks available.")
            return

        for task in tasks:

            print("Task ID       :", task["task_id"])
            print("Task Title    :", task["task_title"])
            print("Employee      :", task["employee_name"])
            print("Priority      :", task["priority_name"])
            print("Status        :", task["task_status"])
            print("Progress      :", str(task["progress"]) + "%")
            print("Due Date      :", task["due_date"])
            print("-" * 45)

    except Exception as error:
        print("View Tasks Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def search_tasks():

    connection = None
    cursor = None

    try:
        print("\n========== SEARCH TASK ==========")
        print("1. Search by Task ID")
        print("2. Search by Task Title")
        print("3. Back to Dashboard")

        choice = input("\nEnter your choice: ").strip()

        if choice == "3":
            return

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        if choice == "1":

            task_id = input("Enter Task ID: ").strip()

            if not task_id.isdigit() or int(task_id) <= 0:
                print("Please enter a valid Task ID.")
                return

            query = """
                SELECT
                    t.task_id,
                    t.task_title,
                    COALESCE(u.full_name, 'Not Assigned') AS employee_name,
                    p.priority_name,
                    COALESCE(ts.status_name, 'Not Assigned') AS task_status,
                    COALESCE(ta.progress_percent, 0) AS progress,
                    t.due_date

                FROM tasks t

                JOIN priorities p
                    ON t.priority_id = p.priority_id

                LEFT JOIN task_assignments ta
                    ON t.task_id = ta.task_id

                LEFT JOIN employee_details ed
                    ON ta.employee_id = ed.employee_id

                LEFT JOIN users u
                    ON ed.user_id = u.user_id

                LEFT JOIN task_statuses ts
                    ON ta.status_id = ts.status_id

                WHERE t.task_id = %s
            """

            cursor.execute(query, (int(task_id),))

        elif choice == "2":

            title = input("Enter Task Title: ").strip()

            if not title:
                print("Task title cannot be empty.")
                return

            query = """
                SELECT
                    t.task_id,
                    t.task_title,
                    COALESCE(u.full_name, 'Not Assigned') AS employee_name,
                    p.priority_name,
                    COALESCE(ts.status_name, 'Not Assigned') AS task_status,
                    COALESCE(ta.progress_percent, 0) AS progress,
                    t.due_date

                FROM tasks t

                JOIN priorities p
                    ON t.priority_id = p.priority_id

                LEFT JOIN task_assignments ta
                    ON t.task_id = ta.task_id

                LEFT JOIN employee_details ed
                    ON ta.employee_id = ed.employee_id

                LEFT JOIN users u
                    ON ed.user_id = u.user_id

                LEFT JOIN task_statuses ts
                    ON ta.status_id = ts.status_id

                WHERE t.task_title LIKE %s
            """

            cursor.execute(query, ("%" + title + "%",))

        else:
            print("Invalid choice!")
            return

        tasks = cursor.fetchall()

        if not tasks:
            print("\nNo matching tasks found.")
            return

        print("\n========== SEARCH RESULTS ==========")

        for task in tasks:
            print("\nTask ID    :", task["task_id"])
            print("Task Title :", task["task_title"])
            print("Employee   :", task["employee_name"])
            print("Priority   :", task["priority_name"])
            print("Status     :", task["task_status"])
            print("Progress   :", str(task["progress"]) + "%")
            print("Due Date   :", task["due_date"])
            print("-" * 40)

    except Exception as error:
        print("Search Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def delete_task():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Display all available tasks
        cursor.execute("""
            SELECT task_id, task_title
            FROM tasks
            ORDER BY task_id
        """)

        tasks = cursor.fetchall()

        print("\n========== DELETE TASK ==========")

        if not tasks:
            print("No tasks available to delete.")
            return

        for task in tasks:
            print(
                "Task ID:", task["task_id"],
                "| Title:", task["task_title"]
            )

        task_id = input("\nEnter Task ID to delete: ").strip()

        if not task_id.isdigit() or int(task_id) <= 0:
            print("Invalid Task ID!")
            return

        task_id = int(task_id)

        # Check whether task exists
        cursor.execute(
            "SELECT task_id, task_title FROM tasks WHERE task_id = %s",
            (task_id,)
        )

        task = cursor.fetchone()

        if task is None:
            print("Task not found!")
            return

        # Check existing assignments
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM task_assignments
            WHERE task_id = %s
        """, (task_id,))

        assignment_count = cursor.fetchone()["total"]

        # Check existing comments
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM comments
            WHERE task_id = %s
        """, (task_id,))

        comment_count = cursor.fetchone()["total"]

        if assignment_count > 0 or comment_count > 0:
            print("\nCannot delete this task!")
            print("It has existing assignments or comments.")
            print("Please resolve those records first.")
            return

        print("\nTask:", task["task_title"])

        confirm = input(
            "Are you sure you want to delete this task? (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Task deletion cancelled.")
            return

        # Delete task
        cursor.execute(
            "DELETE FROM tasks WHERE task_id = %s",
            (task_id,)
        )

        connection.commit()

        print("\nTask deleted successfully!")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Delete Task Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()



def edit_task(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Display available tasks
        cursor.execute("""
            SELECT task_id, task_title, task_description,
                   priority_id, due_date, estimated_hours
            FROM tasks
            ORDER BY task_id
        """)

        tasks = cursor.fetchall()

        print("\n========== EDIT TASK ==========")

        if not tasks:
            print("No tasks available.")
            return

        for task in tasks:
            print(
                "Task ID:", task["task_id"],
                "| Title:", task["task_title"]
            )

        task_id = input("\nEnter Task ID to edit: ").strip()

        if not task_id.isdigit() or int(task_id) <= 0:
            print("Invalid Task ID!")
            return

        task_id = int(task_id)

        # Find selected task
        cursor.execute("""
            SELECT task_id, task_title, task_description,
                   priority_id, due_date, estimated_hours
            FROM tasks
            WHERE task_id = %s
        """, (task_id,))

        task = cursor.fetchone()

        if task is None:
            print("Task not found!")
            return

        print("\nLeave a field blank to keep its current value.")

        new_title = input(
            f"New Title [{task['task_title']}]: "
        ).strip()

        new_description = input(
            "New Description: "
        ).strip()

        cursor.execute("""
            SELECT priority_id, priority_name
            FROM priorities
            ORDER BY priority_id
        """)

        priorities = cursor.fetchall()

        print("\nAvailable Priorities:")

        for priority in priorities:
            print(
                priority["priority_id"],
                priority["priority_name"]
            )

        new_priority = input(
            f"New Priority ID [{task['priority_id']}]: "
        ).strip()

        new_due_date = input(
            f"New Due Date [{task['due_date']}]: "
        ).strip()

        new_hours = input(
            f"New Estimated Hours [{task['estimated_hours']}]: "
        ).strip()

        # Keep existing values when input is blank
        title = new_title if new_title else task["task_title"]

        description = (
            new_description if new_description
            else task["task_description"]
        )

        priority_id = (
            int(new_priority) if new_priority
            else task["priority_id"]
        )

        due_date = (
            new_due_date if new_due_date
            else task["due_date"]
        )

        estimated_hours = (
            float(new_hours) if new_hours
            else task["estimated_hours"]
        )

        # Validate priority
        cursor.execute("""
            SELECT priority_id
            FROM priorities
            WHERE priority_id = %s
        """, (priority_id,))

        if cursor.fetchone() is None:
            print("Invalid Priority ID!")
            return

        # Validate title and estimated hours
        if not title:
            print("Task title cannot be empty!")
            return

        if estimated_hours < 0:
            print("Estimated hours cannot be negative!")
            return

        # Update task
        cursor.execute("""
            UPDATE tasks
            SET task_title = %s,
                task_description = %s,
                priority_id = %s,
                due_date = %s,
                estimated_hours = %s
            WHERE task_id = %s
        """, (
            title,
            description,
            priority_id,
            due_date,
            estimated_hours,
            task_id
        ))

        connection.commit()

        print("\nTask updated successfully!")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print("Edit Task Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()



def reassign_task(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Display existing task assignments
        query = """
            SELECT
                ta.assignment_id,
                t.task_title,
                u.full_name,
                ts.status_name
            FROM task_assignments ta
            JOIN tasks t
                ON ta.task_id = t.task_id
            JOIN employee_details ed
                ON ta.employee_id = ed.employee_id
            JOIN users u
                ON ed.user_id = u.user_id
            JOIN task_statuses ts
                ON ta.status_id = ts.status_id
            ORDER BY ta.assignment_id
        """

        cursor.execute(query)
        assignments = cursor.fetchall()

        print("\n========== REASSIGN TASK ==========")

        if not assignments:
            print("No task assignments available.")
            return

        for assignment in assignments:
            print(
                "Assignment ID:", assignment["assignment_id"],
                "| Task:", assignment["task_title"],
                "| Employee:", assignment["full_name"],
                "| Status:", assignment["status_name"]
            )

        assignment_id = input(
            "\nEnter Assignment ID: "
        ).strip()

        if not assignment_id.isdigit() or int(assignment_id) <= 0:
            print("Invalid Assignment ID!")
            return

        assignment_id = int(assignment_id)

        # Get selected assignment
        cursor.execute("""
            SELECT
                assignment_id,
                task_id,
                employee_id,
                status_id
            FROM task_assignments
            WHERE assignment_id = %s
        """, (assignment_id,))

        selected = cursor.fetchone()

        if selected is None:
            print("Assignment not found!")
            return

        # Display available employees
        cursor.execute("""
            SELECT
                ed.employee_id,
                u.full_name,
                d.department_name
            FROM employee_details ed
            JOIN users u
                ON ed.user_id = u.user_id
            JOIN departments d
                ON ed.department_id = d.department_id
            WHERE ed.employment_status = 'Active'
            ORDER BY u.full_name
        """)

        employees = cursor.fetchall()

        print("\n========== AVAILABLE EMPLOYEES ==========")

        for employee in employees:
            print(
                "Employee ID:", employee["employee_id"],
                "| Name:", employee["full_name"],
                "| Department:", employee["department_name"]
            )

        new_employee_id = input(
            "\nEnter New Employee ID: "
        ).strip()

        if not new_employee_id.isdigit() or int(new_employee_id) <= 0:
            print("Invalid Employee ID!")
            return

        new_employee_id = int(new_employee_id)

        # Validate selected employee
        cursor.execute("""
            SELECT employee_id
            FROM employee_details
            WHERE employee_id = %s
              AND employment_status = 'Active'
        """, (new_employee_id,))

        if cursor.fetchone() is None:
            print("Employee not found or inactive!")
            return

        if new_employee_id == selected["employee_id"]:
            print("This task is already assigned to this employee.")
            return

        # Check whether the new employee already has this task
        cursor.execute("""
            SELECT assignment_id
            FROM task_assignments
            WHERE task_id = %s
              AND employee_id = %s
        """, (selected["task_id"], new_employee_id))

        if cursor.fetchone() is not None:
            print("This employee already has this task assigned!")
            return

        # Get old and new employee names
        cursor.execute("""
            SELECT u.full_name
            FROM employee_details ed
            JOIN users u ON ed.user_id = u.user_id
            WHERE ed.employee_id = %s
        """, (selected["employee_id"],))

        old_employee = cursor.fetchone()

        cursor.execute("""
            SELECT u.full_name
            FROM employee_details ed
            JOIN users u ON ed.user_id = u.user_id
            WHERE ed.employee_id = %s
        """, (new_employee_id,))

        new_employee = cursor.fetchone()

        confirm = input(
            f"\nReassign from {old_employee['full_name']} "
            f"to {new_employee['full_name']}? (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Reassignment cancelled.")
            return

        # Update existing assignment
        cursor.execute("""
            UPDATE task_assignments
            SET employee_id = %s
            WHERE assignment_id = %s
        """, (new_employee_id, assignment_id))

        # Record reassignment in history
        cursor.execute("""
            INSERT INTO task_status_history
            (
                assignment_id,
                old_status_id,
                new_status_id,
                changed_by,
                remarks
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (
            assignment_id,
            selected["status_id"],
            selected["status_id"],
            user["user_id"],
            f"Task reassigned from {old_employee['full_name']} "
            f"to {new_employee['full_name']}"
        ))

        connection.commit()

        print("\nTask reassigned successfully!")
        print("Previous Employee:", old_employee["full_name"])
        print("New Employee     :", new_employee["full_name"])

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print("Reassignment Error:", error)

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def view_task_history():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                h.history_id,
                h.assignment_id,
                t.task_title,
                old_status.status_name AS old_status,
                new_status.status_name AS new_status,
                admin.full_name AS changed_by,
                h.remarks,
                h.changed_at
            FROM task_status_history h
            JOIN task_assignments ta
                ON h.assignment_id = ta.assignment_id
            JOIN tasks t
                ON ta.task_id = t.task_id
            LEFT JOIN task_statuses old_status
                ON h.old_status_id = old_status.status_id
            JOIN task_statuses new_status
                ON h.new_status_id = new_status.status_id
            JOIN users admin
                ON h.changed_by = admin.user_id
            ORDER BY h.changed_at DESC
        """

        cursor.execute(query)
        history = cursor.fetchall()

        print("\n========== TASK HISTORY ==========")

        if not history:
            print("No task history available.")
            return

        for row in history:
            print("\nHistory ID    :", row["history_id"])
            print("Assignment ID :", row["assignment_id"])
            print("Task          :", row["task_title"])
            print("Old Status    :", row["old_status"] or "New Assignment")
            print("New Status    :", row["new_status"])
            print("Changed By    :", row["changed_by"])
            print("Remarks       :", row["remarks"] or "No remarks")
            print("Changed At    :", row["changed_at"])
            print("-" * 50)

    except Exception as error:
        print("Task History Error:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 3. ADMIN DASHBOARD
# ==========================================

def admin_dashboard(user):

    while True:

        print("\n========== ADMIN DASHBOARD ==========")
        print("Welcome,", user["full_name"])
        print("\n1. View Admins")
        print("2. View Employees")
        print("3. Create Task")
        print("4. Assign Task")
        print("5. View Reports")
        print("6. Employee-wise Task Report")
        print("7. View All Tasks")
        print("8. Search Tasks")
        print("9. Delete Task")
        print("10. Edit Task")
        print("11. Reassign Task")
        print("12. View Task History")
        print("13. Logout")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            view_admins()
            
        elif choice == "2":
            
            view_employees()

        elif choice == "3":

            create_task(user)

        elif choice == "4":

            assign_task(user)

        elif choice == "5":
            
            view_reports()

        elif choice == "6":

            employee_task_report()

        elif choice == "7":

            view_all_tasks()

        elif choice == "8":

            search_tasks()

        elif choice == "9":

            delete_task()
        
        elif choice == "10":
    
            edit_task(user)

        elif choice == "11":

            reassign_task(user)

        elif choice == "12":

            view_task_history()

        elif choice == "13":

            print("\nAdmin logged out successfully!")
            break
    

        else:

            print("\nInvalid choice! Please try again.")
