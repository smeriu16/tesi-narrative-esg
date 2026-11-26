"""Distanza tra l'agenda dei report e quella della stampa: indice di dissimilarità (Duncan e Duncan, 1955).

D = ½ · Σ |pᵢ − qᵢ|, dove pᵢ e qᵢ sono le quote del tema i nell'agenda dei report e in quella della stampa.
Va da 0 (agende uguali) a 1 (nessun tema in comune); si legge come la quota dell'agenda che dovrebbe
spostarsi da un tema all'altro per rendere uguali le due agende. È la stessa misura usata per la
convergenza delle agende da Sigelman e Buell (2004) e, più di recente, da Martel e Nadeau (2025).

Dati: i passaggi ESG validi con i pesi dei sette temi (01a_passaggi_misure.csv, da 01_prepara_misure.py).
Soglia del caso: test di permutazione (Good, 2005), 1.000 mescolamenti, seme 2026.
"""
import random
import sys

import pandas as pd

sys.path.insert(0, ".")
import strumenti
from strumenti import IMPRESE, TEMI, TRIENNI, nota


def dissimilarita(p, q):
    """Metà della somma delle differenze tra le quote, tema per tema."""
    p = [x / sum(p) for x in p]
    q = [x / sum(q) for x in q]
    return sum(abs(a - b) for a, b in zip(p, q)) / 2


def soglia_del_caso(df, volte=1000):
    """Come in 03_agende.py: mescolo a caso le etichette Report e Stampa e ricalcolo 1000 volte."""
    caso = random.Random(2026)
    etichette = df["fonte_2"].tolist()
    pesi = df[TEMI].values.tolist()
    risultati = []
    for _ in range(volte):
        caso.shuffle(etichette)
        report = [0.0] * len(TEMI)
        stampa = [0.0] * len(TEMI)
        for etichetta, peso in zip(etichette, pesi):
            somma = report if etichetta == "Report" else stampa
            for i in range(len(TEMI)):
                somma[i] += peso[i]
        risultati.append(dissimilarita(report, stampa))
    risultati.sort()
    return risultati[int(0.95 * volte)]


# 1. I passaggi ESG validi con almeno uno dei sette temi
validi = strumenti.carica_validi()
con_tema = validi[validi[TEMI].sum(axis=1) > 0]

# 2. Per ogni impresa e triennio (e per tutte le imprese insieme): le due agende e la loro dissimilarità
righe = []
celle = [(impresa, triennio) for impresa in IMPRESE for triennio in TRIENNI] + [("Tutte", t) for t in TRIENNI]
for impresa, triennio in celle:
    df = con_tema[con_tema["triennio"] == triennio]
    if impresa != "Tutte":
        df = df[df["impresa"] == impresa]
    report = df[df["fonte_2"] == "Report"]
    stampa = df[df["fonte_2"] == "Stampa"]
    if len(report) == 0 or len(stampa) == 0:
        continue
    pesi_report = report[TEMI].sum()
    pesi_stampa = stampa[TEMI].sum()
    d = dissimilarita(pesi_report.tolist(), pesi_stampa.tolist())
    s = soglia_del_caso(df)
    riga = {"impresa": impresa, "triennio": triennio}
    riga.update({f"report {t}": round(pesi_report[t], 1) for t in TEMI})
    riga.update({f"stampa {t}": round(pesi_stampa[t], 1) for t in TEMI})
    riga.update({"passaggi report": len(report), "passaggi stampa": len(stampa),
                 "dissimilarità %": round(100 * d, 1), "soglia del caso %": round(100 * s, 1),
                 "oltre il caso": "sì" if d > s else "no", "nota": nota(min(len(report), len(stampa)))})
    righe.append(riga)
risultato = pd.DataFrame(righe)
risultato.to_csv("07a_dissimilarita.csv", index=False)
print(risultato[["impresa", "triennio", "dissimilarità %", "soglia del caso %", "oltre il caso", "nota"]].to_string(index=False))
