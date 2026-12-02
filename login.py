import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
import hashlib
import subprocess
import sys
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

USER_FILE = os.path.join(BASE_DIR, "users.json")
EMAIL_FILE = os.path.join(BASE_DIR, "user_emails.json")
GUI_FILE = os.path.join(BASE_DIR, "gui.py")


def load_json(filename):
    if not os.path.exists(filename):
        return {}

    try:
        with open(filename, "r") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        messagebox.showerror(
            "File Error",
            f"Could not read {os.path.basename(filename)}."
        )
        return {}


def save_json(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


def load_users():
    return load_json(USER_FILE)


def load_emails():
    return load_json(EMAIL_FILE)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def valid_email(email):
    pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"
    return re.match(pattern, email) is not None


def register():
    username = username_entry.get().strip()
    email = email_entry.get().strip().lower()
    password = password_entry.get()
    confirm = confirm_entry.get()

    if not username or not email or not password or not confirm:
        messagebox.showwarning("Missing Details", "Please fill in all fields.")
        return

    if not valid_email(email):
        messagebox.showwarning("Invalid Email", "Enter a valid email address.")
        return

    if len(password) < 6:
        messagebox.showwarning(
            "Weak Password",
            "Password must contain at least 6 characters."
        )
        return

    if password != confirm:
        messagebox.showerror("Password Error", "Passwords do not match.")
        return

    users = load_users()
    emails = load_emails()

    if username in users:
        messagebox.showerror("Registration Error", "Username already exists.")
        return

    if email in emails.values():
        messagebox.showerror(
            "Registration Error",
            "This email is already registered."
        )
        return

    users[username] = hash_password(password)
    emails[username] = email

    try:
        save_json(EMAIL_FILE, emails)
        save_json(USER_FILE, users)
    except OSError as error:
        users.pop(username, None)
        emails.pop(username, None)

        try:
            save_json(EMAIL_FILE, emails)
            save_json(USER_FILE, users)
        except OSError:
            pass

        messagebox.showerror("Save Error", str(error))
        return

    messagebox.showinfo(
        "Success",
        "Registration successful! You can now log in."
    )

    password_entry.delete(0, tk.END)
    confirm_entry.delete(0, tk.END)


def login():
    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:
        messagebox.showwarning(
            "Missing Details",
            "Enter your username and password."
        )
        return

    users = load_users()

    if username not in users:
        messagebox.showerror("Login Failed", "Username not found.")
        return

    if users[username] != hash_password(password):
        messagebox.showerror("Login Failed", "Incorrect password.")
        return

    # Add a recovery email for existing accounts if one is missing.
    emails = load_emails()

    if username not in emails:
        recovery_email = simpledialog.askstring(
            "Recovery Email",
            "Enter your recovery email address:",
            parent=root
        )

        if recovery_email:
            recovery_email = recovery_email.strip().lower()

            if valid_email(recovery_email):
                if recovery_email not in emails.values():
                    emails[username] = recovery_email
                    try:
                        save_json(EMAIL_FILE, emails)
                    except OSError as error:
                        messagebox.showwarning(
                            "Email Save Error",
                            f"Your login is successful, but email could not be saved: {error}"
                        )
                else:
                    messagebox.showwarning(
                        "Email Already Used",
                        "This email belongs to another account."
                    )
            else:
                messagebox.showwarning(
                    "Invalid Email",
                    "Your recovery email was not saved."
                )

    if not os.path.exists(GUI_FILE):
        messagebox.showerror("Error", "gui.py was not found.")
        return

    root.withdraw()

    try:
        subprocess.run(
            [sys.executable, GUI_FILE],
            cwd=BASE_DIR
        )
    except Exception as error:
        messagebox.showerror("Dashboard Error", str(error))
    finally:
        root.deiconify()
        password_entry.delete(0, tk.END)


# ---------------- LOGIN WINDOW ----------------

root = tk.Tk()
root.title("Student Study Planner - Login")
root.geometry("420x520")
root.resizable(False, False)

heading = tk.Label(
    root,
    text="STUDENT STUDY PLANNER",
    font=("Arial", 17, "bold")
)
heading.pack(pady=20)

tk.Label(root, text="Username", font=("Arial", 11)).pack()
username_entry = tk.Entry(root, width=32, font=("Arial", 11))
username_entry.pack(pady=7)

tk.Label(root, text="Email Address (for registration)", font=("Arial", 11)).pack()
email_entry = tk.Entry(root, width=32, font=("Arial", 11))
email_entry.pack(pady=7)

tk.Label(root, text="Password", font=("Arial", 11)).pack()
password_entry = tk.Entry(root, width=32, show="*", font=("Arial", 11))
password_entry.pack(pady=7)

tk.Label(root, text="Confirm Password (for registration)", font=("Arial", 11)).pack()
confirm_entry = tk.Entry(root, width=32, show="*", font=("Arial", 11))
confirm_entry.pack(pady=7)

tk.Button(
    root,
    text="LOGIN",
    width=22,
    command=login,
    bg="#2563EB",
    fg="white"
).pack(pady=12)

tk.Button(
    root,
    text="REGISTER",
    width=22,
    command=register,
    bg="#16A34A",
    fg="white"
).pack(pady=5)

root.mainloop()