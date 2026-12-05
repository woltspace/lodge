"""Cloudflare Access login rules from the Lodge Phone room."""
import base64
import hashlib
import json
from pathlib import Path
import os
import re
import time
import urllib.request

def configuration():
    team = os.environ.get("LODGE_PHONE_ACCESS_TEAM")
    audience = os.environ.get("LODGE_PHONE_ACCESS_AUD")
    if not (team or audience):
        try:
            lines = Path(os.environ["LODGE_PHONE_ACCESS_FILE"]).read_text().splitlines()
        except (KeyError, OSError, UnicodeError):
            return "", ""
        fields = {}
        for line in lines:
            match = re.fullmatch(r"\s*(SHELLPHONE_ACCESS_TEAM|SHELLPHONE_ACCESS_AUD)=(.*)", line)
            if match:
                fields[match[1]] = match[2].strip()
        team = fields.get("SHELLPHONE_ACCESS_TEAM")
        audience = fields.get("SHELLPHONE_ACCESS_AUD")
    if not re.fullmatch(r"[a-z0-9-]+\.cloudflareaccess\.com", team or "") or not audience:
        return "", ""
    return team, audience


CERTS = {}


def b64(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def access_email(token):
    """The email in a Cloudflare Access login (RS256 JWT), or "" if it isn't valid for this room."""
    try:
        team, audience = configuration()
        if not team:
            return ""
        head, claims, sig = token.split(".")
        header, body = json.loads(b64(head)), json.loads(b64(claims))
        if header.get("alg") != "RS256":
            return ""
        if (team, header.get("kid")) not in CERTS:
            with urllib.request.urlopen(f"https://{team}/cdn-cgi/access/certs", timeout=10) as reply:
                CERTS.update({(team, k["kid"]): (int.from_bytes(b64(k["n"]), "big"), int.from_bytes(b64(k["e"]), "big")) for k in json.load(reply)["keys"]})
        n, e = CERTS[team, header["kid"]]
        size = (n.bit_length() + 7) // 8
        digest = bytes.fromhex("3031300d060960864801650304020105000420") + hashlib.sha256(f"{head}.{claims}".encode()).digest()
        if pow(int.from_bytes(b64(sig), "big"), e, n).to_bytes(size, "big") != b"\x00\x01" + b"\xff" * (size - len(digest) - 3) + b"\x00" + digest:
            return ""
        aud = body.get("aud") if isinstance(body.get("aud"), list) else [body.get("aud")]
        if audience not in aud or body.get("iss") != f"https://{team}" or body.get("exp", 0) < time.time():
            return ""
        return (body.get("email") or "").lower()
    except Exception:
        return ""
