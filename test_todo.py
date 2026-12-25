import json
import tempfile
import unittest
from pathlib import Path

from todo import add_task, complete_task, delete_task, load_tasks


class TodoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "tasks.json"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_complete_and_delete_tasks(self) -> None:
        first = add_task(self.data_file, "  Buy milk  ")
        second = add_task(self.data_file, "Read a book")

        self.assertEqual(first["id"], 1)
        self.assertEqual(first["title"], "Buy milk")
        self.assertEqual(second["id"], 2)

        completed = complete_task(self.data_file, 1)
        self.assertTrue(completed["completed"])
        self.assertEqual(delete_task(self.data_file, 2)["title"], "Read a book")
        self.assertEqual(load_tasks(self.data_file), [completed])

    def test_empty_title_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            add_task(self.data_file, "   ")

    def test_unknown_task_id_is_reported(self) -> None:
        with self.assertRaisesRegex(KeyError, "No task with ID 42"):
            complete_task(self.data_file, 42)

    def test_invalid_json_is_reported(self) -> None:
        self.data_file.write_text("{not json", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Could not read task file"):
            load_tasks(self.data_file)

    def test_invalid_task_data_is_reported(self) -> None:
        self.data_file.write_text(json.dumps([{"id": 0}]), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "contains an invalid task"):
            load_tasks(self.data_file)


if __name__ == "__main__":
    unittest.main()
