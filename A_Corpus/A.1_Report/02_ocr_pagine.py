"""Ricava con l'OCR il testo delle pagine che nel PDF sono solo un'immagine.

Serve ai due «CSR Update» Disney 2017 e 2018: quasi tutte le pagine sono impaginate come una
sola immagine, e senza OCR di quei report resterebbero poche centinaia di parole. Negli altri
report le pagine senza testo sono copertine e retro, e lì non serve.

Per ogni PDF passato: le pagine con meno di 20 parole estraibili e almeno un'immagine si
rendono a 300 dpi in una cartella temporanea e si leggono con l'OCR di Windows
(ocr_windows.ps1). Il risultato va accanto al PDF, in <nome>_ocr.json: il testo pagina per
pagina, con motore, lingua e risoluzione. 03_estrai_pdf.py lo usa al posto delle pagine vuote.

Uso:  python -I ocr_pagine.py ..\\dati\\report\\disney\\disney_2017.pdf ..\\dati\\report\\disney\\disney_2018.pdf
"""
import datetime
import json
import pathlib
import subprocess
import sys
import tempfile

import pymupdf as fitz

QUI = pathlib.Path(__file__).resolve().parent
SCRIPT_OCR = QUI / "02_ocr_windows.ps1"
DPI = 300
SOGLIA_PAROLE = 20


def pagine_da_leggere(doc):
    return [i for i, p in enumerate(doc) if len(p.get_text().split()) < SOGLIA_PAROLE and p.get_images()]


def ocr(pdf):
    fitz.TOOLS.mupdf_display_errors(False)
    with fitz.open(pdf) as doc, tempfile.TemporaryDirectory() as tmp:
        indici = pagine_da_leggere(doc)
        if not indici:
            print(f"{pdf.name}: nessuna pagina da leggere")
            return
        immagini = []
        for i in indici:
            percorso = pathlib.Path(tmp) / f"p{i + 1:03d}.png"
            doc[i].get_pixmap(dpi=DPI).save(percorso)
            immagini.append(str(percorso))
        uscita = pathlib.Path(tmp) / "ocr.json"
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT_OCR),
                        str(uscita), *immagini], check=True)
        letti = json.loads(uscita.read_text(encoding="utf-8"))
    pagine = {str(i + 1): "\n".join(r["testo"] for r in l["righe"]) for i, l in zip(indici, letti)}
    dest = pdf.with_name(pdf.stem + "_ocr.json")
    dest.write_text(json.dumps({
        "pdf": pdf.name, "motore": "Windows.Media.Ocr", "lingua": letti[0]["lingua"], "dpi": DPI,
        "creato_il": datetime.date.today().isoformat(), "pagine": pagine,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    parole = sum(len(t.split()) for t in pagine.values())
    print(f"{pdf.name}: {len(pagine)} pagine lette, {parole} parole -> {dest.name}")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        ocr(pathlib.Path(arg).resolve())
