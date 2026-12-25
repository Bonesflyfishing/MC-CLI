#commands/start.py
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

import registry
from commands.list_all import running_servers

HELP = "start a server in the background"


def setup(parser):
    parser.add_argument("name", help="instance name")


# ---------- shared with stop and console ----------

def get_instance(name):
    instance = registry.load().get(name)
    if instance is None:
        sys.exit(f'Error: no instance called {name}. See "mc list_all".')
    if not shutil.which("tmux"):
        sys.exit("Error: tmux is not installed (sudo apt install tmux)")
    return instance


def has_session(name):
    """Is there a tmux session for this server?"""
    result = subprocess.run(["tmux", "has-session", "-t", f"=mc-{name}"],
                            capture_output=True)
    return result.returncode == 0


# ---------- start ----------

def run(args):
    instance = get_instance(args.name)
    folder = Path(instance["path"])
    if has_session(args.name) or str(folder) in running_servers():
        sys.exit(f"{args.name} is already running.")
    if not folder.is_dir():
        sys.exit(f"Error: the folder {folder} is missing")

    if instance["software"] == "bedrock":
        command = "env LD_LIBRARY_PATH=. ./bedrock_server"
    else:
        eula = folder / "eula.txt"
        if not eula.exists() or "eula=true" not in eula.read_text().splitlines():
            sys.exit(f'Accept the eula first: mc eula {args.name}')
        forge = instance["software"] == "forge"
        command = "sh run.sh nogui" if forge else "java -jar server.jar nogui"

    ram = instance.get("ram")
    if ram and instance["software"] != "bedrock":
        # Java reads its options from here, so this also works with Forge's run.sh
        command = f"env {shlex.quote(f'JDK_JAVA_OPTIONS=-Xms{ram} -Xmx{ram}')} {command}"

    # the supervisor restarts the server if it crashes
    supervisor = Path(__file__).resolve().parent.parent / "servers" / "supervisor.py"
    wrapped = f"{shlex.join([sys.executable, str(supervisor), str(folder)])} {command}"

    subprocess.run(["tmux", "new-session", "-d", "-s", f"mc-{args.name}",
                    "-c", str(folder), wrapped], check=True)
    time.sleep(3)  # long enough to catch an immediate crash
    if not has_session(args.name):
        sys.exit(f"Error: the server stopped right away. To see why, run:\n"
                 f"  cd {folder} && {command}")
    print(f'Started {args.name}. Use "mc console {args.name}" to watch it.')
