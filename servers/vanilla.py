#servers/vanilla.py - Mojang's own server
import hashlib
import json
import subprocess
import sys

from servers import common, paper

MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
NAMES = ("vanilla",)

check = paper.check            # also needs Java
next_steps = paper.next_steps  # same eula and config steps


def get_json(url):
    with common.open_url(url) as response:
        return json.load(response)


def check_sha1(file, expected):
    if hashlib.sha1(file.read_bytes()).hexdigest() != expected:
        raise ValueError(f"{file.name} is corrupted (checksum mismatch)")


def list_versions(software):
    versions = get_json(MANIFEST)["versions"]
    return ["latest"] + [v["id"] for v in versions if v["type"] == "release"][:8]


def find_build(software, version):
    manifest = get_json(MANIFEST)
    if version == "latest":
        version = manifest["latest"]["release"]
    for entry in manifest["versions"]:
        if entry["id"] == version:
            server = get_json(entry["url"])["downloads"].get("server")
            if server:
                return {"version": version, "url": server["url"], "sha1": server["sha1"]}
    sys.exit(f"Error: there is no vanilla server for {version}")


def install(build, path):
    jar = path / "server.jar"
    common.download(build["url"], jar)
    check_sha1(jar, build["sha1"])
    print("Installing (first run, this can take a few minutes) ...")
    # With no accepted eula, the server creates its files and then exits
    subprocess.run(["java", "-jar", jar.name, "nogui"],
                   cwd=path, stdin=subprocess.DEVNULL, check=True)
    print("Installing [==========100%]")
