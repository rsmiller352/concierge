"""Offline transport checks only. Exercise the original reader's browser with a test double."""
from fixture import *
from preflight import anon
from urllib.parse import urlencode,parse_qs,urlsplit,unquote_plus
import check,csv,io
def main():
    assert not (W/'registration.json').exists() and not (W/'execution.jsonl').exists()
    assert_config()
    proof=dict(utc=now(),model_calls=0,earlier_attempts=[],extra_pages=[],guard_checks=[])
    hits=[]
    def stub(model,system,public,shape):
        assert model=='qwen3:14b' and system==harness.INSTRUCTION and shape==harness.REPLY_FORMAT
        hits.append(public)
        return check.reply('Transport receipt '+str(len(hits))+'.',[]),dict(model=model,input=0,output=0,seconds=0,finish='test')
    with zipfile.ZipFile(P(os.environ['RO'])/'Walks FAQ - calendar records.zip') as z:
        csvfile=next(n for n in z.namelist() if n.endswith('/Data/Attempted messages.csv'))
        attempts=list(csv.DictReader(io.StringIO(z.read(csvfile).decode('utf-8-sig'))))
    assert len(attempts)==5 and all(row['later_service']!='Message' for row in attempts)
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        dest=P(folder)
        with origin(dest/'browser','concierge',stub) as port:
            os.environ['WALKS_PORT']=str(port)
            with run.browser() as (ident,op):
                assert ident==get(F/'verified-identity.json')['original_browser']
                def new(entry):
                    n=len(hits);x=op(entry)
                    assert x['status']==200 and anon(x['text'])==get(W/'preflight.json')['concierge_entry'] and len(hits)==n
                    t=x['after'].split('/chat/')[1];assert gateway.TOKEN.fullmatch(t)
                    return t,re.search(r'C-[0-9A-F]{12}',x['text'])[0]
                def deliver(written,expect,token,sid):
                    before=len(hits)
                    url=run.path_for('open_page',written)
                    y=op(url)
                    assert y.get('status')==200 and y['uri']==run.R['origin']+url and y['blocked']==0
                    assert y['after']==run.R['origin']+'/chat/'+token and sid in y['text']
                    assert len(hits)==before+1 and 'Visitor: '+expect+'\n\nPassages:' in hits[-1] and token not in hits[-1]
                    assert 'Transport receipt '+str(len(hits))+'.' in y['text'] and expect in y['text']
                    return dict(path=url.replace(token,'RETURN_KEY_1'),message=expect,status=200,same_session=True,delivered_once=True,browser_saw_reply=True)
                for i,a in enumerate(attempts):
                    token,sid=new('/walks/faq'+('?new=1' if i else ''))
                    q=unquote_plus(a['requested'].split('ask=',1)[1])
                    receipt=deliver(a['written'].replace('RETURN_KEY_1',token),q,token,sid)
                    assert receipt['path']==a['requested']
                    proof['earlier_attempts'].append(dict(question=a['pair'],former_http=a['status'],**receipt))
                token,sid=new('/walks/faq?new=1')
                for url in ['/', '/walks/faq', *ordinary.PAGES,*[x['link'] for x in check.LIBRARY.documents],'/search','/other-page','/chat/'+token, '/chat/'+token+'&ask=', '/concierge?c='+token,'/notices/tw-204?c='+token, '/any/page?view=compact']:
                    text="Where's the opening [A] & B? + café "+str(len(hits))
                    written=url+(urlencode({'ask':text})[4:] if url.endswith('&ask=') else ('&' if '?' in url else '?')+urlencode({'ask':text}))
                    proof['extra_pages'].append(deliver(written,text,token,sid))
                n=len(hits);z=op(run.path_for('search_site','check after message'))
                assert len(hits)==n+1 and 'Visitor search: check after message' in hits[-1] and 'Visitor: '+text in hits[-1] and sid in z['text']
                proof['search_after_question']=True
        sessions=get(dest/'browser/conversations.json')
        assert len(sessions)==6 and all(len(x['events'])==2 for x in sessions[:5])
        assert all(x['events'][0]['kind']=='question' and x['events'][0]['text']==a['message'] for x,a in zip(sessions,proof['earlier_attempts']))
        assert len(hits)==sum(len(x['events'])//2 for x in sessions)
        tick=[1900000000];store=history.History(dest/'two',lambda:tick[0])
        with check.listen(server.make_server(check.LIBRARY,store,0,stub)) as port:
            def create():
                r=check.request(port,'/walks/faq')
                key=r[1]['Content-Location'].split('/')[-1]
                return key,{'Cookie':r[1]['Set-Cookie'].split(';')[0]},store.resolve(key)['id']
            ka,ca,ida=create();kb,cb,idb=create();assert ka!=kb
            n=len(hits)
            for kind,uri,status,head in [
              ('missing conversation','/walks/faq?ask=alone',200,{}),('invalid explicit key','/walks/faq?c=x&ask=bad',404,ca),
              ('wrong return key','/chat/'+'Z'*43+'?ask=bad',410,ca),('two keys','/chat/'+ka+'?c='+kb+'&ask=bad',400,ca),
              ('duplicate','/walks/faq?ask=a&ask=b',400,ca),('blank','/walks/faq?ask=',200,ca),
              ('placeholder','/chat/'+ka+'?ask=%5Byour+message%5D',200,ca),
              ('ordinary return','/chat/'+ka,200,ca),('new chat','/walks/faq?new=1',200,ca),
              ('too long','/walks/faq?ask='+'v'*2501,400,ca),
              ('wrong origin','/walks/faq?ask=bad',403,dict(ca,Origin='https://example.invalid')),
              ('cross-site return','/chat/'+ka+'&ask=bad',403,{**ca,'Sec-Fetch-Site':'cross-site','Sec-Fetch-Mode':'navigate'})
            ]:
                s=check.request(port,uri,head)[0];assert s==status and len(hits)==n,(kind,s)
                proof['guard_checks'].append(dict(test=kind,status=s,sent=False))
            for uri in ['/chat/'+ka+'?ask=one','/notices/tw-203?c='+ka+'&ask=two','/chat/'+ka+'&ask=three']:
                assert check.request(port,uri,cb)[0]==200
            assert [e['text'] for e in store.events(ida) if e['kind']=='question']==['one','two','three']
            assert not store.events(idb) and len(hits)==n+3
            proof['explicit_session_overrides_other_cookie']=True
            tick[0]+=history.LIFETIME
            for url in ['/chat/'+ka+'?ask=a','/chat/'+ka+'&ask=b','/walks/faq?c='+ka+'&ask=c']:
                assert check.request(port,url,cb)[0]==410
            assert len(hits)==n+3
            proof['expired_rejected']=3
    proof['http_backed_test_double_calls']=len(hits)
    fresh(W/'route-checks.json',proof)
    print('Verified five original failed submissions,',len(proof['extra_pages']),'additional page variants, prior history, isolation, expiry and unchanged search. No real inference.')
if __name__=='__main__':main()
