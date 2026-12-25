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


def list_versions(software):
    """The newest few versions, without pre-releases."""
    with common.open_url(f"{API}/{software}") as response:
        groups = json.load(response)["versions"]
    return [v for group in groups.values() for v in group if "-" not in v][:8]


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
    print("Installing (first run, this can take a few minutes) ...")
    # With no accepted eula, the server creates its files and then exits.
    # Java's output is shown so you can see that it is working.
    subprocess.run(["java", "-jar", jar.name, "nogui"],
                   cwd=path, stdin=subprocess.DEVNULL, check=True)
    if not (path / "eula.txt").exists():
        raise ValueError("the first run did not create eula.txt, see the output above")
    print("Installing [==========100%]")


def next_steps(name):
    return (f'Run "mc eula {name}" to accept the eula and '
            f'"mc config {name}" to open the config file.')
