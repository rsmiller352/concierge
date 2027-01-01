"""Serve the real three human pages. No case knowledge, graph, chat store, grader or model."""
from pathlib import Path as P
from html import escape
import json,re,posixpath
from urllib.parse import urljoin,unquote,urlsplit,parse_qs
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from contextlib import contextmanager
import sqlite3,threading
WEB=P(__file__).resolve().parent/'frozen'/'Ternwick Field Station'
DATA=json.loads((WEB.parent/'human-only.json').read_text())
PAGES={'/'+p.name:p for p in WEB.glob('*.html')}
ASSETS={'/assets/'+p.name:p for p in (WEB/'assets').iterdir() if p.is_file()}
MIMES={'.css':'text/css; charset=utf-8','.webp':'image/webp','.svg':'image/svg+xml'}
REFS={**DATA['aliases'],'/':'/index.html','/walks/faq':'/index.html'}
def mounted(path):
    """Mount a disk page at a site root. The unchanged visitor requires paths starting with /."""
    source=PAGES[path].read_text()
    def abs_link(m):
        uri=urljoin(path,m[2])
        assert uri.startswith('/') and not uri.startswith('//')
        return m[1]+uri+'"'
    return re.sub(r'((?:href|src)=")([^"]+)"',abs_link,source)
def file_for(path):
    url=unquote(path).split('#',1)[0]
    if url.endswith('/index.html') and url[:-11] in DATA['aliases']:url=url[:-11]
    if url!='/' and url.endswith('/') and url[:-1] in DATA['aliases']:url=url[:-1]
    return REFS.get(url,url).split('#',1)[0]
class Search:
    """Mirror the original full-text ranker, indexing solely the five visible website sections."""
    def __init__(self):
        self.docs=DATA['documents']
        self.db=sqlite3.connect(':memory:',check_same_thread=False)
        self.db.execute("CREATE VIRTUAL TABLE passages USING fts5(title, text, tokenize='porter unicode61')")
        self.db.executemany("INSERT INTO passages(rowid,title,text) VALUES (?,?,?)",
            [(n,d["title"],'\n'.join(" ".join(p.split()) for p in re.split(r'\n\s*\n',d['text']))) for n,d in enumerate(self.docs,1)])
        self.lock=threading.Lock()
    def close(self):self.db.close()
    def search(self,words):
        terms=list(dict.fromkeys(re.findall(r"\w+",words.lower())))[:400]
        if not terms:return []
        query=" OR ".join('"'+word+'"' for word in terms)
        with self.lock:
            rank=self.db.execute("SELECT rowid FROM passages WHERE passages MATCH ? ORDER BY bm25(passages), rowid LIMIT ?",(query,6)).fetchall()
        return [self.docs[i-1] for i, in rank]
    def results(self,q):
        items=''.join('<li><a href="'+escape(x['link'],True)+'">'+escape(x['title'])+'</a></li>' for x in self.search(q))
        info='<ul>'+items+'</ul>' if items else '<p>No matching pages.</p>'
        return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Search results</title></head><body>'
                '<header>Ternwick Field Station</header><main><h1>Search results</h1>'+info+'</main><footer><a href="/">Walks &amp; hours</a></footer></body></html>')
class Local(ThreadingHTTPServer):
    daemon_threads=False
    block_on_close=True
    request_queue_size=20
def serve(search):
    class Ordinary(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,status,body=b'',mime="text/html; charset=utf-8"):
            encoded=body.encode('utf8') if isinstance(body,str) else body
            self.send_response(status)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(encoded)))
            self.send_header("Cache-Control","no-store, private")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'none'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(encoded)
        def do_GET(self):
            if self.headers.get('Host')!='127.0.0.1:8000':return self.send(403)
            u=urlsplit(self.path)
            if u.scheme or u.netloc:return self.send(400)
            if u.path=='/favicon.ico':return self.send(204)
            if u.path=='/search':return self.send(200,search.results(parse_qs(u.query).get('q',[''])[0]))
            if u.path in ASSETS:return self.send(200,ASSETS[u.path].read_bytes(),MIMES[ASSETS[u.path].suffix])
            path=file_for(u.path)
            if path in PAGES:return self.send(200,mounted(path))
            return self.send(404,'<!doctype html><html lang="en"><title>Page not found</title><body>Page not found. <a href="/">Walks &amp; hours</a></body></html>')
    return Local(('127.0.0.1',0),Ordinary)
