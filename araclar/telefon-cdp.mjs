const expr=process.argv[2];
const list=await (await fetch('http://127.0.0.1:9333/json')).json();
const p=list.find(x=>/appassets|index\.html|file:|localhost/.test(x.url) && !/doubleclick|googleads/.test(x.url));
if(!p){ console.log(list.map(x=>x.url).join('\n')); process.exit(); }
const ws=new WebSocket(p.webSocketDebuggerUrl);
ws.onopen=()=>ws.send(JSON.stringify({id:1,method:'Runtime.evaluate',params:{expression:expr,awaitPromise:true,returnByValue:true}}));
ws.onmessage=m=>{ const d=JSON.parse(m.data); if(d.id===1){ console.log(JSON.stringify(d.result.result.value ?? d.result, null, 1)); ws.close(); } };
