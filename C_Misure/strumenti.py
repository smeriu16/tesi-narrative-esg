"""Strumenti comuni ai codici delle misure: i dati, la nota sulle celle piccole, gli intervalli, la distanza tra le agende.

Gli altri codici li usano con `import strumenti`.
"""
import math
import random

import pandas as pd

TEMI = ["E1", "E5", "S1", "S2", "S3", "S4", "G1"]
NOMI_TEMI = {"E1": "Emissioni ed energia", "E5": "Materiali e rifiuti", "S1": "Lavoro dei dipendenti",
             "S2": "Lavoro su progetto e fornitori", "S3": "Territori delle riprese",
             "S4": "Pubblico e contenuti", "G1": "Governance e integrità"}
IMPRESE = ["Disney", "Comcast", "Warner Bros.", "Paramount", "Netflix"]
TRIENNI = ["2017-19", "2020-22", "2023-25"]
RIPETIZIONI = 1000  # quante volte si ricampiona per un intervallo


def carica_validi():
    """I passaggi ESG validi (Claude li giudica E, S o G), con due colonne in più:
    - fonte_2: Report oppure Stampa (Guardian e NYT insieme);
    - coppia: il documento a cui appartiene il passaggio (un report, o una coppia articolo-impresa).
    """
    misure = pd.read_csv("01a_passaggi_misure.csv")
    validi = misure[misure["tema_codice"].isin(["E", "S", "G"])].copy()
    validi["fonte_2"] = validi["fonte"].where(validi["fonte"] == "Report", "Stampa")
    validi["coppia"] = validi["fonte"] + ":" + validi["documento"] + ":" + validi["impresa"]
    return validi


def nota(n):
    """La nota per le celle con meno di 20 passaggi (scelta dell'autrice)."""
    if n < 20:
        return "* meno di 20 passaggi"
    return ""


def repliche(df, colonna="valutazione_num", seme=2026):
    """Ricalcola la media della colonna RIPETIZIONI volte, ricampionando per documento (bootstrap).

    - Report: a due stadi. Si estraggono a caso i report, con reimmissione (lo stesso report può uscire
      due volte), poi i passaggi dentro ogni report estratto. Così conta anche l'incertezza tra report.
    - Stampa: si estraggono le coppie articolo-impresa, ognuna con tutti i suoi passaggi, perché i
      passaggi dello stesso articolo non sono indipendenti.
    """
    caso = random.Random(seme)
    documenti = [gruppo[colonna].tolist() for _, gruppo in df.groupby("coppia")]
    e_report = (df["fonte"] == "Report").all()
    medie = []
    for _ in range(RIPETIZIONI):
        estratti = caso.choices(documenti, k=len(documenti))
        valori = []
        for documento in estratti:
            if e_report:
                valori += caso.choices(documento, k=len(documento))
            else:
                valori += documento
        medie.append(sum(valori) / len(valori))
    return medie


def intervallo(medie):
    """L'intervallo al 95%: tolgo il 2,5% dei valori più bassi e il 2,5% dei più alti."""
    ordinate = sorted(medie)
    return ordinate[int(0.025 * len(ordinate))], ordinate[int(0.975 * len(ordinate)) - 1]


def media_con_intervallo(df, colonna="valutazione_num"):
    """Media, limite basso e limite alto dell'intervallo al 95%."""
    if len(df) == 0:
        return None, None, None
    basso, alto = intervallo(repliche(df, colonna))
    return df[colonna].mean(), basso, alto


def dissimilarita(p, q):
    """Indice di dissimilarità (Duncan e Duncan, 1955) tra due agende, in %.

    Metà della somma delle differenze tra le quote dei temi: 0 = agende uguali, 100 = nessun tema in comune.
    """
    p = [x / sum(p) for x in p]
    q = [x / sum(q) for x in q]
    return 100 * sum(abs(a - b) for a, b in zip(p, q)) / 2
