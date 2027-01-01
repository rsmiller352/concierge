"""Select source material, send the conversation to one local model and attach its citations."""
import http.client
import json
import re
import sqlite3
import threading
from pathlib import Path

from gateway import local_path
from graph_context import linked_sources, related_graph
import models

HERE = Path(__file__).resolve().parent
SETTINGS = json.loads((HERE / "settings.json").read_text("utf8"))
PAGES = json.loads((HERE / SETTINGS["pages"]).read_text("utf8"))
INSTRUCTION = (HERE / "prompts/concierge.txt").read_text("utf8").strip()
OPENING = (HERE / "opening.txt").read_text("utf8").strip()

REPLY_FORMAT = {
    "type": "object",
    "properties": {
        "understanding": {"type": "string"},
        "reply": {"type": "string"},
        "passages": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["understanding", "reply", "passages"],
}

# ---- The site: documents cut into passages that can be searched ----

def split(text, size):
    """Cut a document into passages of up to `size` characters, at paragraph or sentence ends."""
    pieces = []
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = " ".join(paragraph.split())
        pieces += re.split(r"(?<=[.!?])\s+", paragraph) if len(paragraph) > size else [paragraph]
    passages = [""]
    for piece in pieces:
        if passages[-1] and len(passages[-1]) + len(piece) >= size:
            passages.append(piece)
        else:
            passages[-1] = (passages[-1] + "\n" + piece).strip()
    return [passage for passage in passages if passage]


class Site:
    """A website's documents. Each document has a title, a link and its text."""

    def __init__(self, documents, passage_size):
        self.documents = documents
        self.passages = [{"title": d["title"], "link": d["link"], "text": text}
                         for d in documents for text in split(d["text"], passage_size)]
        self.index = sqlite3.connect(":memory:", check_same_thread=False)
        self.index.execute(
            "CREATE VIRTUAL TABLE passages USING fts5(title, text, tokenize='porter unicode61')")
        self.index.executemany(
            "INSERT INTO passages(rowid, title, text) VALUES (?, ?, ?)",
            [(n, p["title"], p["text"]) for n, p in enumerate(self.passages, 1)])
        self.lock = threading.Lock()

    def close(self):
        self.index.close()

    def search(self, words, limit):
        """The passages that best match the words, best first. Never more than `limit`."""
        terms = list(dict.fromkeys(re.findall(r"\w+", words.lower())))[:400]
        if not terms:
            return []
        match = " OR ".join(f'"{term}"' for term in terms)
        with self.lock:
            rows = self.index.execute(
                "SELECT rowid FROM passages WHERE passages MATCH ? "
                "ORDER BY bm25(passages), rowid LIMIT ?", (match, limit)).fetchall()
        return [self.passages[n - 1] for (n,) in rows]



def read_json(output):
    try:
        data = json.loads(output[output.index("{"):output.rindex("}") + 1])
    except (ValueError, TypeError, AttributeError):
        return None
    return data if isinstance(data, dict) else None


def read_reply(output, count):
    """The concierge's reply, or None if a part is missing.

    Passage numbers that don't exist, or are repeated, are dropped.
    """
    data = read_json(output)
    if data is None:
        return None
    parts = [data.get("understanding"), data.get("reply")]
    if not all(isinstance(part, str) and part.strip() for part in parts):
        return None
    understanding, reply = (" ".join(part.split()) for part in parts)
    cited = data.get("passages")
    numbers = [int(str(n)) for n in (cited if isinstance(cited, list) else [])
               if len(str(n)) <= 8 and str(n).strip().isdecimal()]
    return {"understanding": understanding, "reply": reply,
            "passages": [n for n in dict.fromkeys(numbers) if 1 <= n <= count]}


class Library(Site):
    """Page labels and source references are configuration, never answer templates."""
    def __init__(self, documents, config):
        super().__init__(documents, SETTINGS["passage_size"])
        self.name = config["name"]
        self.pages = {}
        self.by_link = {}
        for doc in documents:
            link = doc["link"]
            if not local_path(link) or link in self.pages:
                raise ValueError("Each source needs a unique local path.")
            self.pages[link] = {"title": doc["title"], "sources": [link]}
        for p in self.passages:
            self.by_link.setdefault(p["link"], []).append(p)
        for page in config["pages"]:
            if (not local_path(page["path"]) or page["path"] in self.pages
                    or not all(link in self.by_link for link in page["sources"])):
                raise ValueError("Check the page paths and source references.")
            self.pages[page["path"]] = page
        self.pages.setdefault("/", {"title": self.name, "sources": []})
        if config["start"] not in self.pages:
            raise ValueError("Select an existing start page.")

    def label(self, path):
        return self.pages.get(path, {}).get("title", self.name)

    def evidence(self, chat, words):
        """Combine the chosen page, its graph neighbors and the ordinary text search."""
        count = SETTINGS["passages"]
        ranked = self.search(words, count)
        current = self.pages.get(chat["current_page"], {}).get("sources", [])
        entry = self.pages.get(chat["entry"], {}).get("sources", [])
        focus = list(dict.fromkeys([*current, *entry, *(p["link"] for p in ranked[:1])]))
        found = []
        for path in linked_sources(focus):
            parts = self.by_link.get(path, [])
            if parts:
                found.append(next((p for p in ranked if p["link"] == path), parts[0]))
        for p in ranked:
            if p not in found:
                found.append(p)
        selected = found[:count]
        return selected, related_graph(selected, focus)


def load_site():
    return Library(json.loads((HERE / SETTINGS["site"]).read_text("utf8")), PAGES)


def recent_turns(events, limit=6500):
    """Keep whole recent exchanges in the model window. The database retains the full history."""
    turns = []
    size = 0
    for event in reversed(events):
        label = {"reply": "Concierge", "question": "Visitor", "search": "Visitor search"}.get(event["kind"])
        if not label:
            continue
        text = event["text"]
        if turns and size + len(text) > limit:
            break
        turns.append((label, text))
        size += len(text)
    turns.reverse()
    if turns and turns[0][0] == "Concierge":
        turns.pop(0)
    return turns


def prepare(site, chat, events):
    turns = recent_turns(events)
    query = " ".join(text for label, text in reversed(turns) if label != "Concierge")
    passages, graph = site.evidence(chat, query)
    pages = ["Page selected on arrival: " + chat["title"]]
    if chat["entry"] in site.pages:
        pages.append("Entry path: " + chat["entry"])
    if chat["current_page"] != chat["entry"] and chat["current_page"] in site.pages:
        pages.append("Currently selected page: " + site.label(chat["current_page"]) + " " + chat["current_page"])
    numbered = "\n\n".join(f"[{n}] {p['title']}\n{p['text']}" for n, p in enumerate(passages, 1))
    parts = ["\n".join(pages),
             "Conversation:\n" + "\n".join(f"{who}: {text}" for who, text in turns),
             "Passages:\n" + (numbered or "(none found)")]
    if graph:
        parts.append("Knowledge graph for these passages:\n" + graph)
    return "\n\n".join(parts), passages


def respond(site, chat, events, complete=models.complete):
    message, passages = prepare(site, chat, events)
    meta = {"retrieved": [p["link"] for p in passages], "calls": []}
    # At most one extra call for unreadable output or an interrupted local request.
    # A readable draft is delivered immediately, even when its reasoning is wrong.
    for attempt in range(2):
        try:
            raw, usage = complete(SETTINGS["concierge_model"], INSTRUCTION, message, REPLY_FORMAT)
        except (OSError, ValueError, RuntimeError, KeyError, TypeError, http.client.HTTPException) as exc:
            meta["calls"].append({"error": type(exc).__name__})
            continue
        reply = read_reply(raw, len(passages)) if isinstance(raw, str) else None
        meta["calls"].append(dict(usage, readable=bool(reply)))
        if reply:
            meta["understanding"] = reply["understanding"]
            meta["sources"] = [(n, passages[n-1]) for n in reply["passages"]]
            return "reply", reply["reply"], meta
        message += "\n\nYour last output couldn't be read. Return only the JSON object your instructions describe."
    return "unavailable", "I couldn't generate a reply. Your message is saved. Please try again.", meta
