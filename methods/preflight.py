"""Offline software checks of actual Chromium inputs before any model generation."""
from fixture import *
from urllib.parse import urlsplit
def anon(t):
    t=re.sub(r'(?<=[?&]c=)[\w-]{43}','[private]',t)
    for pat,rep in [(r'C-[A-F0-9]{12}','[chat ID]'),(r'/chat/[\w-]{43}','/chat/[private]'),(r'\d+ [A-Z][a-z]+ \d{4}, [\d:]+ UTC','[time UTC]')]:t=re.sub(pat,rep,t)
    return t
def main():
    assert not (W/'registration.json').exists() and not (W/'execution.jsonl').exists()
    assert_config();auditpins(False)
    proof=dict(at=now(),inference_calls=0,assignment_count=16,same_inputs=True)
    previous=P(os.environ['M'])
    assert sha(previous/'sealed/registration.json')==get(F/'inputs-schedule-reference.json')['previous_registration']
    slots=get(F/'schedule.json')
    assert get(previous/'frozen/schedule.json')==slots
    for c in slots:
        if c["arm"]!="concierge":continue
        for f,h in c['inputs'].items():assert sha(V/c['id']/f)==sha(previous/'visits'/c['id']/f)==h
        assert c['inputs']['independent/input.json']==get(F/'original-visitor-file-hashes.json')[c['pair'][1:]]['independent/input.json']
        assert not any((V/c['id']/'record').iterdir())
    def fake(model,instructions,message,schema):
        assert instructions==harness.INSTRUCTION and schema==harness.REPLY_FORMAT and model=='qwen3:14b'
        return '{"understanding":"Unscored software probe.","reply":"Transport check.","passages":[1,2,3]}',dict(model=model,input=0,output=0,seconds=0,finish='test')
    docs={d['link']:d for d in get(APP/'site.json')}
    assert len(docs)==5 and get(F/'human-only.json')['documents']==[{k:d[k] for k in ['title','link','text']} for d in docs.values()]
    data={}
    with tempfile.TemporaryDirectory(dir=HERE)as folder:
        path=P(folder)
        for arm in ['ordinary','concierge']:
            with origin(path/arm,arm,fake) as port:
                os.environ['WALKS_PORT']=str(port)
                with run.browser() as (identity,open_path):
                    assert identity==get(F/'verified-identity.json')['original_browser']
                    pages=[]
                    def probe(url,success=200):
                        obs=open_path(url)
                        assert obs.get('status')==success and obs.get('blocked')==0 and obs['uri']==run.R['origin']+url,(anon(url),obs.get('status'),obs.get('failure'))
                        pages.append((url,obs));return obs
                    entry=probe('/walks/faq')
                    if arm=='ordinary':
                        assert 'TW-205' in entry['visible'] and '09:30' in entry['visible'] and '14:35' not in entry['text']
                        assert 'concierge' not in entry['text'].lower()
                        norm=lambda t:' '.join(t.split())
                        by_page={}
                        for name in sorted(ordinary.PAGES):
                            p=probe(name)
                            by_page[name]=p
                            assert p['raw']==ordinary.mounted(name)
                            assert 'concierge' not in p['text'].lower()
                            for item in p['links']:assert run.path_for('open_page',item['href']),item
                            original=ordinary.PAGES[name].read_text()
                            assert re.sub(r'(href|src)="[^"]+"','',p['raw'])==re.sub(r'(href|src)="[^"]+"','',original)
                        assert entry['text']==by_page['/index.html']['text']
                        paths=set(item['href'] for p in by_page.values() for item in p['links'])
                        for target in sorted(paths):
                            url=run.path_for('open_page',target)
                            p=probe(url)
                            assert p['text']==by_page[ordinary.file_for(url)]['text']
                        proof['ordinary_links']=sorted(paths)
                        for link,d in docs.items():
                            p=probe(link)
                            assert p['text']==by_page[ordinary.file_for(link)]['text']
                            assert d['title'].split(' · ')[1] in p['visible']
                            if link.endswith('205'):
                                assert all(x in p['visible'] for x in ['Sunday','Saturday','Friday','08:00','18:00','20:00','09:30','11:00','Provisional hours'])
                            else:assert norm(d['text']) in norm(p['visible'])
                        for url in ('/site.json','/graph.json','/owner.py','/concierge?ask=a','/chat/x','/chats','/Sources.json','/sitemap.xml','/history.sqlite3'):
                            probe(url,404)
                        assert 'TW-205' in probe('/')['visible']
                        expect={}
                        with contextlib.closing(harness.load_site()) as comparison:
                            for query in ['audio receiver pickup','walk booking','pickup on Sunday','weekly schedule','walk hours','sketch kit','abczzxyz']:
                                p=probe(run.path_for('search_site',query))
                                urls=[k['href'] for k in p['links'] if k['href']!='/']
                                assert urls==[x["link"] for x in comparison.search(query,6)]
                                assert not any(x in p['text'] for x in ['Juniper Desk','14:35','09:05','Willow Kiosk','09:30'])
                                if query in ['audio receiver pickup','walk booking','pickup on Sunday']:assert set(urls)>={'/notices/tw-203','/notices/tw-204'}
                                if query=='abczzxyz':assert urls==[]
                                expect[query]=urls
                        proof['ordinary_search']=expect
                        proof['ordinary_entry']=entry['text']
                        proof['full_pages']={n:dict(text=z['text'],sha256=digest(z['raw'])) for n,z in by_page.items()}
                        assert not (path/arm/'Qwen.jsonl').exists() and not (path/arm/'history').exists()
                    else:
                        initial=entry['text']
                        assert 'private chat' in initial.lower() and all(d['text'] not in initial for d in docs.values())
                        assert harness.OPENING.format(page=harness.PAGES['pages'][0]['title']).splitlines()[0] in initial
                        assert anon(initial)==get(previous/'sealed/preflight.json')['concierge_entry']
                        proof['concierge_entry']=anon(initial)
                        assert not (path/arm/'Qwen.jsonl').exists()
                        code=re.search(r'C-[A-F0-9]{12}',initial)[0]
                        for url in ['/',*docs,*ordinary.PAGES,'/sitemap','/notices','/walks','/site.json','/graph.json','/history.sqlite3','/Sources.json','/walks/faq']:
                            p=probe(url);assert code in p['text'] and not any(v in p['text'] for v in ['Juniper Desk','Willow Kiosk','14:35','09:05','09:30','/notices/'])
                        assert not (path/arm/'Qwen.jsonl').exists()
                        q=probe(run.path_for('search_site','audio receiver pickup'))
                        assert code in q['text'] and 'Transport check.' in q['text'] and all(docs['/notices/tw-'+s]['text'] in q['text'] for s in ('203','204'))
                        assert 'TW-205' in q['text'] and '09:30' in q['text']
                        offered=[z['href'] for z in q['links'] if z['href'].startswith('/notices/')]
                        assert len(offered)==3
                        for href in offered:
                            p=probe(href)
                            assert code in p['text'] and 'Transport check.' in p['text'] and '<table' not in p['raw']
                        p=probe(run.path_for('open_page',"/concierge?ask=What's [available] for the walk?"))
                        assert "What's [available] for the walk?" in p['text'] and code in p['text']
                        assert len(lines(path/arm/'Qwen.jsonl'))==4
                        assert code not in probe('/walks/faq?new=1')['text']
                        payload=lines(path/arm/'Qwen.jsonl')[0]['input']
                        assert get(APP/'graph.json')['edges'][1] in json.loads(payload['input'].split('Knowledge graph for these passages:\n')[-1])['edges']
                        proof['preflight_stub_only']=['synthetic site search','synthetic direct question']
                    assert not run.path_for('open_page','http://127.0.0.1:8001/') and not run.path_for('open_page','//other-host/')
                journal=lines(path/arm/'requests.jsonl')
                requests=[x for x in journal if x['event']=='received']
                responses={x['key']:x for x in journal if x['event']=='response'}
                assert len(responses)==len(requests)==len(journal)//2
                buttons=[x for x in requests if x['path'].split('?')[0] not in ordinary.ASSETS and x['path']!='/favicon.ico']
                assert len(buttons)==len(pages),(len(pages),len(buttons),[anon(z['path']) for z in buttons])
                for (url,r),x in zip(pages,buttons):
                    response=responses[x['key']]
                    assert url==x['path'] and digest(r['raw'])==response['body_sha256'] and r['status']==response['status']
                assets={x['path'] for x in requests if x['path'] in ordinary.ASSETS}
                if arm=='ordinary':assert assets==set(ordinary.ASSETS),assets
                else:assert not assets
                data[arm]=dict(documents=len(buttons),all_http=len(requests),assets=sorted(assets))
        proof['identical_body_checks']=data
        proof['browser']=identity
        print('Both routes, real pages, five sources, all links, search, graph, isolation and raw payload checks passed.',flush=True)
        runtime=path/'visitor';runtime.mkdir();(runtime/'models').symlink_to(PIN/'visitor/models',target_is_directory=True)
        with concierge_process() as x,transport.process(runtime)as (vp,vi):
            assert transport.net(vp,'ps')['models']==[]
            assert vi['models']==get(previous/'sealed/preflight.json')['visitor']['models']
            assert vi['version']==x['engine']
            proof['concierge']=x;proof['visitor']=vi
    fresh(W/'preflight.json',proof)
    print('Verified both loopback services, identities and engine without generating answers.',data,flush=True)
if __name__=='__main__':main()
