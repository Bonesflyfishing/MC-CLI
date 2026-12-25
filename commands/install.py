#commands/install.py
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import registry
from commands import ram, service
from servers import bedrock, forge, paper, vanilla

HELP = "install a server"

# to add a server type, write its file in servers/ and list it here
SERVERS = {name: module for module in (paper, vanilla, forge, bedrock) for name in module.NAMES}


def setup(parser):
    parser.add_argument("software", nargs="?",
                        help="for example paper:26.3 or bedrock:latest (leave out to list them)")


def list_options():
    print("Install with: mc install <type>:<version>\n")
    for software, server in SERVERS.items():
        try:
            versions = ", ".join(server.list_versions(software))
        except (OSError, ValueError, KeyError):
            versions = "(could not fetch the version list)"
        print(f"{software}: {versions}")


def run(args):
    if not args.software:
        list_options()
        return
    software, _, version = args.software.partition(":")
    if software not in SERVERS or not re.fullmatch(r"[\w.-]+", version):
        sys.exit(f"Error: use <type>:<version>. Types: {', '.join(SERVERS)}")
    try:
        install(software, version)
    except KeyboardInterrupt:
        sys.exit("\nAbort.")
    except subprocess.CalledProcessError as error:
        details = (error.stderr or b"").decode(errors="replace").strip()
        sys.exit(f"\nError: Java could not prepare the server\n{details}")
    except (OSError, ValueError) as error:
        sys.exit(f"\nError: {error}")


def ask_location():
    taken = [item["path"] for item in registry.load().values()]
    while True:
        answer = input("Where is the desired install location? (default is working directory): ")
        path = Path(answer.strip() or ".").expanduser().resolve()
        used = any((path / file).exists() for file in ("server.jar", "run.sh", "bedrock_server"))
        if str(path) in taken or used:
            print("There is already a server there. Pick another folder.")
        else:
            return path


def ask_name():
    while True:
        name = input("What would you like to name this server instance: ").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            print("Use only letters, numbers, - and _")
        elif name in registry.load():
            print("That name is already used.")
        else:
            return name


def undo(name, path, before):
    """Remove the JSON entry and only the files this install created."""
    instances = registry.load()
    instances.pop(name, None)
    registry.FILE.write_text(json.dumps(instances, indent=2))
    for item in set(path.iterdir()) - before:
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()


def install(software, version):
    server = SERVERS[software]
    server.check()

    print("Fetching API ...")
    build = server.find_build(software, version)

    answer = input("Found matching version. Would you like to install? [Y, n]:")
    if answer.strip().lower() not in ("", "y", "yes"):
        sys.exit("Abort.")

    path = ask_location()
    name = ask_name()

    path.mkdir(parents=True, exist_ok=True)
    before = set(path.iterdir())
    registry.add(name, path, software, build["version"])
    try:
        server.install(build, path)
    except BaseException:
        undo(name, path, before)
        raise

    print(f"\nThe installation {software}:{build['version']} was successfully installed. "
          + server.next_steps(name))

    if software != "bedrock":
        ram.ask(name)

    answer = input("Start this server automatically at boot? [y, N]: ")
    if answer.strip().lower() in ("y", "yes"):
        service.enable(name)
