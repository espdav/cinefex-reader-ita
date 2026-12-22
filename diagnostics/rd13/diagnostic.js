'use strict';
var $ = function(id){ return document.getElementById(id); };
var samples = [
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
function crc32(buf){
 var c=0xffffffff,bytes=new Uint8Array(buf),i,k;
 for(i=0;i<bytes.length;i++){c^=bytes[i];for(k=0;k<8;k++){c=(c>>>1)^((c&1)?0xedb88320:0);}}
 return (c^0xffffffff)>>>0;
}
function fmt(n){return n==null?'—':Number(n).toLocaleString('it-IT');}
function esc(s){
 return String(s==null?'':s).replace(/[&<>"']/g,function(c){
  return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];
 });
}
function now(){return window.performance&&performance.now?performance.now():new Date().getTime();}
function idb(){
 return new Promise(function(resolve,reject){
  if(!window.indexedDB){reject(new Error('IndexedDB non supportato'));return;}
  var q=indexedDB.open('cinefex-rd13-diagnostic',1);
  q.onupgradeneeded=function(){if(!q.result.objectStoreNames.contains('samples'))q.result.createObjectStore('samples');};
  q.onsuccess=function(){resolve(q.result);};
  q.onerror=function(){reject(q.error||new Error('Apertura IndexedDB fallita'));};
 });
}
function tx(db,mode,fn){
 return new Promise(function(resolve,reject){
  var t=db.transaction('samples',mode),s=t.objectStore('samples'),req;
  try{req=fn(s);}catch(e){reject(e);return;}
  t.oncomplete=function(){resolve(req?req.result:undefined);};
  t.onerror=function(){reject(t.error||new Error('Errore transazione IndexedDB'));};
  t.onabort=function(){reject(t.error||new Error('Transazione IndexedDB annullata'));};
 });
}
function imageLoad(url){
 return new Promise(function(resolve){
  var img=new Image(),start=now(),done=false;
  function finish(ok){
   if(done)return;done=true;
   resolve({ok:ok,ms:Math.round(now()-start),width:img.naturalWidth||0,height:img.naturalHeight||0});
  }
  img.onload=function(){
   if(img.decode){img.decode().then(function(){finish(true);},function(){finish(true);});}
   else finish(true);
  };
  img.onerror=function(){finish(false);};
  img.src=url;
 });
}
function fontLoad(url,name){
 if(!window.FontFace)return Promise.resolve({ok:false,detail:'FontFace non supportato'});
 try{
  var face=new FontFace('RD13_'+name.replace(/[^a-z0-9]/gi,''),'url("'+url+'")');
  return face.load().then(function(loaded){
   if(document.fonts&&document.fonts.add)document.fonts.add(loaded);
   return {ok:true,detail:'FontFace.load riuscito'};
  },function(e){return {ok:false,detail:e.message||String(e)};});
 }catch(e){return Promise.resolve({ok:false,detail:e.message||String(e)});}
}
function header(headers,name){
 if(!headers||!headers.get)return 'non leggibile';
 return headers.get(name)||'non esposto / assente';
}
function row(s){
 var tr=document.createElement('tr');
 var status=s.status==null?'—':'HTTP '+s.status+' · '+(s.type||'tipo n/d');
 var headers='Access-Control-Allow-Origin: '+esc(s.acao||'non leggibile da JS; verificare DevTools')+
  '<br>Cache-Control: '+esc(s.cacheControl||'—')+
  '<br>ETag: '+esc(s.etag||'—')+
  '<br>Accept-Ranges: '+esc(s.acceptRanges||'—')+
  '<br>Content-Range: '+esc(s.contentRange||'—')+
  '<br>Content-Length: '+esc(s.contentLength||'—');
 tr.innerHTML='<td><strong>'+esc(s.kind)+'</strong><br>'+esc(s.name)+'</td>'+
  '<td class="'+(s.cors?'good':'bad')+'">'+esc(s.cors?'OK':'ERRORE')+'<br>'+esc(s.error||status)+'</td>'+
  '<td>'+esc(s.redirected===true?'Sì':s.redirected===false?'No':'n/d')+'<br><code>'+esc(s.finalUrl||'—')+'</code></td>'+
  '<td>'+esc(s.mime||'—')+'<br>'+esc(s.actualBytes==null?'byte non leggibili':fmt(s.actualBytes)+' / '+fmt(s.bytes))+'</td>'+
  '<td>'+esc(s.crc==null?'—':('00000000'+s.crc.toString(16)).slice(-8))+' / '+esc(s.crcOk==null?'—':s.crcOk?'OK':'DIVERSO')+'<br>'+esc(s.visual||s.font||'')+'</td>'+
  '<td>'+headers+'</td><td>'+esc(s.ms==null?'—':s.ms+' ms')+'</td>';
 return tr;
}
function storageEstimate(){
 if(!navigator.storage||!navigator.storage.estimate)return Promise.resolve('Storage estimate non supportato');
 return navigator.storage.estimate().then(function(x){
  var free=(x.quota!=null&&x.usage!=null)?x.quota-x.usage:null;
  return 'Uso stimato: '+fmt(x.usage)+' byte · quota: '+fmt(x.quota)+' byte · disponibili stimati: '+fmt(free)+' byte';
 });
}
function readBlob(blob){
 return new Promise(function(resolve,reject){
  if(!window.FileReader){reject(new Error('FileReader non supportato'));return;}
  var reader=new FileReader();
  reader.onload=function(){resolve(reader.result);};
  reader.onerror=function(){reject(reader.error||new Error('Lettura Blob fallita'));};
  reader.readAsArrayBuffer(blob);
 });
}
function saveSample(item){
 return idb().then(function(db){
  return tx(db,'readwrite',function(store){
   return store.put({blob:item.blob,bytes:item.bytes,crc:item.crc,url:item.url,savedAt:new Date().toISOString()},'sample');
  }).then(function(){
   return tx(db,'readonly',function(store){return store.get('sample');});
  }).then(function(got){
   if(!got||!got.blob)throw new Error('Campione non ritrovato in IndexedDB');
   return readBlob(got.blob).then(function(back){
    var ok=back.byteLength===got.bytes&&crc32(back)===got.crc;
    db.close();
    return 'Scrittura/lettura IndexedDB: '+(ok?'OK':'NON COERENTE')+' · '+fmt(back.byteLength)+' byte · CRC32 '+(ok?'coerente':'diverso')+'. Campione conservato fino alla cancellazione manuale.';
   });
  },function(e){db.close();throw e;});
 });
}
function opaqueProbe(){
 if(!window.caches||!window.fetch)return Promise.resolve('Cache API opaque non supportata');
 var before='non disponibile',url=samples[0].url,cacheName='rd13-diagnostic-temporary';
 return storageEstimate().then(function(v){before=v;return caches.open(cacheName);}).then(function(cache){
  return fetch(url,{mode:'no-cors',credentials:'omit',cache:'no-store'}).then(function(res){
   var kind=res.type;
   return cache.put(url,res).then(function(){
    return cache.keys().then(function(keys){
     return caches.delete(cacheName).then(function(){
      return 'Risposta no-cors: '+kind+' · Cache.put: OK · voci: '+keys.length+' · cache temporanea cancellata. Prima: '+before;
     });
    });
   });
  });
 }).then(null,function(e){
  return caches.delete(cacheName).then(function(){return 'Cache opaque: errore '+(e.message||String(e))+'; cache temporanea eliminata.';},function(){return 'Cache opaque: errore '+(e.message||String(e));});
 });
}
function run(){
 if(!window.Promise||!window.fetch){
  $('summary').textContent='Browser non compatibile con questa diagnostica: servono Promise e Fetch. Il Reader non viene modificato né disabilitato.';
  return;
 }
 $('run').disabled=true;$('results').innerHTML='';$('progress').value=0;
 var secure=(typeof window.isSecureContext==='boolean')?(window.isSecureContext?'sì':'no'):'non esposto dal browser';
 var env=['Origine: '+location.origin,'Browser: '+navigator.userAgent,'Secure context: '+secure,'Connessione: '+(navigator.onLine?'online':'offline'),'Risorse testate: 8 immagini + 4 font','Sintassi dello script: compatibile ES5; API Fetch/Promise rilevate.'];
 $('environment').textContent=env.join('\n');
 var before='non disponibile',good=0,passed=[],i=0;
 storageEstimate().then(function(v){before=v;}).then(function(){
  function next(){
   if(i>=samples.length)return Promise.resolve();
   var s=samples[i],start=now(),out={},k;
   for(k in s)if(Object.prototype.hasOwnProperty.call(s,k))out[k]=s[k];
   out.cors=false;
   return fetch(s.url,{mode:'cors',credentials:'omit',cache:'no-store',redirect:'follow'}).then(function(res){
    out.status=res.status;out.type=res.type;out.redirected=!!res.redirected;out.finalUrl=res.url||'non esposto';
    out.mime=header(res.headers,'content-type');out.contentLength=header(res.headers,'content-length');
    out.cacheControl=header(res.headers,'cache-control');out.etag=header(res.headers,'etag');
    out.acceptRanges=header(res.headers,'accept-ranges');out.contentRange=header(res.headers,'content-range');
    out.acao=header(res.headers,'access-control-allow-origin');
    if(!res.ok)throw new Error('HTTP '+res.status);
    if(res.type==='opaque'||res.type==='opaqueredirect')throw new Error('Risposta opaque: byte non accessibili');
    return res.arrayBuffer().then(function(buf){
     out.actualBytes=buf.byteLength;out.crc=crc32(buf);out.crcOk=out.crc===s.crc;out.sizeOk=buf.byteLength===s.bytes;out.cors=true;good++;
     if(out.sizeOk&&out.crcOk&&s.kind.indexOf('Immagine')===0&&!passed.length){
      passed.push({url:s.url,bytes:buf.byteLength,crc:out.crc,blob:new Blob([buf],{type:out.mime||'application/octet-stream'})});
     }
    });
   }).then(null,function(e){out.error=e.message||String(e);}).then(function(){
    if(s.kind.indexOf('Immagine')===0){
     return imageLoad(s.url).then(function(v){out.visual=v.ok?'img.decode OK '+v.width+'×'+v.height:'img load/decode fallito';});
    }
    return fontLoad(s.url,s.name).then(function(v){out.font=v.ok?'OK':v.detail;});
   }).then(function(){
    out.ms=Math.round(now()-start);$('results').appendChild(row(out));i++;$('progress').value=i;
    $('summary').textContent='Test completati: '+i+'/12 · Fetch CORS riusciti: '+good+'/12. Nessun download massivo in corso.';
    return next();
   });
  }
  return next();
 }).then(function(){
  var saved=passed.length?saveSample(passed[0]).then(null,function(e){return 'Errore IndexedDB: '+(e.message||String(e));}):Promise.resolve('Non eseguito: nessuna immagine ha superato CORS + dimensione + CRC32.');
  return saved.then(function(idbResult){
   return opaqueProbe().then(function(opaque){
    return storageEstimate().then(function(after){
     $('storage').textContent='Persistenza: non richiesta automaticamente.\\nPrima: '+before+'\\nDopo: '+after+'\\n'+idbResult+'\\n'+opaque+'\\nLa quota opaque è indicativa: le stime possono aggiornarsi in ritardo e includere altre attività del sito. Per Access-Control-Allow-Origin, controllare anche la scheda Network degli strumenti sviluppatore: il browser può non esporre quell’header a JavaScript.';
     $('summary').textContent='Diagnostica terminata. Fetch CORS riusciti: '+good+'/12. Controllare separatamente byte, CRC32, caricamento visuale, font e header.';
    });
   });
  });
 }).then(function(){
  $('run').disabled=false;
 },function(e){
  $('summary').textContent='Errore diagnostica: '+(e.message||String(e));
  $('run').disabled=false;
 });
}
function requestPersist(){
 if(!navigator.storage||!navigator.storage.persist){
  $('storage').textContent='navigator.storage.persist() non è supportato da questo browser.';
  return;
 }
 if(!window.confirm('La persistenza chiede al browser di proteggere lo storage del sito dall’eliminazione automatica per pressione dello spazio. Il browser può negarla; non garantisce spazio illimitato né impedisce la cancellazione manuale. Vuoi inviare esplicitamente la richiesta?'))return;
 navigator.storage.persist().then(function(ok){
  $('storage').textContent='Richiesta navigator.storage.persist(): '+(ok?'CONCESSA':'NEGATA')+'. La concessione non garantisce spazio illimitato né impedisce la cancellazione manuale.';
 },function(e){
  $('storage').textContent='Richiesta di persistenza fallita: '+(e.message||String(e));
 });
}
function clearData(){
 if(!window.confirm('Cancellare il campione IndexedDB e i dati temporanei RD-13?'))return;
 var jobs=[];
 if(window.indexedDB)jobs.push(new Promise(function(resolve){
  var q=indexedDB.deleteDatabase('cinefex-rd13-diagnostic');
  q.onsuccess=q.onerror=q.onblocked=function(){resolve();};
 }));
 if(window.caches)jobs.push(caches.delete('rd13-diagnostic-temporary'));
 Promise.all(jobs).then(function(){
  $('storage').textContent='Dati di prova cancellati.';
 },function(e){$('storage').textContent='Errore cancellazione: '+(e.message||String(e));});
}
$('run').addEventListener('click',run);
$('persist').addEventListener('click',requestPersist);
$('clear').addEventListener('click',clearData);
(function restoreSample(){
 if(!window.Promise||!window.indexedDB)return;
 idb().then(function(db){
  return tx(db,'readonly',function(store){return store.get('sample');}).then(function(got){
   if(got)$('storage').textContent='Campione persistente trovato da una visita precedente: '+fmt(got.bytes)+' byte · CRC32 '+('00000000'+got.crc.toString(16)).slice(-8)+' · salvato '+got.savedAt+'.\\n'+ 'Controllo quota disponibile con il pulsante diagnostica.';
   db.close();
  });
 }).then(null,function(){});
}());