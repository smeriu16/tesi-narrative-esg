"""Estrae il testo dai PDF dei report (cartella 01b) e lo salva in 03a_TESTI REPORT, un file .txt per report.

Toglie intestazioni e piè di pagina ripetuti (righe brevi presenti su almeno il 30% delle pagine)
e, per Disney 2017 e 2018, usa il testo OCR di 02a_OCR al posto delle pagine che sono solo un'immagine.
"""
import collections
import json
import re
from pathlib import Path

import pymupdf

pdf = Path("01b_RISCARICATI A MANO")
ocr = Path("02a_OCR")
uscita = Path("03a_TESTI REPORT")
uscita.mkdir(exist_ok=True)
pymupdf.TOOLS.mupdf_display_errors(False)


def normalizza(riga):
    """Tratta allo stesso modo maiuscole e numeri: «Page 12» e «page 13» sono uguali."""
    return re.sub(r"\d+", "#", riga.strip().lower())


def leggi_pagine(percorso):
    """Legge il PDF e restituisce una lista di pagine, ognuna con le sue righe."""
    pagine = []
    with pymupdf.open(percorso) as documento:
        for pagina in documento:
            pagine.append(pagina.get_text("text").splitlines())
    return pagine


def aggiungi_ocr(pagine, percorso):
    """Per le pagine quasi vuote, usa il testo dell'OCR se esiste."""
    file_ocr = ocr / (percorso.stem + "_ocr.json")
    if file_ocr.exists():
        da_ocr = json.loads(file_ocr.read_text(encoding="utf-8"))["pagine"]
        for numero, righe in enumerate(pagine):
            chiave = str(numero + 1)
            if chiave in da_ocr and len(" ".join(righe).split()) < 20:
                pagine[numero] = da_ocr[chiave].splitlines()


def righe_ripetute(pagine):
    """Trova le righe brevi presenti su almeno il 30% delle pagine."""
    conta = collections.Counter()
    for righe in pagine:
        conta.update({normalizza(riga) for riga in righe if riga.strip()})

    soglia = 0.3 * len(pagine)
    ripetute = set()
    for riga, volte in conta.items():
        if volte >= soglia and len(riga) < 120:
            ripetute.add(riga)
    return ripetute


def pulisci(pagine):
    """Toglie le righe ripetute e ricompone il testo."""
    ripetute = righe_ripetute(pagine)
    tenute = []
    for righe in pagine:
        for riga in righe:
            if riga.strip() and normalizza(riga) not in ripetute:
                tenute.append(riga)

    testo = "\n".join(tenute)
    testo = re.sub(r"(\w)-\n(\w)", r"\1\2", testo)
    testo = re.sub(r"[ \t\u00a0]+", " ", testo)
    return testo.strip()


totale = 0
for percorso in sorted(pdf.glob("*.pdf")):
    if "complementare" in percorso.name:
        continue
    pagine = leggi_pagine(percorso)
    aggiungi_ocr(pagine, percorso)
    testo = pulisci(pagine)
    destinazione = uscita / (percorso.stem + ".txt")
    destinazione.write_text(testo, encoding="utf-8")
    totale = totale + 1

print(totale, "report salvati")