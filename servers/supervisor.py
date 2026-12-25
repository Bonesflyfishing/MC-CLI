#servers/supervisor.py - runs a server and restarts it if it crashes
# usage: python3 supervisor.py <server folder> <command...>
import select
import subprocess
import sys
import time
from pathlib import Path

LIMIT = 3      # give up after this many crashes ...
WINDOW = 600   # ... within this many seconds
DELAY = 10     # pause before restarting


def reports(folder):
    return set((folder / "crash-reports").glob("*.txt"))


def main():
    folder, command = Path(sys.argv[1]), sys.argv[2:]
    crashes = []
    while True:
        before = reports(folder)
        code = subprocess.call(command, cwd=folder)
        # Minecraft can exit with 0 after a crash, so check for a new report too
        if code == 0 and reports(folder) == before:
            return  # a normal stop
        now = time.time()
        crashes = [t for t in crashes if now - t < WINDOW] + [now]
        if len(crashes) > LIMIT:
            print("[mc] The server keeps crashing. Giving up.")
            time.sleep(30)  # leave the error on screen for the console
            return
        print(f'[mc] Crashed (exit code {code}). Restarting in {DELAY} seconds. '
              'Type "stop" to cancel.', flush=True)
        ready, _, _ = select.select([sys.stdin], [], [], DELAY)
        if ready and sys.stdin.readline().strip() == "stop":
            return


if __name__ == "__main__":
    main()
