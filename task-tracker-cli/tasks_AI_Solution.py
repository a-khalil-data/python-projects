import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

FILE = Path("tasks.json")
STATUS_NAMES = {0: "Not started", 1: "In progress", 2: "Done"}


def load_data():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"next_id": 1, "tasks": []}


def save_data(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def add_task(title, desc, status):
    data = load_data()
    task = {
        "id": data["next_id"],
        "title": title,
        "desc": desc,
        "status": status,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    data["tasks"].append(task)
    data["next_id"] += 1
    save_data(data)
    print(f"Task {task['id']} added.")
    return True


def list_tasks(status):
    data = load_data()
    shown = 0
    for task in data["tasks"]:
        if status is None or task["status"] == status:
            print(f"[{task['id']}] {task['title']} - {STATUS_NAMES[task['status']]}")
            if task["desc"]:
                print(f"    {task['desc']}")
            shown += 1
    if shown == 0:
        print("No tasks found.")
    return True


def delete_task(task_id):
    data = load_data()
    for index, task in enumerate(data["tasks"]):
        if task["id"] == task_id:
            del data["tasks"][index]
            save_data(data)
            print(f"Task {task_id} deleted.")
            return True
    print(f"Task {task_id} not found.")
    return False


def change_status(task_id, status):
    data = load_data()
    for task in data["tasks"]:
        if task["id"] == task_id:
            task["status"] = status
            save_data(data)
            print(f"Task {task_id} is now: {STATUS_NAMES[status]}.")
            return True
    print(f"Task {task_id} not found.")
    return False


def build_parser():
    parser = argparse.ArgumentParser(prog="tasks", description="Simple task tracker")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a task")
    p_add.add_argument("title")
    p_add.add_argument("--desc", default="")
    p_add.add_argument("--status", type=int, choices=[0, 1, 2], default=0,
                       help="0: Not started, 1: In progress, 2: Done")

    p_list = sub.add_parser("list", help="show tasks")
    p_list.add_argument("--status", type=int, choices=[0, 1, 2], default=None,
                        help="show only this status")

    p_delete = sub.add_parser("delete", help="delete a task")
    p_delete.add_argument("task_id", type=int)

    p_status = sub.add_parser("status", help="change a task's status")
    p_status.add_argument("task_id", type=int)
    p_status.add_argument("new_status", type=int, choices=[0, 1, 2])

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command == "add":
        ok = add_task(args.title, args.desc, args.status)
    elif args.command == "list":
        ok = list_tasks(args.status)
    elif args.command == "delete":
        ok = delete_task(args.task_id)
    elif args.command == "status":
        ok = change_status(args.task_id, args.new_status)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())