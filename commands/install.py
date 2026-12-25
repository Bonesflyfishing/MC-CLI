#install.py
import hashlib
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import registry

HELP = "install a server"

API = "https://fill.papermc.io/v3/projects"
# PaperMC requires this to identify your program. Put your own URL or email here.
USER_AGENT = "mc-cli/0.1 (you@example.com)"
PROJECTS = ("paper", "folia")


def setup(parser):
    parser.add_argument("software", help="for example folia:26.4")


def run(args):
    software, _, version = args.software.partition(":")
    if software not in PROJECTS or not re.fullmatch(r"[\w.-]+", version):
        sys.exit("Error: use paper:<version> or folia:<version>")
    try:
        install(software, version)
    except KeyboardInterrupt:
        sys.exit("\nAbort.")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"\nError: {error}")


# ---------- logic ----------

def open_url(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(request, timeout=30)


def find_build(software, version):
    """Return the download info for the newest stable build."""
    try:
        with open_url(f"{API}/{software}/versions/{version}/builds") as response:
            builds = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            sys.exit(f"Error: {software} {version} was not found")
        raise
    for build in builds:  # newest first
        if build["channel"] == "STABLE":
            return build["downloads"]["server:default"]
    sys.exit(f"Error: {software} {version} has no stable build yet")


def progress(label, percent):
    bar = "=" * (percent // 10)
    print(f"\r{label} [{bar:<10} {percent:3}%]", end="", flush=True)


def download(info, target):
    """Download to a temporary file, verify it, then rename it."""
    partial = target.with_suffix(".part")
    digest = hashlib.sha256()
    done = 0
    with open_url(info["url"]) as response, open(partial, "wb") as file:
        while chunk := response.read(64 * 1024):
            file.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            progress("Downloading installer", min(100, done * 100 // info["size"]))
    print()
    if digest.hexdigest() != info["checksums"]["sha256"]:
        partial.unlink()
        raise ValueError("the download is corrupted (checksum mismatch)")
    partial.replace(target)


def forget(name):
    """Remove an instance from the JSON file after a failed install."""
    instances = registry.load()
    instances.pop(name, None)
    registry.FILE.write_text(json.dumps(instances, indent=2))


def ask_location():
    taken = [item["path"] for item in registry.load().values()]
    while True:
        answer = input("Where is the desired install location? (default is working directory): ")
        path = Path(answer.strip() or ".").expanduser().resolve()
        if str(path) in taken or (path / "server.jar").exists():
            print("There is already a server there. Pick another folder.")
        else:
            return path


def ask_name():
    while True:
        name = input("What would you like to name this server instance: ").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            print("Use only letters, numbers, - and _")
        elif name in registry.load():
            print("That name is already used.")
        else:
            return name


def install(software, version):
    if not shutil.which("java"):
        sys.exit("Error: Java is not installed or not in PATH")

    print("Fetching API ...")
    info = find_build(software, version)

    answer = input("Found matching version. Would you like to install? [Y, n]:")
    if answer.strip().lower() not in ("", "y", "yes"):
        sys.exit("Abort.")

    path = ask_location()
    name = ask_name()

    path.mkdir(parents=True, exist_ok=True)
    registry.add(name, path, software, version)
    try:
        jar = path / "server.jar"
        download(info, jar)

        progress("Installing", 0)
        # Prepares the server files without starting the server
        subprocess.run(
            ["java", "-Dpaperclip.patchonly=true", "-jar", jar.name],
            cwd=path, check=True, capture_output=True,
        )
        progress("Installing", 100)
        print()
    except BaseException:
        forget(name)
        (path / "server.jar").unlink(missing_ok=True)
        (path / "server.part").unlink(missing_ok=True)
        raise

    print(f"\nThe installation {software}:{version} was successfully installed. "
          f'Run "mc eula {name}" to accept the eula and '
          f'"mc config {name}" to open the config file.')
