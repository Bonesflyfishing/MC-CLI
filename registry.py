#registry.py - the one JSON file that holds every instance
import json
from pathlib import Path

FILE = Path.home() / ".config" / "mc" / "instances.json"


def load():
    if not FILE.exists():
        return {}
    return json.loads(FILE.read_text())


def add(name, path, software, version):
    instances = load()
    instances[name] = {
        "path": str(Path(path).expanduser().resolve()),
        "software": software,
        "version": version,
    }
    FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(instances, indent=2))
    tmp.replace(FILE)  # a crash mid-write won't wreck the real file