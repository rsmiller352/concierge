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
