"""Serve each version to an isolated Chromium visitor. No question or case arguments here."""
from basis import *
import contextlib,threading,time,tempfile,http.client
from html import escape as esc
sys.path[:0]=[str(APP),str(V/'V01')]
import gateway,harness,models,server,history,start,transport,run,ordinary
assert __debug__ and sys.dont_write_bytecode
def assert_config():
    spec=get(F/'BASELINE.json')
    assert tree(APP)==(get(F/'inputs-schedule-reference.json')['app'] | {'server.py':get(W/'baseline.json')['after']})
    assert tree(ordinary.WEB)==get(F/'inputs-schedule-reference.json')['website']
    assert harness.REPLY_FORMAT==spec['concierge']['format']
    assert models.OPTIONS==spec['concierge']['options'] and harness.SETTINGS['concierge_model']==spec['concierge']['model']
    assert transport.cfg['options']==spec['test_visitor']['options'] and transport.cfg['thinking']['gpt-oss:20b']=='low'
    assert run.R['model']=='gpt-oss:20b' and run.R['budget']==4
@contextlib.contextmanager
def origin(folder,arm,engine):
    # The journal records calls outside the site. It never submits an answer or changes an output.
    assert arm in ('ordinary','concierge')
    folder.mkdir(exist_ok=False)
    sink=folder/'Qwen.jsonl';index=0
    def measure(model,instructions,message,schema):
        nonlocal index
        index+=1
        log(sink,number=index,input=dict(model=model,system=instructions,input=message,format=schema,think=False,options=models.OPTIONS))
        try:
            text,use=engine(model,instructions,message,schema)
        except Exception as exc:
            log(sink,number=index,error=type(exc).__name__)
            raise
        log(sink,number=index,output=text,usage=use)
        return text,use
    with contextlib.closing(harness.load_site() if arm=='concierge' else ordinary.Search()) as site:
        store=history.History(folder/'history') if arm=='concierge' else None
        door=server.make_server(site,store,0,measure) if store else ordinary.serve(site)
        with door:
            host,port=door.server_address
            assert host=='127.0.0.1' and port not in (8000,8001,11434)
            # Keep links, cookies and the browser-facing host identical to the previous round.
            door.server_port=8000
            parent=door.RequestHandlerClass
            class Journal(parent):
                def do_GET(self):
                    self.began=time.monotonic()
                    self.req_key=os.urandom(8).hex()
                    log(folder/'requests.jsonl',event='received',method='GET',path=self.path,key=self.req_key,resource=self.headers.get('Sec-Fetch-Dest',''))
                    return super().do_GET()
                def send(self,status,body=b'',*args,**kw):
                    b=body.encode() if isinstance(body,str) else body
                    log(folder/'requests.jsonl',event='response',path=self.path,key=self.req_key,resource=self.headers.get('Sec-Fetch-Dest',''),status=status,length=len(b),body_sha256=digest(b),seconds_before_send=time.monotonic()-self.began)
                    return super().send(status,body,*args,**kw)
            door.RequestHandlerClass=Journal
            t=threading.Thread(target=door.serve_forever,args=(.04,),daemon=True);t.start()
            try:yield port
            finally:door.shutdown();t.join(10)
        if store:
            with store.db() as conn:
                sessions=[dict(row) for row in conn.execute('SELECT id,created,expires,entry,title,current_page,greeting FROM chats ORDER BY rowid')]
            for c in sessions:c['events']=store.events(c['id'])
            fresh(folder/'conversations.json',sessions)
        assert not (folder/'Qwen.jsonl').exists() or arm=='concierge'
@contextlib.contextmanager
def concierge_process():
    assert 'CONCIERGE_OLLAMA_PORT' not in os.environ
    with start.local_inference():
        port=int(os.environ['CONCIERGE_OLLAMA_PORT'])
        meta=transport.net(port,'version')
        tags={v['name']:v['digest'] for v in transport.net(port,'tags')['models']}
        assert meta==get(F/'BASELINE.json')['runtime'] and tags=={'qwen3:14b':get(F/'BASELINE.json')['concierge']['model_sha256']}
        yield dict(engine=meta,models=tags,loopback_only=True)
