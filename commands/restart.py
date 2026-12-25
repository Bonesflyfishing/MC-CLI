#commands/restart.py
from commands import start, stop

HELP = "restart a server"


def setup(parser):
    parser.add_argument("name", help="instance name")


def run(args):
    stop.run(args)  # exits with an error if the server won't stop
    start.run(args)
