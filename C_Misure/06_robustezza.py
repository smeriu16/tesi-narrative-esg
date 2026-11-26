"""Controlli di robustezza (blocco E): i risultati principali reggono se cambio qualcosa?

Controlli eseguiti:
1. Guardian e NYT separati;
2. stampa = solo Guardian;
3. senza gli anni AT&T di Warner (2018–2021) e, a parte, senza Comcast: i report di gruppo;
4. l'agenda del Guardian sull'articolo intero invece che sulle frasi vicine al nome dell'impresa;
5. la dissimilarità tra le agende includendo i passaggi senza tema («E altro», «S altro», «G altro»).
Il bootstrap per documento è già negli intervalli di 04_tono.py (strumenti.repliche).
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")  # rende importabili i moduli di questa cartella (strumenti.py, lessico.py)
import lessico
import strumenti
from strumenti import IMPRESE, TEMI, TRIENNI, dissimilarita

validi = strumenti.carica_validi()


def quote_temi(df):
    somme = df[TEMI].sum()
    return (100 * somme / somme.sum()).round(1)


def quota_negativi(df):
    """% di coppie articolo-impresa negative (media dei passaggi sotto 0,5)."""
    medie = df.groupby("coppia")["valutazione_num"].mean()
    return round(100 * (medie < 0.5).mean(), 1) if len(medie) else None


def distanza(df):
    """Dissimilarità (%) tra l'agenda dei report e quella della stampa nei passaggi di df."""
    report = df[df["fonte_2"] == "Report"][TEMI].sum()
    stampa = df[df["fonte_2"] == "Stampa"][TEMI].sum()
    if report.sum() == 0 or stampa.sum() == 0:
        return None
    return round(dissimilarita(report.tolist(), stampa.tolist()), 1)


# 1. Guardian e NYT separati
righe = []
for testata in ["Tutta la stampa", "Guardian", "NYT"]:
    df = validi[validi["fonte_2"] == "Stampa"]
    if testata != "Tutta la stampa":
        df = df[df["fonte"] == testata]
    pilastri = (100 * df["tema_codice"].value_counts(normalize=True)).round(1)
    riga = {"stampa": testata, "passaggi": len(df), "% E": pilastri.get("E", 0), "% S": pilastri.get("S", 0),
            "% G": pilastri.get("G", 0), **quote_temi(df),
            "valutazione media": round(df["valutazione_num"].mean(), 2), "% articoli negativi": quota_negativi(df)}
    righe.append(riga)
testate = pd.DataFrame(righe)
testate.to_csv("06a_per_testata.csv", index=False)
print("1. Guardian e NYT separati:")
print(testate.to_string(index=False))

righe = []
for impresa in IMPRESE:
    for testata in ["Guardian", "NYT"]:
        df = validi[(validi["fonte"] == testata) & (validi["impresa"] == impresa)]
        righe.append({"impresa": impresa, "testata": testata, "passaggi": len(df),
                      "valutazione media": round(df["valutazione_num"].mean(), 2),
                      "% articoli negativi": quota_negativi(df)})
testate_impresa = pd.DataFrame(righe)
testate_impresa.to_csv("06b_per_testata_impresa.csv", index=False)
print(testate_impresa.pivot(index="impresa", columns="testata", values=["valutazione media", "% articoli negativi"]))


# 2. Stampa = solo Guardian, cella per cella
solo_guardian = validi[validi["fonte"] != "NYT"]  # i report restano tutti, della stampa resta il Guardian
righe = []
for impresa in IMPRESE:
    for triennio in TRIENNI:
        tutta = validi[(validi["impresa"] == impresa) & (validi["triennio"] == triennio)]
        guardian = solo_guardian[(solo_guardian["impresa"] == impresa) & (solo_guardian["triennio"] == triennio)]
        stampa_tutta = tutta[tutta["fonte_2"] == "Stampa"]
        stampa_guardian = guardian[guardian["fonte_2"] == "Stampa"]
        righe.append({"impresa": impresa, "triennio": triennio,
                      "dissimilarità % (tutta)": distanza(tutta), "dissimilarità % (Guardian)": distanza(guardian),
                      "valutazione stampa (tutta)": round(stampa_tutta["valutazione_num"].mean(), 2),
                      "valutazione stampa (Guardian)": round(stampa_guardian["valutazione_num"].mean(), 2)
                      if len(stampa_guardian) else None,
                      "% negativi (tutta)": quota_negativi(stampa_tutta),
                      "% negativi (Guardian)": quota_negativi(stampa_guardian),
                      "passaggi stampa (tutta)": len(stampa_tutta), "passaggi stampa (Guardian)": len(stampa_guardian)})
guardian_celle = pd.DataFrame(righe)
guardian_celle.to_csv("06c_solo_guardian.csv", index=False)
print()
print("2. Tutta la stampa contro solo Guardian:")
print(guardian_celle.to_string(index=False))


# 3. Senza gli anni AT&T di Warner, e senza Comcast
anni_att = (validi["impresa"] == "Warner Bros.") & validi["anno"].between(2018, 2021)
versioni = {"tutto": validi, "senza Warner 2018-21 (AT&T)": validi[~anni_att],
            "senza Comcast": validi[validi["impresa"] != "Comcast"]}
righe = []
for nome, df in versioni.items():
    report = df[df["fonte_2"] == "Report"]
    stampa = df[df["fonte_2"] == "Stampa"]
    riga = {"versione": nome, "passaggi report": len(report)}
    riga.update({"report " + tema: valore for tema, valore in quote_temi(report).items()})
    riga["valutazione report"] = round(report["valutazione_num"].mean(), 2)
    riga["valutazione stampa"] = round(stampa["valutazione_num"].mean(), 2)
    for triennio in TRIENNI:
        riga["dissimilarità % " + triennio] = distanza(df[df["triennio"] == triennio])
    righe.append(riga)
gruppo = pd.DataFrame(righe)
gruppo.to_csv("06d_senza_report_di_gruppo.csv", index=False)
print()
print("3. Senza i report di gruppo:")
print(gruppo.T.to_string(header=False))


# 4. L'agenda del Guardian: frasi vicine all'impresa (le finestre) contro articolo intero
coppie_guardian = set(validi.loc[validi["fonte"] == "Guardian", "coppia"])
finestre = {}
with open("../A_Corpus/A.3_Stampa/02a_selezione.jsonl", encoding="utf-8") as file:
    for riga in file:
        voce = json.loads(riga)
        coppia = voce["fonte"] + ":" + voce["id"] + ":" + voce["impresa"]
        if coppia in coppie_guardian:
            finestre[coppia] = {"id": voce["id"], "anno": int(voce["data"][:4]), "brani": " ".join(voce["brani"])}

interi = {}
id_cercati = {v["id"] for v in finestre.values()}
for file in sorted(Path("../A_Corpus/A.3_Stampa/01a_STAMPA/guardian").glob("guardian_*.jsonl")):
    for riga in file.open(encoding="utf-8"):
        articolo = json.loads(riga)
        if articolo["id"] in id_cercati:
            interi[articolo["id"]] = articolo.get("fields", {}).get("bodyText", "")


def conta_temi(testo):
    """Quante volte compaiono i termini di ogni tema nel testo."""
    conta = dict.fromkeys(TEMI, 0)
    for pilastro, tema, termine, volte in lessico.termini_esg(testo):
        if tema in conta:
            conta[tema] += volte
    return conta


righe = []
for coppia, voce in finestre.items():
    nelle_finestre = conta_temi(voce["brani"])
    nell_articolo = conta_temi(interi.get(voce["id"], ""))
    righe.append({"anno": voce["anno"], **{"finestre " + t: n for t, n in nelle_finestre.items()},
                  **{"intero " + t: n for t, n in nell_articolo.items()}})
confronto = pd.DataFrame(righe)
righe = []
for nome, anni in [("2017-25", range(2017, 2026)), ("2017-19", range(2017, 2020)),
                   ("2020-22", range(2020, 2023)), ("2023-25", range(2023, 2026))]:
    df = confronto[confronto["anno"].isin(anni)]
    f = [df["finestre " + t].sum() for t in TEMI]
    i = [df["intero " + t].sum() for t in TEMI]
    righe.append({"periodo": nome, "versione": "finestre", **{t: round(100 * x / sum(f), 1) for t, x in zip(TEMI, f)}})
    righe.append({"periodo": nome, "versione": "articolo intero",
                  **{t: round(100 * x / sum(i), 1) for t, x in zip(TEMI, i)}, "dissimilarità %": round(dissimilarita(f, i), 1)})
finestre_intero = pd.DataFrame(righe)
finestre_intero.to_csv("06e_finestre_contro_articolo_intero.csv", index=False)
print()
print(f"4. Guardian, {len(finestre)} coppie: temi (% dei termini) nelle finestre e nell'articolo intero:")
print(finestre_intero.to_string(index=False))


# 5. La dissimilarità con anche i passaggi ESG validi senza uno dei sette temi
# Ai passaggi senza tema si assegna un'ottava, nona e decima categoria, «E altro», «S altro» e «G altro»,
# secondo il pilastro dato dal modello; la soglia del caso è ricalcolata come in 07_dissimilarita.py.
import random

ALTRO = ["E altro", "S altro", "G altro"]
tutti_validi = strumenti.carica_validi().copy()
senza_tema = tutti_validi[TEMI].sum(axis=1) == 0
for categoria in ALTRO:
    tutti_validi[categoria] = ((senza_tema) & (tutti_validi["tema_codice"] == categoria[0])).astype(float)
CATEGORIE = TEMI + ALTRO
tutti_validi = tutti_validi[tutti_validi[CATEGORIE].sum(axis=1) > 0]


def soglia_altro(df, volte=1000):
    caso = random.Random(2026)
    etichette = df["fonte_2"].tolist()
    pesi = df[CATEGORIE].values.tolist()
    risultati = []
    for _ in range(volte):
        caso.shuffle(etichette)
        report = [0.0] * len(CATEGORIE)
        stampa = [0.0] * len(CATEGORIE)
        for etichetta, peso in zip(etichette, pesi):
            somma = report if etichetta == "Report" else stampa
            for i in range(len(CATEGORIE)):
                somma[i] += peso[i]
        risultati.append(dissimilarita(report, stampa))
    risultati.sort()
    return risultati[int(0.95 * volte)]


principale = pd.read_csv("07a_dissimilarita.csv").set_index(["impresa", "triennio"])["dissimilarità %"]
righe = []
for impresa, triennio in [(i, t) for i in IMPRESE for t in TRIENNI] + [("Tutte", t) for t in TRIENNI]:
    df = tutti_validi[tutti_validi["triennio"] == triennio]
    if impresa != "Tutte":
        df = df[df["impresa"] == impresa]
    r = df[df["fonte_2"] == "Report"][CATEGORIE].sum()
    s = df[df["fonte_2"] == "Stampa"][CATEGORIE].sum()
    d = dissimilarita(r.tolist(), s.tolist())
    soglia = soglia_altro(df)
    righe.append({"impresa": impresa, "triennio": triennio, "dissimilarità % (sette temi)": principale[(impresa, triennio)],
                  "dissimilarità % (con i passaggi senza tema)": round(d, 1), "soglia del caso %": round(soglia, 1),
                  "oltre il caso": "sì" if d > soglia else "no"})
con_altro = pd.DataFrame(righe)
con_altro.to_csv("06f_dissimilarita_con_passaggi_senza_tema.csv", index=False)
print("5. Dissimilarità con i passaggi senza tema:")
print(con_altro.to_string(index=False))
