"""The sign-in in front of the phone's public address: Cloudflare Access, checked here with nothing to configure.

Who may sign in is decided where the lodge's owner already decides it, in the Access policy for the lodge's apps. This
file answers one question: does this request carry a real Access sign-in for this very address? What it needs to know
for that (which Access team, which application) it reads from Cloudflare itself: a visitor who is not signed in is sent
to the team's login page for that application. An address with no sign-in in front of it sends nobody there, so nothing
from outside is let in.
"""
import base64
import hashlib
import http.client
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request

CERTS = {}
FOUND = {}  # origin -> (when, (team, audience))
LOOKING = threading.Lock()  # one look at a time: with no sign-in in front, the look comes back here through the tunnel


def discover(origin):
    """(team, audience) of the Access application in front of origin, or ("", ""). Kept ten minutes; a miss, one."""
    team, audience = os.environ.get("LODGE_PHONE_ACCESS_TEAM", ""), os.environ.get("LODGE_PHONE_ACCESS_AUD", "")
    if team or audience:  # a test fixture's own issuer
        return (team, audience) if re.fullmatch(r"[a-z0-9-]+\.cloudflareaccess\.com", team) and audience else ("", "")
    def kept():
        when, found = FOUND.get(origin, (0.0, ("", "")))
        return found if time.time() - when < (600 if found[0] else 60) else None
    if (found := kept()) is not None:
        return found
    if not LOOKING.acquire(timeout=10):
        return ("", "")
    try:
        if (found := kept()) is None:
            found = look(origin)
            FOUND[origin] = (time.time(), found)
        return found
    finally:
        LOOKING.release()


def look(origin):
    """Ask origin as a stranger would, and read where it sends them."""
    found = ("", "")
    try:
        here = urllib.parse.urlsplit(origin)
        if here.scheme == "https" and here.hostname and not (here.path or here.query or here.fragment):
            conn = http.client.HTTPSConnection(here.hostname, here.port or 443, timeout=8)
            try:
                conn.request("GET", "/")
                reply = conn.getresponse()
                to = urllib.parse.urlsplit(reply.getheader("Location") or "")
            finally:
                conn.close()
            kid = (urllib.parse.parse_qs(to.query).get("kid") or [""])[0]
            if (reply.status == 302 and to.scheme == "https" and re.fullmatch(r"[a-z0-9-]+\.cloudflareaccess\.com", to.hostname or "")
                    and to.path == "/cdn-cgi/access/login/" + here.hostname and re.fullmatch(r"[0-9a-f]{64}", kid)):
                found = (to.hostname, kid)
    except Exception:
        found = ("", "")
    return found


def b64(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def signed_in(token, origin):
    """True when token is a current Cloudflare Access sign-in (RS256 JWT) for the application in front of origin."""
    try:
        if not token or not origin:
            return False
        team, audience = discover(origin)
        if not team:
            return False
        head, claims, sig = token.split(".")
        header, body = json.loads(b64(head)), json.loads(b64(claims))
        if header.get("alg") != "RS256":
            return False
        if (team, header.get("kid")) not in CERTS:
            with urllib.request.urlopen(f"https://{team}/cdn-cgi/access/certs", timeout=10) as reply:
                CERTS.update({(team, k["kid"]): (int.from_bytes(b64(k["n"]), "big"), int.from_bytes(b64(k["e"]), "big")) for k in json.load(reply)["keys"]})
        n, e = CERTS[team, header["kid"]]
        size = (n.bit_length() + 7) // 8
        digest = bytes.fromhex("3031300d060960864801650304020105000420") + hashlib.sha256(f"{head}.{claims}".encode()).digest()
        if pow(int.from_bytes(b64(sig), "big"), e, n).to_bytes(size, "big") != b"\x00\x01" + b"\xff" * (size - len(digest) - 3) + b"\x00" + digest:
            return False
        aud = body.get("aud") if isinstance(body.get("aud"), list) else [body.get("aud")]
        return audience in aud and body.get("iss") == f"https://{team}" and body.get("exp", 0) >= time.time()
    except Exception:
        return False
