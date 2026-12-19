from pathlib import Path
from datetime import datetime
import json
import argparse

path = Path("tasks.json")

def load_tasks(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"next_id": 1, "tasks" : []}

def save_tasks(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

def add_task(title, description=None, status=None):

    tasks = load_tasks(path)
    data = {
            "id" : tasks["next_id"],
            "title": title,
            "description": description,
            "Status" : status,
            "Created" : datetime.now().strftime('%Y-%m-%d-%H:%M')
            }

    tasks["next_id"] = tasks["next_id"] + 1
    tasks["tasks"].append(data)

    return save_tasks(tasks, path)


def get_tasks(data, status = 4):
    content = load_tasks(data)["tasks"]
    tasks = content
    print(list(tasks[0].keys()))
    if status == 4:
        for item in tasks:
            print(list(item.values()))
    else:
        for item in tasks:
            if status in list(item["status"].values()):
                print(list(item.values()))                

def delete(data, id):
    tasks = load_tasks(data)
    counter = 0
    print(counter)
    for task in tasks['tasks']:
        counter += 1
        if id == task["id"]:
            break
    print(counter)
    del tasks['tasks'][counter-1]
    return save_tasks(tasks, path)
    

def build_parser():
    parser = argparse.ArgumentParser(prog="tasks", description="Task tracker CLI")

    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="add a task to the list")
    p_add.add_argument("title", help="brief title of the task")
    p_add.add_argument(
        "--status",
        type=int,
        choices=[0, 1, 2],
        help="0: Not started, 1: In progress, 2: Done",
        default=0,
    )
    p_add.add_argument("--desc", help="description of the task", default="None")

    # list
    p_list = sub.add_parser("list", help="show tasks")
    p_list.add_argument("--status", type=int, choices=[0, 1, 2], help="show all tasks, including done ones")

    # done
    p_done = sub.add_parser("done", help="mark a task as done")
    p_done.add_argument("task_id", type=int)

    # delete
    p_delete = sub.add_parser("delete", help="delete a task from the list")
    p_delete.add_argument("task_id", type=int)

    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "add":
        add_task(args.title, args.status, args.desc)
    elif args.command == "delete":
        delete(path, args.task_id)
    elif args.command == "list":
        get_tasks(path)


if __name__ == "__main__":
    main()
    print("done")