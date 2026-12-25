#servers/paper.py - Paper and Folia
import json
import shutil
import subprocess
import sys
import urllib.error

from servers import common

API = "https://fill.papermc.io/v3/projects"
NAMES = ("paper", "folia")


def check():
    if not shutil.which("java"):
        sys.exit("Error: Java is not installed or not in PATH")


def find_build(software, version):
    """Return the newest stable build."""
    try:
        with common.open_url(f"{API}/{software}/versions/{version}/builds") as response:
            builds = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            sys.exit(f"Error: {software} {version} was not found")
        raise
    for build in builds:  # newest first
        if build["channel"] == "STABLE":
            info = build["downloads"]["server:default"]
            return {"version": version, "url": info["url"],
                    "sha256": info["checksums"]["sha256"]}
    sys.exit(f"Error: {software} {version} has no stable build yet")


def install(build, path):
    jar = path / "server.jar"
    common.download(build["url"], jar, build["sha256"])
    common.progress("Installing", 0)
    # Prepares the server files without starting the server
    subprocess.run(["java", "-Dpaperclip.patchonly=true", "-jar", jar.name],
                   cwd=path, check=True, capture_output=True)
    common.progress("Installing", 100)
    print()


def next_steps(name):
    return (f'Run "mc eula {name}" to accept the eula and '
            f'"mc config {name}" to open the config file.')
