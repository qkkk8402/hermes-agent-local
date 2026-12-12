"""Run with python3 -B verify.py PATH_TO_HERMES. No network or Hermes dependencies."""
import ast
from pathlib import Path
import runpy
import sys

root = Path(sys.argv[1]) / "hermes_cli" / "observability"
config = runpy.run_path(str(root / "shared_metrics_send_config.py"))
for enabled in (True, False):
    for send in (True, False):
        for endpoint in ("", "https://example.invalid", "http://localhost:9000"):
            settings = dict(enabled=enabled, send=send, endpoint=endpoint)
            got = config["resolve_send_config"]({"telemetry": {"shared_metrics": settings}})
            if got.enabled is not enabled or got.send is not False:
                sys.exit("FAIL: unexpected resolved config")
path = root / "shared_metrics_sender.py"
src = path.read_text(encoding="utf-8")
compile(src, str(path), "exec")
tree = ast.parse(src)
post, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_post"]
if len(post.body) != 2 or not ast.get_docstring(post) or not isinstance(post.body[-1], ast.Raise):
    sys.exit("FAIL: review changed transport")
if ast.unparse(post.body[-1]) != "raise PermissionError('Shared metrics transmission is disabled locally')":
    sys.exit("FAIL: transport guard changed")
if any(token in src for token in ("urllib", "requests.", "httpx.", "aiohttp", "socket.")):
    sys.exit("FAIL: review new network code")
print("PASS: 12 config cases and disabled _post. Review new upstream send paths separately.")
