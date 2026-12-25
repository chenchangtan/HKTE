"""A small command-line todo list backed by a local JSON file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DEFAULT_DATA_FILE = Path.home() / ".todo-list.json"


def load_tasks(path: Path) -> list[dict[str, Any]]:
    """Load tasks from a JSON file, returning an empty list if it does not exist."""
    if not path.exists():
        return []

    try:
        tasks = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read task file '{path}': {exc}") from exc

    if not isinstance(tasks, list):
        raise ValueError(f"Task file '{path}' must contain a JSON list.")

    seen_ids: set[int] = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError(f"Task file '{path}' contains an invalid task.")

        task_id = task.get("id")
        title = task.get("title")
        completed = task.get("completed")
        if (
            isinstance(task_id, bool)
            or not isinstance(task_id, int)
            or task_id < 1
            or task_id in seen_ids
            or not isinstance(title, str)
            or not title.strip()
            or not isinstance(completed, bool)
        ):
            raise ValueError(f"Task file '{path}' contains an invalid task.")
        seen_ids.add(task_id)

    return tasks


def save_tasks(path: Path, tasks: list[dict[str, Any]]) -> None:
    """Write tasks to a JSON file."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(tasks, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except OSError as exc:
        raise ValueError(f"Could not save task file '{path}': {exc}") from exc


def add_task(path: Path, title: str) -> dict[str, Any]:
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty.")

    tasks = load_tasks(path)
    task = {
        "id": max((item["id"] for item in tasks), default=0) + 1,
        "title": title,
        "completed": False,
    }
    tasks.append(task)
    save_tasks(path, tasks)
    return task


def find_task(tasks: list[dict[str, Any]], task_id: int) -> dict[str, Any]:
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise KeyError(f"No task with ID {task_id}.")


def complete_task(path: Path, task_id: int) -> dict[str, Any]:
    tasks = load_tasks(path)
    task = find_task(tasks, task_id)
    task["completed"] = True
    save_tasks(path, tasks)
    return task


def delete_task(path: Path, task_id: int) -> dict[str, Any]:
    tasks = load_tasks(path)
    task = find_task(tasks, task_id)
    tasks.remove(task)
    save_tasks(path, tasks)
    return task


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage a simple todo list stored in a local JSON file."
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help=f"task file path (default: {DEFAULT_DATA_FILE})",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="add a task")
    add_parser.add_argument("title", help="task description")

    commands.add_parser("list", help="list all tasks")

    done_parser = commands.add_parser("done", help="mark a task as complete")
    done_parser.add_argument("id", type=int, help="task ID")

    delete_parser = commands.add_parser("delete", help="delete a task")
    delete_parser.add_argument("id", type=int, help="task ID")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "add":
            task = add_task(args.file, args.title)
            print(f"Added task #{task['id']}: {task['title']}")
        elif args.command == "list":
            tasks = load_tasks(args.file)
            if not tasks:
                print("No tasks yet. Add one with: python todo.py add \"Buy milk\"")
            else:
                for task in tasks:
                    marker = "x" if task["completed"] else " "
                    print(f"[{marker}] #{task['id']} {task['title']}")
        elif args.command == "done":
            task = complete_task(args.file, args.id)
            print(f"Completed task #{task['id']}: {task['title']}")
        elif args.command == "delete":
            task = delete_task(args.file, args.id)
            print(f"Deleted task #{task['id']}: {task['title']}")
    except (KeyError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
