import sys
import os

TASK_FILE = 'tasks.txt'

def print_error(message):
    """Prints an error message to sys.stderr."""
    print(f"Error: {message}", file=sys.stderr)

def print_warning(message):
    """Prints a warning message to sys.stderr."""
    print(f"Warning: {message}", file=sys.stderr)

def load_tasks():
    tasks = []
    if not os.path.exists(TASK_FILE):
        return tasks

    try:
        with open(TASK_FILE, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                parts = line.split('|')
                # Expected format: ID|Status|Priority|Description
                # Backward compatibility: ID|Status|Description
                
                try:
                    task_id = int(parts[0])
                    status = parts[1]
                    
                    if len(parts) == 4:
                        priority = parts[2]
                        description = parts[3]
                    elif len(parts) == 3:
                        priority = "P-"
                        description = parts[2]
                    else:
                        raise ValueError("Incorrect number of fields")
                        
                    tasks.append({
                        'id': task_id,
                        'status': status,
                        'priority': priority,
                        'description': description
                    })
                except (ValueError, IndexError) as e:
                    print_warning(f"Skipping malformed line {line_num} in {TASK_FILE}: {line} ({e})")
                    
    except IOError as e:
        print_error(f"Could not read {TASK_FILE}: {e}")
        
    return tasks

def save_tasks(tasks):
    try:
        with open(TASK_FILE, 'w') as f:
            for task in tasks:
                f.write(f"{task['id']}|{task['status']}|{task['priority']}|{task['description']}\n")
    except IOError as e:
        print_error(f"Could not write to {TASK_FILE}: {e}")

def get_next_id(tasks):
    return max([task['id'] for task in tasks]) + 1 if tasks else 1

def add_task(description):
    if not description:
        print_error("Task description cannot be empty.")
        return

    tasks = load_tasks()
    new_id = get_next_id(tasks)
    # Default priority is P-
    tasks.append({'id': new_id, 'status': '[ ]', 'priority': 'P-', 'description': description})
    save_tasks(tasks)
    print(f"Added task {new_id}: {description}")

def list_tasks():
    tasks = load_tasks()
    if not tasks:
        print("No tasks found.")
        return

    # Sort tasks: Priority 1-5, then P-, then by ID
    def sort_key(t):
        p = t['priority']
        if p == 'P-':
            p_val = 6
        else:
            try:
                p_val = int(p)
            except ValueError:
                p_val = 6 # Treat invalid priority as lowest
        return (p_val, t['id'])

    sorted_tasks = sorted(tasks, key=sort_key)

    print(f"{'ID':<5} {'Status':<8} {'Priority':<10} {'Description'}")
    print("-" * 40)
    for task in sorted_tasks:
        print(f"{task['id']:<5} {task['status']:<8} {task['priority']:<10} {task['description']}")

def complete_task(task_id):
    tasks = load_tasks()
    found = False
    for task in tasks:
        if task['id'] == task_id:
            task['status'] = '[X]'
            found = True
            break
    
    if found:
        save_tasks(tasks)
        print(f"Completed task {task_id}")
    else:
        print_error(f"Task {task_id} not found.")

def delete_task(task_id):
    tasks = load_tasks()
    original_len = len(tasks)
    tasks = [t for t in tasks if t['id'] != task_id]
    
    if len(tasks) < original_len:
        save_tasks(tasks)
        print(f"Deleted task {task_id}")
    else:
        print_error(f"Task {task_id} not found.")

def prioritize_task(task_id, priority_level):
    if not (1 <= priority_level <= 5):
        print_error("Priority level must be an integer between 1 and 5.")
        return

    tasks = load_tasks()
    found = False
    for task in tasks:
        if task['id'] == task_id:
            task['priority'] = str(priority_level)
            found = True
            break
            
    if found:
        save_tasks(tasks)
        print(f"Set priority of task {task_id} to {priority_level}")
    else:
        print_error(f"Task {task_id} not found.")

def clear_all_tasks():
    if os.path.exists(TASK_FILE):
        try:
            os.remove(TASK_FILE)
            print("All tasks cleared.")
        except OSError as e:
            print_error(f"Could not clear tasks: {e}")
    else:
        print("No tasks to clear.")

def main():
    if len(sys.argv) < 2:
        print("Usage: python todo.py <command> [arguments]")
        print("Commands:")
        print("  add <description>               Add a new task")
        print("  list                            List all tasks")
        print("  complete <task_id>              Mark a task as complete")
        print("  delete <task_id>                Delete a task")
        print("  prioritize <task_id> <level>    Set task priority (1-5)")
        print("  clear_all                       Delete all tasks")
        return

    command = sys.argv[1]

    if command == 'add':
        description = " ".join(sys.argv[2:]).strip()
        add_task(description)
        
    elif command == 'list':
        list_tasks()
        
    elif command == 'complete':
        if len(sys.argv) < 3:
            print_error("Missing task ID for complete command.")
            return
        try:
            task_id = int(sys.argv[2])
            complete_task(task_id)
        except ValueError:
            print_error("Task ID must be an integer.")
            
    elif command == 'delete':
        if len(sys.argv) < 3:
            print_error("Missing task ID for delete command.")
            return
        try:
            task_id = int(sys.argv[2])
            delete_task(task_id)
        except ValueError:
            print_error("Task ID must be an integer.")
            
    elif command == 'prioritize':
        if len(sys.argv) < 4:
            print_error("Usage: prioritize <task_id> <priority_level>")
            return
        try:
            task_id = int(sys.argv[2])
            priority_level = int(sys.argv[3])
            prioritize_task(task_id, priority_level)
        except ValueError:
            print_error("Task ID and priority level must be integers.")
            
    elif command == 'clear_all':
        clear_all_tasks()
        
    else:
        print_error(f"Invalid command: {command}")

if __name__ == "__main__":
    main()
