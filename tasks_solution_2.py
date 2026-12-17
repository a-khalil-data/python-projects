import json
import argparse
from datetime import datetime
from pathlib import Path

path = Path("tasks.json")

data_scheme = {
    "next_id": 1,
    "tasks":[]
}

def load_file():
    # if the file is 0 then it won't load the file.
    if path.stat().st_size == 0:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data_scheme, f, indent=2)
        return load_file() ## this might work to call the function again to load the data if the file doesn't exist.
    else:           
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
        
def write_file(data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

def get_list(status=0):
    tasks = load_file()
    if not tasks["tasks"]: ## To handle empty list. If a certain object is empty it will return False.
        return print("No tasks found")
    header = tasks["tasks"][0].keys()
    print(header)
    if status == 0:
        for task in tasks:
            if task["status"] == status:
                print(task.items())

def add_task(title, desc = "", status = 0):

    # Handling wrong status input
    if type(status) != int:
        return print("Status should be a number either 0, 1, 2")
    
    tasks = load_file()

    id = tasks["next_id"]
    created = datetime.now().strftime('%Y-%m-%d-%H:%M')
    data = {"id": id, "title":title, "desc":desc, "status":status, "created":created}
    tasks["tasks"].append(data)
    tasks["next_id"] = id + 1
    write_file(tasks)

    return print("Task added to the list")

def delete_task(id):
    tasks = load_file()
    for index, task in enumerate(tasks['tasks']):
        if id == task['id']:
            del tasks['tasks'][index]
            return write_file(tasks)

def get_list(status=3):
    tasks = load_file()
    header = list(tasks['tasks'][0].keys())
    print(header)
    if status == 3:
        for task in tasks['tasks']:
            print(task)
    else:  
        for index, task in enumerate(tasks['tasks']):
            if task['status'] == status:
                # when i use the load method it will load the entire json file dictionary. I need to specify key to item to return the list.
                print(tasks['tasks'][index]) ## task is dictionary and tasks['tasks'] is a list.

def change_status(id, status):
    tasks = load_file()
    for index, task in enumerate(tasks['tasks']):
        if task['id'] == id:
            tasks['tasks'][index]['status'] = status
            print(tasks['tasks'][index])
            return write_file(tasks)

def build_parser():
    parser = argparse.ArgumentParser()
    subparsers=parser.add_subparsers(dest="command")

    add_subparser=subparsers.add_parser("title", help="add a task to the list")
    add_subparser.add_argument("title")
    add_subparser.add_argument("--desc", type=str, default="")
    add_subparser.add_argument("--status", type=int, choices=[0,1,2], default=0)

    delete_subparser=subparsers.add_parser("delete", help="delete a task")
    delete_subparser.add_argument("delete", type=int)

    list_subparser=subparsers.add_parser("list", help="Get the tasks based on status or all")
    list_subparser.add_argument("list", type=int, default=3, choices=[0,1,2,3])

    ch_subparser=subparsers.add_parser("ch", help="change task status")
    ch_subparser.add_argument("ch",type=int, choices=[0,1,2])
    ch_subparser.add_argument("id", type=int)

    args=parser.parse_args()
    if args.command == "title":  ## args.command must match the same dest name to return the value name
        print(args.title, args.desc, args.status)
        return add_task(args.title, args.desc, args.status)
    elif args.command == "delete":
        print(f"delete id number {args.delete}")
        delete_task(args.delete)
    elif args.command == "list":
        get_list(args.list)
    elif args.command == "ch":
        print("working")
        change_status(args.ch, args.id)


if __name__ == "__main__":
    build_parser()