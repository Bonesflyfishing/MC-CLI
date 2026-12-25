#commands/config.py
import shutil
import subprocess
import sys
from pathlib import Path

import registry

HELP = "edit a server's config in micro"


def setup(parser):
    parser.add_argument("name", nargs="?", help="instance name")
    parser.add_argument("-path", metavar="FILE", help="edit this file instead of server.properties")


def run(args):
    if args.name:
        instance = registry.load().get(args.name)
        if instance is None:
            sys.exit(f"Error: no instance called {args.name}")
        # a relative -path is looked up inside the instance folder,
        # an absolute one is used as it is
        target = Path(instance["path"]) / Path(args.path or "server.properties").expanduser()
    elif args.path:
        target = Path(args.path).expanduser()
    else:
        sys.exit("Error: give an instance name or -path FILE")

    if not shutil.which("micro"):
        sys.exit("Error: micro is not installed or not in PATH")
    subprocess.run(["micro", str(target)])
