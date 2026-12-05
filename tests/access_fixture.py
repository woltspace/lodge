"""Disposable issuer for the regular-app install test."""
import base64
import datetime
import http.server
import json
import ssl
import time
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.x509.oid import NameOID

team = "fixture.cloudflareaccess.com"
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, team)])
now = datetime.datetime.now(datetime.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
        .serial_number(1).not_valid_before(now - datetime.timedelta(hours=1))
        .not_valid_after(now + datetime.timedelta(hours=1))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(team)]), False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), True).sign(key, hashes.SHA256()))
pem = serialization.Encoding.PEM
Path("/tmp/issuer.pem").write_bytes(cert.public_bytes(pem))
Path("/tmp/issuer.key").write_bytes(key.private_bytes(pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))

def enc(data):
    return base64.urlsafe_b64encode(data).decode().rstrip("=")

def part(obj):
    return enc(json.dumps(obj).encode())

for label, email, aud in [("owner", "testowner@gmail.com", "test-aud"),
                          ("other", "other@example.invalid", "test-aud"),
                          ("expired", "testowner@gmail.com", "test-aud"),
                          ("wrong-app", "testowner@gmail.com", "different")]:
    message = part({"alg":"RS256","kid":"fixture"}) + "." + part(
        {"email":email, "aud":[aud], "iss":"https://" + team, "exp":time.time() + (-60 if label == "expired" else 900)})
    Path("/tmp/" + label + ".jwt").write_text(message + "." + enc(key.sign(message.encode(), padding.PKCS1v15(), hashes.SHA256())))

class Keys(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        assert self.path == "/cdn-cgi/access/certs"
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"keys":[{"kid":"fixture","e":"AQAB",
            "n":enc(key.public_key().public_numbers().n.to_bytes(256,"big"))}]}).encode())

server = http.server.HTTPServer(("127.0.0.1",443),Keys)
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain("/tmp/issuer.pem","/tmp/issuer.key")
server.socket = ctx.wrap_socket(server.socket,server_side=True)
server.serve_forever()
