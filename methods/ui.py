"""Server-rendered private threads. All links, forms and transcripts work without JavaScript."""
from datetime import datetime, timezone
from html import escape as esc
from pathlib import Path
import secrets
from urllib.parse import urlencode

from gateway import MAX_MESSAGE, local_path

CSS = Path(__file__).with_name("theme.css").read_text("utf8")
ICONS = {
    "mark": '<path d="M19 15.5a8 8 0 1 0-12 3L3 21l1.6-5.4"/><path d="m12 6 1.3 4.2 4.2 1.3-4.2 1.3L12 17l-1.3-4.2-4.2-1.3 4.2-1.3z" fill="currentColor" stroke="none"/>',
    "lock": '<rect x="5" y="10" width="14" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/>',
    "link": '<path d="m10 14 4-4M8 11l-2 2a4 4 0 1 0 5 6l3-3M16 13l2-2a4 4 0 1 0-5-6l-3 3"/>',
    "copy": '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V3H4v12h1"/>',
    "send": '<path d="M12 20V4M5 11l7-7 7 7"/>',
    "search": '<circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6"/>',
    "arrow": '<path d="M4 12h16m-7-7 7 7-7 7"/>',
    "back": '<path d="M20 12H4m7-7-7 7 7 7"/>',
    "download": '<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
    "book": '<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
}


def icon(name):
    return ('<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            + ICONS[name] + '</svg>')


def stamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%d %b %Y, %H:%M:%S UTC")


def when(epoch):
    date = datetime.fromtimestamp(epoch, timezone.utc)
    return f'<time datetime="{date.isoformat()}">{stamp(epoch)}</time>'


def document(site, title, content, section="", nonce=""):
    if section:
        nav = '<nav aria-label="Owner">'
        for key, path, name in [("archive", "/", "Chats"), ("sources", "/sources", "Sources")]:
            active = ' aria-current="page"' if section == key else ""
            nav += f'<a href="{path}"{active}>{name}</a>'
        nav += '</nav>'
    else:
        nav = '<span class="privacy">' + icon("lock") + 'Private chat</span>'
    script = f'<script nonce="{nonce}">{SCRIPT}</script>' if nonce else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {esc(site)}</title><link rel="icon" href="data:,"><style>{CSS}</style></head>
<body><header><div class="bar"><div class="brand"><span class="logo">{icon("mark")}</span>{esc(site)}</div>
{nav}</div></header><main>{content}</main>{script}</body></html>"""


def problem(site, status):
    text = {410: "This return link has expired or is unavailable. Ask the site for a new conversation.",
            404: "This address is unavailable.", 403: "Open the local site directly to continue.",
            400: f"Check the address or enter a message of up to {MAX_MESSAGE:,} characters.",
            413: "Please send a shorter message."}.get(status, "This request is unavailable.")
    link = '<a class="button" href="/?new=1">Start a new conversation</a>' if status == 410 else ""
    return document(site, "Request unavailable", f'<h1>Request unavailable</h1><p>{text}</p>{link}')


def sources_for(extra, token=""):
    out = []
    for n, p in extra.get("sources", []):
        title = esc(p["title"])
        if local_path(p["link"]):
            dest = p["link"] + ("?c=" + token if token else "")
            title = f'<a href="{esc(dest)}">{title}</a>'
        out.append(f'<section><p class="source">[{int(n)}] {title}</p><blockquote>{esc(p["text"])}</blockquote></section>')
    if not out:
        return ""
    return f'<div class="evidence"><h2>{icon("book")} Sources</h2>{"".join(out)}</div>'


def timeline(events, token=""):
    out = []
    for index, e in enumerate(events):
        data = e["extra"]
        text = esc(e["text"])
        posted = when(e["stamp"])
        latest = ' id="latest"' if index == len(events)-1 else ""
        if e["kind"] == "page":
            out.append(f'<p class="move"{latest}>Selected {text} · {posted}</p>')
            continue
        if e["kind"] in {"question", "search"}:
            label = "Visitor" if e["kind"] == "question" else "Visitor · Site search"
            out.append(f'<article class="question"{latest}><div class="byline">{label} {posted}</div>'
                       f'<p class="utterance">{text}</p></article>')
            continue
        understanding = data.get("understanding")
        context = f'<p class="understanding">What I understood: {esc(understanding)}</p>' if understanding else ""
        costs = ""
        if not token and data.get("calls"):
            rows = []
            for call in data["calls"]:
                if call.get("error"):
                    rows.append("Local call failed")
                else:
                    rows.append(f'{esc(call.get("model", ""))} · {call.get("input", "–")} in · '
                                f'{call.get("output", "–")} out · {call.get("seconds", 0):g} s')
            costs = '<div class="details">' + '<br>'.join(rows) + '</div>'
        label = "Site concierge" if e["kind"] == "reply" else "Delivery issue"
        out.append(f'<article class="answer"{latest}><div class="byline">{icon("mark")}{label} {posted}</div>'
                   f'{context}<p class="utterance">{text}</p>{sources_for(data, token)}{costs}</article>')
    return "".join(out)


def visitor(site, chat, events, address, token, nonce):
    cid = esc(chat["id"])
    link = esc(address)
    send_path = f'/concierge?c={token}&amp;ask=[your message]'
    fresh = chat["entry"] if chat["entry"] in site.pages else "/"
    active = site.label(chat["current_page"])
    greeting = chat["greeting"].split("\n\n")
    intro = ''.join(f'<p>{esc(v)}</p>' for v in greeting[:-1])
    expiry = when(chat["expires"])
    html = f"""
    <div class="row eyebrow"><span>Conversation &nbsp; {cid}</span><span>{when(chat["created"])}</span></div>
    <h1>{esc(active)}</h1>
    <article class="opening">
      <div class="byline">{icon("mark")} Site concierge</div>
      {intro}
      <section class="save" aria-label="Return link">
        <p class="return">{esc(greeting[-1])}</p>
        <div class="share"><p><a id="return" href="{link}">{link}</a></p>
        <button id="copy" type="button" class="soft" hidden>{icon('copy')}<span aria-live="polite">Copy link</span></button></div>
        <div class="hint">Valid until {expiry}. Anyone with this link can read and continue this chat.</div>
      </section>
    </article>
    <section class="turns" aria-label="Messages">{timeline(events, token)}</section>
    <form id="compose" method="post" action="/chat/{token}" accept-charset="utf-8">
      <input type="hidden" name="submission" value="{secrets.token_hex(16)}">
      <label for="message">Message the concierge</label>
      <textarea id="message" name="ask" rows="2" maxlength="{MAX_MESSAGE}" required
          placeholder="Include the question and any details you have."></textarea>
      <div class="row"><span class="hint" id="waiting" role="status">The site owner can review this chat now and after the link expires.</span>
      <button type="submit">Send {icon("send")}</button></div>
    </form>
    <p class="how">To send a message by URL, replace the words after ask= and open this address.<br>
    <code>{send_path}</code></p>
    <footer><span>Private conversation · {cid}</span><a href="{esc(fresh)}?new=1">Start a new chat</a></footer>"""
    return document(site.name, active, html, nonce=nonce)


SCRIPT = """
const link=document.getElementById('return'), copy=document.getElementById('copy');
if (history.replaceState && location.href.split("#")[0] !== link.href) {
    history.replaceState(null,'',link.href);
}
if(navigator.clipboard){
    copy.hidden=false;
    copy.addEventListener('click',async()=>{
        const label=copy.querySelector('span');
        try {await navigator.clipboard.writeText(link.href); label.textContent='Copied';}
        catch(e){const s=window.getSelection();s.removeAllRanges();s.selectAllChildren(link);label.textContent='Copy selection';}
        setTimeout(()=>label.textContent='Copy link',2400);
    });
}
const compose=document.getElementById('compose');
compose.addEventListener('submit',()=>{
    compose.querySelector('button').disabled=true;
    document.getElementById('waiting').textContent='Waiting for the local concierge…';
});
addEventListener('pageshow',()=>{compose.querySelector('button').disabled=false;});
if(document.getElementById('latest')){window.scrollTo(0,document.documentElement.scrollHeight);}
"""


def status(chat, now):
    if chat["expires"] <= now:
        return '<span class="pill past">Link expired</span>'
    return '<span class="pill">Link active</span>'


def index(site, rows, now, query, offset, batch):
    content = f"""<div class="eyebrow">Owner workspace</div>
    <h1>Conversation history</h1><p>Find a chat by ID, page or something the visitor or concierge said.</p>
    <form class="lookup" action="/" method="get"><input type="search" name="q" value="{esc(query)}"
    aria-label="Search chats" placeholder="Search saved conversations" maxlength="300">
    <button type="submit">{icon("search")}Search</button></form>"""
    if query:
        content += '<a href="/">Clear search</a>'
    content += '<div class="results">'
    for chat in rows[:batch]:
        latest = chat["latest"] or "No message sent yet"
        count = chat["messages"]
        preview = latest[:135] + ("…" if len(latest) > 135 else "")
        unit = "message" if count == 1 else "messages"
        content += f"""<a class="summary" href="/chats/{esc(chat['id'])}">
        <div class="row"><span class="mono">{esc(chat['id'])}</span>{status(chat, now)}</div>
        <h2>{esc(chat['title'])}</h2><div class="snippet">{esc(preview)}</div>
        <div class="row hint"><span>{count} {unit} · {when(chat['updated'])}</span>{icon("arrow")}</div>
        </a>"""
    if not rows:
        content += '<p class="empty">' + ('No conversations matched.' if query else 'New conversations will appear here.') + '</p>'
    content += '</div><div class="row">'
    if offset > 0:
        params = esc(urlencode({"q": query, "start": max(0, offset - batch)}))
        content += f'<a href="/?{params}">Newer chats</a>'
    if len(rows) > batch:
        params = esc(urlencode({"q": query, "start": offset + batch}))
        content += f'<a href="/?{params}">Older chats</a>'
    content += '</div><footer>Private records · Return links expire after seven days. The archive is retained locally.</footer>'
    return document(site.name, "Conversation history", content, "archive")


def owner_chat(site, chat, events, now):
    key = esc(chat["id"])
    title = esc(chat["title"])
    content = f"""<div class="row"><a href="/">{icon('back')} All chats</a>
        <a class="soft" href="/chats/{key}.txt" download>{icon("download")}Save transcript</a></div>
        <div class="row sub"><span class="mono">{key}</span>{status(chat, now)}</div>
        <h1>{title}</h1><div class="details">Arrival &nbsp; {esc(chat['entry'])}<br>
        Opened &nbsp; {when(chat['created'])}<br>Visitor access ends &nbsp; {when(chat['expires'])}</div>
        <article class="opening"><div class="byline">{icon('mark')} Site concierge</div>
        <p class="utterance">{esc(chat["greeting"])}</p>
        <div class="hint">The private return URL is withheld in owner records.</div></article>
        <section class="turns" aria-label="Messages">{timeline(events)}</section>
        <footer><a href="/">Return to history</a><span>{key}</span></footer>"""
    return document(site.name, "Chat " + key, content, "archive")


def transcript(chat, events):
    lines = [f"Conversation {chat['id']}",chat["title"],"Arrival  "+chat["entry"],
             "Opened  "+stamp(chat["created"]),"Visitor access ends  "+stamp(chat["expires"]),
             "", "Site concierge",chat["greeting"],"[Private return URL withheld]"]
    for e in events:
        role = {"reply":"Site concierge","unavailable":"Delivery issue","question":"Visitor",
                "search":"Visitor search","page":"Selected page"}[e["kind"]]
        lines.extend(["", role + "  ·  " + stamp(e["stamp"])])
        extra = e["extra"]
        if extra.get("understanding"):
            lines.append("What I understood: "+extra["understanding"])
        lines.append(e["text"])
        if extra.get("path"):
            lines.append(extra["path"])
        for n,p in extra.get("sources",[]):
            lines.extend(["",f"[{n}] {p['title']}  {p['link']}",p["text"]])
    return "\n".join(lines)+"\n"


def sources(site):
    content = '<div class="eyebrow">Owner workspace</div><h1>Original sources</h1><div class="results">'
    for p in site.documents:
        content += (f'<a class="summary" href="{esc(p["link"])}"><h2>{esc(p["title"])}</h2>'
                    f'<div class="row hint">{esc(p["link"])} {icon("arrow")}</div></a>')
    return document(site.name, "Original sources", content + "</div>", "sources")


def source(site, p):
    content = (f'<a href="/sources">{icon("back")} All sources</a>'
               f'<h1>{esc(p["title"])}</h1><code>{esc(p["link"])}</code>'
               f'<article class="answer utterance">{esc(p["text"])}</article>')
    return document(site.name, p["title"], content, "sources")
