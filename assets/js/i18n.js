(()=>{'use strict';
const dict={
"Reading controls":"Comandi di lettura",
"Mark as read":"Segna come letto",
"Mark as unread":"Segna come da leggere",
"Mark Cinefex":"Segna Cinefex",
"as read":"come letto",
"as unread":"come non letto",
"Page":"Pagina",
"Page view":"Visualizzazione pagina",
"Reader view":"Modalità lettura",
"Fit text":"Adatta il testo",
"Fit to":"Adatta a",
"Article view":"Visualizzazione articolo",
"Text size":"Dimensione del testo",
"Decrease text size":"Riduci la dimensione del testo",
"Increase text size":"Aumenta la dimensione del testo",
"Gallery":"Galleria",
"Images":"Immagini",
"Hide images":"Nascondi immagini",
"Gallery image":"Immagine della galleria",
"Gallery images":"Immagini della galleria",
"Gallery position unavailable":"Posizione della galleria non disponibile",
"Reading position":"Posizione di lettura",
"Hide controls":"Nascondi i comandi",
"Show controls":"Mostra i comandi",
"Tap the middle or use Back to show controls.":"Tocca il centro oppure usa il pulsante Indietro per mostrare i comandi.",
"Press Escape or use Back to show controls.":"Premi Esc oppure usa il pulsante Indietro per mostrare i comandi.",
"Pages":"Pagine",
"Images and zoom":"Immagini e ingrandimento",
"Saved pages":"Pagine salvate",
"Save page":"Salva pagina",
"Saved":"Salvata",
"Remove saved":"Rimuovi dai salvati",
"No saved pages yet.":"Non hai ancora salvato nessuna pagina.",
"Close contents":"Chiudi l’indice",
"Close clips":"Chiudi i filmati",
"Close video":"Chiudi il video",
"Close message":"Chiudi il messaggio",
"Previous page":"Pagina precedente",
"Next page":"Pagina successiva",
"Previous":"Precedente",
"Next":"Successivo",
"Controls":"Comandi",
"Help":"Aiuto",
"Cover":"Copertina",
"Contents":"Indice",
"Clips":"Filmati",
"Advertiser index":"Indice degli inserzionisti",
"ISSUE":"FASCICOLO",
"THE ISSUE":"IL FASCICOLO",
"05 STORIES":"05 ARTICOLI"," STORIES":" ARTICOLI",
"CONTINUE READING":"CONTINUA A LEGGERE",
"Related:":"Correlati:",
"Companies":"Aziende",
"Everything related to":"Tutto ciò che riguarda",
"Show all titles":"Mostra tutti i titoli",
"Choose from":"Scegli tra",
"articles":"articoli",
"ads":"annunci",
"entry":"voce",
"entries":"voci",
"title":"titolo",
"titles":"titoli",
"feature":"approfondimento",
"features":"approfondimenti",
"advertiser":"inserzionista",
"advertisers":"inserzionisti",
"company":"azienda",
"companies":"aziende",
"result":"risultato",
"results":"risultati",
"Read article":"Leggi l’articolo",
"Read":"Leggi",
"Play":"Riproduci",
"Press Play to start.":"Premi Riproduci per avviare il video.",
"Open source":"Apri la fonte",
"This page is missing from the archive.":"Questa pagina non è presente nell’archivio.",
"This service is no longer available.":"Questo servizio non è più disponibile.",
"This clip is missing from the archive. Other clips are available under Clips.":"Questo filmato non è presente nell’archivio. Altri filmati sono disponibili nella sezione Filmati.",
"Loading clip…":"Caricamento del filmato…",
"Clip unavailable":"Filmato non disponibile",
"This clip couldn’t load.":"Impossibile caricare questo filmato.",
"This clip couldn’t play. Close it and try again.":"Impossibile riprodurre questo filmato. Chiudilo e riprova.",
"Use your browser’s full-screen command.":"Usa il comando a schermo intero del browser.",
"Exit full screen":"Esci dalla modalità a schermo intero",
"Full screen":"Schermo intero",
"Unavailable":"Non disponibile",
"Information":"Informazioni",
"About this reader":"Informazioni su questo lettore",
"Independent version":"Versione indipendente",
"AI-assisted translations":"Traduzioni realizzate con l’aiuto dell’intelligenza artificiale",
"Put your downloaded issue files and the ":"Inserisci in un’unica cartella i file scaricati dei fascicoli e il ",
" in one folder, then choose it below. ZIPs can stay zipped. Extracted folders work too. Subfolders are checked automatically.":", poi selezionala qui sotto. I file ZIP possono restare compressi. Puoi usare anche le cartelle già estratte. Vengono controllate automaticamente anche le sottocartelle.",
"Local files":"File locali",
"Reconnect folder":"Ricollega la cartella",
"Change folder":"Cambia cartella",
"Reconnect":"Ricollega",
"Connected to":"Connesso a",
"Using Archive.org.":"Utilizzo di archive.org.",
"Checking local files":"Controllo dei file locali",
"Checking local files…":"Controllo dei file locali…",
"Checking folder…":"Controllo della cartella…",
"Checking folder...":"Controllo della cartella…",
"The folder could not be opened.":"Impossibile aprire la cartella.",
"The folder stays selected in this tab until you reload or close it.":"La cartella resta selezionata in questa scheda finché non la ricarichi o la chiudi.",
"This browser does not support choosing folders.":"Questo browser non supporta la selezione delle cartelle.",
"Choose folder":"Scegli cartella",
"Recheck folder":"Controlla di nuovo la cartella",
"Use Archive.org":"Usa archive.org",
"Default view":"Visualizzazione predefinita",
"Loading page…":"Caricamento della pagina…",
"This page could not load.":"Impossibile caricare questa pagina.",
"Loading article…":"Caricamento dell’articolo…",
"The article could not load.":"Impossibile caricare l’articolo.",
"Article incomplete":"Articolo incompleto",
"Article unavailable":"Articolo non disponibile",
"Local article unavailable":"Articolo locale non disponibile",
"Retry":"Riprova",
"Photograph":"Fotografia",
"Enlarge photograph":"Ingrandisci la fotografia",
"Retry photograph":"Riprova a caricare la fotografia",
"Close":"Chiudi",
"Cancel":"Annulla",
"Save":"Salva",
"Open":"Apri",
"Search":"Cerca",
"Browse":"Esplora",
"Issues":"Fascicoli",
"Ads":"Pubblicità",
"Films":"Film",
"TV":"TV",
"TV series":"Serie TV",
"Articles":"Articoli",
"Advertisers":"Inserzionisti",
"Franchise":"Franchise",
"Related titles":"Titoli correlati",
"Filter":"Filtra",
"All":"Tutti",
"Title":"Titolo",
"of":"di",
"Loading…":"Caricamento…",
"Loading...":"Caricamento…",
"Done":"Fine",
"Cancelled":"Annullato",
"Pause":"Pausa",
"End export":"Termina esportazione",
"Resume export":"Riprendi esportazione",
"Create PDF":"Crea PDF",
"Save PDF":"Salva PDF",
"Save ZIP":"Salva ZIP",
"Check files":"Controlla i file",
"Local folder":"Cartella locale",
"Download failed":"Download non riuscito",
"Folder not found":"Cartella non trovata",
"File not found":"File non trovato",
"Folder access was not allowed.":"Accesso alla cartella non consentito.",
"Image unavailable":"Immagine non disponibile",
"Extract this ZIP first":"Estrai prima questo file ZIP",
"Invalid ZIP":"File ZIP non valido",
"Invalid size":"Dimensione non valida",
"Invalid expanded size":"Dimensione decompressa non valida",
"File mismatch":"File non corrispondente",
"Incomplete image":"Immagine incompleta",
"Filter titles":"Filtra i titoli",
"Filter films":"Filtra i film",
"Filter TV":"Filtra le serie TV",
"Filter features":"Filtra gli approfondimenti",
"Filter companies":"Filtra le aziende",
"Filter advertisers":"Filtra gli inserzionisti",
"Title or issue":"Titolo o fascicolo",
"Name or issue":"Nome o fascicolo",
"Name or keyword":"Nome o parola chiave",
"Search catalogue":"Cerca nel catalogo",
"Search the archive":"Cerca nell’archivio",
"All years":"Tutti gli anni",
"All editions":"Tutte le edizioni",
"All categories":"Tutte le categorie",
"Newest first":"Dal più recente",
"Oldest first":"Dal meno recente",
"Small grid":"Griglia compatta",
"Large grid":"Griglia ampia",
"List":"Elenco",
"No matches.":"Nessun risultato.",
"No matching issues.":"Nessun fascicolo trovato.",
"No results.":"Nessun risultato.",
"Results":"Risultati",
"More results":"Altri risultati",
"More issues":"Altri fascicoli",
"Searching…":"Ricerca in corso…",
"Counting results…":"Conteggio dei risultati…",
"Loading results…":"Caricamento dei risultati…",
"These results could not load.":"Impossibile caricare questi risultati.",
"Search could not load":"Impossibile caricare la ricerca",
"Some search files could not load. Try again.":"Impossibile caricare alcuni file della ricerca. Riprova.",
"No matches":"Nessuna corrispondenza",
"Nothing found. Try fewer words, or end a word with * to match its start (“harryhaus*”).":"Nessun risultato. Prova con meno parole oppure aggiungi * alla fine per cercare l’inizio di una parola.",

'Independent version':'Versione indipendente',
'This is an independent version of the Cinefex Reader. It is not the official Cinefex website and is not endorsed by Cinefex or its rights holders.':'Questa è una versione indipendente del Cinefex Reader. Non è il sito ufficiale di Cinefex e non è approvata dalla rivista né da chi ne detiene i diritti.',
'AI-assisted translations':'Traduzioni realizzate con l’aiuto dell’intelligenza artificiale',
'The Italian translations were made with the help of AI. They may contain mistakes, unclear wording or missing text. They are unofficial. For accuracy, check the original English text.':'Le traduzioni in italiano sono state realizzate con l’aiuto dell’intelligenza artificiale. Possono contenere errori, passaggi poco chiari o parti mancanti. Non sono ufficiali. Per verificare un’informazione, consulta il testo originale in inglese.',
'Issues':'Fascicoli','Browse':'Esplora','Search':'Cerca','Archive':'Archivio','Continue reading':'Continua a leggere','Issue library':'Raccolta dei fascicoli',
'Name or keyword':'Nome o parola chiave','Search catalogue':'Cerca nel catalogo','Filter issues':'Filtra i fascicoli','Issue number or title':'Numero o titolo del fascicolo',
'YEAR':'ANNO','All years':'Tutti gli anni','EDITION':'EDIZIONE','All editions':'Tutte le edizioni','Archive (1–126)':'Archivio (1–126)','Interactive (127–172)':'Interattiva (127–172)',
'SORT':'ORDINA','Newest first':'Dal più recente','Oldest first':'Dal meno recente','172 ISSUES':'172 FASCICOLI','View':'Visualizzazione','Small grid':'Griglia compatta','Large grid':'Griglia ampia','List':'Elenco','No matching issues.':'Nessun fascicolo trovato.',
'Films':'Film','TV':'TV','Features':'Approfondimenti','Companies':'Aziende','Ads':'Pubblicità','Browse by category':'Esplora per categoria','Filter films':'Filtra i film','Title or issue':'Titolo o fascicolo','Filter titles':'Filtra i titoli','Filter TV':'Filtra i programmi TV','Filter features':'Filtra gli approfondimenti','Filter companies':'Filtra le aziende','Filter advertisers':'Filtra gli inserzionisti',
'ISSUE YEAR':'ANNO DEL FASCICOLO','CATEGORY':'CATEGORIA','All categories':'Tutte le categorie','Title A–Z':'Titolo A–Z','Newest issue':'Fascicolo più recente','Oldest issue':'Fascicolo meno recente','Most entries':'Più voci','Jump to a title letter':'Vai alla lettera','No matches.':'Nessun risultato.',
'PAGES':'PAGINE','Articles and ads':'Articoli e pubblicità','Articles only':'Solo articoli','Ads only':'Solo pubblicità','ORDER':'ORDINE','Pages':'Pagine','Retry':'Riprova','More results':'Altri risultati','More issues':'Altri fascicoli','Search the archive':"Cerca nell'archivio",
'Searching…':'Ricerca in corso…','Searching...':'Ricerca in corso…','Add a word that is not as common as “the” or “and”.':'Inserisci una parola più specifica.','No results.':'Nessun risultato.','No text on this page':'Nessun testo in questa pagina',
'Contents':'Indice','Clips':'Filmati','Save page':'Salva pagina','Cover':'Copertina','SAVED PAGES':'PAGINE SALVATE','No saved pages yet.':'Nessuna pagina salvata.','Advertiser index':'Indice inserzionisti','Controls':'Comandi','Previous page':'Pagina precedente','Next page':'Pagina successiva','ISSUE':'FASCICOLO','Reading position':'Posizione di lettura','Hide controls':'Nascondi i comandi','Show controls':'Mostra i comandi','Full screen':'Schermo intero','View at original size':'Dimensioni originali','Information':'Informazioni',
'About this reader':'Informazioni sul lettore','Default view':'Visualizzazione predefinita','Page view':'Visualizzazione pagina','Reader view':'Visualizzazione lettura','Local files':'File locali','Choose folder':'Scegli cartella','Recheck folder':'Controlla di nuovo la cartella','Use Archive.org':'Usa archive.org','Using Archive.org.':'Utilizzo di archive.org.','Checking folder…':'Controllo della cartella…','The folder could not be opened.':'Impossibile aprire la cartella.',
'Help':'Aiuto','Pages':'Pagine','Images and zoom':'Immagini e zoom','Saved pages':'Pagine salvate','Unavailable':'Non disponibile','Close':'Chiudi','Close contents':'Chiudi indice','Close clips':'Chiudi filmati','Close video':'Chiudi video','Close message':'Chiudi messaggio','Film':'Film','Select a thumbnail to change images.':'Seleziona una miniatura per cambiare immagine.','Magazine content belongs to its respective owners.':'I contenuti della rivista appartengono ai rispettivi proprietari.',
'Saved':'Salvata','Save page':'Salva pagina','Saved pages':'Pagine salvate','Remove saved':'Rimuovi dai salvati','Images':'Immagini','Hide images':'Nascondi immagini','Gallery':'Galleria','Gallery image':'Immagine galleria','Film':'Film','100%':'100%','Mark read':'Segna come letto','Mark unread':'Segna come da leggere','Dismiss':'Nascondi','CONTINUE READING':'CONTINUA A LEGGERE','Related:':'Correlati: ','Show all titles':'Mostra tutti i titoli','See the ad':'Vedi pubblicità','Read article':'Leggi articolo','Choose from':'Scegli tra','articles':'articoli','ads':'annunci','Page':'Pagina','Everything related to':'Tutto ciò che riguarda','Information':'Informazioni','About this reader':'Informazioni su questo lettore','Default view':'Visualizzazione predefinita','Page view':'Vista pagina','Reader view':'Vista lettura','Local files':'File locali','Checking local files':'Controllo dei file locali','The folder stays selected in this tab until you reload or close it.':'La cartella resta selezionata in questa scheda finché non la ricarichi o la chiudi.','Checking folder…':'Controllo della cartella…','Checking folder...':'Controllo della cartella…','This browser does not support choosing folders.':'Questo browser non supporta la selezione delle cartelle.','Choose folder':'Scegli cartella','Recheck folder':'Controlla di nuovo la cartella','Use Archive.org':'Usa archive.org','Using Archive.org.':'Utilizzo di archive.org.','The folder could not be opened.':'Impossibile aprire la cartella.','Reconnect folder':'Ricollega cartella','Hide controls':'Nascondi i comandi','Show controls':'Mostra i comandi','Loading page…':'Caricamento pagina…','This page could not load.':'Impossibile caricare questa pagina.','Loading article…':'Caricamento articolo…','The article could not load.':'Impossibile caricare l’articolo.','This image is unavailable from Internet Archive.':'Questa immagine non è disponibile su archive.org.','Searching…':'Ricerca in corso…','Counting results…':'Conteggio dei risultati…','Loading results…':'Caricamento dei risultati…','More results':'Altri risultati','More issues':'Altri fascicoli','These results could not load.':'Impossibile caricare questi risultati.','Search could not load':'Impossibile caricare la ricerca','Some search files could not load. Try again.':'Impossibile caricare alcuni file della ricerca. Riprova.','No matches':'Nessuna corrispondenza','Nothing found. Try fewer words, or end a word with * to match its start (“harryhaus*”).':'Nessun risultato. Prova con meno parole oppure aggiungi * alla fine per cercare l’inizio di una parola.','results':'risultati','result':'risultato','issue':'fascicolo','issues':'fascicoli','CONTINUE READING':'CONTINUA A LEGGERE','Mark read':'Segna come letto','Mark unread':'Segna come da leggere','Dismiss':'Nascondi','Search catalogue':'Cerca nel catalogo','Filter issues':'Filtra i fascicoli','Filter films':'Filtra i film','Filter TV':'Filtra i programmi TV','Filter features':'Filtra gli approfondimenti','Filter companies':'Filtra le aziende','Filter advertisers':'Filtra gli inserzionisti','Small grid':'Griglia compatta','Large grid':'Griglia ampia','List':'Elenco','Fit text':'Adatta il testo','Text size':'Dimensione del testo','Decrease text size':'Riduci la dimensione del testo','Increase text size':'Aumenta la dimensione del testo','Photograph':'Fotografia','Previous':'Precedente','Next':'Successivo','Retry':'Riprova','About':'Informazioni','Page':'Pagina','Gallery':'Galleria','Hide images':'Nascondi immagini','Images':'Immagini','Save page':'Salva pagina','Saved':'Salvata','No saved pages yet.':'Nessuna pagina salvata.','Close information':'Chiudi informazioni','Original magazine files on':'File originali della rivista su','Put together by':'Realizzato da','Reconnect':'Ricollega','Connected to':'Connesso a','Cinefex issue library':'Raccolta dei fascicoli Cinefex','Issue':'Fascicolo','THE ISSUE':'IL FASCICOLO','05 STORIES':'05 ARTICOLI','Advertiser index':'Indice degli inserzionisti','Contents':'Indice','Clips':'Filmati','Controls':'Comandi','Cover':'Copertina','Saved pages':'Pagine salvate','No text on this page':'Nessun testo in questa pagina','Open':'Apri','Close':'Chiudi','Cancel':'Annulla','Save':'Salva','Settings':'Impostazioni','Continue':'Continua','Unavailable':'Non disponibile','Help':'Aiuto','Full screen':'Schermo intero','View at original size':'Visualizza a dimensione originale','Article view':'Vista articolo','Gallery images':'Immagini della galleria','Film clips':'Clip video','Film':'Film','Video':'Video','Search':'Cerca','Browse':'Esplora','Issues':'Fascicoli','Ads':'Pubblicità','Companies':'Aziende','Features':'Approfondimenti','TV':'TV','All years':'Tutti gli anni','All editions':'Tutte le edizioni','All categories':'Tutte le categorie','Newest first':'Dal più recente','Oldest first':'Dal meno recente','No matching issues.':'Nessun fascicolo trovato.','No matches.':'Nessun risultato.','Results':'Risultati','Loading…':'Caricamento…','Loading...':'Caricamento…','Reading position':'Posizione di lettura','ISSUE':'FASCICOLO','GALLERY':'GALLERIA','Jump to numbers and symbols':'Vai a numeri e simboli','Name or issue':'Nome o fascicolo','Title or issue':'Titolo o fascicolo','Filter titles':'Filtra i titoli','Read article':'Leggi l’articolo','Related:':'Correlati:','Close article list':'Chiudi elenco articoli','Show all titles':'Mostra tutti i titoli','Article line unavailable':'Riga dell’articolo non disponibile','Article passage unavailable':'Passaggio dell’articolo non disponibile','Article index changed':'Indice dell’articolo modificato','Article layout changed':'Impaginazione dell’articolo modificata','Gallery caption unavailable':'Didascalia della galleria non disponibile','An article image is unavailable':'Un’immagine dell’articolo non è disponibile','Article incomplete':'Articolo incompleto','Gallery position unavailable':'Posizione della galleria non disponibile','Local article unavailable':'Articolo locale non disponibile','Article unavailable':'Articolo non disponibile','Enlarge photograph':'Ingrandisci fotografia','Retry photograph':'Riprova a caricare la fotografia','Photograph':'Fotografia','This clip is missing from the archive. Other clips are available under Clips.':'Questo filmato non è presente nell’archivio. Altri filmati sono disponibili nella sezione Filmati.','Loading clip…':'Caricamento filmato…','Clip unavailable':'Filmato non disponibile','This clip couldn’t load.':'Impossibile caricare questo filmato.','Use your browser’s full-screen command.':'Usa il comando a schermo intero del browser.','Saved page removed':'Pagina rimossa dai salvati','Page saved':'Pagina salvata','No issue images or clips were found. If the download contains other ZIPs, extract the outer ZIP first.':'Non sono state trovate immagini o clip del fascicolo. Se il download contiene altri ZIP, estrai prima il file ZIP esterno.','Folder not found':'Cartella non trovata','File not found':'File non trovato','Folder access was not allowed.':'Accesso alla cartella non consentito.','Image unavailable':'Immagine non disponibile','Extract this ZIP first':'Estrai prima questo file ZIP','Invalid ZIP':'File ZIP non valido','Invalid size':'Dimensione non valida','Invalid expanded size':'Dimensione decompressa non valida','File mismatch':'File non corrispondente','This issue needs files from a local folder.':'Questo fascicolo richiede i file di una cartella locale.','Download failed':'Download non riuscito','Incomplete image':'Immagine incompleta','Archive.org could not provide all the images. Try again to resume, or use a local folder.':'archive.org non è riuscito a fornire tutte le immagini. Riprova per riprendere il download oppure usa una cartella locale.','Create PDF':'Crea PDF','PDF export progress':'Avanzamento esportazione PDF','Ready to download this issue.':'Pronto per scaricare questo fascicolo.','Ready to check the local files for this issue.':'Pronto per controllare i file locali di questo fascicolo.','Choose the folder containing your issue files.':'Scegli la cartella che contiene i file del fascicolo.','Archive.org can be very slow. Keep this tab open while the images download.':'archive.org può essere molto lento. Lascia aperta questa scheda durante il download delle immagini.','A local copy of this issue is required for this option.':'Per questa opzione è necessaria una copia locale del fascicolo.','Resume PDF':'Riprendi PDF','Add the original files for this issue to your selected folder.':'Aggiungi i file originali di questo fascicolo alla cartella selezionata.','repair ZIP for issues 11–16':'ZIP di correzione per i fascicoli 11–16','Then recheck the folder and try again.':'Poi controlla di nuovo la cartella e riprova.','Preparing download…':'Preparazione del download…','Checking local files…':'Controllo dei file locali…','Finishing PDF…':'Completamento del PDF…','The PDF could not be created. Please try again.':'Impossibile creare il PDF. Riprova.','Folder connected. Ready to check this issue.':'Cartella collegata. Pronto per controllare questo fascicolo.','Folder selection cancelled.':'Selezione della cartella annullata.','PDF cancelled. Downloaded images are kept while you stay on this issue.':'PDF annullato. Le immagini scaricate restano disponibili finché rimani in questo fascicolo.','PDF cancelled.':'PDF annullato.','Cancelled':'Annullato','Cancel':'Annulla','Local folder':'Cartella locale','Archive.org':'archive.org','Save PDF':'Salva PDF','Save ZIP':'Salva ZIP','Build all PDFs':'Crea tutti i PDF','Check files':'Controlla i file','Resume export':'Riprendi esportazione','Pause':'Pausa','End export':'Termina esportazione','Done':'Fine','Save as PDFs':'Salva come PDF','Create all PDFs':'Crea tutti i PDF','Mark Cinefex':'Segna Cinefex','as read':'come letto','as unread':'come non letto','Tap the middle or use Back to show controls.':'Tocca il centro oppure usa Indietro per mostrare i comandi.','Press Escape or use Back to show controls.':'Premi Esc oppure usa Indietro per mostrare i comandi.','No issue images or clips were found.':'Non sono state trovate immagini o clip del fascicolo.','Filter':'Filtra','All':'Tutti','Title':'Titolo','Films':'Film','TV series':'Serie TV','Articles':'Articoli','Ads':'Pubblicità','Companies':'Aziende','Advertisers':'Inserzionisti','Franchise':'Franchise','Related titles':'Titoli correlati','Gallery image':'Immagine della galleria','Gallery':'Galleria','Page':'Pagina','of':'di','Loading clip':'Caricamento filmato','Photograph ':'Fotografia ','PAGES':'PAGINE','ORDER':'ORDINE','CATEGORY':'CATEGORIA','YEAR':'ANNO','EDITION':'EDIZIONE','titles':'titoli','title':'titolo','feature':'voce','features':'voci','advertiser':'inserzionista','advertisers':'inserzionisti','company':'azienda','companies':'aziende','entry':'voce','entries':'voci','of':'di','Read':'Leggi','Saved':'Salvata','Remove saved':'Rimuovi dai salvati','Image':'Immagine','Fit to':'Adatta a','Tap the middle or use Back to show controls.':'Tocca il centro o usa Indietro per mostrare i comandi.','Press Escape or use Back to show controls.':'Premi Esc o usa Indietro per mostrare i comandi.','The folder stays selected in this tab until you reload or close it.':'La cartella resta selezionata in questa scheda finché non la ricarichi o la chiudi.','Reconnect folder':'Ricollega cartella','Choose folder':'Scegli cartella','Change folder':'Cambia cartella','Using Archive.org.':'Utilizzo di archive.org.','Reconnect':'Ricollega'
};
Object.assign(dict,{
 'Internet Archive':'archive.org',
 'Archive.org':'archive.org',
'Reader view':'Modalità lettura',
'Hide controls':'Nascondi i comandi',
'Show controls':'Mostra i comandi',
'Images and zoom':'Immagini e ingrandimento',
'No saved pages yet.':'Non hai ancora salvato nessuna pagina.',
'Close contents':'Chiudi l’indice',
'Close clips':'Chiudi i filmati',
'Close video':'Chiudi il video',
'Close message':'Chiudi il messaggio',
'Page view':'Visualizzazione pagina',
'Article view':'Visualizzazione articolo',
'Gallery image':'Immagine della galleria',
'Full screen':'Schermo intero',
'Exit full screen':'Esci dalla modalità a schermo intero',
'The folder stays selected in this tab until you reload or close it.':'La cartella resta selezionata in questa scheda finché non la ricarichi o la chiudi.',
'Reconnect folder':'Ricollega la cartella',
'This clip couldn’t play. Close it and try again.':'Impossibile riprodurre questo filmato. Chiudilo e riprova.',
'Press Play to start.':'Premi Riproduci per avviare il video.'
});
Object.assign(dict,{
"Reading controls":"Comandi di lettura",
"Page navigation":"Navigazione tra le pagine",
"Use the left and right arrow keys, or scroll over the page. Space moves forward, Shift–Space goes back.":"Usa i tasti freccia sinistra e destra oppure scorri sulla pagina. La barra spaziatrice va avanti; Maiusc + barra spaziatrice torna indietro.",
"Swipe left for the next page, or swipe right to go back. You can also tap the left or right edge of the page, or use the arrows at the bottom.":"Scorri verso sinistra per andare alla pagina successiva o verso destra per tornare indietro. Puoi anche toccare il bordo sinistro o destro della pagina oppure usare le frecce in basso.",
"Open Contents to choose a story. The slider at the bottom lets you jump through the issue.":"Apri l’indice per scegliere un articolo. Il cursore in basso permette di spostarsi nel fascicolo.",
"Zoom":"Ingrandimento",
"The zoom control in the toolbar has preset sizes and a slider. Fit shows the whole page.":"Il comando di ingrandimento nella barra degli strumenti offre livelli preimpostati e un cursore. Adatta mostra l’intera pagina.",
"When zoomed in, click and drag the page to move around it.":"Quando la pagina è ingrandita, fai clic e trascinala per spostarti al suo interno.",
"Pinch to zoom in on the page, then drag to move around it. Return to Fit to swipe between pages.":"Allarga o stringi due dita per ingrandire o ridurre la pagina, quindi trascinala per spostarti. Torna ad Adatta per scorrere tra le pagine.",
"Galleries":"Gallerie",
"Tap a thumbnail to change the image. Hide images closes the thumbnails. Images brings them back.":"Tocca una miniatura per cambiare immagine. Nascondi immagini chiude le miniature; Immagini le mostra di nuovo.",
"Bookmarks":"Segnalibri",
"Your place is remembered automatically. Save page adds a bookmark in Contents.":"La posizione di lettura viene ricordata automaticamente. Salva pagina aggiunge un segnalibro all’indice.",
"Contents page":"Pagina dell’indice",
"Source files on Archive.org":"File originali su archive.org",
"Use Clips or a play button on the page.":"Usa la sezione Filmati oppure un pulsante di riproduzione nella pagina.",
"Play":"Riproduci",
"Press Play to start.":"Premi Riproduci per avviare il video.",
"Open source":"Apri la fonte",
"Remove saved":"Rimuovi dai salvati",
"Mark as read":"Segna come letto",
"Mark as unread":"Segna come da leggere"
});
Object.assign(dict,{
"Close PDF export":"Chiudi l’esportazione PDF",
"Use files from":"Usa i file da",
"Choose a local copy of this issue to build the PDF.":"Scegli una copia locale di questo fascicolo per creare il PDF.",
"This uses the expanded iPad edition, so it is less faithful to the printed issues. Related gallery images share a caption. Larger galleries continue onto a second page, with the caption on the first. Video buttons link back to the reader.":"Questa opzione usa l’edizione estesa per iPad, quindi è meno fedele ai fascicoli stampati. Le immagini correlate di una galleria condividono una didascalia. Le gallerie più ampie proseguono su una seconda pagina, con la didascalia nella prima. I pulsanti dei video rimandano al lettore.",
"Issues 1–126 are faithful reproductions of the printed issues, preserving their original page layouts.":"I fascicoli dall’1 al 126 riproducono fedelmente le edizioni stampate e ne conservano l’impaginazione originale.",
"Issues 127–172 use the expanded iPad editions, so they are less faithful to the printed issues. Related gallery images share a caption. Larger galleries continue onto a second page, with the caption on the first. Video buttons link back to the reader.":"I fascicoli dal 127 al 172 usano le edizioni estese per iPad e sono quindi meno fedeli alle edizioni stampate. Le immagini correlate di una galleria condividono una didascalia. Le gallerie più ampie proseguono su una seconda pagina, con la didascalia nella prima. I pulsanti dei video rimandano al lettore.",
"PDF collection progress":"Avanzamento della raccolta dei PDF",
"estimated total":"totale stimato",
"estimated ZIP file size":"dimensione stimata del file ZIP",
"Checking issue":"Controllo del fascicolo",
"Missing files in issues":"File mancanti nei fascicoli",
"Preparing export…":"Preparazione dell’esportazione…",
"downloaded":"scaricate",
"Retrying a download…":"Nuovo tentativo di download…",
"saved":"salvati",
"built":"creati",
"Adding issue":"Aggiunta del fascicolo",
"to ZIP…":"allo ZIP…",
"Finishing ZIP…":"Completamento dello ZIP…",
"PDFs ready to save.":"PDF pronti per il salvataggio.",
"Choose Done once the download has finished.":"Seleziona Fine al termine del download.",
"PDFs in":"PDF in",
"The temporary ZIP could not be recovered. Start a new export.":"Non è stato possibile recuperare il file ZIP temporaneo. Avvia una nuova esportazione.",
"Resume export to continue from here. Keep this page open.":"Riprendi l’esportazione per continuare da questo punto. Mantieni aperta questa pagina.",
"Export cleared.":"Esportazione annullata.",
"Save as PDFs":"Salva come PDF",
"Build all PDFs":"Crea tutti i PDF",
"The PDF tools could not load. Try again.":"Impossibile caricare gli strumenti PDF. Riprova.",
"Choose another output folder.":"Scegli un’altra cartella di destinazione.",
"The PDF tools could not load. Please try again.":"Impossibile caricare gli strumenti PDF. Riprova.",
"The PDF page list is incomplete.":"L’elenco delle pagine del PDF è incompleto.",
"Invalid issue":"Fascicolo non valido",
"The PDF page list could not load.":"Impossibile caricare l’elenco delle pagine del PDF.",
"Image conversion failed":"Conversione dell’immagine non riuscita",
"A local file for page ${i + 1} is no longer available. Recheck the folder and try again.":"Il file locale della pagina ${i + 1} non è più disponibile. Controlla di nuovo la cartella e riprova.",
"An image on page ${i + 1} could not be read. No PDF was created.":"Non è stato possibile leggere un’immagine a pagina ${i + 1}. Non è stato creato alcun PDF.",
"This browser cannot save the catalogue as one ZIP. Use Chrome or Edge to save to a folder, or create PDFs one issue at a time.":"Questo browser non può salvare l’intero catalogo in un unico ZIP. Usa Chrome o Edge per salvare in una cartella oppure crea i PDF un fascicolo alla volta.",
"There is not enough temporary storage for this ZIP. Free some space, or use Chrome or Edge to save the PDFs to a folder.":"Lo spazio temporaneo non è sufficiente per questo ZIP. Libera spazio oppure usa Chrome o Edge per salvare i PDF in una cartella.",
"This browser cannot save the catalogue as one ZIP. Use Chrome or Edge, or create PDFs one issue at a time.":"Questo browser non può salvare l’intero catalogo in un unico ZIP. Usa Chrome o Edge oppure crea i PDF un fascicolo alla volta.",
"The ZIP is closed.":"Il file ZIP è chiuso.",
"This PDF is too large to add to the ZIP.":"Questo PDF è troppo grande per essere aggiunto allo ZIP.",
"The ZIP was not saved completely. Please try again.":"Il file ZIP non è stato salvato completamente. Riprova.",
"Translation status unavailable":"Stato della traduzione non disponibile",
"Article format changed":"Il formato dell’articolo è cambiato",
"Italian translation manifest unavailable":"Manifest delle traduzioni italiane non disponibile",
"Italian translation page":"Pagina della traduzione italiana",
"Italian translation page identity mismatch:":"L’identificativo della pagina della traduzione italiana non corrisponde:",
"PDF":"PDF",
"PDFs":"PDF",
"Checking local file":"Controllo del file locale",
"of":"di",
"page":"pagina",
"pages":"pagine",
"images":"immagini",
"image":"immagine",
"Issue":"Fascicolo",
"issues":"fascicoli"
});
Object.assign(dict,{
"Downloaded":"Scaricate",
"Checking local file":"Controllo del file locale",
"Ready to save.":"Pronto per il salvataggio.",
"Local files are missing or unreadable for":"I file locali sono mancanti o illeggibili per",
"pages. No PDF was created.":"pagine. Non è stato creato alcun PDF.",
"A local file for page":"Il file locale della pagina",
"is no longer available":"non è più disponibile",
"Recheck the folder and try again.":"Controlla di nuovo la cartella e riprova.",
"An image on page":"Non è stato possibile leggere un’immagine a pagina",
"could not be read. No PDF was created.":"Non è stato possibile leggere l’immagine. Non è stato creato alcun PDF.",
"Saved ":"Salvati ",
"saved":"salvati",
"built":"creati",
"images":"immagini",
"image":"immagine",
"page":"pagina",
"pages":"pagine"
});
Object.assign(dict,{
"An image on page":"Impossibile leggere l’immagine a pagina",
"could not be read. No PDF was created.":". Non è stato creato alcun PDF."
});
Object.assign(dict,{
"Use the ":"Usa i ",
"left and right arrow keys":"tasti freccia sinistra e destra",
", or ":", oppure ",
"scroll over the page":"scorri sulla pagina",
" moves forward, ":" va avanti, ",
" goes back.":" torna indietro.",
"Swipe left":"Scorri verso sinistra",
" for the next page, or ":" per andare alla pagina successiva o ",
"swipe right":"scorri verso destra",
" to go back. You can also ":" per tornare indietro. Puoi anche ",
"tap the left or right edge":"toccare il bordo sinistro o destro",
" of the page, or use the ":" della pagina oppure usare le ",
"arrows at the bottom":"frecce in basso",
"Open ":"Apri ",
" to choose a story. The ":" per scegliere un articolo. Il ",
"slider at the bottom":"cursore in basso",
" lets you jump through the issue.":" permette di spostarti nel fascicolo.",
"zoom control":"comando di ingrandimento",
" in the toolbar has preset sizes and a slider. ":" nella barra degli strumenti offre livelli preimpostati e un cursore. ",
"Fit":"Adatta",
" shows the whole page.":" mostra l’intera pagina.",
"When zoomed in, ":"Quando la pagina è ingrandita, ",
"click and drag":"fai clic e trascina",
" the page to move around it.":" la pagina per spostarti al suo interno.",
"Pinch":"Allarga o stringi due dita",
" to zoom in on the page, then ":" per ingrandire o ridurre la pagina, quindi ",
"drag":"trascinala",
" to move around it. Return to ":" per spostarti. Torna a ",
" to swipe between pages.":" per scorrere tra le pagine.",
"Tap a thumbnail":"Tocca una miniatura",
" to change the image. ":" per cambiare immagine. ",
" closes the thumbnails. ":" chiude le miniature. ",
" brings them back.":" le mostra di nuovo.",
"Your place is remembered automatically. ":"La posizione di lettura viene ricordata automaticamente. ",
" adds a bookmark in ":" aggiunge un segnalibro nell’",
"Choose ":"Scegli ",
" in the top toolbar or ":" nella barra degli strumenti in alto oppure nell’",
" to fill the window with the ":" per visualizzare a tutto schermo la ",
"page. Use ":"pagina. Usa ",
"Escape":"Esc",
" or your browser’s ":" oppure il comando ",
"Back":"Indietro",
" button to bring the controls back. On a touch screen, you can also ":" del browser per ripristinare i comandi. Su uno schermo tattile puoi anche ",
"tap the middle":"toccare il centro",
"Magazine content belongs to its respective owners.":"I contenuti della rivista appartengono ai rispettivi proprietari.",
"Source files on Archive.org":"File originali su archive.org"
});
Object.assign(dict,{
"Ready to resume.":"Pronto per riprendere.",
"Ready to download this issue.":"Pronto per scaricare questo fascicolo.",
"Ready to check the local files for this issue.":"Pronto per controllare i file locali di questo fascicolo.",
"Choose the folder containing your issue files.":"Scegli la cartella che contiene i file del fascicolo.",
"Archive.org can be very slow. Keep this tab open while the images download.":"archive.org può essere molto lento. Lascia aperta questa scheda durante il download delle immagini.",
"A local copy of this issue is required for this option.":"Per questa opzione è necessaria una copia locale del fascicolo.",
"Resume PDF":"Riprendi il PDF",
"Finishing PDF…":"Completamento del PDF…",
"The PDF could not be created. Please try again.":"Impossibile creare il PDF. Riprova.",
"Folder connected. Ready to check this issue.":"Cartella collegata. Pronto per controllare questo fascicolo.",
"Folder selection cancelled.":"Selezione della cartella annullata.",
"PDF cancelled. Downloaded images are kept while you stay on this issue.":"Esportazione PDF annullata. Le immagini scaricate restano disponibili finché rimani in questo fascicolo.",
"PDF cancelled.":"Esportazione PDF annullata.",
"repair ZIP for issues 11–16":"file ZIP di riparazione per i fascicoli 11–16",
"Then recheck the folder and try again.":"Controlla di nuovo la cartella e riprova.",
"Add the original files for this issue to your selected folder.":"Aggiungi alla cartella selezionata i file originali di questo fascicolo.",
"Download the catalogue from Archive.org, including the repairs for issues 11–16. This can take a very long time. Keep this page open while it works.":"Scarica il catalogo da archive.org, inclusi i file di riparazione per i fascicoli 11–16. L’operazione può richiedere molto tempo. Lascia aperta questa pagina.",
"Choose your local issue files above, then check which issues are complete. Issues 11–16 also need the repair files.":"Seleziona sopra la cartella con i file locali dei fascicoli, poi controlla quali sono completi. Per i fascicoli 11–16 servono anche i file di riparazione.",
"Ready to download the catalogue.":"Pronto per scaricare il catalogo.",
"Check which issues are complete in your local folder.":"Controlla quali fascicoli sono completi nella cartella locale.",
"Choose a local folder above.":"Scegli una cartella locale qui sopra.",
"Cancelling file check…":"Annullamento del controllo dei file…",
"Pausing…":"Pausa…",
"The full catalogue is ready.":"Il catalogo completo è pronto.",
"File check cancelled.":"Controllo dei file annullato.",
"No output folder selected.":"Nessuna cartella di destinazione selezionata.",
"Export ended.":"Esportazione terminata.",
"Reconnect ":"Ricollega ",
" to use your local files.":" per usare i tuoi file locali.",
"Incomplete clip":"Filmato incompleto",
"Close guide":"Chiudi la guida",
"Page navigation":"Navigazione tra le pagine",
"Bookmarks":"Segnalibri",
"Magazine content belongs to its respective owners.":"I contenuti della rivista appartengono ai rispettivi proprietari."
});
Object.assign(dict,{
"Ready to resume.":"Pronto per riprendere.",
"Ready to download this issue.":"Pronto per scaricare questo fascicolo.",
"Ready to check the local files for this issue.":"Pronto per controllare i file locali di questo fascicolo.",
"Choose the folder containing your issue files.":"Scegli la cartella che contiene i file del fascicolo.",
"Archive.org can be very slow. Keep this tab open while the images download.":"archive.org può essere molto lento. Lascia aperta questa scheda durante il download delle immagini.",
"A local copy of this issue is required for this option.":"Per questa opzione è necessaria una copia locale del fascicolo.",
"Resume PDF":"Riprendi il PDF",
"Finishing PDF…":"Completamento del PDF…",
"The PDF could not be created. Please try again.":"Impossibile creare il PDF. Riprova.",
"Folder connected. Ready to check this issue.":"Cartella collegata. Pronto per controllare questo fascicolo.",
"Folder selection cancelled.":"Selezione della cartella annullata.",
"PDF cancelled. Downloaded images are kept while you stay on this issue.":"Esportazione PDF annullata. Le immagini scaricate restano disponibili finché rimani in questo fascicolo.",
"PDF cancelled.":"Esportazione PDF annullata.",
"repair ZIP for issues 11–16":"file ZIP di riparazione per i fascicoli 11–16",
"Then recheck the folder and try again.":"Controlla di nuovo la cartella e riprova.",
"Add the original files for this issue to your selected folder.":"Aggiungi alla cartella selezionata i file originali di questo fascicolo.",
"Download the catalogue from Archive.org, including the repairs for issues 11–16. This can take a very long time. Keep this page open while it works.":"Scarica il catalogo da archive.org, inclusi i file di riparazione per i fascicoli 11–16. L’operazione può richiedere molto tempo. Lascia aperta questa pagina.",
"Choose your local issue files above, then check which issues are complete. Issues 11–16 also need the repair files.":"Seleziona sopra la cartella con i file locali dei fascicoli, poi controlla quali sono completi. Per i fascicoli 11–16 servono anche i file di riparazione.",
"Ready to download the catalogue.":"Pronto per scaricare il catalogo.",
"Check which issues are complete in your local folder.":"Controlla quali fascicoli sono completi nella cartella locale.",
"Choose a local folder above.":"Scegli una cartella locale qui sopra.",
"Cancelling file check…":"Annullamento del controllo dei file…",
"Pausing…":"Pausa…",
"The full catalogue is ready.":"Il catalogo completo è pronto.",
"File check cancelled.":"Controllo dei file annullato.",
"No output folder selected.":"Nessuna cartella di destinazione selezionata.",
"Export ended.":"Esportazione terminata.",
"Reconnect ":"Ricollega ",
" to use your local files.":" per usare i tuoi file locali.",
"Incomplete clip":"Filmato incompleto",
"Close guide":"Chiudi la guida",
"Missing files in issues":"File mancanti nei fascicoli",
"Save ZIP,":"Salva ZIP,",
"Resume export":"Riprendi l’esportazione",
"Choose an output folder when you start. Each issue is saved as a separate PDF. You can pause and resume while this page stays open.":"Scegli una cartella di destinazione all’avvio. Ogni fascicolo viene salvato come PDF separato. Puoi mettere in pausa e riprendere finché questa pagina resta aperta.",
"The PDFs are saved together in one ZIP. You can pause and resume while this page stays open.":"I PDF vengono salvati insieme in un unico file ZIP. Puoi mettere in pausa e riprendere finché questa pagina resta aperta."
});
Object.assign(dict,{
"Build ":"Crea ",
"Checking issue ":"Controllo del fascicolo ",
" of 172…":" di 172…",
", file ":", file ",
" issues are ready. ":" fascicoli sono pronti. ",
" need more local files.":" richiedono altri file locali.",
". These issues will be skipped. Add their files and check again to include them.":". Questi fascicoli verranno esclusi. Aggiungi i relativi file e ripeti il controllo per includerli.",
"Checking ZIP ":"Controllo dello ZIP ",
" files found":" file trovati",
" downloaded ":" scaricate ",
"Downloaded ":"Scaricate ",
"Finishing issue ":"Completamento del fascicolo ",
", page ":", pagina ",
"Adding issue ":"Aggiunta del fascicolo ",
" to ZIP…":" allo ZIP…",
" PDFs ready to save.":" PDF pronti per il salvataggio.",
" PDFs in ":" PDF in ",
" complete PDFs remain in ":" PDF completi restano in ",
"Paused. ":"In pausa. ",
"Export ended. ":"Esportazione terminata. ",
"Checking folder, ":"Controllo della cartella: ",
"Ready to resume.":"Pronto per riprendere.",
"Reconnect ":"Ricollega ",
" to use your local files.":" per usare i tuoi file locali.",
"Saved ":"Salvati ",
"Build all PDFs":"Crea tutti i PDF",
"Page ":"Pagina ",
"Gallery":"Galleria",
"Image ":"Immagine ",
"Gallery image ":"Immagine della galleria ",
"Remove saved ":"Rimuovi dai salvati ",
"Read ":"Leggi ",
"Saved page removed":"Pagina rimossa dai salvati",
"Page saved":"Pagina salvata"
});
Object.assign(dict,{'The Empire Strikes Back':"L'Impero colpisce ancora",'Star Trek: The Motion Picture':'Star Trek – Il film','Star Wars':'Star Wars'});
const keys=Object.keys(dict).sort((a,b)=>b.length-a.length);
const langKey='cinefex-language';
let lang='en';try{lang=localStorage.getItem(langKey)||'en'}catch{}
function normalizeArchiveBrand(value){return value.replace(/\b(?:Internet\s+(?:Archive|Archivio)|Archive\.org|Archivio\.org)\b/gi,'Archive.org')}
function normalizeItalianDateText(value){if(lang!=='it')return value;const months={january:'Gennaio',february:'Febbraio',march:'Marzo',april:'Aprile',may:'Maggio',june:'Giugno',july:'Luglio',august:'Agosto',september:'Settembre',october:'Ottobre',november:'Novembre',december:'Dicembre',gennaio:'Gennaio',febbraio:'Febbraio',marzo:'Marzo',aprile:'Aprile',maggio:'Maggio',giugno:'Giugno',luglio:'Luglio',agosto:'Agosto',settembre:'Settembre',ottobre:'Ottobre',novembre:'Novembre',dicembre:'Dicembre'};return value.replace(/\b(january|february|march|april|may|june|july|august|september|october|november|december|gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+(\d{4})\b/gi,(match,month,year)=>{const formatted=months[month.toLowerCase()];return (match===match.toUpperCase()?formatted.toUpperCase():formatted)+' '+year})}
function translate(s){let out;if(Object.prototype.hasOwnProperty.call(dict,s))out=dict[s];else{out=s;for(const k of keys){if(!out.includes(k))continue;if(/^[A-Za-z0-9]+$/.test(k)){const rx=new RegExp('(^|[^A-Za-z0-9_])'+k+'($|[^A-Za-z0-9_])','g');out=out.replace(rx,(_,before,after)=>before+dict[k]+after)}else{out=out.split(k).join(dict[k])}}}return normalizeItalianDateText(normalizeArchiveBrand(out))}
function localizeIssueDates(root){if(lang!=='it'||!root)return;const selectors='.issue-meta span:nth-child(2),#coverButton small';const nodes=[];if(root.matches?.(selectors))nodes.push(root);nodes.push(...(root.querySelectorAll?.(selectors)||[]));const months={january:'gennaio',february:'febbraio',march:'marzo',april:'aprile',may:'maggio',june:'giugno',july:'luglio',august:'agosto',september:'settembre',october:'ottobre',november:'novembre',december:'dicembre'};for(const el of nodes){const value=el.textContent.trim(),match=value.match(/^(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})$/i);if(!match)continue;const month=months[match[1].toLowerCase()];el.textContent=(value===value.toUpperCase()?month.toUpperCase():month[0].toUpperCase()+month.slice(1))+' '+match[2]}}
function isEditorialNode(node){return !!node.parentElement?.closest('#articleReading .article-prose,#articleReading .article-figure,#page,#paper,.article-content,.reading-content,.reading-view-content,#chapterList .story h3,#chapterList .story-related a,.stories,.stories,.title-name,.feature-detail,.film-card,.story-preview,#section,#videoTitle,#chooserTitle,.hit-title,.hit-snippet,.saved-page span:first-child')}
function translateNode(root){
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const nodes=[];
 while(walker.nextNode())nodes.push(walker.currentNode);
 for(const n of nodes){if(n.parentElement?.closest('script,style,svg,code,pre,textarea,[contenteditable="true"],#articleReading .article-prose,#articleReading .article-figure,#page,#paper,.article-content,.reading-content,.reading-view-content,#chapterList .story h3,#chapterList .story-related a,.stories,.title-name,.feature-detail,.film-card,.story-preview,#section,#videoTitle,#chooserTitle,.hit-title,.hit-snippet,.saved-page span:first-child'))continue;const v=n.nodeValue;if(!isEditorialNode(n)&&v.trim()){const t=translate(v);if(t!==v)n.nodeValue=t}}
 if(root.nodeType===1){const els=[root,...root.querySelectorAll('*')];for(const el of els){if(el.closest?.('#articleReading .article-prose,#articleReading .article-figure,#page,#paper,.article-content,.reading-content,.reading-view-content,#chapterList .story h3,#chapterList .story-related a,.stories,.title-name,.feature-detail,.film-card,.story-preview,#section,#videoTitle,#chooserTitle,.hit-title,.hit-snippet,.saved-page span:first-child'))continue;for(const a of ['placeholder','aria-label','title'])if(el.hasAttribute?.(a)){const v=el.getAttribute(a),t=translate(v);if(t!==v)el.setAttribute(a,t)}}}
 localizeIssueDates(root);
}
function setButton(){let b=document.getElementById('languageSwitch');if(!b){const nav=document.querySelector('header nav');if(nav){b=document.createElement('button');b.type='button';b.id='languageSwitch';b.className='language-switch';nav.append(b)}}if(b){b.textContent=lang==='it'?'EN':'IT';b.setAttribute('aria-label',lang==='it'?'Switch to English':"Passa all'italiano");b.title=b.getAttribute('aria-label')}}
function apply(){document.documentElement.lang=lang;setButton();if(lang==='it'){document.title=translate(document.title);translateNode(document.body);translateReaderOverlays(document)}}
function toggle(){lang=lang==='it'?'en':'it';try{localStorage.setItem(langKey,lang)}catch{}location.reload()}
document.addEventListener('click',e=>{if(e.target.closest('#languageSwitch'))toggle()});
function observeRoot(root){
  if(!root)return null;
  translateNode(root);
  const observer=new MutationObserver(records=>{
    for(const record of records){
      if(record.type==='childList'){
        record.addedNodes.forEach(node=>{
          if(node.nodeType===Node.TEXT_NODE){
            if(isEditorialNode(node))return;
            const value=node.nodeValue,translated=translate(value);
            if(value!==translated)node.nodeValue=translated;
            localizeIssueDates(node.parentElement);
          }else if(node.nodeType===Node.ELEMENT_NODE){
            translateNode(node);
          }
        });
      }else if(record.type==='characterData'){
        if(isEditorialNode(record.target))continue;
        const value=record.target.nodeValue,translated=translate(value);
        if(value!==translated)record.target.nodeValue=translated;
        localizeIssueDates(record.target.parentElement);
      }
    }
  });
  observer.observe(root,{subtree:true,childList:true,characterData:true});
  return observer;
}
function translateReaderOverlays(doc){
  const help=doc.querySelector('#help');
  if(help){
    const dl=help.querySelector('dl');
    if(dl){
      const hasGallery=!!doc.defaultView.ISSUE?.pages?.some(page=>page.gallery);
      const hasHideControls=!!doc.getElementById('hideControlsButton')||!!doc.getElementById('hideControlsToolbar');
      dl.innerHTML=`<dt>Navigazione tra le pagine</dt>
<dd class="desktop-controls">Usa i <strong>tasti freccia sinistra e destra</strong>, oppure <strong>scorri sulla pagina</strong>. La <strong>barra spaziatrice</strong> va avanti; <strong>Maiusc + barra spaziatrice</strong> torna indietro.</dd>
<dd class="mobile-controls"><strong>Scorri verso sinistra</strong> per andare alla pagina successiva o <strong>verso destra</strong> per tornare indietro. Puoi anche toccare il bordo sinistro o destro della pagina oppure usare le frecce in basso.</dd>
<dt>Indice</dt><dd>Apri <strong>Indice</strong> per scegliere un articolo. Il cursore in basso permette di spostarti nel fascicolo.</dd>
<dt>Ingrandimento</dt><dd>Il comando di ingrandimento nella barra degli strumenti offre livelli preimpostati e un cursore. <strong>Adatta</strong> mostra l’intera pagina.</dd>
<dd class="desktop-controls">Quando la pagina è ingrandita, fai clic e trascina la pagina per spostarti al suo interno.</dd>
<dd class="mobile-controls">Allarga o stringi due dita per ingrandire o ridurre la pagina, quindi trascinala per spostarti. Torna a <strong>Adatta</strong> per scorrere tra le pagine.</dd>
${hasGallery?'<dt>Gallerie</dt><dd>Tocca una miniatura per cambiare immagine. <strong>Nascondi immagini</strong> chiude le miniature; <strong>Immagini</strong> le mostra di nuovo.</dd>':''}
<dt>Segnalibri</dt><dd>La posizione di lettura viene ricordata automaticamente. <strong>Salva pagina</strong> aggiunge un segnalibro nell’<strong>Indice</strong>.</dd>
${hasHideControls?'<dt>Nascondi i comandi</dt><dd>Scegli <strong>Nascondi i comandi</strong> nella barra degli strumenti in alto oppure nell’<strong>Indice</strong> per visualizzare a tutto schermo la pagina. Usa <strong>Esc</strong> o il comando <strong>Indietro</strong> del browser per ripristinare i comandi. Su uno schermo tattile puoi anche <strong>toccare il centro</strong>.</dd>':''}`;
    }
    const heading=help.querySelector('h2');if(heading)heading.textContent='Comandi di lettura';
    const about=help.querySelector('.about');
    if(about){
      const textNode=[...about.childNodes].find(node=>node.nodeType===Node.TEXT_NODE&&node.nodeValue.trim());
      if(textNode)textNode.nodeValue='I contenuti della rivista appartengono ai rispettivi proprietari. Le traduzioni italiane sono assistite dall’IA e possono contenere errori o omissioni. ';
      const link=about.querySelector('a');if(link)link.textContent='File originali su Archive.org';
    }
    const close=help.querySelector('[data-close="help"]');if(close)close.setAttribute('aria-label','Chiudi la guida');
  }

  const info=doc.querySelector('#readerInfo');
  if(info){
    const local=info.querySelector('.local-files');
    if(local){
      const heading=local.querySelector('h3');if(heading)heading.textContent='File locali';
      const paragraph=local.querySelector('p:not(.folder-note):not(.folder-status)');
      const link=paragraph?.querySelector('a');
      if(paragraph&&link){
        link.textContent='file ZIP di riparazione per i fascicoli 11–16';
        paragraph.replaceChildren(
          doc.createTextNode('Inserisci in un’unica cartella i file scaricati dei fascicoli e il '),
          link,
          doc.createTextNode(', poi selezionala qui sotto. I file ZIP possono restare compressi. Puoi usare anche le cartelle già estratte. Vengono controllate automaticamente anche le sottocartelle.')
        );
      }
    }
    const archiveLink=info.querySelector('p a[href*="archive.org/details/cinefex-index"]');
    if(archiveLink)archiveLink.textContent='Archive.org';
  }

}
function observeReaderFrame(){
  const frame=document.querySelector('#reader[name="cinefex-session"]');
  if(!frame)return;
  let frameObserver=null;
  const attach=()=>{
    try{
      const doc=frame.contentDocument;
      if(!doc?.body)return;
      frameObserver?.disconnect();
      translateReaderOverlays(doc);
      frameObserver=observeRoot(doc.body);
    }catch{}
  };
  frame.addEventListener('load',attach);
  attach();
}
function init(){
  apply();
  if(lang==='it'){
    observeRoot(document.body);
    observeReaderFrame();
  }
}
if(document.readyState==='loading'){
  document.addEventListener('DOMContentLoaded',init,{once:true});
}else{
  init();
}
})();
