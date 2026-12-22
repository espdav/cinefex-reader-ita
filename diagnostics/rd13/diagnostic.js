'use strict';
const $=id=>document.getElementById(id);
const samples=[
{kind:'Immagine PNG',name:'Cinefex-1-p33-img01.png',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p33-img01.png',bytes:19041,crc:3377411731},
{kind:'Immagine PNG',name:'Cinefex-1-p38-img01.png',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p38-img01.png',bytes:15984,crc:168329895},
{kind:'Immagine PNG',name:'Cinefex-1-p54-img01.png',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p54-img01.png',bytes:18280,crc:581657801},
{kind:'Immagine JPG',name:'Cinefex-1-p67-img02.jpg',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p67-img02.jpg',bytes:61690,crc:2557598241},
{kind:'Immagine JPG',name:'Cinefex-1-p67-img01.jpg',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p67-img01.jpg',bytes:73913,crc:2825363923},
{kind:'Immagine JPG',name:'Cinefex-1-p37-img01.jpg',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p37-img01.jpg',bytes:408548,crc:2406535977},
{kind:'Immagine PNG',name:'Cinefex-1-p56-img01.png',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p56-img01.png',bytes:230548,crc:2237030995},
{kind:'Immagine JPG',name:'Cinefex-1-p58-img01.jpg',url:'https://archive.org/download/CineFex_1980/CineFex%201980%20No%20001.zip/images%2FCinefex-1-p58-img01.jpg',bytes:833649,crc:1794376307},
{kind:'Font OTF',name:'GillSans.otf',url:'https://archive.org/download/cinefex_2021/CineFex%202021%20No%20172.zip/fonts%2FGillSans.otf',bytes:31480,crc:2037104979},
{kind:'Font OTF',name:'GillSans-Italic.otf',url:'https://archive.org/download/cinefex_2021/CineFex%202021%20No%20172.zip/fonts%2FGillSans-Italic.otf',bytes:31392,crc:2006137},
{kind:'Font OTF',name:'Benguiat-Book.otf',url:'https://archive.org/download/cinefex_2021/CineFex%202021%20No%20172.zip/fonts%2FBenguiat-Book.otf',bytes:39436,crc:3352200089},
{kind:'Font OTF',name:'Benguiat-BookItalic.otf',url:'https://archive.org/download/cinefex_2021/CineFex%202021%20No%20172.zip/fonts%2FBenguiat-BookItalic.otf',bytes:44092,crc:4078390195}
];
function crc32(buf){let c=0xffffffff;for(const b of new Uint8Array(buf)){c^=b;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0);}return (c^0xffffffff)>>>0;}
function fmt(n){return n==null?'—':Number(n).toLocaleString('it-IT');}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function idb(){return new Promise((resolve,reject)=>{const q=indexedDB.open('cinefex-rd13-diagnostic',1);q.onupgradeneeded=()=>q.result.createObjectStore('samples');q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error);});}
function tx(db,mode,fn){return new Promise((resolve,reject)=>{const t=db.transaction('samples',mode),s=t.objectStore('samples');let req;try{req=fn(s);}catch(e){reject(e);return;}t.oncomplete=()=>resolve(req?.result);t.onerror=()=>reject(t.error);t.onabort=()=>reject(t.error||new Error('Transazione annullata'));});}
async function imageLoad(url){return new Promise(resolve=>{const img=new Image();const start=performance.now();const done=ok=>resolve({ok,ms:Math.round(performance.now()-start),width:img.naturalWidth,height:img.naturalHeight});img.onload=()=>{if(img.decode)img.decode().then(()=>done(true)).catch(()=>done(true));else done(true);};img.onerror=()=>done(false);img.src=url;});}
async function fontLoad(url,name){if(!('FontFace'in window))return {ok:false,detail:'FontFace non supportato'};try{const face=new FontFace('RD13_'+name.replace(/[^a-z0-9]/gi,''), 'url("'+url+'")');await face.load();document.fonts.add(face);return {ok:true,detail:'FontFace.load riuscito'};}catch(e){return {ok:false,detail:e.message||String(e)};}}
function row(s){const tr=document.createElement('tr');tr.innerHTML='<td><strong>'+esc(s.kind)+'</strong><br>'+esc(s.name)+'</td><td class="'+(s.cors?'good':'bad')+'">'+esc(s.cors?'OK':'ERRORE')+'<br>'+esc(s.error||('HTTP '+s.status+' · '+s.type))+'</td><td>'+esc(s.redirected?'Sì':'No')+'<br><code>'+esc(s.finalUrl||'—')+'</code></td><td>'+esc(s.mime||'—')+'<br>'+esc(s.actualBytes==null?'byte non leggibili':fmt(s.actualBytes)+' / '+fmt(s.bytes))+'</td><td>'+esc(s.crc==null?'—':s.crc.toString(16).padStart(8,'0'))+' / '+esc(s.crcOk==null?'—':s.crcOk?'OK':'DIVERSO')+'<br>'+esc(s.visual||s.font||'')+'</td><td>'+esc(s.ms==null?'—':s.ms+' ms')+'</td>';return tr;}
async function storageEstimate(){if(!navigator.storage?.estimate)return 'Storage estimate non supportato';const x=await navigator.storage.estimate();return 'Uso stimato: '+fmt(x.usage)+' byte · quota: '+fmt(x.quota)+' byte · disponibili stimati: '+fmt(x.quota!=null&&x.usage!=null?x.quota-x.usage:null)+' byte';}
async function run(){
$('run').disabled=true;$('results').replaceChildren();$('progress').value=0;
const env=['Origine: '+location.origin,'Browser: '+navigator.userAgent,'Secure context: '+(isSecureContext?'sì':'no'),'Connessione: '+(navigator.onLine?'online':'offline'),'Risorse testate: 8 immagini + 4 font'];
$('environment').textContent=env.join('\n');
let persist='non disponibile';if(navigator.storage?.persist){try{persist=await navigator.storage.persist()?'concesso':'negato';}catch(e){persist='errore: '+e.message;}}
const before=await storageEstimate().catch(e=>e.message);
let good=0,bytesOk=[];
for(let i=0;i<samples.length;i++){
 const s=samples[i],start=performance.now(),out={...s,cors:false};
 try{
  const res=await fetch(s.url,{mode:'cors',credentials:'omit',cache:'no-store',redirect:'follow'});
  out.status=res.status;out.type=res.type;out.redirected=res.redirected;out.finalUrl=res.url;out.mime=res.headers.get('content-type');out.contentLength=res.headers.get('content-length');
  if(!res.ok)throw new Error('HTTP '+res.status);
  if(res.type==='opaque'||res.type==='opaqueredirect')throw new Error('Risposta opaque: byte non accessibili');
  const buf=await res.arrayBuffer();out.actualBytes=buf.byteLength;out.crc=crc32(buf);out.crcOk=out.crc===s.crc;out.sizeOk=buf.byteLength===s.bytes;out.cors=true;good++;
  if(out.sizeOk&&out.crcOk&&s.kind.startsWith('Immagine')&&!bytesOk.length)bytesOk.push({url:s.url,name:s.name,bytes:buf.byteLength,crc:out.crc,blob:new Blob([buf],{type:out.mime||'application/octet-stream'})});
 }catch(e){out.error=e.message||String(e);}
 if(s.kind.startsWith('Immagine')){const v=await imageLoad(s.url);out.visual=v.ok?'img.decode OK '+v.width+'×'+v.height:'img load/decode fallito';}
 else {const f=await fontLoad(s.url,s.name);out.font=f.ok?'OK':f.detail;}
 out.ms=Math.round(performance.now()-start);$('results').append(row(out));$('progress').value=i+1;
 $('summary').textContent='Test completati: '+(i+1)+'/12 · Fetch CORS riusciti: '+good+'/12. Nessun download massivo in corso.';
}
let idbResult='IndexedDB non disponibile';if(bytesOk.length){try{const db=await idb();const item=bytesOk[0];await tx(db,'readwrite',s=>s.put({blob:item.blob,bytes:item.bytes,crc:item.crc,url:item.url,savedAt:new Date().toISOString()},'sample'));const got=await tx(db,'readonly',s=>s.get('sample'));const back=await got.blob.arrayBuffer();idbResult='Scrittura/lettura IndexedDB: OK · '+fmt(back.byteLength)+' byte · CRC32 '+(crc32(back)===got.crc?'coerente':'NON COERENTE')+'. Campione conservato fino alla cancellazione manuale.';db.close();}catch(e){idbResult='Errore IndexedDB: '+e.message;}}
else idbResult='Non eseguito: nessuna immagine ha superato CORS + dimensione + CRC32.';
let opaque='Cache opaque non testabile';if('caches'in window){try{const c=await caches.open('rd13-diagnostic-temporary');const u=samples[0].url;const res=await fetch(u,{mode:'no-cors',credentials:'omit',cache:'no-store'});opaque='Risposta no-cors: '+res.type+' · status '+res.status+'; ';await c.put(u,res);opaque+='Cache.put: OK; ';const keys=await c.keys();opaque+='voci temporanee: '+keys.length;await caches.delete('rd13-diagnostic-temporary');opaque+='; cache temporanea cancellata.';}catch(e){await caches.delete('rd13-diagnostic-temporary').catch(()=>{});opaque='Cache opaque: errore '+e.message;}}
const after=await storageEstimate().catch(e=>e.message);
$('storage').textContent='navigator.storage.persist(): '+persist+'\nPrima: '+before+'\nDopo: '+after+'\n'+idbResult+'\n'+opaque+'\nLa quota opaque è difficile da attribuire con precisione: la stima può aggiornarsi in ritardo e include altre attività del sito.';
$('summary').textContent='Diagnostica terminata. Fetch CORS riusciti: '+good+'/12. Controllare i dettagli per distinguere caricamento visuale, accesso ai byte, integrità e FontFace.';
$('run').disabled=false;
}
$('run').addEventListener('click',()=>run().catch(e=>{$('summary').textContent='Errore diagnostica: '+e.message;$('run').disabled=false;}));
$('clear').addEventListener('click',async()=>{if(!confirm('Cancellare il campione IndexedDB e i dati temporanei RD-13?'))return;await new Promise(resolve=>{const q=indexedDB.deleteDatabase('cinefex-rd13-diagnostic');q.onsuccess=q.onerror=q.onblocked=()=>resolve();});await caches.delete('rd13-diagnostic-temporary').catch(()=>{});$('storage').textContent='Dati di prova cancellati.';});
(async()=>{try{const db=await idb();const got=await tx(db,'readonly',s=>s.get('sample'));if(got){$('storage').textContent='Campione persistente trovato da una visita precedente: '+fmt(got.bytes)+' byte · CRC32 '+got.crc.toString(16)+' · salvato '+got.savedAt+'.\n'+await storageEstimate();}db.close();}catch(e){}})();
