#commands/stop.py
import subprocess
import sys
import time

from commands.list_all import running_servers
from commands.start import get_instance, has_session

HELP = "stop a server"


def setup(parser):
    parser.add_argument("name", help="instance name")


def run(args):
    instance = get_instance(args.name)
    if not has_session(args.name):
        if instance["path"] in running_servers():
            sys.exit("Error: it wasn't started with mc. Type stop in its console.")
        print(f"{args.name} is not running.")
        return

    pane = f"=mc-{args.name}:"
    # Ctrl+U clears anything half typed, then send "stop" so the world is saved
    subprocess.run(["tmux", "send-keys", "-t", pane, "C-u"], check=True)
    subprocess.run(["tmux", "send-keys", "-t", pane, "stop", "Enter"], check=True)

    print(f"Stopping {args.name} ...")
    for _ in range(60):
        if not has_session(args.name):
            print("Stopped.")
            return
        time.sleep(1)
    sys.exit(f'Still running after 60 seconds. Check "mc console {args.name}".')
