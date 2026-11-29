tasks = []

def show_menu():
    print("\n===== STUDENT STUDY PLANNER =====")
    print("1. Add Study Task")
    print("2. View Study Tasks")
    print("3. Exit")

while True:
    show_menu()

    choice = input("Enter your choice: ")

    if choice == "1":
        subject = input("Enter subject name: ")
        task = input("Enter study task: ")

        tasks.append({
            "subject": subject,
            "task": task
        })

        print("Task added successfully!")

    elif choice == "2":
        if len(tasks) == 0:
            print("No study tasks available.")
        else:
            print("\nYour Study Tasks:")

            for i, item in enumerate(tasks, start=1):
                print(f"{i}. {item['subject']} - {item['task']}")

    elif choice == "3":
        print("Thank you for using Student Study Planner!")
        break

    else:
        print("Invalid choice. Please try again.")