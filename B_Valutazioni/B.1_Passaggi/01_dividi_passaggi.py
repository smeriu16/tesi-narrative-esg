"""Divide i testi dei report e gli articoli selezionati in passaggi di tre frasi consecutive e segna,
per ogni passaggio, se contiene almeno un termine del dizionario ESG. Salva 01a_passaggi.csv.
"""
import csv
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
import lessico

A = Path("..") / ".." / "A_Corpus"

passaggi = []
visti = set()


def aggiungi(id_passaggio, fonte, impresa, anno, documento, testo):
    """Aggiunge un passaggio, se non è già presente per quel documento e impresa."""
    chiave = (documento, impresa, testo)
    if chiave not in visti:
        visti.add(chiave)
        termini = lessico.termini_esg(testo)
        passaggi.append({
            "id": id_passaggio,
            "fonte": fonte,
            "impresa": impresa,
            "anno": anno,
            "documento": documento,
            "esg": bool(termini),
            "testo": testo,
        })


# Report e testi Comcast: dalle righe alle frasi, poi blocchi da tre
file_testo = list((A / "A.1_Report" / "03a_TESTI REPORT").glob("*.txt")) + list((A / "A.1_Report" / "06a_TESTI COMCAST").glob("*.txt"))
for file in sorted(file_testo, key=lambda f: (f.parent.name[4:], f.name)):  # ordine fisso: prima TESTI COMCAST, poi TESTI REPORT
    frasi = lessico.frasi_di_prosa(file.read_text(encoding="utf-8"))
    # Il numero si assegna prima di togliere i doppioni, così coincide con il codice delle valutazioni
    for numero, blocco in enumerate(lessico.blocchi(frasi, 3)):
        id_passaggio = f"R:{file.stem}:{numero:04d}"
        aggiungi(id_passaggio, "Report", file.stem.rsplit("_", 1)[0], file.stem[-4:], file.name, blocco)

# Articoli: i brani del filtro, divisi in frasi e poi in blocchi da tre
with open(A / "A.3_Stampa" / "02a_selezione.jsonl", encoding="utf-8") as file:
    for riga in file:
        voce = json.loads(riga)
        numero = 0  # si conta in tutta la coppia articolo-impresa, non brano per brano
        for brano in voce["brani"]:
            frasi = lessico.frasi(html.unescape(brano))
            for blocco in lessico.blocchi(frasi, 3):
                id_passaggio = f"{voce['fonte']}:{voce['id']}:{voce['impresa']}:{numero:03d}"
                aggiungi(id_passaggio, voce["fonte"], voce["impresa"], voce["data"][:4], voce["id"], blocco)
                numero += 1

with open("01a_passaggi.csv", "w", newline="", encoding="utf-8") as file:
    scrittore = csv.DictWriter(file, fieldnames=["id", "fonte", "impresa", "anno", "documento", "esg", "testo"])
    scrittore.writeheader()
    scrittore.writerows(passaggi)

print(len(passaggi), "passaggi")
print(sum(p["esg"] for p in passaggi), "passaggi ESG")
for fonte in ["Report", "Guardian", "NYT"]:
    print(fonte, sum(p["fonte"] == fonte for p in passaggi))