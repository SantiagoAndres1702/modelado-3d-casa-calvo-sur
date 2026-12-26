// node capturar.js DIR_VISOR SALIDA ANCHO ALTO tiempos(t1,t2,..) | FPS:parte/partes
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const[V,OUT,W,H,q]=process.argv.slice(2);fs.mkdirSync(OUT,{recursive:true});
const ty={'.js':'text/javascript','.html':'text/html','.json':'application/json','.jpg':'image/jpeg'};
const srv=http.createServer((r,s)=>{const u=decodeURIComponent(r.url.split('?')[0]);const f=u==='/captura.html'?path.join(__dirname,'captura.html'):path.join(V,u);fs.readFile(f,(e,d)=>{s.writeHead(e?404:200,{'content-type':ty[path.extname(f)]||'application/octet-stream'});s.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto(`http://localhost:${srv.address().port}/captura.html?w=${W}&h=${H}`);await p.waitForFunction('window.listo',{timeout:60000});
let L;if(q.includes(':')){const[f,r]=q.split(':'),[i,n]=r.split('/').map(Number);const D=await p.evaluate('DUR'),T=Math.round(D*f);L=[];for(let k=Math.floor(T*i/n);k<Math.floor(T*(i+1)/n);k++)L.push([k/f,String(k).padStart(5,'0')])}else L=q.split(',').map((t,i)=>[+t,String(i).padStart(3,'0')]);
const t0=Date.now();for(const[t,n]of L){const o=`${OUT}/${n}.jpg`;if(q.includes(':')&&fs.existsSync(o))continue;fs.writeFileSync(o+'.tmp',Buffer.from(await p.evaluate(t=>cuadro(t),t),'base64'));fs.renameSync(o+'.tmp',o)}
console.log(L.length,'cuadros',(Date.now()-t0)/1000,'s');await b.close();srv.close()})()
