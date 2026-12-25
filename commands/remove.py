#commands/remove.py
import json
import shutil
import sys
from pathlib import Path

import registry
from commands import service
from commands.list_all import running_servers

HELP = "remove a server and its files"

# never delete a whole folder with one of these names
PROTECTED = {"downloads", "documents", "desktop"}


def setup(parser):
    parser.add_argument("name", help="instance name")


def safe_to_delete(folder, others):
    home = Path.home().resolve()
    if folder == home or folder in home.parents:
        return False
    if folder.name.lower() in PROTECTED or len(folder.parts) < 3:
        return False
    if (folder / "mc.py").exists():  # the mc project itself
        return False
    # don't take another server down with it
    return not any(folder == other or folder in other.parents for other in others)


def forget(name):
    service.disable(name)
    instances = registry.load()
    instances.pop(name, None)
    registry.FILE.write_text(json.dumps(instances, indent=2))


def run(args):
    instances = registry.load()
    instance = instances.pop(args.name, None)
    if instance is None:
        sys.exit(f'Error: no instance called {args.name}. See "mc list_all".')

    folder = Path(instance["path"])
    if str(folder) in running_servers():
        sys.exit("Error: that server is running. Stop it first.")

    if not folder.is_dir():
        forget(args.name)
        print(f'The folder was already gone. Removed "{args.name}" from the list.')
        return

    others = [Path(item["path"]) for item in instances.values()]
    delete = safe_to_delete(folder, others)
    if delete:
        print(f"This will permanently delete {folder} and everything in it:")
        for item in sorted(folder.iterdir()):
            print(f"  {item.name}")
    else:
        print(f"{folder} is not safe to delete automatically.")
        print("Only the entry will be removed. Your files will be left alone.")

    try:
        answer = input(f'Type "{args.name}" to confirm: ')
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nAbort.")
    if answer.strip() != args.name:
        sys.exit("Abort.")

    if delete:
        try:
            shutil.rmtree(folder)
        except OSError as error:
            sys.exit(f"Error: could not delete everything: {error}")
    forget(args.name)
    print(f'Removed "{args.name}".')
