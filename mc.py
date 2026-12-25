#!/usr/bin/env python3
import argparse

from commands import config, console, eula, install, list_all, ram, remove, restart, service, start, stop

COMMANDS = {"install": install, "config": config, "eula": eula, "console": console, "list_all": list_all, "start": start, "stop": stop, "restart": restart, "remove": remove, "service": service, "ram": ram}


def main():
    parser = argparse.ArgumentParser(prog="mc", description="Build and manage Minecraft servers")
    subparsers = parser.add_subparsers(dest="command", metavar="command", required=True)

    for command, module in COMMANDS.items():
        sub = subparsers.add_parser(command, help=module.HELP, description=module.HELP)
        module.setup(sub)                  # each file adds its own arguments
        sub.set_defaults(func=module.run)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
