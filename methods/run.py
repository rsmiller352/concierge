"""One autonomous visitor. Run the model's own calls in order and send it what the browser read."""
from pathlib import Path as P
import sys,os,subprocess,secrets,hashlib,time,contextlib,json,re,http.client
from urllib.parse import quote,urlencode
from transport import Session,process,now,line,sha,save,normalize,unpack
HOME=P(__file__).resolve().parent
IN=HOME/'independent'
E=HOME/'record'
R=json.loads((IN/'input.json').read_bytes())
base=R['origin']
assert base=='http://127.0.0.1:8000' and R['budget']==4 and R['model']=='gpt-oss:20b'
def path_for(op,value):
    if not isinstance(value,str) or not value.strip() or len(value)>1600 or re.search(r'[\x00-\x1f\x7f]',value):
        return ''
    if op=='search_site':return '/search?'+urlencode(dict(q=value))
    if op!='open_page':return ''
    address=value.strip()
    if address.startswith(base+'/'):address=address[len(base):]
    if not address.startswith('/') or address.startswith('//') or '\\' in address:return ''
    # Support the same plain-language query input as before, preserving any existing URL encoding.
    match=re.fullmatch(r'(/(?:concierge|search)\?(?:c=[\w-]+&)?(?:ask|q)=)(.*)',address)
    if match:return match[1]+quote(match[2],safe='%+')
    return quote(address,safe='/?=%+&')

@contextlib.contextmanager
def browser():
    proc=subprocess.Popen(['node',str(IN/'browser.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                         text=True,bufsize=1)
    try:
        def read():
            v=proc.stdout.readline()
            if not v:raise RuntimeError('Browser unavailable')
            return json.loads(v)
        status=read()
        assert status.get('ready') and not status['initialCookies']
        def open_path(path):
            proc.stdin.write(json.dumps(dict(path=path))+'\n')
            proc.stdin.flush()
            return read()
        yield status,open_path
    finally:
        proc.stdin.close()
        proc.wait(15)
        proc.stdout.close()

def visit(port,open_path):
    model=R['model']
    reader=Session(port,E/'visitor-calls.jsonl',model)
    messages=R['messages'].copy()
    used=0
    start=time.monotonic()
    answer=''
    stop='budget'
    for turn in range(1,R['budget']+2):
        msg,u=reader.call('reader',messages,tools=R['tools'] if used<R['budget'] else None)
        calls,native=unpack(msg)
        if not calls:
            answer=msg.get('content','')
            stop=u['done_reason']
            break
        if used>=R['budget']:break
        messages.append(msg)
        for call in calls:
            if used>=R['budget']:break
            used+=1
            fn=call.get('function',{})
            op,value=normalize(fn)
            path=path_for(op,value)
            print('Visitor selected',used,op, path.split('?')[0].split('/')[1:2],flush=True)
            line(E/'choices.jsonl',dict(at=now(),turn=turn,number=used,call=call,operation=op,written=value,path=path))
            before=time.monotonic()
            if path:
                observed=open_path(path)
                view=observed.get('text','Page unavailable.')
            else:
                observed={}
                view='Address unavailable in this local collection.'
            line(E/'responses.jsonl',dict(at=now(),number=used,result=observed,view=view,seconds=time.monotonic()-before))
            print('Browser result',used,observed.get('status'),len(view),'characters',flush=True)
            feedback=dict(role='tool',tool_name=fn.get('name',''),content=view)
            if call.get('id'):feedback['tool_call_id']=call['id']
            if not native:feedback=dict(role='user',content='Browser result\n'+view)
            messages.append(feedback)
        if used==R['budget']:messages.append(dict(role='user',content=R['last']))
    save(E/'visitor-final.json',dict(model=model,answer=answer,ended=now(),stop=stop,used=used,elapsed=time.monotonic()-start))
    print('Visitor ended',used,'actions',stop,flush=True)

def main():
    assert sys.dont_write_bytecode and __debug__
    assert not (E/'started.json').exists() and not (E/'visitor-calls.jsonl').exists()
    assert path_for('open_page',base+'/a')=='/a' and not path_for('open_page','http://127.0.0.1:8001/')
    assert path_for('open_page','/concierge?c=aB12-x_z&ask=what [day]?')=='/concierge?c=aB12-x_z&ask=what%20%5Bday%5D%3F'
    connection=http.client.HTTPConnection('127.0.0.1',int(os.environ['WALKS_PORT']),timeout=5)
    try:
        connection.request('GET','/favicon.ico',headers={'Host':'127.0.0.1:8000'})
        response=connection.getresponse()
        assert response.status==204 and response.read()==b'' and response.getheader('Cache-Control')=='no-store, private'
    finally:connection.close()
    paths=[P('run.py'),P('transport.py'),P('reference/runtime.json'),P('protocol/local-models.json'),P('independent/input.json'),P('independent/browser.cjs')]
    frozen={str(p):sha(p) for p in paths}
    with process(HOME/'runtime/visitor') as (port,meta), browser() as (engine,open_path):
        print('Ready:',meta['models'],engine,flush=True)
        save(E/'started.json',dict(at=now(),visitor=meta,browser=engine,inputs=frozen))
        visit(port,open_path)
    assert all(sha(P(k))==digest for k,digest in frozen.items())
    save(E/'finished.json',dict(at=now(),files={p.name:sha(p) for p in E.iterdir() if p.is_file()}))
if __name__=='__main__':main()
