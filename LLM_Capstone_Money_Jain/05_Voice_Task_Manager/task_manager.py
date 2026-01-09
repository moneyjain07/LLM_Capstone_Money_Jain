import json
from datetime import datetime

TASKS_FILE = "tasks.json"

def load_tasks():
    try:
        with open(TASKS_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)

def add_task(task, priority, due):
    tasks = load_tasks()
    tasks.append({
        "task": task,
        "priority": priority,
        "due": due,
        "status": "Pending"
    })
    save_tasks(tasks)

def list_tasks():
    tasks = load_tasks()
    for i, t in enumerate(tasks, 1):
        print(f"{i}. {t['task']} | {t['priority']} | {t['status']} | Due: {t['due']}")

def complete_task(index):
    tasks = load_tasks()
    tasks[index]["status"] = "Completed"
    save_tasks(tasks)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "add":
            task = sys.argv[2] if len(sys.argv) > 2 else ""
            priority = sys.argv[3] if len(sys.argv) > 3 else "Medium"
            due = sys.argv[4] if len(sys.argv) > 4 else "No due date"
            add_task(task, priority, due)
            print(f"Task '{task}' added successfully!")
            
        elif command == "list":
            list_tasks()
            
        elif command == "complete":
            index = int(sys.argv[2]) - 1 if len(sys.argv) > 2 else -1
            complete_task(index)
            print(f"Task {index + 1} marked as completed!")
    else:
        # Default: show all tasks
        list_tasks()
