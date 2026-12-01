import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import shutil
from datetime import datetime, date, timedelta

# ---------------- FILE SETTINGS ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "tasks.json")
BACKUP_FILE = os.path.join(BASE_DIR, "tasks_backup.json")

tasks = []


# ---------------- DATA MANAGEMENT ----------------

def normalize_task(task):
    task.setdefault("status", "Pending")
    task.setdefault("deadline", "Not set")
    task.setdefault("priority", "Medium")
    task.setdefault("created_at", "Not recorded")
    task.setdefault("completed_at", "Not recorded")
    return task


def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid task file format.")

        for task in data:
            if not isinstance(task, dict):
                raise ValueError("A task record is invalid.")
            normalize_task(task)

        return data

    except (OSError, ValueError, json.JSONDecodeError) as error:
        messagebox.showerror("File Error", str(error))
        return []


tasks = load_tasks()


def save_tasks():
    try:
        if os.path.exists(FILE_NAME):
            shutil.copy2(FILE_NAME, BACKUP_FILE)

        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=4)

        return True

    except OSError as error:
        messagebox.showerror("Save Error", str(error))
        return False


# ---------------- COLORS ----------------

NAVY = "#172B4D"
BLUE = "#24476B"
LIGHT_BG = "#F3F6FB"
WHITE = "#FFFFFF"
TEXT = "#24344D"
GREEN = "#219653"
RED = "#D64545"
ORANGE = "#E59A28"
PURPLE = "#7655C5"
MUTED = "#718096"


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("Student Study Planner")
root.geometry("1250x780")
root.minsize(1000, 650)
root.configure(bg=LIGHT_BG)


# ---------------- STYLES ----------------

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=TEXT,
    rowheight=34,
    fieldbackground=WHITE,
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background=NAVY,
    foreground=WHITE,
    font=("Arial", 10, "bold"),
    padding=10
)

style.map(
    "Treeview",
    background=[("selected", "#D9E8FA")],
    foreground=[("selected", NAVY)]
)

style.configure(
    "Horizontal.TProgressbar",
    troughcolor="#DFE6EF",
    background=GREEN,
    thickness=15
)


# ---------------- HEADER ----------------

header = tk.Frame(root, bg=NAVY, height=75)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="STUDENT STUDY PLANNER",
    font=("Arial", 23, "bold"),
    bg=NAVY,
    fg=WHITE
).pack(pady=(12, 0))

tk.Label(
    header,
    text="Organize your learning • Track your progress • Achieve your goals",
    font=("Arial", 9),
    bg=NAVY,
    fg="#D7E4F3"
).pack(pady=3)


# ---------------- STATISTICS CARDS ----------------

stats_frame = tk.Frame(root, bg=LIGHT_BG)
stats_frame.pack(fill="x", padx=18, pady=14)


def create_stat_card(parent, title, color):
    card = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground="#DCE3EC",
        highlightthickness=1
    )

    card.pack(side="left", expand=True, fill="x", padx=6)

    tk.Frame(card, bg=color, height=5).pack(fill="x")

    value_label = tk.Label(
        card,
        text="0",
        font=("Arial", 22, "bold"),
        fg=color,
        bg=WHITE
    )
    value_label.pack(pady=(10, 2))

    tk.Label(
        card,
        text=title,
        font=("Arial", 10, "bold"),
        fg=MUTED,
        bg=WHITE
    ).pack(pady=(0, 12))

    return value_label


total_value = create_stat_card(stats_frame, "TOTAL TASKS", BLUE)
completed_value = create_stat_card(stats_frame, "COMPLETED", GREEN)
pending_value = create_stat_card(stats_frame, "PENDING", ORANGE)
progress_value = create_stat_card(stats_frame, "PROGRESS", PURPLE)


# ---------------- PROGRESS BAR ----------------

progress_frame = tk.Frame(root, bg=WHITE)
progress_frame.pack(fill="x", padx=24, pady=(0, 12))

progress_top = tk.Frame(progress_frame, bg=WHITE)
progress_top.pack(fill="x", padx=12, pady=(8, 3))

tk.Label(
    progress_top,
    text="OVERALL STUDY PROGRESS",
    font=("Arial", 10, "bold"),
    bg=WHITE,
    fg=TEXT
).pack(side="left")

progress_text = tk.Label(
    progress_top,
    text="0% completed",
    font=("Arial", 10, "bold"),
    bg=WHITE,
    fg=GREEN
)
progress_text.pack(side="right")

progress_bar = ttk.Progressbar(
    progress_frame,
    style="Horizontal.TProgressbar",
    maximum=100
)
progress_bar.pack(fill="x", padx=12, pady=(3, 12))


# ---------------- MAIN CONTENT ----------------

content_frame = tk.Frame(root, bg=LIGHT_BG)


content_frame.grid_columnconfigure(0, weight=4)
content_frame.grid_columnconfigure(1, weight=1)
content_frame.grid_rowconfigure(0, weight=1)


# ---------------- TASK TABLE AREA ----------------

table_frame = tk.Frame(
    content_frame,
    bg=WHITE,
    highlightbackground="#DCE3EC",
    highlightthickness=1
)

table_frame.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 8)
)

tk.Label(
    table_frame,
    text="MY STUDY TASKS",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=NAVY
).pack(anchor="w", padx=12, pady=(10, 5))


# ---------------- SEARCH BAR ----------------

search_frame = tk.Frame(table_frame, bg=WHITE)
search_frame.pack(fill="x", padx=10, pady=5)

search_entry = tk.Entry(
    search_frame,
    font=("Arial", 10),
    relief="solid",
    bd=1
)
search_entry.pack(side="left", fill="x", expand=True, ipady=6)

search_entry.insert(0, "Search subject or task...")


def on_search_focus(event):
    if search_entry.get() == "Search subject or task...":
        search_entry.delete(0, "end")


search_entry.bind("<FocusIn>", on_search_focus)


# ---------------- TREEVIEW ----------------

columns = ("Subject", "Task", "Status", "Deadline", "Priority")

task_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="browse"
)

for column in columns:
    task_table.heading(column, text=column)
    task_table.column(column, width=120, anchor="center")

task_table.column("Task", width=190)

task_table.tag_configure(
    "completed",
    foreground=GREEN
)

task_table.tag_configure(
    "pending",
    foreground=TEXT
)

task_table.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(10, 0),
    pady=(5, 12)
)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=task_table.yview
)

task_table.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y", pady=(5, 12))


# ---------------- SUBJECT CHART AREA ----------------

chart_frame = tk.Frame(
    content_frame,
    bg=WHITE,
    highlightbackground="#DCE3EC",
    highlightthickness=1,
    width=260
)

chart_frame.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=(8, 0)
)

chart_frame.grid_propagate(False)

tk.Label(
    chart_frame,
    text="SUBJECT PROGRESS",
    font=("Arial", 12, "bold"),
    bg=WHITE,
    fg=NAVY
).pack(pady=(12, 5))

chart_canvas = tk.Canvas(
    chart_frame,
    bg=WHITE,
    highlightthickness=0
)
chart_canvas.pack(fill="both", expand=True, padx=8, pady=8)


def draw_subject_chart():
    chart_canvas.delete("all")

    subjects = {}

    for task in tasks:
        subject = task.get("subject", "Unknown")

        if subject not in subjects:
            subjects[subject] = [0, 0]

        subjects[subject][0] += 1

        if task.get("status") == "Completed":
            subjects[subject][1] += 1

    if not subjects:
        chart_canvas.create_text(
            120, 100,
            text="No subject data yet",
            fill=MUTED,
            font=("Arial", 10)
        )
        return

    width = max(chart_canvas.winfo_width(), 220)
    y = 20

    for subject, values in list(subjects.items())[:10]:
        total, completed = values
        percentage = completed / total * 100

        chart_canvas.create_text(
            8, y,
            text=subject[:22],
            anchor="w",
            fill=TEXT,
            font=("Arial", 9, "bold")
        )

        y += 17

        bar_width = width - 35

        chart_canvas.create_rectangle(
            8, y,
            8 + bar_width, y + 12,
            fill="#E7EDF5",
            outline=""
        )

        chart_canvas.create_rectangle(
            8, y,
            8 + bar_width * percentage / 100, y + 12,
            fill=GREEN,
            outline=""
        )

        chart_canvas.create_text(
            width - 8, y + 6,
            text=f"{percentage:.0f}%",
            anchor="e",
            fill=NAVY,
            font=("Arial", 8, "bold")
        )

        y += 32


# ---------------- DASHBOARD UPDATE ----------------

def update_dashboard():
    total = len(tasks)

    completed = sum(
        task.get("status") == "Completed"
        for task in tasks
    )

    pending = total - completed

    percentage = (
        completed / total * 100
        if total else 0
    )

    total_value.config(text=str(total))
    completed_value.config(text=str(completed))
    pending_value.config(text=str(pending))
    progress_value.config(text=f"{percentage:.1f}%")

    progress_text.config(
        text=f"{percentage:.1f}% completed"
    )

    progress_bar["value"] = percentage

    draw_subject_chart()


# ---------------- TABLE DISPLAY ----------------

def populate_table(keyword=""):
    for item in task_table.get_children():
        task_table.delete(item)

    keyword = keyword.lower().strip()

    for index, task in enumerate(tasks):
        subject = str(task.get("subject", ""))
        name = str(task.get("task", ""))

        if keyword and keyword not in subject.lower() and keyword not in name.lower():
            continue

        tag = (
            "completed"
            if task.get("status") == "Completed"
            else "pending"
        )

        task_table.insert(
            "",
            "end",
            iid=str(index),
            values=(
                subject,
                name,
                task.get("status", "Pending"),
                task.get("deadline", "Not set"),
                task.get("priority", "Medium")
            ),
            tags=(tag,)
        )

    update_dashboard()


def refresh_tasks():
    populate_table()


def selected_task_index():
    selected = task_table.selection()

    if not selected:
        messagebox.showwarning(
            "Select Task",
            "Please select a task first."
        )
        return None

    return int(selected[0])


# ---------------- SEARCH ----------------

def search_tasks():
    keyword = search_entry.get()

    if keyword == "Search subject or task...":
        keyword = ""

    populate_table(keyword)


def clear_search():
    search_entry.delete(0, "end")
    populate_table()


search_entry.bind("<Return>", lambda event: search_tasks())


# ---------------- FORM WINDOW ----------------

def open_task_form(title, existing_task=None):
    window = tk.Toplevel(root)
    window.title(title)
    window.geometry("420x440")
    window.configure(bg=WHITE)
    window.transient(root)
    window.grab_set()

    tk.Label(
        window,
        text=title.upper(),
        font=("Arial", 17, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(pady=18)

    fields = {}

    field_names = [
        "Subject",
        "Task Name",
        "Deadline (YYYY-MM-DD)"
    ]

    old_values = [
        existing_task.get("subject", "") if existing_task else "",
        existing_task.get("task", "") if existing_task else "",
        existing_task.get("deadline", "") if existing_task else ""
    ]

    for label, value in zip(field_names, old_values):
        tk.Label(
            window,
            text=label,
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=38, pady=(7, 2))

        entry = tk.Entry(
            window,
            font=("Arial", 11),
            width=38,
            relief="solid",
            bd=1
        )
        entry.pack(padx=35, ipady=6)

        entry.insert(0, value)
        fields[label] = entry

    tk.Label(
        window,
        text="Priority",
        bg=WHITE,
        fg=TEXT,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", padx=38, pady=(10, 3))

    priority_box = ttk.Combobox(
        window,
        values=["High", "Medium", "Low"],
        state="readonly",
        width=35
    )

    priority_box.set(
        existing_task.get("priority", "Medium")
        if existing_task else "Medium"
    )

    priority_box.pack(ipady=4)

    def save_form():
        subject = fields["Subject"].get().strip()
        name = fields["Task Name"].get().strip()
        deadline = fields["Deadline (YYYY-MM-DD)"].get().strip()
        priority = priority_box.get()

        if not subject or not name:
            messagebox.showwarning(
                "Missing Details",
                "Enter subject and task name.",
                parent=window
            )
            return

        try:
            datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter the date in YYYY-MM-DD format.",
                parent=window
            )
            return

        if existing_task is None:
            new_task = {
                "subject": subject,
                "task": name,
                "status": "Pending",
                "deadline": deadline,
                "priority": priority,
                "created_at": date.today().isoformat(),
                "completed_at": "Not recorded"
            }

            tasks.append(new_task)

            if save_tasks():
                refresh_tasks()
                messagebox.showinfo(
                    "Success",
                    "Task added successfully!",
                    parent=window
                )
                window.destroy()
            else:
                tasks.pop()

        else:
            old_task = existing_task.copy()

            existing_task["subject"] = subject
            existing_task["task"] = name
            existing_task["deadline"] = deadline
            existing_task["priority"] = priority

            if save_tasks():
                refresh_tasks()
                window.destroy()
                messagebox.showinfo(
                    "Success",
                    "Task updated successfully!"
                )
            else:
                existing_task.clear()
                existing_task.update(old_task)

    tk.Button(
        window,
        text="SAVE TASK",
        command=save_form,
        bg=GREEN,
        fg=WHITE,
        font=("Arial", 10, "bold"),
        width=22,
        relief="flat",
        pady=9,
        cursor="hand2"
    ).pack(pady=20)

def logout():
    if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
        root.destroy()
        
# ---------------- ADD TASK ----------------

def add_task():
    open_task_form("Add Study Task")


# ---------------- EDIT TASK ----------------

def edit_task():
    index = selected_task_index()

    if index is None:
        return

    open_task_form("Edit Study Task", tasks[index])


# ---------------- COMPLETE TASK ----------------

def complete_task():
    index = selected_task_index()

    if index is None:
        return

    task = tasks[index]

    if task.get("status") == "Completed":
        messagebox.showinfo(
            "Information",
            "This task is already completed."
        )
        return

    old_status = task.get("status", "Pending")
    old_date = task.get("completed_at", "Not recorded")

    task["status"] = "Completed"
    task["completed_at"] = date.today().isoformat()

    if save_tasks():
        refresh_tasks()
        messagebox.showinfo(
            "Success",
            "Task completed successfully!"
        )
    else:
        task["status"] = old_status
        task["completed_at"] = old_date


# ---------------- DELETE TASK ----------------

def delete_task():
    index = selected_task_index()

    if index is None:
        return

    if messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this task?"
    ):
        deleted = tasks.pop(index)

        if save_tasks():
            refresh_tasks()
            messagebox.showinfo(
                "Deleted",
                "Task deleted successfully!"
            )
        else:
            tasks.insert(index, deleted)


# ---------------- SORT TASKS ----------------

def sort_tasks():
    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    sorted_items = sorted(
        enumerate(tasks),
        key=lambda item: priority_order.get(
            item[1].get("priority", "Medium"), 2
        )
    )

    for item in task_table.get_children():
        task_table.delete(item)

    for index, task in sorted_items:
        tag = (
            "completed"
            if task.get("status") == "Completed"
            else "pending"
        )

        task_table.insert(
            "",
            "end",
            iid=str(index),
            values=(
                task.get("subject", ""),
                task.get("task", ""),
                task.get("status", "Pending"),
                task.get("deadline", "Not set"),
                task.get("priority", "Medium")
            ),
            tags=(tag,)
        )


# ---------------- READABLE REPORT WINDOW ----------------

def show_report_window(title, report_text):
    """Display long reports in a readable, resizable window with scrolling."""
    window = tk.Toplevel(root)
    window.title(title)
    window.geometry("760x560")
    window.minsize(600, 420)
    window.configure(bg=LIGHT_BG)
    window.transient(root)

    header = tk.Frame(window, bg=NAVY, height=58)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text=title.upper(),
        font=("Arial", 16, "bold"),
        bg=NAVY,
        fg=WHITE
    ).pack(expand=True)

    body = tk.Frame(window, bg=WHITE)
    body.pack(fill="both", expand=True, padx=16, pady=16)

    report_box = tk.Text(
        body,
        wrap="word",
        font=("Consolas", 11),
        bg=WHITE,
        fg=TEXT,
        padx=16,
        pady=14,
        relief="flat",
        spacing1=3,
        spacing3=5
    )
    report_scroll = ttk.Scrollbar(
        body,
        orient="vertical",
        command=report_box.yview
    )
    report_box.configure(yscrollcommand=report_scroll.set)

    report_scroll.pack(side="right", fill="y")
    report_box.pack(side="left", fill="both", expand=True)
    report_box.insert("1.0", report_text)
    report_box.configure(state="disabled")

    tk.Button(
        window,
        text="CLOSE",
        command=window.destroy,
        bg=BLUE,
        fg=WHITE,
        activebackground=NAVY,
        activeforeground=WHITE,
        font=("Arial", 10, "bold"),
        relief="flat",
        padx=28,
        pady=8,
        cursor="hand2"
    ).pack(pady=(0, 14))


# ---------------- DEADLINE REMINDERS ----------------

def deadline_reminders():
    today = date.today()
    reminders = []

    for task in tasks:
        if task.get("status") == "Completed":
            continue

        try:
            due = datetime.strptime(
                task.get("deadline", ""),
                "%Y-%m-%d"
            ).date()
        except (ValueError, TypeError):
            continue

        if due < today:
            status = "OVERDUE"
        elif due == today:
            status = "DUE TODAY"
        else:
            status = "UPCOMING"

        reminders.append(
            f"SUBJECT : {task.get('subject', '')}\n"
            f"TASK    : {task.get('task', '')}\n"
            f"DEADLINE: {due}\n"
            f"STATUS  : {status}\n"
            f"PRIORITY: {task.get('priority', 'Medium')}\n"
            f"{'-' * 55}"
        )

    report = (
        f"DEADLINE REMINDERS\n"
        f"Date: {today}\n"
        f"Pending tasks with valid deadlines: {len(reminders)}\n"
        f"{'=' * 55}\n\n"
    )

    report += "\n\n".join(reminders) if reminders else (
        "There are no pending tasks with valid deadlines."
    )
    show_report_window("Deadline Reminders", report)


# ---------------- PROGRESS REPORT ----------------

def progress_report():
    total = len(tasks)

    if total == 0:
        show_report_window(
            "Progress Report",
            "STUDY PROGRESS\n"
            "==============================\n\n"
            "No tasks are available yet. Add a study task to begin tracking progress."
        )
        return

    completed = sum(
        task.get("status") == "Completed"
        for task in tasks
    )
    pending = total - completed
    percentage = completed / total * 100

    report = (
        "OVERALL STUDY PROGRESS\n"
        "=======================================================\n\n"
        f"Total tasks       : {total}\n"
        f"Completed tasks   : {completed}\n"
        f"Pending tasks     : {pending}\n"
        f"Completion rate   : {percentage:.1f}%\n\n"
        f"Progress bar      : [{'#' * round(percentage / 5)}"
        f"{'-' * (20 - round(percentage / 5))}] {percentage:.1f}%\n\n"
        "Keep working consistently. Every completed task brings you closer to your goal."
    )
    show_report_window("Progress Report", report)


# ---------------- SUBJECT REPORT ----------------

def subject_report():
    subjects = {}

    for task in tasks:
        subject = task.get("subject", "Unknown")

        if subject not in subjects:
            subjects[subject] = [0, 0]

        subjects[subject][0] += 1
        if task.get("status") == "Completed":
            subjects[subject][1] += 1

    if not subjects:
        show_report_window(
            "Subject Report",
            "SUBJECT-WISE PROGRESS\n"
            "==============================\n\n"
            "No tasks are available yet."
        )
        return

    report = (
        "SUBJECT-WISE STUDY PROGRESS\n"
        "=======================================================\n\n"
    )

    for subject, values in sorted(subjects.items()):
        total = values[0]
        completed = values[1]
        pending = total - completed
        percentage = completed / total * 100

        report += (
            f"SUBJECT: {subject}\n"
            f"  Total tasks     : {total}\n"
            f"  Completed       : {completed}\n"
            f"  Pending         : {pending}\n"
            f"  Progress        : {percentage:.1f}%\n"
            f"  [{'#' * round(percentage / 5)}"
            f"{'-' * (20 - round(percentage / 5))}]\n"
            f"{'-' * 55}\n\n"
        )

    show_report_window("Subject Report", report)


# ---------------- WEEKLY REPORT ----------------

def weekly_report():
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)

    completed_tasks = []

    for task in tasks:
        try:
            completed_date = datetime.strptime(
                task.get("completed_at", ""),
                "%Y-%m-%d"
            ).date()
        except (ValueError, TypeError):
            continue

        if monday <= completed_date <= sunday:
            completed_tasks.append(task)

    report = (
        "WEEKLY STUDY REPORT\n"
        "=======================================================\n"
        f"Week: {monday} to {sunday}\n\n"
        f"Tasks completed this week: {len(completed_tasks)}\n"
        f"{'-' * 55}\n\n"
    )

    if completed_tasks:
        for number, task in enumerate(completed_tasks, start=1):
            report += (
                f"{number}. {task.get('task', '')}\n"
                f"   Subject : {task.get('subject', '')}\n"
                f"   Priority: {task.get('priority', 'Medium')}\n"
                f"   Finished: {task.get('completed_at', 'Not recorded')}\n\n"
            )
    else:
        report += (
            "No tasks have been marked completed this week.\n"
            "Complete a task to see it included in your next weekly report."
        )

    show_report_window("Weekly Report", report)


# ---------------- CREATE BACKUP ----------------

def create_backup():
    if not os.path.exists(FILE_NAME):
        messagebox.showinfo(
            "Backup",
            "No task file available."
        )
        return

    try:
        shutil.copy2(FILE_NAME, BACKUP_FILE)

        messagebox.showinfo(
            "Backup",
            "Backup created successfully!"
        )

    except OSError as error:
        messagebox.showerror("Backup Error", str(error))


# ---------------- RESTORE BACKUP ----------------

def restore_backup():
    if not os.path.exists(BACKUP_FILE):
        messagebox.showwarning(
            "Restore",
            "No backup file found."
        )
        return

    if not messagebox.askyesno(
        "Restore Backup",
        "Replace current tasks with backup tasks?"
    ):
        return

    try:
        with open(BACKUP_FILE, "r", encoding="utf-8") as file:
            backup_data = json.load(file)

        if not isinstance(backup_data, list):
            raise ValueError("Invalid backup format.")

        for task in backup_data:
            if not isinstance(task, dict):
                raise ValueError("Invalid task in backup.")
            normalize_task(task)

        # Keep a separate copy of current data before restoring.
        if os.path.exists(FILE_NAME):
            shutil.copy2(
                FILE_NAME,
                os.path.join(BASE_DIR, "tasks_before_restore.json")
            )

        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(backup_data, file, indent=4)

        tasks.clear()
        tasks.extend(backup_data)

        refresh_tasks()

        messagebox.showinfo(
            "Restore",
            "Backup restored successfully!"
        )

    except (OSError, ValueError, json.JSONDecodeError) as error:
        messagebox.showerror("Restore Error", str(error))

# ---------------- LOGOUT ----------------

def logout():
    if messagebox.askyesno(
        "Logout",
        "Are you sure you want to logout?"
    ):
        root.destroy()
# ---------------- BUTTON DESIGN ----------------

button_frame = tk.Frame(root, bg=LIGHT_BG)
button_frame.pack(side="bottom", fill="x", padx=18, pady=8)
content_frame.pack(fill="both", expand=True, padx=18, pady=5)
buttons = [
    ("+ Add Task", add_task, GREEN),
    ("Complete", complete_task, BLUE),
    ("Edit Task", edit_task, PURPLE),
    ("Delete Task", delete_task, RED),
    ("Search", search_tasks, BLUE),
    ("Clear Search", clear_search, MUTED),
    ("Sort Priority", sort_tasks, BLUE),
    ("Reminders", deadline_reminders, ORANGE),
    ("Progress Report", progress_report, GREEN),
    ("Subject Report", subject_report, PURPLE),
    ("Weekly Report", weekly_report, BLUE),
    ("Create Backup", create_backup, GREEN),
    ("Restore Backup", restore_backup, ORANGE),
    ("Logout", logout, RED)
]

for index, (button_text, command, color) in enumerate(buttons):
    button = tk.Button(
        button_frame,
        text=button_text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=NAVY,
        activeforeground=WHITE,
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=8,
        pady=9,
        cursor="hand2"
    )

    button.grid(
        row=index // 4,
        column=index % 4,
        padx=5,
        pady=4,
        sticky="ew"
    )

for column in range(4):
    button_frame.grid_columnconfigure(column, weight=1)


# ---------------- START APPLICATION ----------------

refresh_tasks()

root.after(300, draw_subject_chart)

root.mainloop()