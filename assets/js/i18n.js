(function(){
"use strict";
const translations={
"Issues":"Fascicoli","Browse":"Esplora","Search":"Cerca","Archive":"Archivio","Continue reading":"Continua a leggere","Issue library":"Raccolta dei fascicoli",
"Name or keyword":"Nome o parola chiave","Search catalogue":"Cerca nel catalogo","Filter issues":"Filtra i fascicoli","Issue number or title":"Numero o titolo del fascicolo",
"YEAR":"ANNO","All years":"Tutti gli anni","EDITION":"EDIZIONE","All editions":"Tutte le edizioni","Archive (1–126)":"Archivio (1–126)","Interactive (127–172)":"Interattiva (127–172)",
"SORT":"ORDINA","Newest first":"Dal più recente","Oldest first":"Dal meno recente","172 ISSUES":"172 FASCICOLI","View":"Visualizzazione","Small grid":"Griglia compatta","Large grid":"Griglia ampia","List":"Elenco","No matching issues.":"Nessun fascicolo trovato.",
"Films":"Film","TV":"TV","Features":"Approfondimenti","Companies":"Aziende","Ads":"Pubblicità","Browse by category":"Esplora per categoria","Filter films":"Filtra i film","Title or issue":"Titolo o fascicolo",
"ISSUE YEAR":"ANNO DEL FASCICOLO","CATEGORY":"CATEGORIA","All categories":"Tutte le categorie","Title A–Z":"Titolo A–Z","Newest issue":"Fascicolo più recente","Oldest issue":"Fascicolo meno recente","Most entries":"Più voci","Jump to a title letter":"Vai alla lettera","No matches.":"Nessun risultato.",
"PAGES":"PAGINE","Articles and ads":"Articoli e pubblicità","Articles only":"Solo articoli","Ads only":"Solo pubblicità","ORDER":"ORDINE","Issues":"Fascicoli","Pages":"Pagine","Retry":"Riprova","More results":"Altri risultati","Search the archive":"Cerca nell'archivio",
"All":"Tutti","Loading…":"Caricamento…","Loading...":"Caricamento…","No results.":"Nessun risultato.","Results":"Risultati","Article":"Articolo","Advertisement":"Pubblicità","Read":"Leggi","Open":"Apri","Download":"Scarica","Back":"Indietro","Close":"Chiudi","Cancel":"Annulla","Save":"Salva","Settings":"Impostazioni","Continue":"Continua","Previous":"Precedente","Next":"Successivo","Page":"Pagina","of":"di","Filter":"Filtra","Clear":"Cancella"
};
const pairs=Object.entries(translations).sort((a,b)=>b[0].length-a[0].length);
let lang=localStorage.getItem("cinefex-language")||"en";
function translateText(s){let out=s; for(const [en,it] of pairs){if(out===en)return it; if(out.includes(en))out=out.split(en).join(it);} return out;}
function apply(){
 const it=lang==="it";
 document.documentElement.lang=lang;
 document.querySelectorAll("#languageSwitch").forEach(b=>{b.textContent=it?"EN":"IT";b.setAttribute("aria-label",it?"Switch to English":"Passa all'italiano");b.setAttribute("title",it?"Switch to English":"Passa all'italiano");});
 if(!it){location.reload();return;}
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 nodes.forEach(n=>{if(n.nodeValue.trim())n.nodeValue=translateText(n.nodeValue);});
 document.querySelectorAll("[placeholder],[aria-label],[title]").forEach(el=>["placeholder","aria-label","title"].forEach(a=>{if(el.hasAttribute(a))el.setAttribute(a,translateText(el.getAttribute(a)));}));
}
document.addEventListener("click",e=>{if(e.target.closest("#languageSwitch")){lang=lang==="it"?"en":"it";localStorage.setItem("cinefex-language",lang);location.reload();}});
if(lang==="it")document.addEventListener("DOMContentLoaded",apply);
else document.addEventListener("DOMContentLoaded",()=>{const b=document.getElementById("languageSwitch");if(b)b.textContent="IT";});
})();