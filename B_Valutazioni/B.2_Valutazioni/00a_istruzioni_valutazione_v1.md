# Istruzioni di valutazione dei passaggi, versione 1

**Congelate il 28/10/2026, prima della verifica.** Valgono per due lavori:

- la valutazione di tutti i 6.525 passaggi ESG, fatta da Claude;
- la verifica alla cieca di Lucia sui 457 passaggi del campione.

Non si modificano. Se dopo il primo gruppo della verifica serve correggerle, si scrive una
versione 2 motivata, e l'accordo finale si misura solo su passaggi nuovi (richiesta del
correlatore, 28/10/2026). L'impronta sha256 di questo file è registrata in `CONTEXT.md`.

Riuniscono senza cambiarne la sostanza:

- il codebook del foglio `3_Codebook` (`per-lucia/Lucia_capitolo3_file-di-lavoro.xlsx`);
- le due precisazioni fissate prima della prova;
- i casi ricorrenti decisi durante la prova del 24–26/10 (`istruzioni_annotazione.md`).

Qui sono scritti come regole, senza rimandi a passaggi del campione.

## Che cosa si riceve

Per ogni passaggio:

- un codice;
- la fonte: Report (report di sostenibilità dell'impresa) o Stampa (Guardian o New York Times;
  del New York Times solo titolo e sommario);
- l'impresa;
- l'anno;
- il testo: tre frasi consecutive.

Non si sa quali termini ESG contenga né come lo abbiano classificato i dizionari. Si giudica
solo il testo; non serve sapere altro sull'impresa.

## Etichetta 1: Tema

Si legge il passaggio e ci si chiede di quale tema ESG parla.

| Tema | Di cosa parla il passaggio |
|---|---|
| E - Ambiente | Clima, emissioni, energia, rifiuti, riciclo, produzione sostenibile dei set, acqua, biodiversità. |
| S - Sociale | Persone: dipendenti, troupe e freelance, sindacati e scioperi, salari, salute e sicurezza, molestie, diversità e inclusione, comunità locali, rappresentazione nei contenuti, accessibilità. |
| G - Governance | Come è guidata l'impresa: consiglio di amministrazione, retribuzione dei dirigenti, etica, corruzione, lobbying, donazioni politiche, diritti umani nelle scelte di business, privacy. |
| Non ESG | Il passaggio non parla di sostenibilità: incassi, recensioni, uscite, casting, trame. Anche quando contiene una parola ESG per caso («green» in Green Book, la «diversity» di un catalogo). |

Se ci sono più temi, si sceglie quello principale, cioè quello su cui il passaggio dice qualcosa
dell'impresa.

## Etichetta 2: Valutazione

Come il passaggio presenta ciò che l'impresa fa su quel tema. Resta vuota se il tema è Non ESG.

| Valore | Quando |
|---|---|
| 0 - negativa | L'impresa appare in torto: danno, ritardo, promessa mancata, critica, protesta, causa, sciopero contro di lei, accusa di ipocrisia. |
| 0,5 - neutra | Descrive senza giudicare, oppure il giudizio è misto (un merito e una critica insieme), oppure riporta solo un fatto. |
| 1 - positiva | L'impresa appare virtuosa: risultato raggiunto, impegno presentato come merito, premio, iniziativa lodata. Vale anche quando è l'impresa a lodarsi da sola nel proprio report. |

## Tre regole

1. Conta il giudizio sull'impresa, non se le parole sono allegre o cupe.
2. Un impegno futuro presentato come merito («raggiungeremo zero emissioni nette entro il 2040»)
   vale 1.
3. Se l'etichetta è incerta, si sceglie la più probabile e si segna il dubbio.

## Due precisazioni

- **L'impresa è quella indicata.** Se il passaggio parla soprattutto di un'altra impresa o del
  settore, il tema è quello del passaggio e la valutazione riguarda come ne esce l'impresa
  indicata. Se l'impresa indicata non c'entra con il tema ESG, la valutazione è 0,5 e lo si
  scrive nelle note.
- **Testo rotto dei report** (indici, frammenti di tabelle, frasi incollate dall'impaginazione):
  si valuta quello che si capisce. Se non si capisce di che cosa parla, è Non ESG, con una nota.

## Casi ricorrenti

- Una critica rivolta al settore, con l'impresa indicata compresa, vale 0. Se l'impresa non è
  nominata o non c'entra, vale 0,5, con una nota.
- Se l'impresa è attaccata da attori politici proprio per le sue politiche o i suoi contenuti
  inclusivi (per esempio da un governo, da un'autorità di regolazione o da un imprenditore), vale
  0,5 con dubbio: l'impresa è criticata, ma sul tema ESG non appare in torto. Uno scontro con un
  governo o con uno Stato su questi temi è G.
- Se l'impresa ritira un contenuto o interrompe un rapporto con un artista dopo accuse o
  critiche, vale 1 con dubbio.
- Gli scandali di molestie che coinvolgono i vertici sono S, con valutazione 0.
- Antitrust e acquisizioni sono Non ESG.
- Gli indici GRI e SASB e le tabelle di rimando sono G, con valutazione 0,5.
- Un progresso verso un obiettivo dichiarato nel report vale 1, anche se l'obiettivo non è ancora
  raggiunto.

## Per chi valuta con il computer: il formato della risposta

Una riga per passaggio, nello stesso ordine, con cinque campi separati da una barra verticale:

```
T0001|S|0|no|critica alle condizioni di lavoro sui set
```

1. il codice del passaggio;
2. il tema: `E`, `S`, `G` oppure `N` (Non ESG);
3. la valutazione: `0`, `0.5` oppure `1`, e `-` se il tema è `N`;
4. il dubbio: `si` oppure `no`;
5. una nota breve, al massimo 15 parole, senza barre verticali e senza copiare il testo del
   passaggio.

Nient'altro: niente intestazione, niente righe vuote, niente commenti.
