# mc

A command-line tool for installing and managing Minecraft servers on headless Linux. It uses only the Python standard library.

## Features

- Guided, APT-style server installation
- Manage several server instances by name
- Run servers in the background, with a simple built-in console
- Supports Paper, Folia, Vanilla, Forge and Bedrock

## Commands

| Command | Description |
|---|---|
| `mc install` | List the available server types and versions |
| `mc install <type>:<version>` | Install a new server |
| `mc eula <name>` | Accept the Minecraft EULA (not needed for Bedrock) |
| `mc config <name>` | Edit `server.properties` in micro |
| `mc config <name> -path <file>` | Edit another file in the server's folder |
| `mc config -path <file>` | Edit any file |
| `mc start <name>` | Start a server in the background |
| `mc stop <name>` | Stop a server |
| `mc restart <name>` | Restart a server |
| `mc console <name>` | View output and send server commands. Type `leave` or `exit` to return |
| `mc list_all` | Show all servers and whether they are running |
| `mc service <name> on` or `off` | Start a server at boot, or stop doing so |
| `mc ram <name> <amount>` | Set a Java server’s memory, such as `4G` |
| `mc remove <name>` | Remove a server, with confirmation before deleting files |

Run `mc --help` or `mc <command> --help` for usage details.

Servers started with `mc` restart automatically after a crash, giving up after repeated failures.

## Supported servers

| Type | Example | Notes |
|---|---|---|
| Paper | `mc install paper:26.3` | Stable builds only |
| Folia | `mc install folia:26.3` | Stable builds only |
| Vanilla | `mc install vanilla:latest` | Official Mojang server |
| Forge | `mc install forge:26.3` | Minecraft 1.17 and newer |
| Bedrock | `mc install bedrock:latest` | Also `preview` or a full version number. x86-64 only |

## Requirements

```bash
sudo apt update
sudo apt install python3 openjdk-25-jre-headless tmux micro libcurl4 ca-certificates
```

An internet connection is needed to install servers.

## Installation

From the project folder:

```bash
sudo cp mc.py /usr/local/bin/mc
sudo cp -r registry.py commands servers /usr/local/bin/
sudo chmod 755 /usr/local/bin/mc
```

Before using the tool, set your contact information in `USER_AGENT` in `servers/common.py`. PaperMC requires it.

## Quick start

```bash
mc install paper:26.3     # follow the prompts and name the server, e.g. survival
mc eula survival
mc start survival
mc console survival
```

## Data

Installed servers are recorded per user in `~/.config/mc/instances.json`. Run all `mc` commands as the same user.
