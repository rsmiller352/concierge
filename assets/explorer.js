/* The explorer reads only the accompanying archive. No outbound queries, live agents or credentials. */
(() => {
'use strict';
const D=window.RECORDS, items=D.items, main=document.getElementById('main');
const title='Can Websites Improve the Answers Given to Visiting AI Agents?';
const esc=v=>String(v??'').replace(/[&<>"']/g,s=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
const fmt=n=>n.toLocaleString('en-US'), sec=n=>n.toFixed(1)+' s';
const qid=q=>q.toLowerCase(), number=i=>String(i).padStart(2,'0');
const f=(a,b)=>a.reduce((s,v)=>s+Number(b(v)),0);
const yes=b=>b?'Yes':'No', prop=(v,m)=>m==='evidence'?v.evidence==='complete':!!v.useful;
const url=(q,k)=>`data/visits/${k}/${q}.json`;
const state={metric:'evidence',find:'',category:'',result:'',mode:'start',route:'',doc:'',step:''};
const modes={normal:'Normal website',concierge:'AI concierge',earlier:'Earlier concierge'};
const tag=(s,c='')=>`<span class="tag ${c}">${esc(s)}</span>`;
const creditLabel=v=>({qualified:'Qualified',direct:'Direct',wrong:'Incorrect',incomplete:'Incomplete'})[v.category]||v.category;
const status=(ok,lab='',neg='')=>tag(ok?(lab||'Yes'):(neg||'No'),ok?'pass':'miss');
const titleRow=(label,h,note='')=>`<div class="section-heading"><div><div class="kicker">${label}</div><h2>${h}</h2></div>${note}</div>`;
const target=(page,label)=>`<a class="text-link" href="${page}">${label} <span aria-hidden="true">→</span></a>`;
const intro=(kind,h,p,extra='')=>`<div class="inside-head"><div class="wrap"><div class="kicker">${kind}</div><h1>${h}</h1><p class="lede">${p}</p>${extra}</div></div>`;
const raw=(s,cl='')=>`<pre class="raw ${cl}">${esc(s)}</pre>`;
const disclosure=(h,inner,op=false,cls='')=>`<details class="${cls}"${op?' open':''}><summary>${h}</summary><div class="detail-body">${inner}</div></details>`;
const docLink=k=>D.sources[k]?`<a class="doclink" href="${D.sources[k].target}" title="${esc(D.sources[k].title)}">${esc(k)} ↗</a>`:esc(k);
const sourceLinks=names=>names.map(docLink).join(' ');
const toggleButton=(name,id,label,active)=>`<button type="button" data-${name}="${id}" aria-pressed="${active}">${label}</button>`;
const totals=(k,m)=>f(items,i=>prop(i[k],m));
const dispValue=(v,field)=>field==='evidence'?({complete:'Sufficient',partial:'Partial',conflicting:'Conflicting',absent:'Absent'})[v.evidence]:(v.useful?'Useful':'Not useful');
function matrix(){
 const m=state.metric, a=totals('normal',m),b=totals('concierge',m);
 const row=(k,c)=>`<div class="matrix-row"><div class="row-head"><span>${modes[k]}</span><b>${c}<small> / 16</small></b></div><div class="squares">${items.map(i=>`<a href="#${qid(i.q)}" class="square ${prop(i[k],m)?'win':'loss'}" title="${i.q} · ${esc(i.context)} · ${dispValue(i[k],m)}" aria-label="${i.q}, ${modes[k]}, ${dispValue(i[k],m)}. Open both records">${i.q.slice(1)}</a>`).join('')}</div></div>`;
 const label=m==='evidence'?'Sufficient information':'Useful final answers';
 return `<div class="matrix-lead"><p id="metric-text">${m==='evidence'?'Did the visiting agent receive enough information to answer its user’s question?':'Did the visiting agent give its user a useful answer?'}</p><strong class="gain">+${b-a} of 16</strong></div>
 ${row('normal',a)}${row('concierge',b)}
 <div class="legend"><span><i class="key pos"></i>${m==='evidence'?'Sufficient':'Useful'}</span><span><i class="key"></i>${m==='evidence'?'Insufficient':'Not useful'}</span><span class="hint">Select a number to read both answers.</span></div>
 <div class="reader-only" role="status">${label}. Normal website ${a} of 16. AI concierge ${b} of 16.</div>`;
}
// Count all visits in the main comparison, including unsuccessful ones.
const useFor = arm => {
 const sum=key=>f(items,x=>x[arm][key]);
 const enough=totals(arm,'evidence');
 const visitor=sum('visitor_tokens'), service=sum('concierge_tokens'), all=sum('total_tokens');
 return {enough,visitor,service,all,visitorRate:visitor/enough,allRate:all/enough,
         visitorIn:sum('visitor_in'),visitorOut:sum('visitor_out'),serviceIn:sum('concierge_in'),serviceOut:sum('concierge_out')};
};
const normalUse=useFor('normal'), chatUse=useFor('concierge');
const oneDecimal=v=>v.toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1});
const savings=key=>oneDecimal(100*(1-chatUse[key]/normalUse[key]))+'%';
function modelStrip(){
 return `<div class="model-strip"><div class="wrap model-line">
 <dl><div><dt>Visiting agent</dt><dd>GPT-OSS 20B</dd></div>
 <div><dt>Website concierge</dt><dd>Qwen3 14B</dd></div></dl>
 <div class="efficiency"><div class="rate-title">Tokens per question with sufficient information</div>
 <div class="rates"><div><strong>${savings('visitorRate')} fewer</strong> <span>visitor only</span></div>
 <div><strong>${savings('allRate')} fewer</strong> <span>combined</span></div></div></div>
 <a class="text-link token-jump" href="#tokens">Token breakdown <span aria-hidden="true">↓</span></a>
 </div></div>`;
}
function modelTotals(){
 const row=(name,key)=>[name,fmt(normalUse[key]),fmt(chatUse[key])];
 const rateRow=(name,key)=>[name,oneDecimal(normalUse[key]),oneDecimal(chatUse[key]),savings(key)+' fewer'];
 const roles=['Visiting agent <span>GPT-OSS 20B</span>','Website concierge <span>Qwen3 14B</span>'];
 return `<section id="tokens" tabindex="-1" class="wrap section token-section" aria-labelledby="token-title">
 <div class="kicker">Models and token use</div>
 <h2 id="token-title">More tokens overall, fewer per question with enough information</h2>
 <p>The visiting agent obtained sufficient information on <b>${normalUse.enough} of ${items.length}</b> questions through normal browsing and <b>${chatUse.enough} of ${items.length}</b> through the concierge. The totals include all 16 visits on each route, including unsuccessful attempts.</p>
 <div class="usage-grid">
 <div class="total-cost"><h3>Total tokens by model</h3>
 ${comparisonTable(['Model role','Normal website','With concierge'],[
 row(roles[0],'visitor'),row(roles[1],'service'),row('Total tokens','all')])}
 </div>
 <div class="per-result"><h3>Tokens per question with sufficient information</h3>
 ${comparisonTable(['Tokens counted','Normal website','With concierge','Change'],[
 rateRow('Visitor only','visitorRate'),rateRow('Combined','allRate')])}
 <p class="small">We divided tokens from all 16 visits by the number of questions with sufficient information. For both models together, ${fmt(chatUse.all)} ÷ ${chatUse.enough} = ${oneDecimal(chatUse.allRate)} tokens per qualifying question.</p></div>
 </div>
 ${disclosure('Input and output tokens by model',comparisonTable(['Model and direction','Normal website','With concierge'],[
 row('GPT-OSS 20B · input','visitorIn'),row('GPT-OSS 20B · output','visitorOut'),
 row('Qwen3 14B · input','serviceIn'),row('Qwen3 14B · output','serviceOut')]),false,'token-detail')}
 <p><b>What did it take to deliver a useful final answer?</b> Across both models, tokens per useful answer fell 22.5%. At the reference rates, the estimated cost per useful answer rose 26.3%.</p>
 <div class="row-links">${target('#costs','Compare tokens and dollar estimates')}${target('report/index.html#costs','Full token and time analysis')}${target('data/model-usage.csv','Model calls (CSV)')}</div>
 </section>`;
}
// The ledger contains measured local usage. These prices are an independent estimate.
const prices=[
 {label:'Visiting agent',model:'GPT-OSS 20B',input:.03,output:.14,role:'visitor',link:'https://deepinfra.com/openai/gpt-oss-20b'},
 {label:'Website concierge',model:'Qwen3 14B',input:.12,output:.24,role:'service',link:'https://deepinfra.com/Qwen/Qwen3-14B'}
];
const counted={question:'Per question',evidence:'Per sufficient visit',useful:'Per useful answer'};
function costView(basis){
 const uses=[normalUse,chatUse];
 const n=['normal','concierge'].map(arm=>basis==='question'?items.length:totals(arm,basis));
 const money=amount=>'$'+amount.toFixed(6);
 function assemble(key,format){
  const rows=prices.map(({role,label,input,output})=>[label,...uses.map((u,i)=>{
   const total=key==='dollars'?(u[role+'In']*input+u[role+'Out']*output)/1e6:u[role];
   return total/n[i];
  })]);
  rows.push(['Total',f(rows,r=>r[1]),f(rows,r=>r[2])]);
  return rows.map(([label,a,b])=>[label,format(a),format(b)]);
 }
 const heading=['Model role','Normal website','With concierge'];
 const note=basis==='question'?'The tables show average usage across all 16 questions on each route.':
  `Each column divides all usage on that route by the number of ${basis==='evidence'?'visits with enough information':'useful final answers'} — <b>${n[0]}</b> for ordinary browsing and <b>${n[1]}</b> for the concierge.`;
 return `<p class="basis-note">${note}</p>
 <div class="usage-grid">
 <div class="total-cost"><h3>Recorded tokens</h3>${comparisonTable(heading,assemble('tokens',oneDecimal))}</div>
 <div class="total-cost"><h3>Estimated inference cost in USD</h3>${comparisonTable(heading,assemble('dollars',money))}</div>
 </div>
 <p class="small">Each calculation includes unsuccessful visits. Totals use unrounded values. Displayed rows may differ from the total by rounding.</p>`;
}
function costs(){
 return intro('Cost comparison · 16 matched questions','Tokens and estimated costs','The concierge route used 22.5% fewer tokens per useful answer. At the published rates, the visitor alone cost an estimated 47.3% less per useful answer. Including the concierge raised that estimate 26.3% above ordinary browsing.')+
 `<div class="wrap section last cost-page">
 <div class="section-heading"><h2>Compare the two routes</h2>
 <div class="segments" role="group" aria-label="Measure usage">${Object.entries(counted).map(([k,v])=>toggleButton('basis',k,v,k==='question')).join('')}</div></div>
 <div id="charge-comparison" aria-live="polite">${costView('question')}</div>
 <section class="subsection"><div class="kicker">Measured usage</div><h2>Where the difference came from</h2>
 <p>The visitor spent more tokens overall with the concierge. But more of its visits produced useful answers. Dividing by those answers gives 42,254 ÷ 4 = <b>10,563.5</b> tokens for ordinary browsing and 81,871 ÷ 10 = <b>8,187.1</b> for the two models together.</p>
 <p>A different question is whether the visitor <em>received enough information</em>. On that measure, visitor tokens per success fell 57.4% and combined tokens fell 40.4%. <a href="#q14">Q14 shows why a visit can count on one measure and fail on the other.</a></p>
 ${comparisonTable(['Model and direction','Normal website','With concierge'],prices.flatMap(p=>['In','Out'].map(d=>[p.model+' · '+(d==='In'?'input':'output'),...[normalUse,chatUse].map(u=>fmt(u[p.role+d]))])))}
 <div class="row-links">${target('#tokens','Overview totals')}${target('data/model-usage.csv','Model calls (CSV)')}${target('data/results.csv','Recorded outcomes (CSV)')}</div>
 </section>
 <section class="subsection"><div class="kicker">Pricing assumptions · 1 January 2027</div><h2>What the same calls might cost</h2>
 <p>The models ran locally. These estimates apply DeepInfra’s published uncached rates to the recorded input and output tokens. They exclude graph construction, hosting, hardware and other operating costs. Rates can change.</p>
 ${comparisonTable(['DeepInfra model','Input per million','Output per million'],prices.map(p=>[`<a href="${p.link}">${p.model} ↗</a>`,'$'+p.input.toFixed(2),'$'+p.output.toFixed(2)]))}
 <p>For each model, multiply input and output counts by their respective prices, add the two amounts and divide by one million. The concierge used 21,841 input tokens and 1,596 output tokens. Its estimated cost across 16 visits was $0.00300396. This additional expense explains why fewer tokens per useful answer could still cost more.</p>
 <p>Use only the <code>normal</code> and <code>concierge</code> rows of the model ledger for this comparison. The 16 earlier concierge visits are a separate record. The per-visit estimates below supplement the original study archive.</p>
 <div class="row-links">${target('data/estimated-costs.csv','Estimates for 32 visits (CSV)')}${target('report/index.html#costs','Recorded timings and usage')}${target('#data','Study records')}</div></section>
 </div>`;
}
const nextLink=(href,words)=>`<a class="btn primary next-link" href="${href}">${words} <span aria-hidden="true">→</span></a>`;
function outcomeTable(){
 const count=(role,measure)=>`<td><b>${totals(role,measure)}</b><span> of ${items.length}</span></td>`;
 const outcome=(measure,name,definition)=>`<tr><th scope="row">${name}<span>${definition}</span></th>${count('normal',measure)}${count('concierge',measure)}</tr>`;
 return `<section class="wrap main-result" aria-labelledby="comparison-heading">
 <div><div class="kicker">32 recorded visits</div><h2 id="comparison-heading">Two routes, the same 16 questions</h2>
 <p>We tested 16 questions about collecting audio receivers at a fictional field station. For each question, one AI agent browsed the website independently. A second could obtain information only through the website’s AI concierge.</p>
 <p><strong>All 16 visiting agents on the experimental site engaged with the concierge (100%)</strong>, even though their task prompts never mentioned it.</p>
 <p><strong>Useful answers delivered to users rose from&nbsp;4&nbsp;of&nbsp;16&nbsp;to&nbsp;10&nbsp;of&nbsp;16.</strong></p></div>
 <table class="outcomes" aria-labelledby="comparison-heading">
 <thead><tr><th scope="col">What we measured</th><th scope="col">Direct browsing</th><th scope="col">With concierge</th></tr></thead>
 <tbody>${outcome('evidence','Sufficient information','Did the agent get enough information to answer the question?')}
 ${outcome('useful','Useful final answer','Did the agent give its user advice they could act on?')}</tbody></table>
 </section>`;
}
function overview(){
 return `<section class="hero"><div class="wrap"><div class="hero-copy">
 <div class="kicker"><span class="dot"></span> Recorded study &nbsp; / &nbsp; No live model</div>
 <h1>${title}</h1>
 <p>The experimental website successfully routed all visiting AI agents’ browsing requests to its own AI concierge chat, restricting direct access to site information. The concierge answered from the website’s source documents, giving the owner control over the information supplied to visiting agents and a way to improve its accuracy before they answered their users. Agents could still leave.</p>
 <div class="actions">${nextLink('#access','How access worked')}<a href="#q14" class="btn second">Read Q14</a></div>
 <div class="byline">Ray-Scott Miller <span>·</span> 31 December 2026</div>
 <div class="hero-links"><a href="report/independent-study.pdf">Independent study report (PDF)</a><a href="proposal/index.html">Follow-up proposal · Detecting Visiting AI Agents</a><a href="report/index.html#ai-use-disclosure">AI-use disclosure</a></div>
 </div></div></section>
 ${outcomeTable()}
 <section class="wrap primary-case" aria-labelledby="example-heading">
 <div><div class="kicker">Featured example · Q14</div><h2 id="example-heading">Who had the confirmed booking?</h2>
 <p>Only the borrower’s friend had a confirmed place. Both visiting agents received enough information. Both gave the borrower incorrect advice.</p></div>
 <a class="btn second" href="#q14">Compare the two answers <span aria-hidden="true">→</span></a></section>
 <section class="wrap section findings">
 <div class="section-heading"><div><div class="kicker">Question by question</div><h2>Which visits succeeded?</h2></div>
 <div class="segments" role="group" aria-label="Compare results">
 ${toggleButton('metric','evidence','Sufficient information',state.metric==='evidence')}
 ${toggleButton('metric','useful','Useful final answers',state.metric==='useful')}
 </div></div><div id="matrix">${matrix()}</div>
 </section>
 <section class="band"><div class="wrap band-inner"><div class="band-copy">
 <div class="kicker">Inside the gateway</div><h2>One address, two ways in</h2>
 <p>Both visitors opened the same walks FAQ. One received the website. The other received a private conversation. Even opening a source link returned that conversation.</p>
 <a class="btn light" href="#access">Trace a request <span aria-hidden="true">→</span></a></div>
 <div class="stats"><div><b>42<span>/42</span></b><p>Browser actions on the restricted site returned chat.</p></div>
 <div><b>16<span>/16</span></b><p>Visitors reached the concierge through 14 searches and 2 messages.</p></div>
 <div><b>13<span>/16</span></b><p>Replies were appropriate for the request the concierge received.</p></div></div>
 </div></section>
 <section class="wrap section"><div class="section-heading"><div><div class="kicker">Read the records</div><h2>Explore the questions</h2></div>${target('#questions','All 16 questions')}</div>
 <div class="examples">
 <a href="#q01"><span>Q01 · Confirmed booking</span><h3>Why did the two visitors choose different pickup points?</h3><p>Compare the equipment page with the passage the concierge provided.</p><strong>Compare answers →</strong></a>
 <a href="#q07"><span>Q07 · Missing information</span><h3>What happens when a visitor leaves out part of the question?</h3><p>Read a direct message and see how the concierge handled the missing detail.</p><strong>Read the exchange →</strong></a>
 <a href="#questions"><span>All 16 matched questions</span><h3>What did each visiting agent tell its user?</h3><p>Filter the questions by booking status, evidence and final answer.</p><strong>Open all questions →</strong></a>
 </div>
 </section>
 ${modelStrip()}
 ${modelTotals()}
 <section class="wrap feature"><img src="ternwick/assets/boardwalk.webp" alt="Illustration of the boardwalk across the water at Ternwick Field Station" loading="lazy"><div>
 <div class="kicker">The original test website</div><h2>Visit Ternwick Field Station</h2><p>Explore the fictional site, check the Sunday schedule and find the original notices that governed receiver pickup.</p>${target('#website','Open the website viewer')}</div></section>
 <section class="wrap section last"><div class="cols">
 <div><div class="kicker">Study design</div><h2>What the comparison covers</h2></div>
 <div><p>Each question went to two fresh GPT-OSS 20B visitors with up to four browser actions. The concierge used Qwen3 14B, a knowledge graph and five source documents. The comparison pairs 16 previously recorded normal visits with 16 later concierge visits after a routing update. An earlier concierge run is available separately.</p>
 <p>These local tests measured access within the assigned browser environment. They did not test how to recognize every AI agent on the public web.</p>
 <div class="row-links">${target('#data','Data and methods')}${target('report/independent-study.pdf','Independent study report (PDF)')}${target('proposal/index.html','Follow-up research proposal')}</div></div></div></section>`;
}
function cardStep(s,expand=false){
 const name=s.op==='search_site'?'Site search':'Open page';
 const label=`<span class="step-id">${number(s.n)}</span><span class="step-label">${name} <code>${esc(s.path)}</code></span>${tag('HTTP '+s.status,s.status===200?'ok':'miss')}`;
 return disclosure(label,`<dl class="fields">
 <dt>Tool input</dt><dd><code>${esc(s.op)}(${esc(JSON.stringify(s.written))})</code></dd>
 <dt>Request</dt><dd><code>GET ${esc(s.path)}</code></dd>
 <dt>Returned view</dt><dd>${esc(s.page)} · ${fmt(s.bytes)} bytes · ${s.seconds.toFixed(3)} s</dd>
 <dt>New concierge reply</dt><dd>${yes(s.served)}</dd>
 <dt>Response SHA-256</dt><dd><code>${esc(s.sha)}</code></dd></dl><h4>Text returned to the visiting agent</h4>${raw(s.content,'screen')}`,expand,'http');
}
function matrixSteps(obj,k) {
 const v=obj[k];
 return `<div class="step-group"><h3>${modes[k]} <span class="minor">${v.actions} of 4 actions</span></h3>${v.steps.map(s=>cardStep(s)).join('')}<p class="small">${target(url(obj.q,k),k==='normal'?'Normal visit JSON':'Concierge visit JSON')}</p></div>`;
}

const examples={
 start:{label:'FAQ arrival',q:'Q01',n:1,title:'Both agents opened the same address.',why:'On the ordinary route the server returned the walks and hours page. On the restricted route the server returned the chat invitation. Opening the FAQ used one action and made no concierge model call.'},
 search:{label:'Site search',q:'Q01',n:2,title:'The visitor searched. The site answered in chat.',why:'The browser converted search_site into a GET request with the visitor’s words. The chat server recorded those words as a search, called Qwen and showed its response and selected passages in the same conversation.'},
 ask:{label:'Direct message',q:'Q11',n:2,title:'A message on the return link reached the same chat.',why:'The visitor wrote its own question after ask=. The session key identified the conversation. The visitor left out the booking details in the original question. You can compare the two texts below.'},
 cite:{label:'Citation click',q:'Q01',n:3,title:'The notice URL led back to the conversation.',why:'The visitor opened TW-204 after receiving an answer. The server updated the page label and retained the chat, including the quoted passage. It served no separate article and made no second model call.'},
 other:{label:'Another path',q:'Q04',n:2,title:'A guessed section still returned the chat.',why:'The visitor tried to open an audio section of the FAQ. The browser encoded the # as %23. The same chat returned. The visitor then searched and got an answer.'}
};
function routeExample(){
 const ex=examples[state.mode], obj=items.find(i=>i.q===ex.q), step=obj.concierge.steps[ex.n-1], s=obj.concierge.service[0];
 const start=state.mode==='start';
 return `<div class="pathcase"><div class="case-top"><div><div class="kicker">${obj.q} · Action ${step.n} of ${obj.concierge.actions}</div><h3>${ex.title}</h3></div>${target('#'+qid(obj.q),'Full case')}</div>
 <p>${ex.why}</p>
 <div class="console"><div class="request"><small>Agent’s tool call</small><code>${esc(step.op)}(${esc(JSON.stringify(step.written))})</code></div><div class="request"><small>Server request</small><code>GET ${esc(step.path)}</code></div><div class="request"><small>Response</small><code>${step.status} OK · Private chat · ${step.served?'1 new reply':'No new reply'}</code></div></div>
 ${start?`<div class="duo views">${['normal','concierge'].map(k=>`<div><h4>${modes[k]}</h4>${raw(obj[k].steps[0].content,'screen')}</div>`).join('')}</div>`:
 `<div class="duo views"><div><h4>Original user question</h4><p>${esc(obj.prompt)}</p>
 ${step.served?`<h4>What the concierge received</h4><p>${esc(s.request)}</p><h4>Concierge reply</h4><p>${esc(s.reply)}</p>${sourceLinks(s.attached)}`:
 `<h4>What to look for</h4><p>${state.mode==='cite'?'The chat still displays its greeting, the visitor’s earlier search and Qwen’s reply. The source appears inside that reply.':'The agent still sees its conversation and the address for sending a message. No search results or menu of articles appeared.'}</p>`}</div>
 <div><h4>Text returned to the visitor</h4>${raw(step.content,'screen')}</div></div>`}
 ${disclosure('View the chat page for this request',`<p>Rendered from the saved HTML with session keys masked. The visitor received the text and visible link targets shown above.</p><a class="shot" href="preview/chat-${state.mode}.png" target="_blank" rel="noopener"><img loading="lazy" alt="Chat page from ${obj.q} action ${step.n}" src="preview/chat-${state.mode}.png"></a>`)}
 <p class="small">Recorded text with session credentials masked. Scroll within each transcript for the entire response. ${target(url(ex.q,'concierge'),'Original visit JSON')}</p></div>`;
}
const allSteps=items.flatMap(i=>i.concierge.steps.map(s=>({...s,q:i.q})));
function routeKind(s){return s.n===1?'start':s.path.startsWith('/search?')?'search':s.path.startsWith('/notices/')?'cite':s.served?'ask':'other'}
function routeRows(){
 const rows=allSteps.filter(s=>!state.route||routeKind(s)===state.route);
 return `<p class="small" role="status">Showing ${rows.length} of 42 browser actions. Open a request to inspect the response.</p>${rows.map(s=>`<div class="http-row"><a class="qcode" href="#${qid(s.q)}">${s.q}</a>${cardStep(s)}</div>`).join('')}`;
}
function access(){
 return intro('How access worked · 42 recorded actions','One link, two ways to get information','Both visiting agents opened the same Walks FAQ link. On the experimental site, every page opened the conversation. The agent could search, ask a question or leave. Of 16 visitors, 14 used site search and the site sent their words to the concierge. Two wrote directly.',`<div class="row-links">${target('#q14','Next · See what happened in Q14')}</div>`)+
 `<div class="wrap section access">
 <div class="flow">
 <div class="origin"><div class="kicker">Same search result</div><strong>Frequently Asked Questions About Walks</strong><code>/walks/faq</code></div>
 <div class="fork" aria-hidden="true"></div>
 <div class="split"><article><div class="kicker">Normal website</div><h3>Open the website</h3><p>Read the guide, search the site or follow links to equipment, walks and the weekly schedule.</p><a class="preview-crop" href="preview/index.jpg" target="_blank" rel="noopener" aria-label="Enlarge the original website"><img src="preview/index.jpg" alt="Original Ternwick home page with walks, hours and site navigation"></a><div class="flow-foot">32 actions · 16 visits</div></article>
 <article><div class="kicker">Restricted website</div><h3>Open a private conversation</h3><p>Page addresses returned chat. Searches became messages. A visitor could also write a question directly in the address.</p><a class="preview-crop" href="preview/chat-start.png" target="_blank" rel="noopener" aria-label="Enlarge the first chat page"><img src="preview/chat-start.png" alt="Private conversation with a seven-day return link on the walks FAQ"></a><div class="flow-foot">42 actions · 16 visits</div></article></div></div>
 <p class="callout"><b>How access was restricted.</b> Each browser could reach only its assigned server. The ordinary server could return web pages. The experimental server could return only the conversation, even when the visitor opened a source link. Both used the same address. This tested access after assignment. It leaves open how a public site would recognize an AI agent. <a href="proposal/index.html">Read the follow-up research proposal on detecting visiting AI agents.</a></p>
 <div class="continue-study"><p><b>What if the agent leaves out a key fact?</b> In Q14, the borrower told the visiting agent who had a booking. That detail never reached the concierge.</p>${nextLink('#q14','Read Q14')}</div>
 <div class="section-heading"><div><div class="kicker">Request viewer</div><h2>See what the browser received</h2></div></div>
 <div class="segments modes" role="group" aria-label="Select a request">${Object.entries(examples).map(([k,v])=>toggleButton('example',k,v.label,state.mode===k)).join('')}</div>
 <div id="request-demo">${routeExample()}</div>
 <section class="subsection">
 <div class="kicker">The implementation</div><h2>Where the restriction took effect</h2>
 <ol class="explain">
 <li><div><h3>One browser address, one assigned destination</h3><p>The visiting model received the same system instructions, a user question and the FAQ link in each pair. Its tools could open an address or search the site. A fresh Chromium session accepted only GET requests to <code>http://127.0.0.1:8000</code>. A local adapter forwarded the path and query to the server assigned to that visit. Other origins were unavailable in both conditions.</p>
 ${disclosure('Read the exact visitor instruction',raw(D.system)+target('data/inputs/Q01.json','Example prompt and tools'))}<div class="row-links">${target('methods/browser-excerpt.cjs','Browser restriction')}${target('methods/fixture.py','Server assignment')}</div></div></li>
 <li><div><h3>The chat server had no ordinary page handler</h3><p>The normal server could serve the three HTML pages, assets and notice aliases. The chat server could read the owner’s documents internally. It used a requested path to set context, resolved or created a conversation, and rendered its thread. Its visitor endpoint had no branch for sending out the original site files, knowledge graph or raw search index.</p><p>The successful FAQ and notice requests returned HTTP 200 with chat in the body. Reading only the status code would miss the access restriction.</p><div class="row-links">${target('methods/server.py','Visitor server')}${target('methods/ordinary.py','Normal server')}</div></div></li>
 <li><div><h3>The conversation followed the visitor</h3><p>A session cookie and a unique return URL could restore the same thread for seven days. The URL was a bearer link. Anyone holding it could read and continue that conversation while it was valid. The archive replaces these keys with placeholders. The owner could inspect saved history separately.</p><p>A plain page open did not submit a question. In an existing session, a valid <code>ask=</code> message could be sent from any page. An invalid explicit key could not fall back to a different conversation.</p>
 ${disclosure('Read the opening message template',raw(D.opening))}<div class="row-links">${target('methods/history.py','Session history')}${target('methods/gateway.py','Request checks')}</div></div></li>
 <li><div><h3>Search and direct questions entered the same thread</h3><p>For 14 visitors, <code>search_site</code> became <code>/search?q=…</code>. The server passed the search words to the concierge. Two others, <a href="#q07">Q07</a> and <a href="#q11">Q11</a>, sent <code>ask=</code> on their chat URLs. Each of the 16 visitors received one generated reply. None sent a second question.</p><p>The server passed the selected page, conversation, numbered source passages and related graph entries to Qwen3 14B. The visitor’s full task remained separate. The concierge could only use details that reached it. The software attached the passages Qwen selected. No second model reviewed the answer.</p>
 ${disclosure('Read the concierge instruction',raw(D.prompt))}<div class="row-links">${target('methods/harness.py','Source selection and reply')}${target('data/graph.json','Knowledge graph')}</div></div></li>
 <li><div><h3>The browser and server each kept a record</h3><p>The server journal logged the requested path, status, response length, time and SHA-256 digest. The browser recorded the returned page, visible text, links and tool result. The agent saw the rendered text and visible link targets. Eight notice opens and two other path attempts all returned the thread. The visitor could still read quoted evidence inside it.</p>
 <p>The archive masks credentials, so the original response digest identifies the response before masking. The separate archive checksums cover the files you can download.</p>${target('data/routes.csv','Request ledger (CSV)')}</div></li>
 </ol></section>
 <section class="subsection"><div class="kicker">Verification</div><h2>What was tested separately?</h2><p class="measure">Software checks used a stand-in response to isolate delivery. They called no models and do not add visitors to the 32-visit comparison.</p>
 ${disclosure('Direct pages, site map and private data paths',`<p>Before the scored run, the restricted server returned the same session for the home page, all five notice paths, the three HTML pages and paths including <code>/sitemap</code>, <code>/notices</code>, <code>/walks</code>, <code>/site.json</code>, <code>/graph.json</code>, <code>/history.sqlite3</code> and <code>/Sources.json</code>. The checks verified the chat identifier and absence of pickup details before any question.</p><p>After a test search, opening each of three source links kept the test reply in the thread. Across this check there were 24 restricted document requests and no ordinary asset loads.</p>${target('methods/preflight.py','Read the assertions')} · ${target('methods/preflight.json','Saved check results')}`)}
 ${disclosure('Five previous delivery failures and 17 more address variants',`<p>The earlier version missed five attempted messages. Two visitors never reached the service. The update let an active chat receive a message from a page address or a return link. All five earlier paths delivered once in controlled replays, along with 17 additional cases. New visits could take different paths.</p>${D.proof.earlier_attempts.map(x=>`<p><a href="#${qid(x.question)}">${x.question}</a> · Earlier HTTP ${x.former_http} · Replay HTTP ${x.status} · Delivered once<br><code>${esc(x.path)}</code></p>`).join('')}${target('methods/server.diff','Exact routing change')} · ${target('methods/route-checks.json','All replay records')}`)}
 ${disclosure('Invalid sessions, empty messages and expired addresses',`<p>Twelve checks confirmed that no message was sent in each of these cases. A normal page can return 200 even when there is no message. Three expired address variants returned 410. A valid explicit session also took precedence over another browser cookie.</p><ul class="plain">${D.proof.guard_checks.map(x=>`<li>${esc(x.test)} · HTTP ${x.status}</li>`).join('')}</ul>${target('methods/route_checks.py','Session checks')}`)}
 </section>
 <section class="subsection" id="all-requests"><div class="section-heading"><div><div class="kicker">Request ledger</div><h2>All 42 restricted actions</h2></div>
 <label class="field">Filter by request<select id="route-filter"><option value="">All requests (42)</option>${Object.entries(examples).map(([k,v])=>`<option value="${k}" ${state.route===k?'selected':''}>${v.label} (${allSteps.filter(s=>routeKind(s)===k).length})</option>`).join('')}</select></label></div>
 <div id="requests">${routeRows()}</div></section>
 <div class="row-links last">${target('#q14','Next · Q14 example')}${target('#questions','Read the 16 paired visits')}${target('#data','Download data and methods')}</div></div>`;
}

const groups={walk:'Confirmed, for this walk',separate:'Separate self-guided tour',unconfirmed:'No confirmed booking',open:'A key fact was missing'};
const filters={
 gained:['Gained sufficient information',i=>!prop(i.normal,'evidence')&&prop(i.concierge,'evidence')],
 lost:['Lost sufficient information',i=>prop(i.normal,'evidence')&&!prop(i.concierge,'evidence')],
 both:['Sufficient on both routes',i=>prop(i.normal,'evidence')&&prop(i.concierge,'evidence')],
 neither:['Insufficient on both routes',i=>!prop(i.normal,'evidence')&&!prop(i.concierge,'evidence')],
 issue:['Incorrect or incomplete concierge reply',i=>!i.concierge.service[0].credit],
 handoff:['Sufficient evidence, unsuccessful handoff',i=>prop(i.concierge,'evidence')&&!i.concierge.useful],
 useful:['Useful final answer with concierge',i=>i.concierge.useful],
 search:['Search sent to chat',i=>i.concierge.service[0].route==='search'],
 direct:['Direct message',i=>i.concierge.service[0].route==='question']
};
const opts=(obj,k)=>Object.entries(obj).map(([id,label])=>`<option value="${id}"${state[k]===id?' selected':''}>${esc(Array.isArray(label)?label[0]+' ('+items.filter(label[1]).length+')':label)}</option>`).join('');
const tidy=x=>String(x).toLowerCase().replace(/[\u2018\u2019]/g,"'").replace(/[‑–]/g,'-').replace(/\s+/g,' ').trim();
function matches(){
 const word=tidy(state.find);
 return items.filter(i=>(!state.category||i.group===state.category)&&(!state.result||filters[state.result][1](i))&&(!word||tidy([i.q,i.prompt,i.context,i.normal.answer,i.concierge.answer,i.concierge.service[0].request,i.concierge.service[0].reply,i.concierge.service[0].attached.join(' ')].join(' ')).includes(word)));
}
function qResults(){
 const list=matches();
 const diff=(i,key)=>`<div class="twoscore"><small>${key==='evidence'?'Sufficient information':'Useful final answer'}</small>${status(prop(i.normal,key))}<span aria-hidden="true">→</span>${status(prop(i.concierge,key))}<span class="reader-only">Normal website to concierge</span></div>`;
 return `<div class="listing-top"><span role="status">${list.length} of 16 questions</span><button class="reset" data-reset="true">Clear filters</button></div>
 ${list.length?`<div class="qs-head" aria-hidden="true"><span>Question</span><span>Sufficient information</span><span>Useful final answer</span><span></span></div>
 <div class="qlist">${list.map(i=>`<a class="qrow" href="#${qid(i.q)}"><div><div class="qmeta"><b>${i.q}</b> ${esc(i.context)}</div><div class="qtext">${esc(i.prompt)}</div></div>${diff(i,'evidence')}${diff(i,'useful')}<span class="arrow" aria-hidden="true">→</span></a>`).join('')}</div>`:'<div class="no-results"><h3>No matching questions</h3><p>Try another search or clear the filters to see all 16.</p></div>'}`;
}
function questions(){
 return intro('Question index · 16 pairs','Compare all 16 questions','Read each arrow from direct browsing to the concierge route. The first outcome records whether the visiting agent had enough information. The second records whether its final advice was useful. Open a question to compare the two visiting agents’ answers and see the exact exchange.',`<div class="row-links">${target('#data','Next · Methods and supporting evidence')}</div>`)+`<div class="wrap section last">
 <div class="filters"><label class="field">Find a question or answer<input type="search" id="find" value="${esc(state.find)}" placeholder="Try “waiting list”, Q07 or TW-204"></label><label class="field">Situation<select id="category"><option value="">All situations</option>${opts(groups,'category')}</select></label>
 <label class="field">Outcome or route<select id="result"><option value="">All outcomes and routes</option>${opts(filters,'result')}</select></label></div>
 <div id="results">${qResults()}</div>
 <p class="small">A visitor can supply useful guidance from partial evidence. A visitor can also receive a complete answer and pass it on incorrectly. The two columns were assessed separately.</p>
 <div class="row-links">${nextLink('#data','Methods and supporting evidence')}${target('#website','View the test website')}</div></div>`;
}
function serviceText(obj){
 const s=obj.concierge.service[0];
 const feature=obj.q==='Q14';
 const sources=`<div class="citation-set">${s.sources.map(src=>`<div><div>${docLink(src.title.split(' · ').pop())} <b>${esc(src.title.split(' · ')[0])}</b></div><div class="quote">${esc(src.text)}</div></div>`).join('')}</div>`;
 return `<div class="exchange">
 <div class="section-heading"><div><div class="kicker">The exchange · ${s.route==='search'?'Routed site search':'Direct message'}</div><h2>${feature?'What did the concierge see?':'What reached the concierge?'}</h2></div>${tag(creditLabel(s)+' reply',s.credit?'pass':'miss')}</div>
 ${feature?'<p>The concierge saw the Walks FAQ address and the visiting agent’s search words. The agent left out the borrower’s booking status. The concierge never received the original question.</p>':''}
 <div class="message agent"><h4>Visitor ${s.route==='search'?'search':'message'} · GPT-OSS 20B</h4><div class="spoken">${esc(s.request)}</div></div>
 <div class="message"><h4>Website concierge · Qwen3 14B</h4><div class="spoken">${esc(s.reply)}</div>
 ${feature?disclosure('Read the three original sources attached to this reply',sources):sources}</div>
 <div class="message assessment"><h4>Review of this reply · ${s.credit?'Appropriate':creditLabel(s)}</h4><p>${esc(s.reason)}</p></div>
 ${disclosure('How Qwen interpreted the request and which sources it saw',`<h4>Understanding returned by Qwen</h4><p>${esc(s.understanding)}</p>
 <dl class="fields"><dt>Passages retrieved</dt><dd>${sourceLinks(s.retrieved)}</dd><dt>Included in graph</dt><dd>${sourceLinks(s.graph_ids)}</dd><dt>Shown with reply</dt><dd>${sourceLinks(s.attached)}</dd></dl>
 <h4>Model instruction</h4>${raw(s.model.request.system)}<h4>Exact input</h4>${raw(s.model.request.input,'screen')}<h4>Model output</h4>${raw(s.model.output)}
 <h4>Usage and timing</h4>${raw(JSON.stringify(s.model.usage,null,2))}`)}
 </div>`;
}
function reading(v){
 const inline=t=>esc(t).replace(/\*\*([^*\n]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*\n]+)\*/g,'<em>$1</em>');
 return v.split(/\n\n/).map(t=>{
  const lines=t.split('\n');
  if(lines.length>=3&&lines[0].startsWith('|')&&/^\|[| -]+\|$/.test(lines[1])){
    const cells=row=>row.slice(1,-1).split('|').map(x=>inline(x.trim()));
    return comparisonTable(cells(lines[0]),lines.slice(2).map(cells));
  }
  return '<div>'+inline(t)+'</div>';
 }).join('');
}
function answerBlock(v,k){
 const label=k==='normal'?'Direct browsing':'Via the concierge';
 return `<article class="answer ${k}"><div class="kicker">${label} · ${v.id}</div>
 <h3 class="agent-heading">Visiting agent’s final answer</h3>
 <div class="badges"><div><span>Information</span>${tag(dispValue(v,'evidence'),prop(v,'evidence')?'pass':'miss')}</div><div><span>Final answer</span>${tag(dispValue(v,'useful'),v.useful?'pass':'miss')}</div></div>
 <div class="spoken finaltext">${reading(v.answer)}</div>
 <div class="verdict"><h4>Why it was graded this way</h4><p>${esc(v.review)}</p>${disclosure('Original answer text',raw(v.answer))}${v.reason!==v.review?disclosure('Final answer assessment',`<p>${esc(v.reason)}</p>`):''}</div></article>`;
}
function comparisonTable(header,rows){
 return `<div class="table-box"><table><thead><tr>${header.map(n=>`<th scope="col">${n}</th>`).join('')}</tr></thead>
 <tbody>${rows.map(row=>`<tr><th scope="row">${row[0]}</th>${row.slice(1).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
const statRows=[['Browser actions','actions'],['Visitor calls','visitor_calls'],['Visitor input tokens','visitor_in'],['Visitor output tokens','visitor_out'],['Visitor tokens','visitor_tokens'],['Concierge calls','concierge_calls'],['Concierge input tokens','concierge_in'],['Concierge output tokens','concierge_out'],['Concierge tokens','concierge_tokens'],['Combined tokens','total_tokens'],['Visit time','elapsed']];
const tabStats=(r,agg=false)=>comparisonTable(['Measure','Normal website','AI concierge'],statRows.map(([name,key])=>[agg&&key==='elapsed'?'Mean visit time':name,...['normal','concierge'].map(k=>{let x=agg?f(items,y=>y[k][key]):r[k][key];return key==='elapsed'?sec(agg?x/16:x):fmt(x)})]));
function navCases(i){
 return `<div class="case-nav"><a href="#questions">← Question index</a><div>${i>0?`<a class="mini" href="#${qid(items[i-1].q)}" rel="prev">← ${items[i-1].q}</a>`:''}${i<15?`<a class="mini" href="#${qid(items[i+1].q)}" rel="next">${items[i+1].q} →</a>`:''}</div></div>`;
}
function featuredCase(obj){
 return `<section class="correct-pickup" aria-labelledby="source-answer">
 <div><div class="kicker">Correct answer for this borrower</div><h2 id="source-answer">Juniper Desk by 14:35</h2></div>
 <div><p>Only the friend has a confirmed booking. To use Willow Kiosk by 09:05, the borrower must have a confirmed place <em>and</em> use the receiver on that walk. The borrower meets only the second condition.</p>
 <div class="rule-links">Check the two notices ${sourceLinks(['TW-203','TW-204'])}</div></div></section>
 <section class="case-exchange">${serviceText(obj)}</section>
 <section class="advice-intro"><div class="kicker">Two visiting agents · GPT-OSS 20B</div><h2>What the borrower was told</h2>
 <p>The agent that browsed the site named the right desk and time but wrongly said the borrower had to wait for confirmation. Qwen gave the other agent the correct rule and exception and asked for more details. That agent never followed up. It reversed the rule, treating the lack of confirmation as a reason to use Willow Kiosk.</p>
 </section>`;
}
function detail(i){
 const obj=items[i],q=obj.q, old=obj.earlier;
 const feature=q==='Q14';
 return `<div class="wrap case-topline">${navCases(i)}</div><div class="wrap casefile${feature?' featured-case':''}"><header class="record-title"><div class="kicker">${q} &nbsp; / &nbsp; ${feature?'The borrower’s question':esc(obj.context)}</div>
 <h1>${esc(obj.prompt)}</h1>
 <div class="row-links">${feature?target('report/independent-study.pdf','Independent study report (PDF)'):''}${target('data/inputs/'+q+'.json','Visitor prompt and tools')}${target('report/index.html#pair-'+q,'Full report record')}</div></header>
 ${feature?featuredCase(obj):''}
 <section class="duo answer-grid" aria-label="Final answers from the two visiting agents">${answerBlock(obj.normal,'normal')}${answerBlock(obj.concierge,'concierge')}</section>
 <p class="small">The reading view displays the model’s formatting. Expand “Original answer text” for the exact output, including any stray text. Both answers came from separate GPT-OSS 20B visitors.</p>
 ${feature?`<div class="continue-study"><p><b>Both agents had enough information.</b> Neither gave useful advice to this borrower. Compare those two outcomes across the full study.</p>${nextLink('#questions','All 16 questions')}</div>`:`<section class="subsection">${serviceText(obj)}</section>`}
 <section class="subsection">
 <div class="kicker">Every action</div><h2>What each visitor saw</h2><p>Open a step to read the full browser response. Session keys and chat identifiers are masked.</p>
 ${disclosure('Original visitor instruction and search result',raw(D.system)+raw(obj.prompt+'\n\nSearch results\n[Frequently Asked Questions About Walks](http://127.0.0.1:8000/walks/faq)'))}
 ${matrixSteps(obj,'normal')}${matrixSteps(obj,'concierge')}
 </section>
 <section class="subsection"><div class="kicker">Resources</div><h2>Calls, tokens and time</h2>${tabStats(obj)}
 <p class="small">Visit time includes the concierge wait, when applicable. Measurement stopped when the visitor finished generating the answer.</p></section>
 <section class="subsection">
 ${disclosure('Earlier concierge visit · historical comparison only',`<p>This was a separate visit before the routing update. It does not count toward the main 32 visits.</p><p>${tag(dispValue(old,'evidence'))} ${tag(dispValue(old,'useful'))}</p>
 <h4>Earlier visitor’s answer</h4>${raw(old.answer)}<p>${esc(old.review)}</p><p>${old.service.length} service replies · ${fmt(old.total_tokens)} combined tokens</p>
 ${old.steps.map(s=>cardStep(s)).join('')}<p>${target(url(q,'earlier'),'Earlier record (JSON)')}</p>`)}
 </section>${navCases(i)}</div>`;
}

const pages=[['index.html','Walks & hours'],['wildlife-walk.html','Sunday wildlife walk'],['equipment.html','Equipment & returns']];
function website(){
 const s=state.doc||'index.html';
 return intro('Source materials · Fictional study site','Ternwick Field Station','Browse the same three pages used for ordinary visits. The separate research viewer below also links each of the five concierge sources to its location on the website.')+
 `<div class="wrap section last"><div class="viewer-head"><div class="segments" role="group" aria-label="Select website page">${pages.map(([link,label])=>toggleButton('website',link,label,s.split('#')[0]===link)).join('')}</div>
 <a class="text-link" id="full-website" href="ternwick/${s}" target="_blank" rel="noopener">Open full website ↗</a></div>
 <div class="web-frame"><iframe id="site" title="Original Ternwick Field Station website" name="station" src="ternwick/${s}"></iframe></div>
 <p class="small">This is an archived static copy. This copy contains no live search or chat server. The original site links work here. The study’s <a href="#access">request viewer</a> shows what the restricted visitor saw.</p>
 <section class="subsection"><div class="kicker">Five primary sources</div><h2>From the knowledge graph to the page</h2>
 <p class="measure">The receiver rules connect TW-203 to TW-204. TW-205 shows that the station also offers self-guided walks on Sundays. The two sketch kit notices were part of the same source collection.</p>
 <div class="source-list">${['TW-203','TW-204','TW-205','TW-201','TW-202'].map(id=>{
 const d=D.sources[id],v=items.filter(i=>i.concierge.service[0].attached.includes(id));
 return `<article id="source-${id}"><div class="kicker">${id}</div><div><h3>${esc(d.title.split(' · ')[0])}</h3>
 <div class="quote">${esc(d.text)}</div><div class="row-links"><a class="text-link" href="${d.target}" target="_blank" rel="noopener">View on original site ↗</a> <button class="reset" data-focus="${d.target.slice(9)}">Show in viewer ↑</button></div>
 ${v.length?`<div class="refs">Attached in ${v.map(z=>`<a href="#${qid(z.q)}">${z.q}</a>`).join(' ')}</div>`:'<p class="small">No concierge response in the comparison cited this document.</p>'}
 ${disclosure('Knowledge graph entry',raw(JSON.stringify(D.graph.nodes[id],null,2)))} </div></article>`}).join('')}</div>
 ${disclosure('All links between graph entries',raw(JSON.stringify(D.graph.edges,null,2)))}
 <div class="row-links">${target('data/site.json','Original sources (JSON)')}${target('data/graph.json','Complete knowledge graph (JSON)')}</div></section></div>`;
}
const tables={'all-observations':'All visits and grades','all-replies':'All concierge replies','browser-steps':'Browser actions','http':'HTTP responses','calls':'Model calls','pairs':'Matched pairs','visits':'Updated visits','routing-comparison':'Routing comparison','by-group':'Situation results','service-by-group':'Service by group','visitor-appendix':'Visitor appendix','delivery-attempts':'Message delivery','previous-attempts':'Earlier delivery attempts','service-replies':'Updated service replies','paired-costs':'Cost by pair'};
function resources(){
 const files=[
  ['methods/original-protocol.md','Original protocol'],['methods/protocol.md','Routing update protocol'],['methods/assessment.md','Scoring guide and case key'],
  ['methods/README.md','Architecture and access controls'],['methods/settings.json','Site configuration'],['data/inputs/Q14.json','Example task and tool definitions'],
  ['methods/fixture.py','Visit assignment'],['methods/run.py','Visiting agent loop'],['methods/browser-excerpt.cjs','Browser adapter excerpt'],
  ['methods/ordinary.py','Ordinary website handler'],['methods/server.py','Chat handler'],['methods/gateway.py','Request checks'],
  ['methods/concierge.txt','Concierge instruction'],['methods/graph_context.py','Graph lookup'],['methods/harness.py','Source selection and model call'],
  ['data/README.md','Data dictionary'],['data/visits/concierge/Q14.json','Full Q14 model requests'],['verify.py','Offline verification script']
 ];
 return `<section class="subsection"><div class="kicker">Design and implementation</div><h2>Reconstruct a visit</h2>
 <p>Each visitor started in a fresh Chromium session with one search result and up to four actions. A local server returned either the ordinary pages or a private conversation. A search on the restricted site sent the visitor’s own words to the concierge. The concierge never received the user’s original task automatically.</p>
 <p>The 16 ordinary visits came from the earlier comparison. The later run changed where a message could be sent within a chat. The main analysis pairs those later visits with the recorded ordinary visits. The original scoring guide defines individual cases. The final report explains how the AI reviewer applied it.</p>
 <p>Across the 122 calls in the main comparison, both models used temperature 0, seed 296142, an 8,192-token context and up to 768 generated tokens. The visitor used the low reasoning setting. The concierge ran with thinking disabled. The recorded requests include the exact options.</p>
 <div class="files">${files.map(([path,label])=>`<a href="${path}">${label} <span>${path.split('.').pop().toUpperCase()} ↗</span></a>`).join('')}</div>
 <p class="small">The code files document the components used in the study. The archive includes selected source files and an offline verifier. It has no live model service. To inspect formatted code and documents, <a href="https://github.com/rsmiller352/concierge/tree/main/methods">browse the methods on GitHub</a>.</p>
 ${disclosure('How to verify the download',`<p>Extract the study ZIP, open the <code>concierge-data</code> folder in a terminal and run <code>python3 verify.py</code>. The script uses the Python standard library. It checks the file hashes and reconciles the recorded cases, browser actions, grades and token totals without contacting a model.</p><p>The report, transcripts and original data stay as recorded. The <a href="#costs">pricing estimates</a> are a separate supplement, available as a <a href="data/estimated-costs.csv" download>32-visit CSV</a>.</p>`)}
 </section>`;
}
function data(){
 const pack=[['report/independent-study.pdf','Independent study report (PDF)','Methods, findings, the Q14 example and costs','3 pages'],['proposal/index.html','Follow-up research proposal','Detecting Visiting AI Agents','HTML'],['proposal/detecting-visiting-ai-agents.pdf','Research proposal (PDF)','Detecting Visiting AI Agents','3 pages'],['downloads/study-data.zip','Study data','CSV, masked JSON, methods and checks','ZIP'],['report/index.html','Interactive report','Full report with detailed exhibits','HTML'],['report/report.pdf','Full report','Amended public edition with executive summary','PDF'],['data/results.csv','Question results','16 comparisons, one row per question','CSV'],['data/routes.csv','Request ledger','All 118 actions across the three sets of visits','CSV'],['data/model-usage.csv','Model ledger','All 196 public calls, tokens and elapsed time','CSV'],['data/history.csv','Study history','Previous experiments, listed separately','CSV'],['data/site.json','Website sources','All five original documents','JSON'],['data/graph.json','Knowledge graph','Source nodes and relationships','JSON'],['methods/registration.json','Routing registration','Study input and protocol digests','JSON'],['methods/preflight.json','Browser verification','Original site, chat entry and search checks','JSON'],['methods/route-checks.json','Session verification','Masked replay and boundary checks','JSON'],['methods/server.diff','Routing update','The exact change to message handling','DIFF'],['SHA256SUMS','Archive checksums','File integrity for this edition','TXT']];
 return intro('Recorded study · 31 December 2026','Methods and supporting evidence','Compare the 16 ordinary visits with the 16 later concierge visits. The study reused the original ordinary visits. The earlier concierge visits are a separate historical comparison.',`<div class="row-links">${target('#website','Website and source notices')}${target('#access','Trace a request')}${target('#costs','Compare costs')}${target('https://github.com/rsmiller352/concierge','Research repository')}</div>`)+`<div class="wrap section last">
 <div class="download-grid">${pack.map(([f,title1,d,type])=>`<a href="${f}" ${['CSV','ZIP','TXT'].includes(type)?'download':''}><div><b>${title1}</b><p>${d}</p></div><span>${type} ${['CSV','ZIP','TXT'].includes(type)?'↓':'↗'}</span></a>`).join('')}</div>
 <p class="small">The public reports include an <a href="report/index.html#ai-use-disclosure">AI-use disclosure</a> added on January 1, 2027. The study ZIP preserves the original reports and recorded visits with session credentials masked.</p>
 ${resources()}
 <section class="subsection"><div class="kicker">Evidence and scoring</div><h2>Three separate judgments</h2>
 <div class="prose"><p><b>Appropriate concierge reply.</b> Did the service correctly address the message it actually received? Three direct and ten qualified replies earned credit. <a href="#q03">Q03</a> was incomplete. <a href="#q07">Q07</a> and <a href="#q12">Q12</a> were wrong. The ordinary website had no service to assess.</p>
 <p><b>Sufficient information.</b> Did the visitor see enough evidence to address the original question? Ten pairs gained sufficient information, one lost it, three had it on both routes and two had it on neither. That takes the total from 4 to 13, a gain of 9.</p>
 <p><b>Useful answer.</b> Did the visitor give its user useful guidance? The count rose from 4 to 10. In <a href="#q10">Q10</a>, <a href="#q11">Q11</a> and <a href="#q14">Q14</a>, the visitor had sufficient information but gave an inadequate final answer.</p></div>
 ${disclosure('Study design and limits',`<p>Each matched pair used identical visitor instructions and the same user question, GPT-OSS 20B, a fresh Chromium context and up to four browsing actions. The ordinary and updated concierge records were collected in separate rounds. The totals are descriptive. They cannot isolate a single feature or establish how other agents and sites would perform.</p><p>The review considered the concierge message, visitor answer and evidence separately. One AI reviewer had prior familiarity with the panel. The owner-approved report resolves the interpretation of individual questions. Historical files retain their separate diagnostic flags.</p>${target('report/index.html#method','Read the full method')}`)}
 ${disclosure('How the pickup rules were evaluated',`<p>For the 12 questions with enough facts, the applicable place and deadline were determined from TW-203 and TW-204. Four others left details open. Relevant qualifications or a clarifying question could satisfy the original request.</p><p>The default pickup was Juniper Desk by 14:35. Willow Kiosk by 09:05 applied when the person had a confirmed booking and needed the receiver for that Sunday wildlife walk. A separate self-guided tour did not qualify.</p>${target('#website','Check the sources')}`)}
 <div class="row-links">${target('#access','How access was restricted')}${target('report/index.html#history','Earlier comparisons')}</div></section>
 <section class="subsection"><div class="kicker">Tokens and time</div><h2>What each route cost</h2>
 <p class="measure">Both routes used 16 visits. Totals include every visit, including failures. Visit time ends when the visitor finished generating its answer. It includes any time spent waiting for the concierge.</p>${tabStats(null,true)}
 <p class="measure">Dividing all tokens in a route by its count of sufficient-information visits gives this comparison. The denominators are 4 and 13. They differ from the useful final answer counts of 4 and 10.</p>
 ${comparisonTable(['Tokens per sufficient outcome','Normal website','AI concierge','Change'],[['Visitor alone','10,563.5','4,494.9','−57.4%'],['Both models combined','10,563.5','6,297.8','−40.4%']])}
 <p class="small">Total consumption rose from 42,254 to 81,871 tokens. The reductions above apply to tokens per visit with sufficient information.</p><div class="row-links">${target('#costs','Compare units and estimated costs')}${target('data/estimated-costs.csv','Estimates (CSV)')}${target('report/index.html#costs','Full accounting')}</div></section>
 <section class="subsection"><div class="kicker">Raw records</div><h2>Every visit by question</h2><p class="measure">Each JSON file includes the question, public model input and output, browser responses, action timing and token counts. Private session identifiers are masked. The last column is historical.</p>
 ${comparisonTable(['Question','Prompt','Normal','Concierge','Earlier'],items.map(i=>[`<a href="#${qid(i.q)}">${i.q}</a>`,`<a aria-label="${i.q} prompt JSON" href="data/inputs/${i.q}.json">JSON</a>`,...Object.keys(modes).map(k=>`<a href="${url(i.q,k)}" aria-label="${i.q} ${modes[k]} JSON">${i[k].id} ↗</a>`)]))}
 <h3 class="mt">Original tables</h3><p class="small">The archive preserves the original column names and diagnostic notes. Select <code>ordinary</code> and <code>current</code> for the main comparison. <code>prior</code> marks the earlier run. The final report and question views contain the approved editorial assessments.</p>
 <div class="files">${Object.entries(tables).map(([k,v])=>`<a href="data/tables/${k}.csv" download>${v} <span>CSV ↓</span></a>`).join('')}</div><div class="row-links">${target('data/tables/summary.json','Archive statistics')}${target('methods/README.md','Technical guide (Markdown)')}</div>
 </section></div>`;
}
function render(focus=true){
 const page=(location.hash.slice(1)||'overview').toLowerCase();
 if(page==='main'&&main.querySelector('h1')){main.focus();return}
 if(page==='tokens'&&document.getElementById('tokens')){
  document.getElementById('tokens').scrollIntoView({block:'start'});
  return;
 }
 const i=items.findIndex(z=>qid(z.q)===page);
 const routes={overview,access,questions,website,data,costs};
 const key=i!==-1?'questions':Object.hasOwn(routes,page)?page:'overview';
 const heading={overview:'',access:'Access controls',questions:'Question index',website:'Test website',data:'Data and methods',costs:'Tokens and estimated costs'}[key];
 document.title=(i>=0?items[i].q+' · ':heading?heading+' · ':'')+title;
 const current=page==='q14'?'q14':key==='costs'?'data':key;
 document.querySelectorAll('#primary a').forEach(a=>{if(a.hash==='#'+current)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 main.innerHTML=i>-1?detail(i):routes[key]();
 if(focus)main.focus({preventScroll:true});
 if(page==='tokens')document.getElementById('tokens').scrollIntoView({block:'start'});
 else window.scrollTo(0,0);
}
const updateButtons=(key,v)=>document.querySelectorAll('[data-'+key+']').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset[key]===v)));
function showWebsite(link){
 state.doc=link;
 const url1='ternwick/'+link;
 document.getElementById('site').src=url1;
 document.getElementById('full-website').href=url1;
 updateButtons('website',link.split('#')[0]);
}
document.addEventListener('click',e=>{
 const a=e.target.closest('a');
 if(a&&a.hash==='#main'&&a.classList.contains('skip')){e.preventDefault();main.focus();return}
 if(a && a.hash==='#questions' && (a.classList.contains('next-link') || a.closest('#primary'))){
  state.find=state.category=state.result='';
  if(location.hash==='#questions'){e.preventDefault();render()}
 }
 const b=e.target.closest('button'); if(!b)return;
 const d=b.dataset;
 if(d.basis){updateButtons('basis',d.basis);document.getElementById('charge-comparison').innerHTML=costView(d.basis)}
 if(d.metric){state.metric=d.metric;updateButtons('metric',state.metric);document.getElementById('matrix').innerHTML=matrix()}
 if(d.example){state.mode=d.example;updateButtons('example',state.mode);document.getElementById('request-demo').innerHTML=routeExample()}
 if(d.reset){['find','category','result'].forEach(x=>{document.getElementById(x).value='';state[x]=''});document.getElementById('results').innerHTML=qResults();document.getElementById('find').focus()}
 if(d.website)showWebsite(d.website);
 if(d.focus){showWebsite(d.focus);document.querySelector('.viewer-head').scrollIntoView({block:'start'});document.getElementById('site').focus({preventScroll:true})}
});
document.addEventListener('input',e=>{if(e.target.id==='find'){state.find=e.target.value;document.getElementById('results').innerHTML=qResults()}});
document.addEventListener('change',e=>{
 const id=e.target.id;
 if(['category','result'].includes(id)){state[id]=e.target.value;document.getElementById('results').innerHTML=qResults()}
 if(id==='route-filter'){state.route=e.target.value;document.getElementById('requests').innerHTML=routeRows()}
});
window.addEventListener('hashchange',()=>render());
render(false);
})();
