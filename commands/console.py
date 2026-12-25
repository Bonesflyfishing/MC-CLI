#commands/console.py
import os
import re
import readline  # gives input() arrow keys and command history
import shlex
import subprocess
import sys
import threading
from pathlib import Path

from commands.start import get_instance, has_session

HELP = "open the server console"
LEAVE = ("leave", "leave console", "exit")
PROMPT = "> "


def setup(parser):
    parser.add_argument("name", help="instance name")
    # used internally by the new tab, so it doesn't open yet another one
    parser.add_argument("-here", action="store_true", help="don't open a new tab")


def tmux(*args):
    return subprocess.run(["tmux", *args], capture_output=True, text=True,
                          errors="replace").stdout


def show(line):
    """Print server output above whatever is being typed."""
    line = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\r", "", line.rstrip("\n"))
    sys.stdout.write(f"\r\033[K{line}\n{PROMPT}{readline.get_line_buffer()}")
    sys.stdout.flush()


def follow(log, done, name):
    """Print new lines from the log until the user leaves."""
    position, partial = 0, ""
    while True:
        running = has_session(name)
        if log.exists():
            with open(log, errors="replace") as file:
                if log.stat().st_size < position:  # a new log was started
                    position = 0
                file.seek(position)
                partial += file.read()
                position = file.tell()
            *lines, partial = partial.split("\n")
            for line in lines:
                show(line)
        if not running:
            show('--- the server has stopped. Type "leave" to go back ---')
            return
        if done.wait(0.5):
            return


def run(args):
    instance = get_instance(args.name)
    folder = Path(instance["path"])
    bedrock = instance["software"] == "bedrock"
    log = folder / ("mc-console.log" if bedrock else "logs/latest.log")

    if not has_session(args.name):
        # show the old log, so a crash can still be read
        if log.exists():
            print(log.read_text(errors="replace"))
        sys.exit(f"{args.name} is not running.")

    if os.environ.get("TMUX") and not args.here:
        # inside tmux, open the console in its own tab (a tmux "window")
        command = shlex.join([sys.executable, str(Path(sys.argv[0]).resolve()),
                              "console", args.name, "-here"])
        tmux("set-option", "mouse", "on")  # lets the mouse wheel scroll
        tmux("new-window", "-n", args.name, command)
        return

    pane = f"=mc-{args.name}:"
    if bedrock:  # Bedrock writes no log of its own, so copy its screen
        print(tmux("capture-pane", "-p", "-J", "-S", "-2000", "-t", pane).rstrip())
        log.write_text("")
        tmux("pipe-pane", "-t", pane, f"cat >> {shlex.quote(str(log))}")

    print('--- type server commands below, or "leave" to exit ---')
    done = threading.Event()
    reader = threading.Thread(target=follow, args=(log, done, args.name), daemon=True)
    reader.start()
    try:
        while True:
            command = input(PROMPT).strip()
            if command.lower() in LEAVE or not has_session(args.name):
                break
            if command:
                tmux("send-keys", "-t", pane, "C-u")
                tmux("send-keys", "-t", pane, "-l", "--", command)
                tmux("send-keys", "-t", pane, "Enter")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        done.set()
        reader.join()
        if bedrock and has_session(args.name):
            tmux("pipe-pane", "-t", pane)  # stop copying
    print("\nLeft the console.")
