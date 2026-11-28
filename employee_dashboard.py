
from database import get_connection


# ==========================================
# 1. VIEW MY ASSIGNED TASKS
# ==========================================

def view_my_tasks(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                t.task_id,
                t.task_title,
                t.task_description,
                tc.category_name,
                p.priority_name,
                ts.status_name,
                ta.progress_percent,
                t.start_date,
                t.due_date,
                t.estimated_hours,
                admin.full_name
            FROM users u
            JOIN employee_details ed
                ON u.user_id = ed.user_id
            JOIN task_assignments ta
                ON ed.employee_id = ta.employee_id
            JOIN tasks t
                ON ta.task_id = t.task_id
            JOIN task_categories tc
                ON t.category_id = tc.category_id
            JOIN priorities p
                ON t.priority_id = p.priority_id
            JOIN task_statuses ts
                ON ta.status_id = ts.status_id
            JOIN users admin
                ON ta.assigned_by = admin.user_id
            WHERE u.user_id = %s
            ORDER BY t.due_date
        """

        cursor.execute(query, (user["user_id"],))

        tasks = cursor.fetchall()

        print("\n========== MY ASSIGNED TASKS ==========")

        if not tasks:
            print("\nNo tasks assigned to you yet!")
            return

        for task in tasks:

            print("\n----------------------------------------")
            print("Task ID:", task[0])
            print("Title:", task[1])
            print("Description:", task[2])
            print("Category:", task[3])
            print("Priority:", task[4])
            print("Status:", task[5])
            print("Progress:", str(task[6]) + "%")
            print("Start Date:", task[7])
            print("Due Date:", task[8])
            print("Estimated Hours:", task[9])
            print("Assigned By:", task[10])
            print("----------------------------------------")

        print("\nTotal Assigned Tasks:", len(tasks))

    except Exception as error:
        print("Unable to display tasks:", error)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()



# ==========================================
# 2. UPDATE TASK PROGRESS
# ==========================================

def update_task_progress(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        print("\n========== UPDATE TASK PROGRESS ==========")

        # Step 1: Display tasks assigned to logged-in employee
        query = """
            SELECT
                ta.assignment_id,
                t.task_id,
                t.task_title,
                ta.progress_percent,
                ts.status_name
            FROM task_assignments ta
            JOIN tasks t
                ON ta.task_id = t.task_id
            JOIN task_statuses ts
                ON ta.status_id = ts.status_id
            JOIN employee_details ed
                ON ta.employee_id = ed.employee_id
            WHERE ed.user_id = %s
            ORDER BY ta.assignment_id
        """

        cursor.execute(query, (user["user_id"],))
        tasks = cursor.fetchall()

        if not tasks:
            print("\nNo assigned tasks available!")
            return

        print("\nYOUR ASSIGNED TASKS")
        print("-" * 65)

        for task in tasks:
            print(
                "Assignment ID:", task[0],
                "| Task ID:", task[1],
                "| Title:", task[2],
                "| Progress:", str(task[3]) + "%",
                "| Status:", task[4]
            )

        # Step 2: Select assignment
        assignment_id = int(
            input("\nEnter Assignment ID: ")
        )

        selected_task = None

        for task in tasks:
            if task[0] == assignment_id:
                selected_task = task
                break

        if selected_task is None:
            print("Invalid assignment ID!")
            return

        old_progress = selected_task[3]
        old_status = selected_task[4]

        # Step 3: Get new progress
        new_progress = int(
            input("Enter new progress (0-100): ")
        )

        if new_progress < 0 or new_progress > 100:
            print("Progress must be between 0 and 100!")
            return

        # Step 4: Determine new status
        if new_progress == 0:
            new_status_name = "Pending"

        elif new_progress == 100:
            new_status_name = "Completed"

        else:
            new_status_name = "In Progress"

        # Step 5: Get new status ID
        cursor.execute("""
            SELECT status_id
            FROM task_statuses
            WHERE status_name = %s
        """, (new_status_name,))

        status_result = cursor.fetchone()

        if status_result is None:
            print("Required task status is missing!")
            return

        new_status_id = status_result[0]

        # Step 6: Update assignment
        completed_at = None

        if new_progress == 100:
            cursor.execute("""
                UPDATE task_assignments
                SET
                    progress_percent = %s,
                    status_id = %s,
                    completed_at = CURRENT_TIMESTAMP
                WHERE assignment_id = %s
                  AND employee_id = (
                      SELECT ed.employee_id
                      FROM employee_details ed
                      WHERE ed.user_id = %s
                  )
            """, (
                new_progress,
                new_status_id,
                assignment_id,
                user["user_id"]
            ))

        else:
            cursor.execute("""
                UPDATE task_assignments
                SET
                    progress_percent = %s,
                    status_id = %s,
                    completed_at = NULL
                WHERE assignment_id = %s
                  AND employee_id = (
                      SELECT ed.employee_id
                      FROM employee_details ed
                      WHERE ed.user_id = %s
                  )
            """, (
                new_progress,
                new_status_id,
                assignment_id,
                user["user_id"]
            ))

        # Step 7: Save status history only if status changes
        if old_status != new_status_name:

            cursor.execute("""
                SELECT status_id
                FROM task_statuses
                WHERE status_name = %s
            """, (old_status,))

            old_status_result = cursor.fetchone()
            old_status_id = old_status_result[0]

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
                old_status_id,
                new_status_id,
                user["user_id"],
                "Progress updated to " + str(new_progress) + "%"
            ))

        # Step 8: Commit changes
        connection.commit()

        print("\nTask progress updated successfully!")
        print("Previous Progress:", str(old_progress) + "%")
        print("New Progress:", str(new_progress) + "%")
        print("Previous Status:", old_status)
        print("New Status:", new_status_name)

    except ValueError:
        if connection:
            connection.rollback()

        print("\nInvalid input! Enter valid numeric values.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("\nUnable to update task progress:", error)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()



# ==========================================
# 3. ADD TASK COMMENT
# ==========================================

def add_task_comment(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        print("\n========== ADD TASK COMMENT ==========")

        # Step 1: Display tasks assigned to logged-in employee
        query = """
            SELECT
                ta.assignment_id,
                t.task_id,
                t.task_title
            FROM task_assignments ta
            JOIN tasks t
                ON ta.task_id = t.task_id
            JOIN employee_details ed
                ON ta.employee_id = ed.employee_id
            WHERE ed.user_id = %s
            ORDER BY ta.assignment_id
        """

        cursor.execute(query, (user["user_id"],))
        tasks = cursor.fetchall()

        if not tasks:
            print("\nNo assigned tasks available!")
            return

        print("\nYOUR ASSIGNED TASKS")

        for task in tasks:
            print(
                "Assignment ID:", task[0],
                "| Task ID:", task[1],
                "| Title:", task[2]
            )

        # Step 2: Select assignment
        assignment_id = int(
            input("\nEnter Assignment ID: ")
        )

        selected_task = None

        for task in tasks:
            if task[0] == assignment_id:
                selected_task = task
                break

        if selected_task is None:
            print("Invalid assignment ID!")
            return

        # Step 3: Enter comment
        comment_text = input(
            "\nEnter your comment: "
        ).strip()

        if not comment_text:
            print("Comment cannot be empty!")
            return

        # Step 4: Insert comment into database
        insert_query = """
            INSERT INTO comments
            (
                task_id,
                user_id,
                comment_text
            )
            VALUES (%s, %s, %s)
        """

        values = (
            selected_task[1],
            user["user_id"],
            comment_text
        )

        cursor.execute(insert_query, values)

        connection.commit()

        print("\nComment added successfully!")
        print("Task ID:", selected_task[1])
        print("Comment:", comment_text)

    except ValueError:
        if connection:
            connection.rollback()

        print("\nInvalid assignment ID!")

    except Exception as error:
        if connection:
            connection.rollback()

        print("\nUnable to add comment:", error)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


def view_task_comments(user):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                c.comment_id,
                t.task_title,
                u.full_name AS commented_by,
                c.comment_text,
                c.created_at
            FROM comments c
            JOIN tasks t
                ON c.task_id = t.task_id
            JOIN users u
                ON c.user_id = u.user_id
            JOIN task_assignments ta
                ON c.task_id = ta.task_id
            JOIN employee_details ed
                ON ta.employee_id = ed.employee_id
            WHERE ed.user_id = %s
            ORDER BY c.created_at DESC
        """

        cursor.execute(query, (user["user_id"],))
        comments = cursor.fetchall()

        if not comments:
            print("\nNo comments available for your tasks.")
            return

        print("\n========== TASK COMMENTS ==========")

        for comment in comments:
            print("\nComment ID:", comment["comment_id"])
            print("Task:", comment["task_title"])
            print("Commented By:", comment["commented_by"])
            print("Comment:", comment["comment_text"])
            print("Date:", comment["created_at"])
            print("-----------------------------------")

    except Exception as error:
        print("Error viewing comments:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# ==========================================
# 2. EMPLOYEE DASHBOARD
# ==========================================

def employee_dashboard(user):

    while True:

        print("\n========== EMPLOYEE DASHBOARD ==========")
        print("Welcome,", user["full_name"])

        print("1. View My Tasks")
        print("2. Update Task Progress")
        print("3. Add Task Comment")
        print("4. View Task Comments")
        print("5. View My Profile")
        print("6. Logout")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            view_my_tasks(user)

        elif choice == "2":

            update_task_progress(user)

        elif choice == "3":

            add_task_comment(user)
        
        elif choice == "4":

            view_task_comments(user)

        elif choice == "5":

            print("\n========== MY PROFILE ==========")
            print("Username:", user["username"])
            print("Name:", user["full_name"])
            print("Email:", user["email"])
            print("Role:", user["role_name"])

        elif choice == "6":

            print("\nEmployee logged out successfully!")
            break

        else:

            print("\nInvalid choice! Please try again.")
