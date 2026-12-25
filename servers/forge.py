#servers/forge.py - Forge (Minecraft 1.17 and newer)
import subprocess
import sys

from servers import common, paper, vanilla

PROMOTIONS = "https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json"
MAVEN = "https://maven.minecraftforge.net/net/minecraftforge/forge"
NAMES = ("forge",)

check = paper.check
next_steps = paper.next_steps


def number(version):
    return [int(part) if part.isdigit() else 0 for part in version.split(".")]


def list_versions(software):
    promos = vanilla.get_json(PROMOTIONS)["promos"]
    versions = {key.rsplit("-", 1)[0] for key in promos if "_" not in key}
    return sorted(versions, key=number, reverse=True)[:8]


def find_build(software, version):
    """version is the Minecraft version; picks the recommended Forge for it."""
    promos = vanilla.get_json(PROMOTIONS)["promos"]
    forge = promos.get(f"{version}-recommended") or promos.get(f"{version}-latest")
    if not forge or number(version) < [1, 17]:
        sys.exit(f"Error: no supported Forge for Minecraft {version}")
    full = f"{version}-{forge}"
    url = f"{MAVEN}/{full}/forge-{full}-installer.jar"
    with common.open_url(url + ".sha1") as response:
        sha1 = response.read().decode().strip()
    print(f"Forge {forge} for Minecraft {version}")
    return {"version": version, "url": url, "sha1": sha1}


def install(build, path):
    installer = path / "forge-installer.jar"
    common.download(build["url"], installer)
    vanilla.check_sha1(installer, build["sha1"])
    print("Installing (this can take several minutes) ...")
    subprocess.run(["java", "-jar", installer.name, "--installServer"],
                   cwd=path, check=True)
    installer.unlink()
    # First run creates eula.txt and server.properties, then exits
    subprocess.run(["sh", "run.sh", "nogui"],
                   cwd=path, stdin=subprocess.DEVNULL, check=True)
    print("Installing [==========100%]")
