#commands/list_all.py
from pathlib import Path

import registry

HELP = "list all server installations"


def setup(parser):
    pass  # takes no arguments


def is_server(args):
    """Is this command line a Minecraft server?"""
    if not args:
        return False
    program = Path(args[0]).name
    if program == "bedrock_server":
        return True
    # Forge is started from unix_args.txt (or a shim jar) instead of server.jar
    return program == "java" and any(
        Path(a).name == "server.jar" or a.endswith(("unix_args.txt", "-shim.jar"))
        for a in args[1:])


def running_servers():
    """Map each folder with a running server to its process ID (Linux)."""
    found = {}
    for process in Path("/proc").glob("[0-9]*"):
        try:
            args = (process / "cmdline").read_bytes().decode(errors="replace").split("\0")
            if is_server(args):
                found[str((process / "cwd").resolve(strict=True))] = int(process.name)
        except OSError:
            continue  # it just exited, or belongs to another user
    return found


def status(instance, running):
    path = instance["path"]
    if path in running:
        return f"running (PID {running[path]})"
    if not Path(path).is_dir():
        return "folder missing"
    return "stopped"


def run(args):
    instances = registry.load()
    if not instances:
        print('No servers yet. Run "mc install <type>:<version>" to add one.')
        return

    running = running_servers()
    rows = [("NAME", "TYPE", "VERSION", "STATUS", "PATH")]
    for name, item in sorted(instances.items()):
        rows.append((name, item["software"], item["version"],
                     status(item, running), item["path"]))

    widths = [max(len(row[i]) for row in rows) for i in range(5)]
    for row in rows:
        print("  ".join(text.ljust(width) for text, width in zip(row, widths)).rstrip())
