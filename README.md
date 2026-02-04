# Simple Todo List

This is a robust command-line todo list application written in Python.

## Features

-   Add tasks
-   List tasks (sorted by priority)
-   Prioritize tasks (1-5)
-   Complete tasks
-   Delete tasks
-   Clear all tasks
-   Comprehensive error handling
-   Persistent storage in `tasks.txt`

## Usage

Run the application using Python:

-   **Add a task**:
    ```bash
    python todo.py add "Your task description"
    ```
    *Note: Description cannot be empty.*

-   **List tasks**:
    ```bash
    python todo.py list
    ```
    Displays tasks sorted by priority (1 is highest, 5 is lowest, P- is no priority).

-   **Prioritize a task**:
    ```bash
    python todo.py prioritize <task_id> <priority_level>
    ```
    `priority_level` must be an integer between 1 (highest) and 5 (lowest).

-   **Complete a task**:
    ```bash
    python todo.py complete <task_id>
    ```
    Marks the task as completed `[X]`.

-   **Delete a task**:
    ```bash
    python todo.py delete <task_id>
    ```
    Permanently removes the task.

-   **Clear all tasks**:
    ```bash
    python todo.py clear_all
    ```
    Deletes the `tasks.txt` file and removes all tasks.

## Storage Format

Tasks are saved in `tasks.txt` with the following format:

```
ID|Status|Priority|Description
```

Example:
```
1|[ ]|1|Buy groceries
2|[X]|3|Walk the dog
3|[ ]|P-|Read a book
```

The application is backward compatible with the older format (`ID|Status|Description`) and will automatically assign a default priority of `P-` to such tasks.
