// lam.js VISOR SALIDA.png SALIDA.pdf : lámina comparativa del apartaestudio con cotas de los planos
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const[V,O,PDF]=process.argv.slice(2);const s=http.createServer((r,q)=>{const u=r.url.split('?')[0];const f=u==='/captura.html'?path.join(V,'../fuente/captura.html'):path.join(V,u);fs.readFile(f,(e,d)=>{q.writeHead(e?404:200,{'content-type':{'.js':'text/javascript','.html':'text/html','.json':'application/json'}[path.extname(f)]||'application/octet-stream'});q.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});let p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
// ventana del plano: x 3.4..6.7, y 6.6..15.0  => 200 px por metro
const X0=3.4,X1=6.7,Y0=6.6,Y1=15.0,K=200,W=Math.round((X1-X0)*K),H=Math.round((Y1-Y0)*K);
await p.goto(`http://localhost:${s.address().port}/captura.html?w=${W}&h=${H}`);await p.waitForFunction('window.listo',{timeout:60000});
const top=on=>p.evaluate(async([on,x,y,h])=>{await casa.propuesta(on);casa.ver('L1');const c=casa.camera;c.up.set(0,0,-1);const D=110;casa.mirar([x,y,D+2.25],[x,y,0],2*Math.atan(h/2/D)*180/Math.PI);c.near=50;c.updateProjectionMatrix();casa.render();return casa.renderer.domElement.toDataURL('image/jpeg',.93)},[on,(X0+X1)/2,(Y0+Y1)/2,Y1-Y0]);
const A=await top(false),B=await top(true);
const vis=await b.newPage();await vis.goto(`http://localhost:${s.address().port}/captura.html?w=960&h=640`);await vis.waitForFunction('window.listo',{timeout:60000});
const foto=(a,t)=>vis.evaluate(async([a,t])=>{await casa.propuesta(true);casa.ver();casa.mirar(a,t,80);casa.render();return casa.renderer.domElement.toDataURL('image/jpeg',.93)},[a,t]);
const F=[await foto([4.25,7.85,1.55],[5.5,9.9,1.0]),await foto([4.75,10.0,1.5],[4.75,11.9,1.05]),await foto([4.6,11.2,1.5],[6.1,10.4,1.1])];
const px=(x,y)=>[(x-X0)*K,(Y1-y)*K];
const h=(x0,x1,y,t)=>{const[a,c]=px(x0,y),[d]=px(x1,y);return`<path d="M${a} ${c}H${d}M${a} ${c-9}v18M${d} ${c-9}v18"/><text x="${(a+d)/2}" y="${c-11}">${t}</text>`};
const v=(x,y0,y1,t)=>{const[a,c]=px(x,y1),[,d]=px(x,y0);return`<path d="M${a} ${c}V${d}M${a-9} ${c}h18M${a-9} ${d}h18"/><text transform="translate(${a-11} ${(c+d)/2}) rotate(-90)">${t}</text>`};
const n=(x,y,t,u)=>{const[a,c]=px(x,y);const w=Math.max(t.length*17,(u||'').length*13)+26;return`<g class="n"><rect x="${a-w/2}" y="${c-27}" width="${w}" height="${u?62:38}"/><text x="${a}" y="${c}">${t}</text>${u?`<text class="u" x="${a}" y="${c+25}">${u}</text>`:''}</g>`};
const svg=(i,c)=>`<svg viewBox="-70 0 ${W+140} ${H}"><image href="${i}" width="${W}" height="${H}"/>${c}</svg>`;
const com=h(3.81,6.25,8.02,'2,44')+n(4.41,13.6,'Patio')+n(5.68,13.62,'Baño');
const ca=com+v(6.72,7.74,11.97,'4,23')+v(6.72,12.86,14.55,'1,69')+n(5.05,10.0,'Cuarto','10,9 m²');
const cb=n(4.41,13.6,'Patio')+n(5.68,13.62,'Baño')+h(3.81,6.25,11.0,'2,44')+v(6.72,7.74,9.80,'2,06')+v(6.72,9.88,11.97,'2,09')+v(6.72,12.86,14.55,'1,69')+n(4.95,8.5,'Cuarto','5,6 m²')+n(5.0,10.45,'Cocina','5,1 m²');
p=await b.newPage({viewport:{width:1400,height:990},deviceScaleFactor:2});
await p.setContent(`<html lang=es><style>@page{size:A3 landscape;margin:0}*{box-sizing:border-box;margin:0}body{width:1400px;height:990px;background:#fff;color:#1b1a18;font:17px/1.42 Overpass,Inter,Arial,sans-serif;padding:38px 44px;display:grid;grid-template-columns:350px 350px 1fr;gap:0 34px;grid-template-rows:auto 1fr;-webkit-print-color-adjust:exact}
header{grid-column:1/4;margin-bottom:18px}h1{font-size:34px;line-height:1.1}h2{font-size:22px;margin-bottom:8px}svg{width:100%;display:block;overflow:visible}svg image{filter:brightness(1.55)}svg path{stroke:#a8402b;stroke-width:3.5;fill:none}svg text{font-size:27px;font-weight:700;text-anchor:middle;fill:#a8402b;paint-order:stroke;stroke:#fff;stroke-width:7px}.n rect{fill:#fff}.n text{fill:#1b1a18;stroke:none}.n .u{font-size:22px;font-weight:400}
aside{display:grid;gap:12px;align-content:start}aside img{width:100%;height:178px;object-fit:cover;display:block}.g{display:grid;grid-template-columns:1fr 1fr;gap:12px}ul{padding-left:19px}li{margin-bottom:5px}</style>
<header><h1>Apartaestudio del piso 1: planos V3 y propuesta</h1><p>Casa Calvo Sur. Medidas en metros, tomadas del DWG del piso 1. Boceto para discutir, no es plano de obra.</p></header>
<section><h2>Planos V3</h2>${svg(A,ca)}</section><section><h2>Propuesta</h2>${svg(B,cb)}</section>
<aside><h2 style="margin:0">Qué cambia</h2><ul><li>Una división con ventana fija separa el cuarto de la cocina.</li><li>La cocina queda al fondo, junto al patio y cerca de las tuberías del baño.</li><li>Se abre una ventana de 0,72 × 0,95 m hacia el patio.</li><li>El baño, el patio, la escalera y los muros exteriores quedan igual.</li></ul><img src="${F[1]}"><div class="g"><img src="${F[0]}"><img src="${F[2]}"></div>
<h2 style="margin:0">Para revisar con arquitectos e ingenieros</h2><ul><li>Si el muro del patio permite abrir la ventana.</li><li>Agua, desagüe, gas y salida de la campana.</li><li>El cuarto no tiene ventana directa: recibe luz por la división.</li></ul></aside>`);
await p.waitForTimeout(400);console.log(await p.evaluate(()=>[document.documentElement.scrollHeight,...[...document.body.children].map(e=>Math.round(e.getBoundingClientRect().bottom))].join()));await p.screenshot({path:O});await p.pdf({path:PDF,width:'1400px',height:'990px',printBackground:true});await b.close();s.close()})()
