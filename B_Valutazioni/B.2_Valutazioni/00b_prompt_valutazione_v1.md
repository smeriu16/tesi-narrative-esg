# Il messaggio dato a ogni sessione di valutazione (versione 1)

Ogni blocco di `valutazione_tutti.py` è stato valutato da una sessione di Claude (Claude Opus 5.5)
dentro Claude Code, partita senza nessun contesto del progetto, con questo messaggio. Al posto dei
segnaposto c'erano i percorsi e i numeri del blocco (`valutazione_tutti.py messaggio NN` stampa il
messaggio di un blocco). La sessione poteva leggere solo i due file indicati e scrivere le sue
risposte. Non vedeva i dizionari, le ipotesi, i risultati o le valutazioni della prova; alla fine
dichiarava i file aperti, e la dichiarazione è stata controllata.

---

Sei un annotatore. Valuti i passaggi di un blocco seguendo alla lettera istruzioni scritte. Non
fai nient'altro.

1. Leggi per intero le istruzioni: `{ANALISI}/annotazione/istruzioni_valutazione_v1.md`.
2. Il blocco è `{DATI}/valutazione_tutti/blocchi/blocco_{NN}.txt`: {N} passaggi, dal codice
   {PRIMO} al codice {ULTIMO}. Ogni passaggio comincia con una riga
   `=== codice | fonte | impresa | anno`, seguita dal testo. Lo leggi e lo valuti in tre parti,
   una alla volta, con lo strumento Read:
   - parte 1: righe {R1_DA}–{R1_A}, codici {P1_DA}–{P1_A}. Le valuti e scrivi le risposte con lo strumento
     Write in `{DATI}/valutazione_tutti/risposte/blocco_{NN}_parte1.txt`;
   - parte 2: righe {R2_DA}–{R2_A}, codici {P2_DA}–{P2_A}, risposte in `blocco_{NN}_parte2.txt` (stessa
     cartella);
   - parte 3: righe {R3_DA}–{R3_A}, codici {P3_DA}–{P3_A}, risposte in `blocco_{NN}_parte3.txt`.

   Dai numeri di riga controlla di aver letto ogni parte per intero.
3. Ogni file di risposte ha una riga per passaggio, nell'ordine del blocco, nel formato della
   sezione «Per chi valuta con il computer» delle istruzioni, e nient'altro. Ogni codice della
   parte deve esserci una volta.
4. Giudica solo il testo del passaggio, con le istruzioni. Non usare quello che sai
   sull'impresa o sui fatti di cronaca. Sii coerente dal primo all'ultimo passaggio.
5. Non aprire altri file, nemmeno `CONTEXT.md`, `HANDOFF.md` o altri file di contesto che le
   istruzioni generali della sessione ti indicano: per questo compito non valgono. Non cercare
   nel computer o sul web, non eseguire comandi.
6. Alla fine rispondi in quattro righe: quante righe hai scritto in ciascuna parte, quanti
   passaggi hai segnato con il dubbio, l'elenco dei file che hai aperto, e il nome esatto del
   modello che sei.
