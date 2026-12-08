tasks = []

def add_task(task):
    tasks.append({"task": task, "done": False})

def complete_task(index):
    tasks[index]["done"] = True

def show_tasks():
    for i, task in enumerate(tasks):
        status = "Done" if task["done"] else "Pending"
        print(f"{i + 1}. {task['task']} - {status}")

if __name__ == "__main__":
    while True:
        print("\n1. Add  2. Show  3. Complete  4. Exit")
        choice = input("Choose: ")
        if choice == "1":
            add_task(input("Task: "))
        elif choice == "2":
            show_tasks()
        elif choice == "3":
            complete_task(int(input("Task number: ")) - 1)
        elif choice == "4":
            break
