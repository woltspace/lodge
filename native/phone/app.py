"""Regular lodge app listener. The connector decides who gets in, on every request: it is handed the browser's cookie,
the sign-in the lodge's edge attached, and every header that says the request was passed on from outside."""
import http.client
import http.server
import os
import shutil
import sys


class Relay(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def forward(self):
        if not self.path.startswith("/") or self.headers.get("Transfer-Encoding"):
            return self.send_error(400)
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self.send_error(400)
        if length < 0 or length > 100_000_000:
            return self.send_error(413)
        upstream = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]), timeout=30)
        started = False
        try:
            upstream.putrequest(self.command, self.path, skip_host=True, skip_accept_encoding=True)
            for key in ("Host", "Cookie", "Origin", "Sec-Fetch-Site", "Content-Type", "Content-Length",
                        "Cf-Access-Jwt-Assertion",
                        "X-Forwarded-For", "X-Forwarded-Host", "Forwarded", "Cf-Connecting-Ip", "X-Real-Ip"):
                if key in self.headers:
                    upstream.putheader(key, self.headers[key])
            upstream.endheaders()
            while length:
                block = self.rfile.read(min(length, 65536))
                if not block:
                    return
                upstream.send(block)
                length -= len(block)
            response = upstream.getresponse()
            started = True
            self.send_response(response.status)
            for key, value in response.getheaders():
                if key.lower() not in {"server", "date", "connection", "transfer-encoding"}:
                    self.send_header(key, value)
            self.end_headers()
            shutil.copyfileobj(response, self.wfile)
        except (OSError, http.client.HTTPException):
            self.close_connection = True
            if not started:
                self.send_error(502, "Phone connector unavailable")
        finally:
            upstream.close()

    do_GET = do_POST = forward


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", int(os.environ["PORT"])), Relay).serve_forever()
