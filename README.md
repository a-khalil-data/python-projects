# Task Tracker CLI

## Solution 1

Score: 62/100

| Area                       | Score | Instructor comment                                                    |
| -------------------------- | ----- | --------------------------------------------------------------------- |
| CLI structure and argparse | 17/25 | Right building blocks, but list --status and done were never wired up |
| Data model and persistence | 14/20 | JSON load/save works, but key names are inconsistent                  |
| Command logic              | 12/25 | add works. list and delete have crashing or data-losing bugs          |
| Correctness and robustness | 8/15  | No exit codes and no "not found" handling                             |
| Style and readability      | 11/15 | Uneven naming, spacing and leftover debug code                        |

### What went well
- You used add_subparsers, add_parser, positionals, type=int, choices and default correctly. Those are the core argparse tools.
- You separated building the parser from running commands, which makes the code easier to test later.
- You stored tasks in JSON with an incrementing next_id. This is the right way to keep IDs unique after deletions.
- You wrapped file loading in try/except, so a missing or broken file didn't crash the program.

### What went wrong
- You called add_task(title, description, status) as add_task(args.title, args.status, args.desc), so the two values were swapped. The program didn't crash, so the bad data went into the file unnoticed.
- delete counted every task while looking for a match. If the ID didn't exist, it deleted the last task, and on an empty list it raised IndexError. A failed lookup must never change data.
- You saved the key as "Status" but read "status", and you called .values() on an integer. JSON keys are case-sensitive, and you need to know the type of each value you handle.
- The list function indexed tasks[0] without checking for an empty list, and main never passed args.status to it.
- You built a done subparser with no matching branch in main. The parser accepted the command, but nothing happened.
- --desc defaulted to the string "None", which saves the text "None" for every task without a description.
- main returned nothing and the guard printed "done" regardless of the result. A CLI should report success or failure through its exit code.
- A later debugging session showed two more mistakes. The else inside the delete loop printed "invalid id" once per task, and a hard-coded ID in main ignored what the user typed.

### How to improve
- Use one lowercase naming convention for JSON keys, and use the same names when you read and write.
- Search the whole list first. Return as soon as you find a match, and report "not found" only after the loop ends.
- Handle empty data before you index into it.
- Read every value from args, never from a literal.
- Return 0 or 1 from main and call sys.exit(main()).
- Test the failure paths first, because most of your bugs were there.

## Solution 2

| Area                       | Score | Instructor comment                                                                  |
| -------------------------- | ----- | ----------------------------------------------------------------------------------- |
| CLI structure and argparse | 17/25 | Good subcommands, but confusing argument names and optional subparsers              |
| Data model and persistence | 15/20 | Consistent keys now, but a missing file crashes loading                             |
| Command logic              | 18/25 | delete is fixed, but change_status has swapped arguments and get_list is duplicated |
| Correctness and robustness | 10/15 | Better empty-file handling, still no exit codes or not-found messages               |
| Style and readability      | 10/15 | Helpers are cleaner, with some leftover prints and id shadowing a built-in          |

### What went well
- You fixed the Status and status mismatch, so your data keys are now consistent.
- delete_task now returns on a match instead of counting through the list, which fixed the data-loss bug.
- You added a change_status command, a real feature that wasn't in your first version.
- You moved file access into load_file and write_file, which is the right place to keep reading and writing logic.
- Your inline comments show you were checking your own understanding, and your note about args.command matching the dest name is exactly right.

### What went wrong
- You defined change_status(id, status) but called change_status(args.ch, args.id). The ID and status are swapped, so the wrong task gets the wrong value. Positional arguments depend on order, not on names.
- get_list is defined twice, and Python keeps only the last one. The surviving version indexes tasks['tasks'][0] without checking for an empty list.
- load_file calls path.stat(), which raises FileNotFoundError when the file doesn't exist. Your recursive call is a workaround. A try/except around opening the file is simpler and safer.
- The positionals are named after their commands (delete, list, ch). Names such as task_id and new_status describe the data and make main easier to read.
- list uses a positional with default=3. A positional is required unless you add nargs="?", so the default never applies. An optional --status with default None is cleaner than a magic number.
- The add command is named title, so users have to type tasks.py title "Buy milk". Commands should be verbs, such as add.
- You didn't set required=True on the subparsers, so running the script with no command does nothing. build_parser also parses and runs commands, which makes it hard to test.
- delete_task and change_status stay silent when the ID is missing, and there are no exit codes.

### How to improve
- Read each function's signature before calling it, and check the order of arguments.
- Give every function one definition, and run ruff check . to catch duplicates and unused variables.
- Handle a missing file with try/except FileNotFoundError instead of checking the file size.
- Rename arguments after the data they hold, and name commands as verbs.
- Make build_parser return the parser only, and put parsing and dispatch in main(argv=None).
- Print a clear message and return 1 when an ID isn't found.
- Write pytest tests that use tmp_path so each test gets a fresh data file.

## Usage

### Adding tasks
```cmd
python tasks.py add "Buy groceries" --status 1 --desc "I will go to the near store to buy some groceries"

Task 1 added to the list

python tasks.py add "Gym" --status 1 --desc "I will go to the gym and workout 15 mins cardio and 30 mins lifting weights"
Task 2 added to the list

python tasks.py add "Gym" --status 1 --desc "I will go to the gym and workout 15 mins cardio and 30 mins lifting weights"
Task 3 added to the list

python tasks.py add "Gym" --status 2 --desc "I will go to the gym and workout 15 mins cardio and 30 mins lifting weights"
Task 4 added to the list
```

### Get tasks list

The defaul without using --status will return all the tasks in the list.

```cmd
python tasks.py list           
{'id': 1, 'title': 'Buy groceries', 'desc': 'I will go to the near store to buy some groceries', 'status': 1, 'created': '2026-12-19 16:10'}
{'id': 2, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 1, 'created': '2026-12-19 16:11'}
{'id': 3, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 1, 'created': '2026-12-19 16:11'}
{'id': 4, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 2, 'created': '2026-12-19 16:14'}
```

Here we use --status to return based on the task status.

```cmd
python tasks.py list --status 0
No tasks with that status

python tasks.py list --status 1
{'id': 1, 'title': 'Buy groceries', 'desc': 'I will go to the near store to buy some groceries', 'status': 1, 'created': '2026-12-19 16:10'}
{'id': 2, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 1, 'created': '2026-12-19 16:11'}
{'id': 3, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 1, 'created': '2026-12-19 16:11'}

python tasks.py list --status 2
{'id': 4, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 2, 'created': '2026-12-19 16:14'}
```

### Delete a task

```cmd
python tasks.py delete 2
Task 2 deleted

python tasks.py delete 3       
Task 3 deleted
```

```cmd
python tasks.py list    
{'id': 1, 'title': 'Buy groceries', 'desc': 'I will go to the near store to buy some groceries', 'status': 1, 'created': '2026-12-19 16:10'}
{'id': 4, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 2, 'created': '2026-12-19 16:14'}
```

### Change task status

```cmd
python tasks.py ch 4 0
Task 4 status set to 0
```

```cmd
python tasks.py list  
{'id': 1, 'title': 'Buy groceries', 'desc': 'I will go to the near store to buy some groceries', 'status': 1, 'created': '2026-12-19 16:10'}
{'id': 4, 'title': 'Gym', 'desc': 'I will go to the gym and workout 15 mins cardio and 30 mins lifting weights', 'status': 0, 'created': '2026-12-19 16:14'}
```

## Parser Explanation

```
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("square", type=int,
                    help="Display a square of a given number")
parser.add_argument("-v" , "--verbosity", action="count", default=0,
                    help='increase output verbosity')
args=parser.parse_args()
answer=args.square**2

if args.verbosity >= 2:
    print(f"the square of {args.square} equals {answer}")
elif args.verbosity >= 1:
    print(f"{args.square}^2 == {answer}")
else:
    print(answer)
```

Source: [Useful argparser tutorial](https://docs.python.org/3/howto/argparse.html)

## Subparsers Explanation

```
parser = argparse.ArgumentParser()
subparser = parser.add_subparsers(dest="commands") # dest is the argparse function name.

create_subparser=subparser.add_parser("create", help="create a directory")
create_subparser.add_argument("-d")

delete_subparser=subparser.add_parser("delete", help="delete a directory")
delete_subparser.add_argument("-d")

args=parser.parse_args()
print(args)
if args.commands=="create":
    print(args.commands)
elif args.commands=="delete":
    print(args.commands)
```