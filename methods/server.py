"""The visitor port. Pages, searches and direct questions share a private thread."""
from contextlib import closing
from http.cookies import CookieError, SimpleCookie
import re
import secrets
import threading

import gateway
import harness
from history import History, data_directory
import models
import ui


def make_server(site, history, port, complete=models.complete):
    # A single local model can serve multiple threads without concurrent generations.
    model_slot = threading.Lock()

    class Door(gateway.LocalHandler):
        @property
        def cookie_name(self):
            return f"conversation_{self.server.server_port}"

        def session_cookie(self):
            jar = SimpleCookie()
            try:
                jar.load(self.headers.get("Cookie", ""))
            except CookieError:
                return None
            field = jar.get(self.cookie_name)
            return field.value if field and gateway.TOKEN.fullmatch(field.value) else None

        def problem(self, code):
            self.send(code, ui.problem(site.name, code))

        def do_GET(self):
            self.route(False)

        def do_POST(self):
            self.route(True)

        def route(self, posting):
            if not self.check_origin():
                return self.problem(403)
            try:
                target = self.path
                # A visitor may append &ask= directly to the bare return link.
                base, separator, question = target.partition("&ask=")
                if (not posting and separator and base.startswith("/chat/")
                        and gateway.TOKEN.fullmatch(base[len("/chat/"):])):
                    if self.headers.get("Sec-Fetch-Site") in {"cross-site", "same-site"}:
                        return self.problem(403)
                    target = base + "?ask=" + question
                path, args = gateway.parse(target)
                if path == "/favicon.ico":
                    return self.send(204)
                key = args.pop("c", None)
                resume = path.startswith("/chat/")
                if resume:
                    if key is not None or (args and (posting or set(args) != {"ask"})):
                        raise ValueError()
                    key = path[len("/chat/"):]
                submission = None
                if posting:
                    if not resume:
                        return self.problem(405)
                    if (self.headers.get_content_type() != "application/x-www-form-urlencoded"
                            or self.headers.get("Transfer-Encoding")):
                        return self.problem(415)
                    length = int(self.headers.get("Content-Length", "-1"))
                    if not 0 < length <= 32768:
                        return self.problem(413)
                    data = gateway.fields(self.rfile.read(length).decode("utf8"))
                    submission = data.pop("submission", None)
                    if submission is not None and not re.fullmatch(r"[a-f0-9]{32}", submission):
                        raise ValueError()
                    action = gateway.message("/concierge", data) if set(data) == {"ask"} else None
                    if action is None:
                        raise ValueError()
                else:
                    action = gateway.message(path, args)
            except (UnicodeError, ValueError, OverflowError):
                return self.problem(400)

            # An explicit return link always wins over a browser cookie, even if invalid.
            # Never fall through to a different person's session on a bad return URL.
            fresh = not resume and key is None and not action and args == {"new": "1"}
            if key is not None and not gateway.TOKEN.fullmatch(key):
                return self.problem(404)
            token = key if key is not None else (None if fresh else self.session_cookie())
            chat = history.resolve(token) if token else None
            if key is not None and not chat:
                return self.problem(410)
            # In a live session any page can carry a question. Use the same
            # message validation as the original question address.
            if chat and not posting and not action and "ask" in args and "new" not in args:
                try:
                    action = gateway.message("/concierge", {"ask": args["ask"]})
                except ValueError:
                    return self.problem(400)
            if not chat:
                entry = "/" if path in ("/search", "/concierge") else path
                title = site.label(entry)
                token, chat = history.start(entry, title, harness.OPENING.format(page=title))
            identity = chat["id"]
            link = f"{self.base}/chat/{token}"
            with history.lock(identity):
                chat = history.lookup(identity)
                if history.now() >= chat["expires"]:
                    return self.problem(410)
                if path in site.pages and path != chat["current_page"] and not action:
                    history.add(identity, "page", site.label(path), {"path": path})
                    chat = history.lookup(identity)

                if action:
                    kind, text = action
                    # A browser can submit the same form twice. Record a single turn.
                    if history.add(identity, kind, text, {"page": chat["current_page"]}, submission):
                        with model_slot:
                            reply, body, meta = harness.respond(site, chat, history.events(identity), complete)
                        history.add(identity, reply, body, meta)

                remaining = chat["expires"] - history.now()
                if remaining <= 0:
                    return self.problem(410)
                headers = [
                    ("Set-Cookie", f"{self.cookie_name}={token}; Path=/; Max-Age={remaining}; HttpOnly; SameSite=Strict"),
                    ("Content-Location", link),
                ]
                if posting:
                    return self.send(303, headers=headers + [("Location", link + "#latest")])
                nonce = secrets.token_urlsafe(18)
                page = ui.visitor(site, chat, history.events(identity), link, token, nonce)
                self.send(200, page, headers=headers, nonce=nonce)

    return gateway.LocalServer((gateway.ADDRESS, port), Door)


if __name__ == "__main__":
    library = harness.load_site()
    folder = data_directory(harness.PAGES["profile"])
    with closing(library), make_server(library, History(folder), harness.SETTINGS["port"]) as door:
        print(f"Visitor http://{gateway.ADDRESS}:{door.server_port}{harness.PAGES['start']}", flush=True)
        try:
            door.serve_forever()
        except KeyboardInterrupt:
            pass
