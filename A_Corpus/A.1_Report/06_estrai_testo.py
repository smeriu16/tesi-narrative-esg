"""Estrae il testo dalle pagine HTML del report Comcast salvate da Internet Archive (05a_PAGINE COMCAST)
e lo salva in 06a_TESTI COMCAST, togliendo menu, intestazioni, piè di pagina e righe ripetute.
L'anno da elaborare si indica nella variabile anno.
"""
import collections
import re
from pathlib import Path

from bs4 import BeautifulSoup

anno = "2017"
cartella = Path("05a_PAGINE COMCAST") / anno
uscita = Path("06a_TESTI COMCAST")
uscita.mkdir(exist_ok=True)


def righe_pagina(percorso):
    """Legge una pagina e restituisce la lista delle sue righe di testo."""
    html = percorso.read_text(encoding="utf-8")
    pagina = BeautifulSoup(html, "html.parser")

    for parte in pagina(["script", "style", "noscript", "svg", "header", "footer", "nav"]):
        parte.decompose()

    contenuto = pagina.find("main") or pagina

    # Andiamo a capo solo dove finisce un blocco di testo
    for interruzione in contenuto("br"):
        interruzione.replace_with("\n")

    for blocco in contenuto(["p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6"]):
        blocco.append("\n")

    righe = []
    for riga in contenuto.get_text(" ").splitlines():
        riga = re.sub(r"\s+", " ", riga).strip()
        if riga:
            righe.append(riga)
    return righe


# Leggiamo tutte le pagine dell'anno, in ordine di numero
tutte = []
for percorso in sorted(cartella.glob("*.html")):
    tutte.append(righe_pagina(percorso))

# Contiamo su quante pagine compare ogni riga
conta = collections.Counter()
for righe in tutte:
    conta.update(set(righe))

# Una riga ripetuta su almeno il 30% delle pagine è un menu: la togliamo
soglia = 0.3 * len(tutte)
tenute = []
for righe in tutte:
    for riga in righe:
        if conta[riga] < soglia:
            tenute.append(riga)

destinazione = uscita / f"comcast_{anno}.txt"
destinazione.write_text("\n".join(tenute), encoding="utf-8")

print(len(tutte), "pagine")
print(len(tenute), "righe tenute")
print(len(" ".join(tenute).split()), "parole")