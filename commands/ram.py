#commands/ram.py - how much memory each server gets
import json
import re
import sys
from pathlib import Path

import registry

HELP = "set how much RAM a server gets"


def setup(parser):
    parser.add_argument("name", help="instance name")
    parser.add_argument("amount", nargs="?",
                        help="such as 4G or 2048M, or default (leave out to see it)")


def total_mb():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemTotal:"):
            return int(line.split()[1]) // 1024


def check(text):
    """Return (amount, None) if usable, otherwise (None, why not)."""
    match = re.fullmatch(r"(\d+)([MG])", text.strip().upper())
    if not match:
        return None, "Use a number followed by G or M, such as 4G or 2048M"
    size = int(match[1]) * (1024 if match[2] == "G" else 1)
    if size < 512:
        return None, "A server needs at least 512M"
    if size >= total_mb():
        return None, f"This system only has {total_mb()}M of RAM"
    return match[0], None


def save(name, amount):
    """Store the amount. None means use Java's default."""
    instances = registry.load()
    if amount:
        instances[name]["ram"] = amount
    else:
        instances[name].pop("ram", None)
    registry.FILE.write_text(json.dumps(instances, indent=2))


def ask(name):
    """Used by install."""
    while True:
        answer = input("How much RAM should it get, such as 4G? (Enter for default): ").strip()
        if not answer:
            return
        amount, problem = check(answer)
        if amount:
            save(name, amount)
            return
        print(problem)


def run(args):
    instance = registry.load().get(args.name)
    if instance is None:
        sys.exit(f'Error: no instance called {args.name}. See "mc list_all".')
    if instance["software"] == "bedrock":
        sys.exit("Bedrock manages its own memory, so there is nothing to set.")
    if not args.amount:
        print(f"{args.name}: {instance.get('ram', 'default')}")
        return
    amount = None
    if args.amount.lower() != "default":
        amount, problem = check(args.amount)
        if problem:
            sys.exit(f"Error: {problem}")
    save(args.name, amount)
    print(f'Saved. Run "mc restart {args.name}" to apply it.')
