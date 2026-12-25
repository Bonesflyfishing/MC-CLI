#commands/eula.py
import sys
from pathlib import Path

import registry

HELP = "accept the eula"
EULA_URL = "https://aka.ms/MinecraftEULA"


def setup(parser):
    parser.add_argument("name", help="instance name")


def run(args):
    instance = registry.load().get(args.name)
    if instance is None:
        sys.exit(f"Error: no instance called {args.name}")
    if instance["software"] == "bedrock":
        print("Bedrock has no eula file, so there is nothing to do.")
        return

    folder = Path(instance["path"])
    if not folder.is_dir():
        sys.exit(f"Error: the folder {folder} is missing")

    file = folder / "eula.txt"
    lines = file.read_text().splitlines() if file.exists() else []
    if "eula=true" in lines:
        print("The eula is already accepted.")
        return

    print(f"Read the Minecraft EULA here: {EULA_URL}")
    try:
        answer = input("Do you accept the EULA? (y, N): ")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nAbort.")
    if answer.strip().lower() not in ("y", "yes"):
        sys.exit("The eula was not accepted.")

    lines = [line for line in lines if not line.startswith("eula=")]
    file.write_text("\n".join(lines + ["eula=true"]) + "\n")
    print(f'EULA accepted for "{args.name}".')