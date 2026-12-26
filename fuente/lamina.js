// node lamina.js VISOR SALIDA.png SALIDA.pdf PISO(1|3) : lámina comparativa con cotas de los planos
const CFG={1:{titulo:'Apartaestudio del piso 1: planos V3 y propuesta',X0:3.4,X1:6.7,Y0:6.6,Y1:15.0,K:200,
 fotos:[[[4.25,7.85,1.55],[5.5,9.9,1.0]],[[4.75,10.0,1.5],[4.75,11.9,1.05]],[[4.6,11.2,1.5],[6.1,10.4,1.1]]],
 a:({h,v,n})=>h(3.81,6.25,8.02,'2,44')+n(4.41,13.6,'Patio')+n(5.68,13.62,'Baño')+v(6.72,7.74,11.97,'4,23')+v(6.72,12.86,14.55,'1,69')+n(5.05,10.0,'Cuarto','10,9 m²'),
 b:({h,v,n})=>n(4.41,13.6,'Patio')+n(5.68,13.62,'Baño')+h(3.81,6.25,11.0,'2,44')+v(6.72,7.74,9.80,'2,06')+v(6.72,9.88,11.97,'2,09')+v(6.72,12.86,14.55,'1,69')+n(4.95,8.5,'Cuarto','5,6 m²')+n(5.0,10.45,'Cocina','5,1 m²'),
 cambia:['Una división con ventana fija separa el cuarto de la cocina.','La cocina queda al fondo, junto al patio y cerca de las tuberías del baño.','Se abre una ventana de 0,72 × 0,95 m hacia el patio.','El baño, el patio, la escalera y los muros exteriores quedan igual.'],
 revisar:['Si el muro del patio permite abrir la ventana.','Agua, desagüe, gas y salida de la campana.','El cuarto no tiene ventana directa: recibe luz por la división.']},
3:{titulo:'Apartamento del frente, piso 3: planos V3 y propuesta',X0:-.1,X1:4.7,Y0:-.95,Y1:11.5,K:135,
 fotos:[[[3.2,9.1,6.4],[1.4,10.9,5.4]],[[2.25,4.2,6.4],[.7,2.6,5.4]],[[2.3,8.55,6.4],[1.7,7.2,5.6]]],
 a:({h,v,n})=>v(-.12,2.18,3.82,'1,64')+v(-.12,3.97,6.27,'2,29')+v(-.12,6.42,7.51,'1,09')+v(-.12,7.66,8.75,'1,09')+v(-.12,8.9,11.28,'2,38')+h(.15,2.02,3.6,'1,87')+h(.15,2.02,5.9,'1,87')+h(2.32,3.5,8.0,'1,18')+h(.15,3.5,9.25,'3,35')+n(1.05,2.75,'Estudio','3,1 m²')+n(1.1,5.1,'Hab. 2','4,3 m²')+n(1.1,7.0,'Baño')+n(1.2,8.25,'Baño')+n(1.9,10.2,'Hab. 1','8,0 m²')+n(1.6,.5,'Cocina'),
 b:({h,v,n})=>v(-.12,2.18,4.51,'2,33')+v(-.12,4.61,6.94,'2,33')+v(-.12,7.04,8.75,'1,71')+v(-.12,8.9,11.28,'2,38')+h(.15,2.45,4.25,'2,30')+h(.15,2.45,4.8,'2,30')+h(2.55,3.5,6.4,'0,95')+h(.15,1.25,7.3,'1,10')+h(1.35,2.45,7.3,'1,10')+h(.15,3.5,9.25,'3,35')+n(1.3,3.3,'Cuarto 1','5,4 m²')+n(1.3,5.8,'Cuarto 2','5,4 m²')+n(.7,8.15,'Baño','ppal.')+n(1.9,8.15,'Baño','social')+n(1.9,10.2,'Cuarto principal','8,0 m²')+n(1.6,.5,'Cocina'),
 cambia:['El estudio pasa a ser un cuarto: 3,1 a 5,4 m². El otro cuarto sube de 4,3 a 5,4 m².','Los dos baños quedan lado a lado y comparten el muro de tuberías.','El pasillo queda de 0,95 m.','Seis claraboyas que se abren dan luz y aire a cuartos, baños y pasillo.','Cocina, balcón, sala y apartamento de atrás quedan igual.'],
 revisar:['Claraboyas en la placa de cubierta.','Desagües: los baños se corren y deben coincidir con los bajantes.','Peso y tipo de los muros nuevos, dibujados de 10 cm.','Área mínima por cuarto y ventilación según la norma local.']}};
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const[V,O,PDF,NUM]=process.argv.slice(2);const s=http.createServer((r,q)=>{const u=r.url.split('?')[0];const f=u==='/captura.html'?path.join(V,'../fuente/captura.html'):path.join(V,u);fs.readFile(f,(e,d)=>{q.writeHead(e?404:200,{'content-type':{'.js':'text/javascript','.html':'text/html','.json':'application/json'}[path.extname(f)]||'application/octet-stream'});q.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});let p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
const C=CFG[NUM],{X0,X1,Y0,Y1,K}=C,W=Math.round((X1-X0)*K),H=Math.round((Y1-Y0)*K),Z=(NUM-1)*2.4;
await p.goto(`http://localhost:${s.address().port}/captura.html?w=${W}&h=${H}`);await p.waitForFunction('window.listo',{timeout:60000});
const top=on=>p.evaluate(async([on,x,y,h,Z,L])=>{await casa.propuesta(on);casa.ver(L);const c=casa.camera;c.up.set(0,0,-1);const D=110;casa.mirar([x,y,Z+D+2.25],[x,y,Z],2*Math.atan(h/2/D)*180/Math.PI);c.near=50;c.updateProjectionMatrix();casa.render();return casa.renderer.domElement.toDataURL('image/jpeg',.93)},[on,(X0+X1)/2,(Y0+Y1)/2,Y1-Y0,Z,'L'+NUM]);
const A=await top(false),B=await top(true);
const vis=await b.newPage();await vis.goto(`http://localhost:${s.address().port}/captura.html?w=960&h=640`);await vis.waitForFunction('window.listo',{timeout:60000});
const F=[];for(const[a,t]of C.fotos)F.push(await vis.evaluate(async([a,t])=>{await casa.propuesta(true);casa.ver();casa.mirar(a,t,80);casa.render();return casa.renderer.domElement.toDataURL('image/jpeg',.93)},[a,t]));
const px=(x,y)=>[(x-X0)*K,(Y1-y)*K];
const h=(x0,x1,y,t)=>{const[a,c]=px(x0,y),[d]=px(x1,y);return`<path d="M${a} ${c}H${d}M${a} ${c-9}v18M${d} ${c-9}v18"/><text x="${(a+d)/2}" y="${c-11}">${t}</text>`};
const v=(x,y0,y1,t)=>{const[a,c]=px(x,y1),[,d]=px(x,y0);return`<path d="M${a} ${c}V${d}M${a-9} ${c}h18M${a-9} ${d}h18"/><text transform="translate(${a-11} ${(c+d)/2}) rotate(-90)">${t}</text>`};
const n=(x,y,t,u)=>{const[a,c]=px(x,y);const w=Math.max(t.length*17,(u||'').length*13)+26;return`<g class="n"><rect x="${a-w/2}" y="${c-27}" width="${w}" height="${u?62:38}"/><text x="${a}" y="${c}">${t}</text>${u?`<text class="u" x="${a}" y="${c+25}">${u}</text>`:''}</g>`};
const svg=(i,c)=>`<svg viewBox="-70 0 ${W+140} ${H}"><image href="${i}" width="${W}" height="${H}"/>${c}</svg>`;
const ca=C.a({h,v,n}),cb=C.b({h,v,n}),li=l=>'<ul>'+l.map(t=>`<li>${t}</li>`).join('')+'</ul>';
p=await b.newPage({viewport:{width:1400,height:990},deviceScaleFactor:2});
await p.setContent(`<html lang=es><style>@page{size:A3 landscape;margin:0}*{box-sizing:border-box;margin:0}body{width:1400px;height:990px;background:#fff;color:#1b1a18;font:17px/1.42 Overpass,Inter,Arial,sans-serif;padding:38px 44px;display:grid;grid-template-columns:350px 350px 1fr;gap:0 34px;grid-template-rows:auto 1fr;-webkit-print-color-adjust:exact}
header{grid-column:1/4;margin-bottom:18px}h1{font-size:34px;line-height:1.1}h2{font-size:22px;margin-bottom:8px}svg{width:100%;display:block;overflow:visible}svg image{filter:brightness(${NUM==1?1.55:1.2})}svg path{stroke:#a8402b;stroke-width:3.5;fill:none}svg text{font-size:27px;font-weight:700;text-anchor:middle;fill:#a8402b;paint-order:stroke;stroke:#fff;stroke-width:7px}.n rect{fill:#fff}.n text{fill:#1b1a18;stroke:none}.n .u{font-size:22px;font-weight:400}
aside{display:grid;gap:12px;align-content:start}aside img{width:100%;height:165px;object-fit:cover;display:block}.g{display:grid;grid-template-columns:1fr 1fr;gap:12px}ul{padding-left:19px}li{margin-bottom:5px}</style>
<header><h1>${C.titulo}</h1><p>Casa Calvo Sur. Medidas en metros, tomadas del DWG del piso ${NUM}. Boceto para discutir, no es plano de obra.</p></header>
<section><h2>Planos V3</h2>${svg(A,ca)}</section><section><h2>Propuesta</h2>${svg(B,cb)}</section>
<aside><h2 style="margin:0">Qué cambia</h2>${li(C.cambia)}<img src="${F[1]}"><div class="g"><img src="${F[0]}"><img src="${F[2]}"></div>
<h2 style="margin:0">Para revisar con arquitectos e ingenieros</h2>${li(C.revisar)}</aside>`);
await p.waitForTimeout(400);console.log(await p.evaluate(()=>[document.documentElement.scrollHeight,...[...document.body.children].map(e=>Math.round(e.getBoundingClientRect().bottom))].join()));await p.screenshot({path:O});await p.pdf({path:PDF,width:'1400px',height:'990px',printBackground:true});await b.close();s.close()})()
