"""Manage only the three local policy settings, using Hermes's own YAML runtime."""
from collections.abc import MutableMapping
from io import StringIO
import os
from pathlib import Path
import sys
import tempfile

from ruamel.yaml import YAML

path = Path(os.environ["HERMES_HOME"]) / "config.yaml"
if path.is_symlink() or (path.exists() and not path.is_file()):
    sys.exit(f"Refusing non-regular config: {path}")
yaml = YAML(typ="rt")
yaml.preserve_quotes = True
old = path.read_bytes() if path.exists() else None
data = yaml.load(old or b"")
if data is None:
    if old and old.strip():
        sys.exit(f"Expected a YAML mapping in {path}")
    data = yaml.map()
changed = False
for dotted in ("cli.expose_on_path", "telemetry.shared_metrics.enabled", "telemetry.shared_metrics.send"):
    keys = dotted.split(".")
    node = data
    for key in keys[:-1]:
        if not isinstance(node, MutableMapping):
            sys.exit(f"Invalid config section for {dotted}")
        node = node.setdefault(key, yaml.map())
        if getattr(getattr(node, "anchor", None), "value", None):
            sys.exit(f"Review YAML anchor before changing {dotted}")
    if not isinstance(node, MutableMapping):
        sys.exit(f"Invalid config section for {dotted}")
    if node.get(keys[-1]) is not False:
        if sys.argv[1] != "init":
            sys.exit(f"Expected {dotted} to be false in {path}")
        node[keys[-1]] = False
        changed = True
if changed:
    buf = StringIO()
    yaml.dump(data, buf)
    new = buf.getvalue().encode()
    if yaml.load(new) != data:
        sys.exit("YAML round trip failed")
    if old is not None:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix="config.yaml.bak.", delete=False) as backup:
            backup.write(old)
            print(f"Config backup: {backup.name}")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        output.write(new)
    tmp = Path(output.name)
    try:
        if old is None:
            os.link(tmp, path)
        else:
            if path.is_symlink() or path.read_bytes() != old:
                sys.exit("Config changed during setup")
            tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
