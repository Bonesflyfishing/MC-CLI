#servers/bedrock.py - Bedrock Dedicated Server (Linux)
import json
import platform
import re
import sys
import zipfile

from servers import common

API = "https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
CDN = "https://www.minecraft.net/bedrockdedicatedserver"
# Minecraft's servers can block script-like user agents
AGENT = "Mozilla/5.0 (X11; Linux x86_64) mc-cli/0.1"
NAMES = ("bedrock",)
KEEP = ("server.properties", "allowlist.json", "permissions.json")


def check():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        sys.exit("Error: this installer needs 64-bit x86 Linux for Bedrock")


def list_versions(software):
    with common.open_url(API, AGENT) as response:
        links = json.load(response)["result"]["links"]
    names = {"serverBedrockLinux": "latest", "serverBedrockPreviewLinux": "preview"}
    found = []
    for link in links:
        if link["downloadType"] in names:
            number = re.search(r"server-([\d.]+)\.zip", link["downloadUrl"]).group(1)
            found.append(f"{names[link['downloadType']]} ({number})")
    return found


def find_build(software, version):
    """version is latest, preview, or a number such as 1.26.71.1"""
    print("By installing you agree to the Minecraft EULA: https://minecraft.net/eula")
    if version in ("latest", "preview"):
        wanted = "serverBedrockPreviewLinux" if version == "preview" else "serverBedrockLinux"
        with common.open_url(API, AGENT) as response:
            links = json.load(response)["result"]["links"]
        for link in links:
            if link["downloadType"] == wanted:
                url = link["downloadUrl"]
                number = re.search(r"server-([\d.]+)\.zip", url).group(1)
                return {"version": number, "url": url}
        sys.exit("Error: no Bedrock download link was returned")
    if not re.fullmatch(r"\d+(\.\d+){3}", version):
        sys.exit("Error: use bedrock:latest, bedrock:preview or a full version number")
    return {"version": version, "url": f"{CDN}/bin-linux/bedrock-server-{version}.zip"}


def install(build, path):
    archive = path / "bedrock.zip"
    common.download(build["url"], archive, agent=AGENT)
    with zipfile.ZipFile(archive) as files:
        names = files.namelist()
        for count, name in enumerate(names, 1):
            # never overwrite settings that already exist
            if not (name in KEEP and (path / name).exists()):
                files.extract(name, path)
            common.progress("Installing", count * 100 // len(names))
    print()
    (path / "bedrock_server").chmod(0o755)  # zipfile drops the execute bit
    archive.unlink()


def next_steps(name):
    return f'Run "mc config {name}" to open the config file.'
