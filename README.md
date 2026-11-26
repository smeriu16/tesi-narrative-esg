# Narrative ESG nel settore cinematografico e audiovisivo: codici dell'analisi

Codici usati nella tesi di laurea magistrale *Analisi delle convergenze e divergenze nelle narrative ESG del settore cinematografico e dei media* (Lucia Smerilli, Università Cattolica del Sacro Cuore, a.a. 2025/2026). La tesi confronta i report di sostenibilità di Disney, Comcast, Warner Bros. Discovery, Paramount e Netflix con la loro rappresentazione nel Guardian e nel New York Times, dal 2017 al 2025.

L'elenco dei codici, con la funzione di ciascuno, è nella Tabella A.32 dell'appendice della tesi.

## Struttura

| Cartella | Contenuto |
|---|---|
| `A_Corpus/A.1_Report` | OCR, estrazione del testo dai report e dalle pagine Comcast archiviate, lunghezza e disponibilità dei report |
| `A_Corpus/A.2_Dizionari` | Estrazione dei termini di Davidescu et al. (2026) e unione con il dizionario per l'audiovisivo |
| `A_Corpus/A.3_Stampa` | Scaricamento degli articoli dalle API del Guardian e del New York Times e selezione degli articoli pertinenti |
| `A_Corpus/A.4_Dizionario_definitivo` | Dizionario ESG definitivo (343 termini) |
| `B_Valutazioni` | Divisione in passaggi, valutazione dei passaggi, campione di verifica e accordo tra autrice e modello |
| `C_Misure` | Misure del capitolo 3 (agende, valutazione, critica della stampa e disclosure, robustezza, dissimilarità) |
| `FIGURE` | Figure del capitolo 3 |

I file con lo stesso numero iniziale vanno eseguiti in ordine (01, 02, …) all'interno di ogni cartella, e le cartelle nell'ordine A, B, C, FIGURE. Ogni codice va lanciato dalla propria cartella. `lessico.py` (funzioni comuni per nomi delle imprese, dizionario e frasi) è copiato nelle cartelle che lo usano.

## Dati non inclusi

Il repository contiene i codici, i dizionari e l'inventario dei report. Non contiene:

- i testi degli articoli del Guardian e del New York Times, protetti dal diritto d'autore e dalle condizioni d'uso delle API; si possono riscaricare con `A_Corpus/A.3_Stampa/01_scarica_stampa.py`, con le proprie chiavi API nelle variabili d'ambiente `GUARDIAN_API_KEY` e `NYT_API_KEY`;
- i PDF e i testi dei report, scaricabili dagli indirizzi riportati in `A_Corpus/A.1_Report/01a_inventario_report.csv`;
- i file intermedi con il testo dei passaggi.

## Valutazione dei passaggi

La valutazione dei passaggi (tema E, S, G o Non ESG e valutazione 0, 0,5 o 1) è stata svolta da sessioni di Claude (Claude Opus 5.5) con le istruzioni in `B_Valutazioni/B.2_Valutazioni/00a_istruzioni_valutazione_v1.md` e il messaggio in `00b_prompt_valutazione_v1.md`, e verificata dall'autrice su un campione di 457 passaggi (paragrafo 3.4.4 e appendice A.3 della tesi). Il file delle istruzioni è riportato senza modifiche, perché la sua impronta SHA-256 è citata nella tesi. `01_valutazione_tutti.py` prepara i blocchi di passaggi e riunisce le risposte; i percorsi delle cartelle di lavoro indicati al suo interno vanno adattati.

## Requisiti

Python 3 con pandas, NumPy, SciPy, scikit-learn, matplotlib, openpyxl, PyMuPDF, BeautifulSoup e requests. L'OCR di `02_ocr_windows.ps1` usa il motore OCR incluso in Windows.
