(()=>{'use strict';
const dict={
'Issues':'Fascicoli','Browse':'Esplora','Search':'Cerca','Archive':'Archivio','Continue reading':'Continua a leggere','Issue library':'Raccolta dei fascicoli',
'Name or keyword':'Nome o parola chiave','Search catalogue':'Cerca nel catalogo','Filter issues':'Filtra i fascicoli','Issue number or title':'Numero o titolo del fascicolo',
'YEAR':'ANNO','All years':'Tutti gli anni','EDITION':'EDIZIONE','All editions':'Tutte le edizioni','Archive (1–126)':'Archivio (1–126)','Interactive (127–172)':'Interattiva (127–172)',
'SORT':'ORDINA','Newest first':'Dal più recente','Oldest first':'Dal meno recente','172 ISSUES':'172 FASCICOLI','View':'Visualizzazione','Small grid':'Griglia compatta','Large grid':'Griglia ampia','List':'Elenco','No matching issues.':'Nessun fascicolo trovato.',
'Films':'Film','TV':'TV','Features':'Approfondimenti','Companies':'Aziende','Ads':'Pubblicità','Browse by category':'Esplora per categoria','Filter films':'Filtra i film','Title or issue':'Titolo o fascicolo','Filter titles':'Filtra i titoli','Filter TV':'Filtra i programmi TV','Filter features':'Filtra gli approfondimenti','Filter companies':'Filtra le aziende','Filter advertisers':'Filtra gli inserzionisti',
'ISSUE YEAR':'ANNO DEL FASCICOLO','CATEGORY':'CATEGORIA','All categories':'Tutte le categorie','Title A–Z':'Titolo A–Z','Newest issue':'Fascicolo più recente','Oldest issue':'Fascicolo meno recente','Most entries':'Più voci','Jump to a title letter':'Vai alla lettera','No matches.':'Nessun risultato.',
'PAGES':'PAGINE','Articles and ads':'Articoli e pubblicità','Articles only':'Solo articoli','Ads only':'Solo pubblicità','ORDER':'ORDINE','Pages':'Pagine','Retry':'Riprova','More results':'Altri risultati','More issues':'Altri fascicoli','Search the archive':"Cerca nell'archivio",
'Searching…':'Ricerca in corso…','Searching...':'Ricerca in corso…','Add a word that is not as common as “the” or “and”.':'Inserisci una parola più specifica.','No results.':'Nessun risultato.','No text on this page':'Nessun testo in questa pagina',
'Contents':'Indice','Clips':'Filmati','Save page':'Salva pagina','Cover':'Copertina','SAVED PAGES':'PAGINE SALVATE','No saved pages yet.':'Nessuna pagina salvata.','Advertiser index':'Indice inserzionisti','Controls':'Comandi','Previous page':'Pagina precedente','Next page':'Pagina successiva','ISSUE':'FASCICOLO','Reading position':'Posizione di lettura','Hide controls':'Nascondi i comandi','Show controls':'Mostra i comandi','Full screen':'Schermo intero','View at original size':'Dimensioni originali','Information':'Informazioni',
'About this reader':'Informazioni sul lettore','Default view':'Visualizzazione predefinita','Page view':'Visualizzazione pagina','Reader view':'Visualizzazione lettura','Local files':'File locali','Choose folder':'Scegli cartella','Recheck folder':'Controlla di nuovo la cartella','Use Archive.org':'Usa Archive.org','Using Archive.org.':'Utilizzo di Archive.org.','Checking folder…':'Controllo della cartella…','The folder could not be opened.':'Impossibile aprire la cartella.',
'Help':'Aiuto','Pages':'Pagine','Images and zoom':'Immagini e zoom','Saved pages':'Pagine salvate','Unavailable':'Non disponibile','Close':'Chiudi','Close contents':'Chiudi indice','Close clips':'Chiudi filmati','Close video':'Chiudi video','Close message':'Chiudi messaggio','Film':'Film','Select a thumbnail to change images.':'Seleziona una miniatura per cambiare immagine.','Magazine content belongs to its respective owners.':'I contenuti della rivista appartengono ai rispettivi proprietari.',
'Mark read':'Segna come letto','Mark unread':'Segna come da leggere','Dismiss':'Nascondi','CONTINUE READING':'CONTINUA A LEGGERE','Related:':'Correlati: ','Show all titles':'Mostra tutti i titoli','See the ad':'Vedi pubblicità','Read article':'Leggi articolo','Choose from':'Scegli tra','articles':'articoli','ads':'annunci','Page':'Pagina','Everything related to':'Tutto ciò che riguarda'
};
const keys=Object.keys(dict).sort((a,b)=>b.length-a.length);
const langKey='cinefex-language';
let lang='en';try{lang=localStorage.getItem(langKey)||'en'}catch{}
function translate(s){if(dict[s])return dict[s];let out=s;for(const k of keys){if(out===k)continue;out=out.split(k).join(dict[k])}return out}
function translateNode(root){
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const nodes=[];
 while(walker.nextNode())nodes.push(walker.currentNode);
 for(const n of nodes){if(n.parentElement?.closest('script,style,svg,code,pre,textarea,[contenteditable="true"]'))continue;const v=n.nodeValue;if(v.trim()){const t=translate(v);if(t!==v)n.nodeValue=t}}
 if(root.nodeType===1){const els=[root,...root.querySelectorAll('*')];for(const el of els){for(const a of ['placeholder','aria-label','title'])if(el.hasAttribute?.(a)){const v=el.getAttribute(a),t=translate(v);if(t!==v)el.setAttribute(a,t)}}}
}
function setButton(){let b=document.getElementById('languageSwitch');if(!b){const nav=document.querySelector('header nav');if(nav){b=document.createElement('button');b.type='button';b.id='languageSwitch';b.className='language-switch';nav.append(b)}}if(b){b.textContent=lang==='it'?'EN':'IT';b.setAttribute('aria-label',lang==='it'?'Switch to English':"Passa all'italiano");b.title=b.getAttribute('aria-label')}}
function apply(){document.documentElement.lang=lang;setButton();if(lang==='it')translateNode(document.body)}
function toggle(){lang=lang==='it'?'en':'it';try{localStorage.setItem(langKey,lang)}catch{}location.reload()}
document.addEventListener('click',e=>{if(e.target.closest('#languageSwitch'))toggle()});
document.addEventListener('DOMContentLoaded',()=>{apply();if(lang==='it'){const observer=new MutationObserver(records=>{for(const r of records){if(r.type==='childList')r.addedNodes.forEach(n=>{if(n.nodeType===1||n.nodeType===3){if(n.nodeType===3){const v=n.nodeValue,t=translate(v);if(t!==v)n.nodeValue=t}else translateNode(n)}});else if(r.type==='characterData'){const t=translate(r.target.nodeValue);if(t!==r.target.nodeValue)r.target.nodeValue=t}}});observer.observe(document.body,{subtree:true,childList:true,characterData:true})}});
})();
