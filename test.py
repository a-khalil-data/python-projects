import argparse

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