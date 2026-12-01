
import tkinter as tk
from tkinter import messagebox
import json
import os
import hashlib
import subprocess
import sys

# ---------------- FILE SETTINGS ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USER_FILE = os.path.join(BASE_DIR, "users.json")
GUI_FILE = os.path.join(BASE_DIR, "gui.py")


# ---------------- USER MANAGEMENT ----------------

def load_users():
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r", encoding="utf-8") as file:
                users = json.load(file)

            return users if isinstance(users, dict) else {}

        except (json.JSONDecodeError, OSError):
            messagebox.showerror(
                "File Error",
                "Unable to read users.json."
            )
            return {}

    return {}


def save_users(users):
    try:
        with open(USER_FILE, "w", encoding="utf-8") as file:
            json.dump(users, file, indent=4)

        return True

    except OSError as error:
        messagebox.showerror("Save Error", str(error))
        return False


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ---------------- REGISTER ----------------

def register():
    username = username_entry.get().strip()
    password = password_entry.get()
    confirm = confirm_entry.get()

    if not username or not password or not confirm:
        messagebox.showwarning(
            "Missing Details",
            "Please fill in all fields."
        )
        return

    if len(password) < 6:
        messagebox.showwarning(
            "Weak Password",
            "Password must contain at least 6 characters."
        )
        return

    if password != confirm:
        messagebox.showerror(
            "Error",
            "Passwords do not match."
        )
        return

    users = load_users()

    if username in users:
        messagebox.showerror(
            "Error",
            "Username already exists."
        )
        return

    users[username] = hash_password(password)

    if save_users(users):
        messagebox.showinfo(
            "Success",
            "Registration successful! Please log in."
        )

        username_entry.delete(0, tk.END)
        password_entry.delete(0, tk.END)
        confirm_entry.delete(0, tk.END)


# ---------------- LOGIN ----------------

def login():
    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:
        messagebox.showwarning(
            "Missing Details",
            "Enter username and password."
        )
        return

    users = load_users()

    if username not in users:
        messagebox.showerror(
            "Login Failed",
            "Invalid username or password."
        )
        return

    if users[username] != hash_password(password):
        messagebox.showerror(
            "Login Failed",
            "Invalid username or password."
        )
        return

    if not os.path.exists(GUI_FILE):
        messagebox.showerror(
            "File Not Found",
            "gui.py was not found in the project folder."
        )
        return

    messagebox.showinfo(
        "Welcome",
        "Login successful!"
    )

    # Hide Login window
    root.withdraw()

    try:
        # Open Dashboard and wait until it closes
        result = subprocess.run(
            [sys.executable, GUI_FILE],
            cwd=BASE_DIR
        )

        if result.returncode != 0:
            messagebox.showerror(
                "Dashboard Error",
                "The dashboard closed because of an error. "
                "Please check the VS Code terminal."
            )

    except Exception as error:
        messagebox.showerror(
            "Dashboard Error",
            str(error)
        )

    finally:
        # Show Login window again after Dashboard closes
        if root.winfo_exists():
            root.deiconify()
            password_entry.delete(0, tk.END)


# ---------------- LOGIN WINDOW ----------------

root = tk.Tk()

root.title("Student Study Planner - Login")
root.geometry("420x480")
root.configure(bg="#F1F5F9")
root.resizable(False, False)


# ---------------- TITLE ----------------

title = tk.Label(
    root,
    text="STUDENT STUDY PLANNER",
    font=("Arial", 18, "bold"),
    bg="#F1F5F9",
    fg="#1E3A8A"
)
title.pack(pady=25)


# ---------------- USERNAME ----------------

tk.Label(
    root,
    text="Username",
    font=("Arial", 11),
    bg="#F1F5F9"
).pack()

username_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=28
)
username_entry.pack(pady=8)


# ---------------- PASSWORD ----------------

tk.Label(
    root,
    text="Password",
    font=("Arial", 11),
    bg="#F1F5F9"
).pack()

password_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=28,
    show="*"
)
password_entry.pack(pady=8)


# ---------------- CONFIRM PASSWORD ----------------

tk.Label(
    root,
    text="Confirm Password (Registration)",
    font=("Arial", 10),
    bg="#F1F5F9"
).pack()

confirm_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=28,
    show="*"
)
confirm_entry.pack(pady=8)


# ---------------- LOGIN BUTTON ----------------

tk.Button(
    root,
    text="LOGIN",
    command=login,
    font=("Arial", 11, "bold"),
    bg="#2563EB",
    fg="white",
    width=22,
    cursor="hand2"
).pack(pady=12)


# ---------------- REGISTER BUTTON ----------------

tk.Button(
    root,
    text="REGISTER",
    command=register,
    font=("Arial", 11, "bold"),
    bg="#16A34A",
    fg="white",
    width=22,
    cursor="hand2"
).pack(pady=5)


# ---------------- START APPLICATION ----------------

root.mainloop()
