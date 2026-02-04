import unittest
from unittest.mock import patch, mock_open, MagicMock
import os
import sys
import io
import todo

class TestTodoApp(unittest.TestCase):

    def setUp(self):
        # Redirect stdout and stderr to capture output
        self.held_stdout = io.StringIO()
        self.held_stderr = io.StringIO()
        sys.stdout = self.held_stdout
        sys.stderr = self.held_stderr

    def tearDown(self):
        # Reset stdout and stderr
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__

    @patch('os.path.exists')
    def test_load_tasks_no_file(self, mock_exists):
        mock_exists.return_value = False
        tasks = todo.load_tasks()
        self.assertEqual(tasks, [])

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data="1|[ ]|1|Task 1\n2|[X]|P-|Task 2")
    def test_load_tasks_normal(self, mock_file, mock_exists):
        mock_exists.return_value = True
        tasks = todo.load_tasks()
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]['priority'], '1')
        self.assertEqual(tasks[1]['priority'], 'P-')

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data="1|[ ]|Task 1")
    def test_load_tasks_backward_compat(self, mock_file, mock_exists):
        mock_exists.return_value = True
        tasks = todo.load_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]['priority'], 'P-')

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data="1|[ ]|Task 1\nMalformed Line\n2|[X]|3|Task 2")
    def test_load_tasks_malformed(self, mock_file, mock_exists):
        mock_exists.return_value = True
        tasks = todo.load_tasks()
        self.assertEqual(len(tasks), 2)
        # Should print warning to stderr
        self.assertIn("Skipping malformed line", self.held_stderr.getvalue())

    @patch('os.path.exists')
    @patch('builtins.open', side_effect=IOError("Read error"))
    def test_load_tasks_io_error(self, mock_file, mock_exists):
        mock_exists.return_value = True
        tasks = todo.load_tasks()
        self.assertEqual(tasks, [])
        self.assertIn("Could not read", self.held_stderr.getvalue())

    @patch('builtins.open', new_callable=mock_open)
    def test_save_tasks(self, mock_file):
        tasks = [{'id': 1, 'status': '[ ]', 'priority': '1', 'description': 'Task 1'}]
        todo.save_tasks(tasks)
        mock_file().write.assert_called_once_with("1|[ ]|1|Task 1\n")

    @patch('builtins.open', side_effect=IOError("Write error"))
    def test_save_tasks_io_error(self, mock_file):
        tasks = [{'id': 1, 'status': '[ ]', 'priority': '1', 'description': 'Task 1'}]
        todo.save_tasks(tasks)
        self.assertIn("Could not write", self.held_stderr.getvalue())

    @patch('todo.save_tasks')
    @patch('todo.load_tasks')
    def test_add_task(self, mock_load, mock_save):
        mock_load.return_value = []
        todo.add_task("New Task")
        mock_save.assert_called_once()
        args = mock_save.call_args[0][0]
        self.assertEqual(len(args), 1)
        self.assertEqual(args[0]['description'], "New Task")
        self.assertEqual(args[0]['priority'], "P-")

    def test_add_task_empty(self):
        todo.add_task("")
        self.assertIn("Task description cannot be empty", self.held_stderr.getvalue())

    @patch('todo.load_tasks')
    def test_list_tasks_empty(self, mock_load):
        mock_load.return_value = []
        todo.list_tasks()
        self.assertIn("No tasks found", self.held_stdout.getvalue())

    @patch('todo.load_tasks')
    def test_list_tasks_sorted(self, mock_load):
        tasks = [
            {'id': 1, 'status': '[ ]', 'priority': 'P-', 'description': 'T1'},
            {'id': 2, 'status': '[ ]', 'priority': '1', 'description': 'T2'},
            {'id': 3, 'status': '[ ]', 'priority': '5', 'description': 'T3'}
        ]
        mock_load.return_value = tasks
        todo.list_tasks()
        output = self.held_stdout.getvalue()
        # Order should be T2 (p1), T3 (p5), T1 (pP-)
        lines = output.strip().split('\n')
        # Skip header and separator
        data_lines = lines[2:]
        self.assertIn("T2", data_lines[0])
        self.assertIn("T3", data_lines[1])
        self.assertIn("T1", data_lines[2])

    @patch('todo.save_tasks')
    @patch('todo.load_tasks')
    def test_prioritize_task(self, mock_load, mock_save):
        tasks = [{'id': 1, 'status': '[ ]', 'priority': 'P-', 'description': 'T1'}]
        mock_load.return_value = tasks
        todo.prioritize_task(1, 1)
        mock_save.assert_called_once()
        self.assertEqual(tasks[0]['priority'], '1')

    def test_prioritize_task_invalid_level(self):
        todo.prioritize_task(1, 6)
        self.assertIn("between 1 and 5", self.held_stderr.getvalue())

    @patch('todo.load_tasks')
    def test_prioritize_task_not_found(self, mock_load):
        mock_load.return_value = []
        todo.prioritize_task(1, 1)
        self.assertIn("Task 1 not found", self.held_stderr.getvalue())

    @patch('todo.save_tasks')
    @patch('todo.load_tasks')
    def test_complete_task(self, mock_load, mock_save):
        tasks = [{'id': 1, 'status': '[ ]', 'priority': 'P-', 'description': 'T1'}]
        mock_load.return_value = tasks
        todo.complete_task(1)
        mock_save.assert_called_once()
        self.assertEqual(tasks[0]['status'], '[X]')

    @patch('todo.load_tasks')
    def test_complete_task_not_found(self, mock_load):
        mock_load.return_value = []
        todo.complete_task(1)
        self.assertIn("Task 1 not found", self.held_stderr.getvalue())

    @patch('todo.save_tasks')
    @patch('todo.load_tasks')
    def test_delete_task(self, mock_load, mock_save):
        tasks = [{'id': 1, 'status': '[ ]', 'priority': 'P-', 'description': 'T1'}]
        mock_load.return_value = tasks
        todo.delete_task(1)
        mock_save.assert_called_once()
        self.assertEqual(len(mock_save.call_args[0][0]), 0)

    @patch('todo.load_tasks')
    def test_delete_task_not_found(self, mock_load):
        mock_load.return_value = []
        todo.delete_task(1)
        self.assertIn("Task 1 not found", self.held_stderr.getvalue())

    @patch('os.remove')
    @patch('os.path.exists')
    def test_clear_all_tasks(self, mock_exists, mock_remove):
        mock_exists.return_value = True
        todo.clear_all_tasks()
        mock_remove.assert_called_once_with(todo.TASK_FILE)
        self.assertIn("All tasks cleared", self.held_stdout.getvalue())

    @patch('os.path.exists')
    def test_clear_all_tasks_no_file(self, mock_exists):
        mock_exists.return_value = False
        todo.clear_all_tasks()
        self.assertIn("No tasks to clear", self.held_stdout.getvalue())

if __name__ == '__main__':
    unittest.main()
