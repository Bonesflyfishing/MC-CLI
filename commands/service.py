#commands/service.py - start a server automatically at boot
import subprocess
import sys
from pathlib import Path

import registry

HELP = "turn starting at boot on or off"

UNITS = Path.home() / ".config" / "systemd" / "user"
MC = Path(__file__).resolve().parent.parent / "mc.py"


def setup(parser):
    parser.add_argument("name", help="instance name")
    parser.add_argument("state", choices=["on", "off"])


def systemctl(*args):
    subprocess.run(["systemctl", "--user", *args], check=True, capture_output=True)


def enable(name):
    UNITS.mkdir(parents=True, exist_ok=True)
    (UNITS / f"mc-{name}.service").write_text(f"""[Unit]
Description=Minecraft server {name} (mc)

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart={sys.executable} "{MC}" start {name}
ExecStop={sys.executable} "{MC}" stop {name}
KillMode=process
TimeoutStopSec=90

[Install]
WantedBy=default.target
""")
    try:
        systemctl("daemon-reload")
        systemctl("enable", f"mc-{name}.service")
        # "linger" lets the service run at boot, before anyone logs in
        subprocess.run(["loginctl", "enable-linger"], check=True, capture_output=True)
    except (OSError, subprocess.CalledProcessError) as error:
        details = (getattr(error, "stderr", None) or b"").decode(errors="replace").strip()
        print(f"Warning: could not finish setting up the service. {details or error}")
        print("Try: sudo loginctl enable-linger $USER, then "
              f"mc service {name} on")
        return
    print(f"{name} will start at boot.")


def disable(name):
    unit = UNITS / f"mc-{name}.service"
    if not unit.exists():
        return
    try:
        systemctl("disable", unit.name)
    except (OSError, subprocess.CalledProcessError):
        print("Warning: systemd could not disable the service")
    unit.unlink()
    print(f"{name} will no longer start at boot.")


def run(args):
    if args.name not in registry.load():
        sys.exit(f'Error: no instance called {args.name}. See "mc list_all".')
    if args.state == "on":
        enable(args.name)
    else:
        disable(args.name)
