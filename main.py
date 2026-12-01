import json
import os
import shutil
from datetime import datetime, date, timedelta

FILE_NAME = "tasks.json"
BACKUP_FILE = "tasks_backup.json"


# LOAD TASKS
def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid task data.")

        for task in data:
            task.setdefault("status", "Pending")
            task.setdefault("deadline", "Not set")
            task.setdefault("priority", "Medium")
            task.setdefault("created_at", "Not recorded")
            task.setdefault("completed_at", "Not recorded")

        return data

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print("Loading error:", error)
        return []


tasks = load_tasks()


# SAVE TASKS AND AUTOMATIC BACKUP
def save_tasks():
    try:
        if os.path.exists(FILE_NAME):
            shutil.copy2(FILE_NAME, BACKUP_FILE)

        with open(FILE_NAME, "w") as file:
            json.dump(tasks, file, indent=4)

        return True

    except OSError as error:
        print("Saving error:", error)
        return False


# ADD TASK
def add_task():
    subject = input("Enter subject name: ").strip()
    task_name = input("Enter study task: ").strip()

    if not subject or not task_name:
        print("Subject and task cannot be empty.")
        return

    while True:
        deadline = input("Enter deadline (YYYY-MM-DD): ")
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
            break
        except ValueError:
            print("Invalid date.")

    while True:
        priority = input("Priority (High/Medium/Low): ").strip().capitalize()
        if priority in ["High", "Medium", "Low"]:
            break
        print("Invalid priority.")

    new_task = {
        "subject": subject,
        "task": task_name,
        "status": "Pending",
        "deadline": deadline,
        "priority": priority,
        "created_at": date.today().isoformat(),
        "completed_at": "Not recorded"
    }

    tasks.append(new_task)

    if save_tasks():
        print("Task added successfully!")
    else:
        tasks.pop()


# VIEW TASKS
def view_tasks():
    if not tasks:
        print("No tasks available.")
        return

    print("\n===== STUDY TASKS =====")

    for i, task in enumerate(tasks, 1):
        print(f"\nTask Number: {i}")
        print("Subject:", task["subject"])
        print("Task:", task["task"])
        print("Status:", task["status"])
        print("Deadline:", task["deadline"])
        print("Priority:", task["priority"])


# COMPLETE TASK
def complete_task():
    if not tasks:
        print("No tasks available.")
        return

    view_tasks()

    try:
        number = int(input("Enter task number: "))

        if not 1 <= number <= len(tasks):
            print("Invalid task number.")
            return

        task = tasks[number - 1]

        if task["status"] == "Completed":
            print("Already completed.")
            return

        task["status"] = "Completed"
        task["completed_at"] = date.today().isoformat()

        if save_tasks():
            print("Task completed!")
    except ValueError:
        print("Enter a valid number.")


# DEADLINE REMINDERS
def deadline_reminder():
    today = date.today()
    found = False

    print("\n===== DEADLINE REMINDERS =====")

    for i, task in enumerate(tasks, 1):
        if task["status"] == "Completed":
            continue

        try:
            due = datetime.strptime(
                task["deadline"], "%Y-%m-%d"
            ).date()
        except (ValueError, TypeError):
            continue

        if due < today:
            status = "OVERDUE"
        elif due == today:
            status = "DUE TODAY"
        else:
            status = "UPCOMING"

        print(f"\n{i}. {task['subject']} - {task['task']}")
        print("Deadline:", due)
        print("Reminder:", status)
        found = True

    if not found:
        print("No pending reminders.")


# SORT TASKS
def sort_tasks_by_priority():
    priority_order = {"High": 1, "Medium": 2, "Low": 3}

    sorted_tasks = sorted(
        enumerate(tasks, 1),
        key=lambda item: priority_order.get(
            item[1].get("priority", "Medium"), 2
        )
    )

    print("\n===== PRIORITY SORTING =====")

    for number, task in sorted_tasks:
        print(
            number, task["subject"], task["task"],
            task["priority"], task["status"]
        )


# SEARCH TASKS
def search_tasks():
    keyword = input("Enter search keyword: ").strip().lower()

    if not keyword:
        print("Enter a keyword.")
        return

    found = False

    for i, task in enumerate(tasks, 1):
        if (
            keyword in task["subject"].lower()
            or keyword in task["task"].lower()
        ):
            print(f"\nTask {i}: {task['subject']} - {task['task']}")
            print("Status:", task["status"])
            print("Deadline:", task["deadline"])
            print("Priority:", task["priority"])
            found = True

    if not found:
        print("No matching tasks.")


# EDIT TASK
def edit_task():
    if not tasks:
        print("No tasks available.")
        return

    view_tasks()

    try:
        number = int(input("Enter task number to edit: "))

        if not 1 <= number <= len(tasks):
            print("Invalid number.")
            return

        task = tasks[number - 1]
        updated = task.copy()

        subject = input("New subject (Enter to skip): ").strip()
        name = input("New task (Enter to skip): ").strip()
        deadline = input("New deadline (Enter to skip): ").strip()
        priority = input("New priority (Enter to skip): ").strip().capitalize()

        if subject:
            updated["subject"] = subject

        if name:
            updated["task"] = name

        if deadline:
            try:
                datetime.strptime(deadline, "%Y-%m-%d")
                updated["deadline"] = deadline
            except ValueError:
                print("Invalid deadline. Keeping old deadline.")

        if priority:
            if priority in ["High", "Medium", "Low"]:
                updated["priority"] = priority
            else:
                print("Invalid priority. Keeping old priority.")

        old_task = task.copy()
        task.update(updated)

        if save_tasks():
            print("Task updated!")
        else:
            task.clear()
            task.update(old_task)

    except ValueError:
        print("Invalid task number.")


# DELETE TASK
def delete_task():
    if not tasks:
        print("No tasks available.")
        return

    view_tasks()

    try:
        number = int(input("Enter task number to delete: "))

        if not 1 <= number <= len(tasks):
            print("Invalid number.")
            return

        confirm = input("Confirm deletion (yes/no): ").lower()

        if confirm == "yes":
            deleted = tasks.pop(number - 1)

            if save_tasks():
                print("Deleted:", deleted["task"])
            else:
                tasks.insert(number - 1, deleted)
        else:
            print("Deletion cancelled.")

    except ValueError:
        print("Invalid number.")


# OVERALL PROGRESS
def study_progress_report():
    total = len(tasks)

    if total == 0:
        print("No tasks available.")
        return

    completed = sum(
        task["status"] == "Completed" for task in tasks
    )
    pending = total - completed
    percentage = completed / total * 100

    print("\n===== STUDY PROGRESS =====")
    print("Total:", total)
    print("Completed:", completed)
    print("Pending:", pending)
    print(f"Progress: {percentage:.2f}%")


# SUBJECT-WISE REPORT
def subject_wise_report():
    subjects = {}

    for task in tasks:
        subject = task["subject"]

        if subject not in subjects:
            subjects[subject] = [0, 0]

        subjects[subject][0] += 1

        if task["status"] == "Completed":
            subjects[subject][1] += 1

    if not subjects:
        print("No tasks available.")
        return

    print("\n===== SUBJECT-WISE REPORT =====")

    for subject, values in subjects.items():
        total, completed = values
        pending = total - completed
        percentage = completed / total * 100

        print("\nSubject:", subject)
        print("Total:", total)
        print("Completed:", completed)
        print("Pending:", pending)
        print(f"Progress: {percentage:.2f}%")


# WEEKLY REPORT
def weekly_study_report():
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)

    completed_this_week = []

    for task in tasks:
        try:
            completed_date = datetime.strptime(
                task.get("completed_at", ""), "%Y-%m-%d"
            ).date()
        except (ValueError, TypeError):
            continue

        if monday <= completed_date <= sunday:
            completed_this_week.append(task)

    pending = sum(
        task["status"] != "Completed" for task in tasks
    )

    print("\n===== WEEKLY REPORT =====")
    print("Week:", monday, "to", sunday)
    print("Completed this week:", len(completed_this_week))
    print("Currently pending:", pending)

    for task in completed_this_week:
        print(task["subject"], "-", task["task"])


# CREATE BACKUP
def create_backup():
    if not os.path.exists(FILE_NAME):
        print("No task file to back up.")
        return

    try:
        shutil.copy2(FILE_NAME, BACKUP_FILE)
        print("Backup created successfully!")
    except OSError as error:
        print("Backup error:", error)


# RESTORE BACKUP
def restore_backup():
    if not os.path.exists(BACKUP_FILE):
        print("No backup file found.")
        return

    confirm = input("Restore backup? (yes/no): ").lower()

    if confirm != "yes":
        print("Restore cancelled.")
        return

    try:
        with open(BACKUP_FILE, "r") as file:
            backup_data = json.load(file)

        if not isinstance(backup_data, list):
            print("Invalid backup.")
            return

        if os.path.exists(FILE_NAME):
            shutil.copy2(FILE_NAME, "tasks_before_restore.json")

        old_tasks = tasks.copy()
        tasks.clear()
        tasks.extend(backup_data)

        if save_tasks():
            print("Backup restored!")
        else:
            tasks.clear()
            tasks.extend(old_tasks)

    except (OSError, json.JSONDecodeError):
        print("Unable to restore backup.")


# MAIN MENU
def main():
    while True:
        print("\n===== STUDENT STUDY PLANNER =====")
        print("1. Add Study Task")
        print("2. View Study Tasks")
        print("3. Mark Task Completed")
        print("4. Deadline Reminders")
        print("5. Sort by Priority")
        print("6. Search Tasks")
        print("7. Edit Task")
        print("8. Delete Task")
        print("9. Study Progress Report")
        print("10. Subject-wise Report")
        print("11. Weekly Study Report")
        print("12. Create Backup")
        print("13. Restore Backup")
        print("14. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_task()
        elif choice == "2":
            view_tasks()
        elif choice == "3":
            complete_task()
        elif choice == "4":
            deadline_reminder()
        elif choice == "5":
            sort_tasks_by_priority()
        elif choice == "6":
            search_tasks()
        elif choice == "7":
            edit_task()
        elif choice == "8":
            delete_task()
        elif choice == "9":
            study_progress_report()
        elif choice == "10":
            subject_wise_report()
        elif choice == "11":
            weekly_study_report()
        elif choice == "12":
            create_backup()
        elif choice == "13":
            restore_backup()
        elif choice == "14":
            print("Thank you for using Student Study Planner!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()