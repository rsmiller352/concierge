"""Request parsing shared by the local visitor and owner services."""
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

ADDRESS = "127.0.0.1"
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
CHAT_ID = re.compile(r"C-[A-F0-9]{12}")
MAX_MESSAGE = 2500


def local_path(address):
    return (isinstance(address, str) and address.startswith("/") and not address.startswith("//")
            and "\\" not in address and not re.search(r"[\x00-\x20\x7f?#]", address))


def parse(raw):
    if not raw.startswith("/") or raw.startswith("//") or "\\" in raw:
        raise ValueError("Invalid address")
    target = urlsplit(raw)
    if target.fragment or not local_path(target.path) or len(raw) > 32768:
        raise ValueError("Invalid path")
    return target.path, fields(target.query)


def fields(query):
    values = parse_qs(query, keep_blank_values=True, max_num_fields=8, errors="strict")
    if any(len(v) != 1 for v in values.values()):
        raise ValueError("Duplicate field")
    return {k: v[0] for k, v in values.items()}


def message(path, query):
    if path == "/search" and set(query) <= {"q", "c"}:
        kind, key = "search", "q"
    elif path == "/concierge" and set(query) <= {"ask", "c"}:
        kind, key = "question", "ask"
    else:
        return None
    text = query.get(key, "").strip()
    if len(text) > MAX_MESSAGE or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", text):
        raise ValueError("Message too long or contains invalid characters")
    if not text or text.casefold() in {"your question", "[your message]", "[your question]",
                                       "[your user's question and situation]"}:
        return None
    return kind, text


class LocalServer(ThreadingHTTPServer):
    # Allow in-flight writes to finish when the user stops the app.
    daemon_threads = False
    block_on_close = True
    request_queue_size = 20

    def handle_error(self, request, client_address):
        # Never write credentials, message text or request paths to the terminal.
        print("A local request ended unexpectedly.", flush=True)


class LocalHandler(BaseHTTPRequestHandler):
    timeout = 20

    @property
    def base(self):
        return f"http://{ADDRESS}:{self.server.server_port}"

    def check_origin(self):
        if self.headers.get("Host") != self.base.removeprefix("http://"):
            return False
        origin = self.headers.get("Origin", self.base)
        scope = self.headers.get("Sec-Fetch-Site")
        # A no-referrer HTML form can report a null origin. Only accept that
        # case when the browser explicitly records a same-origin navigation.
        local_form = (self.command == "POST" and origin == "null" and scope == "same-origin"
                      and self.headers.get("Sec-Fetch-Mode") == "navigate")
        if origin != self.base and not local_form:
            return False
        if scope in {"cross-site", "same-site"}:
            # Allow navigation to a saved link, never a cross-site write.
            return (self.command == "GET" and self.headers.get("Sec-Fetch-Mode") == "navigate"
                    and "?" not in self.path)
        return True

    def send(self, status, body=b"", mime="text/html; charset=utf-8", headers=(), nonce=""):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        script = "'nonce-" + nonce + "'" if nonce else "'none'"
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store, private")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
                         "form-action 'self'; img-src data:; style-src 'unsafe-inline'; script-src " + script)
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def send_error(self, code, message=None, explain=None):
        self.send(code, "Request unavailable.", mime="text/plain; charset=utf-8")

    def log_message(self, *args):
        pass
