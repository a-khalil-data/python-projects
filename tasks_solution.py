import json
import argparse
import sys  # FIX: needed for sys.exit() so the program can report success or failure
from datetime import datetime
from pathlib import Path


path = Path("tasks.json")

# FIX: removed data_scheme. load_file now returns a fresh empty dictionary
# when needed, so there is no shared global that could be changed by accident.


def load_file():
    # FIX: path.stat() crashes if the file does not exist at all.
    # Trying to open the file and catching the error handles both a missing
    # file and an empty or broken file, so the recursive call is not needed.
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"next_id": 1, "tasks": []}


def write_file(data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


# FIX: you had two get_list functions. Python keeps only the last one,
# so the first was never used. They are merged into one.
# FIX: status=None means "show all". It replaces the magic number 3.
def get_list(status=None):
    tasks = load_file()

    # An empty list is falsy, so this check stops the crash on tasks[0] below.
    if not tasks["tasks"]:
        print("No tasks found")
        return True

    shown = 0
    for task in tasks["tasks"]:  # FIX: loop over the list, not the whole dictionary
        if status is None or task["status"] == status:
            print(task)
            shown += 1

    # FIX: tell the user when the filter matched nothing
    if shown == 0:
        print("No tasks with that status")
    return True


def add_task(title, desc="", status=0):
    # FIX: removed the type(status) check. argparse already guarantees an int
    # of 0, 1 or 2 through type=int and choices=[0, 1, 2].
    tasks = load_file()

    task_id = tasks["next_id"]  # FIX: 'id' shadows a built-in, so use task_id
    created = datetime.now().strftime('%Y-%m-%d %H:%M')  # FIX: space instead of an extra dash
    data = {"id": task_id, "title": title, "desc": desc, "status": status, "created": created}
    tasks["tasks"].append(data)
    tasks["next_id"] = task_id + 1
    write_file(tasks)

    # FIX: 'return print(...)' returns None. Print first, then return a result.
    print(f"Task {task_id} added to the list")
    return True


def delete_task(task_id):
    tasks = load_file()
    for index, task in enumerate(tasks['tasks']):
        if task_id == task['id']:
            del tasks['tasks'][index]
            write_file(tasks)
            print(f"Task {task_id} deleted")
            return True

    # FIX: reached only if the loop finished without finding the ID,
    # so the "not found" message prints once, after the loop.
    print(f"Task {task_id} not found")
    return False


def change_status(task_id, status):
    tasks = load_file()
    for task in tasks['tasks']:
        if task['id'] == task_id:
            task['status'] = status  # FIX: 'task' is already the dictionary, no index needed
            write_file(tasks)
            print(f"Task {task_id} status set to {status}")
            return True

    # FIX: same pattern as delete_task
    print(f"Task {task_id} not found")
    return False


def build_parser():
    parser = argparse.ArgumentParser(prog="tasks")
    # FIX: required=True, so running the script with no command shows an error
    subparsers = parser.add_subparsers(dest="command", required=True)

    # FIX: the command was called "title", so users had to type: tasks.py title "Buy milk".
    # A command should be a verb: tasks.py add "Buy milk".
    add_subparser = subparsers.add_parser("add", help="add a task to the list")
    add_subparser.add_argument("title")
    add_subparser.add_argument("--desc", type=str, default="")
    add_subparser.add_argument("--status", type=int, choices=[0, 1, 2], default=0)

    # FIX: the argument was named "delete", the same as the command. task_id says what it holds.
    delete_subparser = subparsers.add_parser("delete", help="delete a task")
    delete_subparser.add_argument("task_id", type=int)

    # FIX: a positional argument is always required, so default=3 never applied
    # and 'tasks.py list' failed. An optional --status with default None fixes it.
    list_subparser = subparsers.add_parser("list", help="Get the tasks based on status or all")
    list_subparser.add_argument("--status", type=int, choices=[0, 1, 2], default=None)

    # FIX: the arguments are now named task_id and new_status, in the same order
    # as change_status(task_id, status). Usage: tasks.py ch 1 2
    ch_subparser = subparsers.add_parser("ch", help="change task status")
    ch_subparser.add_argument("task_id", type=int)
    ch_subparser.add_argument("new_status", type=int, choices=[0, 1, 2])

    # FIX: build_parser should only build and return the parser.
    # Parsing and running the commands now happen in main().
    return parser


# FIX: new function. Parsing and calling your functions lives here.
def main(argv=None):
    args = build_parser().parse_args(argv)

    # FIX: removed the debug prints ("working", the print of all args)
    if args.command == "add":
        ok = add_task(args.title, args.desc, args.status)
    elif args.command == "delete":
        ok = delete_task(args.task_id)
    elif args.command == "list":
        ok = get_list(args.status)
    elif args.command == "ch":
        # FIX: the old call was change_status(args.ch, args.id), which swapped the ID and status
        ok = change_status(args.task_id, args.new_status)

    # FIX: 0 means success and 1 means failure, like most command-line tools
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())  # FIX: pass main's result to sys.exit so the exit code is real