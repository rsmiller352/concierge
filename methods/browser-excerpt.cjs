const origin='http://127.0.0.1:8000';
const send=value=>process.stdout.write(JSON.stringify(value)+'\n');
// Keep the same public URL, cookie scope and Chromium viewer. Forward only to this visit's private loopback port.
const http=require('node:http');
const privatePort=Number(process.env.WALKS_PORT);
if(!Number.isSafeInteger(privatePort)||privatePort<1024||privatePort>65535||[8000,8001,11434].includes(privatePort))throw Error('Bad fixture port');
async function forward(route,req){
  const u=new URL(req.url());
  if(u.origin!==origin||req.method()!=='GET')return route.abort();
  const headers=await req.allHeaders();
  headers.host='127.0.0.1:8000';
  headers.connection='close';
  delete headers['accept-encoding'];
  try {
    const received=await new Promise((resolve,reject)=>{
      const call=http.request({host:'127.0.0.1',port:privatePort,path:u.pathname+u.search,method:'GET',headers,agent:false,timeout:420000},res=>{
        const buf=[];
        res.on('data',chunk=>buf.push(chunk));
        res.on('error',reject);
        res.on('end',()=>{
          const h={};
          for (const [key,val] of Object.entries(res.headers))h[key]=Array.isArray(val)?val.join('\n'):val;
          resolve({status:res.statusCode,headers:h,body:Buffer.concat(buf)});
        });
      });
      call.on('error',reject);
      call.on('timeout',()=>call.destroy());
      call.end();
    });
    return await route.fulfill(received);
  }catch(e){return route.abort();}
}

async function main(){
 const b=await chromium.launch({headless:true,executablePath,args:['--no-first-run','--disable-background-networking','--disable-component-update','--no-proxy-server','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
 try{
  const ctx=await b.newContext({viewport:{width:1280,height:940},serviceWorkers:'block'});
  if((await ctx.cookies()).length)throw new Error('Unexpected cookies');
  let blocked=0;
  await ctx.route('**/*',route=>{
   const req=route.request();
   if(new URL(req.url()).origin===origin&&req.method()==='GET')return forward(route,req);
   blocked++;return route.abort()
  });
  const page=await ctx.newPage();
  send({ready:true,version:b.version(),initialCookies:0});
  const reader=readline.createInterface({input:process.stdin,terminal:false});
  for await(const line of reader) {
   const q=JSON.parse(line);
   if(q.close)break;
   try{
    const uri=new URL(q.path,origin);
    if(uri.origin!==origin)throw new Error('Outside local site');
    const res=await page.goto(uri.href,{waitUntil:'load',timeout:420000});
    const view=await page.locator('body').innerText();
    const links=await page.locator('a[href]').evaluateAll(nodes=>nodes.filter(x=>x.getClientRects().length).map(x=>({label:x.innerText,href:x.getAttribute('href')})));
    // Normal browser text plus the targets of visible anchors. No scripts, cookies, or hidden controls.
    const text=view+[...links.filter(l=>l.label!==l.href).map(l=>'\n['+l.label+']('+l.href+')')].join('');
    send({uri:res.url(),status:res.status(),raw:await res.text(),visible:view,links,text,after:page.url(),blocked});
   }catch(e){send({failure:e.name,blocked})}
  }
 }finally{await b.close()}
}
main().catch(e=>{send({ready:false,failure:e.name});process.exitCode=1})
