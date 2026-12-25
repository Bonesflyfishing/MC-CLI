import argparse
from tools import install config console eula list_all start stop restart

COMMANDS = {"install": install, "config": config, "eula": eula, "console": console, "list_all": list_all, "start": start, "stop": stop, "restart": restart}