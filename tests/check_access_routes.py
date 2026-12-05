"""Run inside the install fixture after its regular app starts."""
import ast
import http.client
import json
from pathlib import Path
import sys

active = Path(sys.argv[1])
routes = {
    "GET": {"/", "/?k=x", "/sw.js", "/sealed.html", "/files/picture.png", "/voice/note.ogg",
            "/api/page", "/api/push", "/api/status/history", "/api/apps", "/api/sessions",
            "/api/board", "/api/site", "/api/state", "/api/unknown", "/some/chat"},
    "POST": {"/api/files", "/api/voice", "/api/push", "/api/page", "/api/react",
             "/api/messages", "/api/unknown"},
}
routes["GET"].update("/" + str(p.relative_to(active / "dist"))
                     for p in (active / "dist").rglob("*") if p.is_file())
tree = ast.parse((active / "phone_connector.py").read_text())
page = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Page")
for method, paths in routes.items():
    handler = next(n for n in page.body if isinstance(n, ast.FunctionDef) and n.name == "do_" + method)
    for node in ast.walk(handler):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("/") and not node.value.startswith("/("):
            assert any(p == node.value or (node.value.endswith("/") and p.startswith(node.value))
                       for p in paths), (method, "missing route test", node.value)

count = 0
for method, paths in routes.items():
    for path in sorted(paths):
        for identity in ("missing", "other", "wrong-app", "expired"):
            headers = {"Host":sys.argv[3]}
            if identity != "missing":
                headers["Cf-Access-Jwt-Assertion"] = Path("/tmp/" + identity + ".jwt").read_text()
            conn = http.client.HTTPConnection("127.0.0.1", int(sys.argv[2]), timeout=5)
            conn.request(method, path, headers=headers)
            res = conn.getresponse()
            assert res.status == 403 and json.load(res)["error"].startswith("open the protected"), (method, path, identity, res.status)
            conn.close()
            count += 1
print(f"{count} route and identity combinations refused at the Access gate.")
