"""Agende (blocco B): di quali temi parlano report e stampa.

Misure 6–13 della lista: pilastri E, S, G; i sette temi della Tabella 2.5; temi più e meno trattati;
H1; H2; parole distintive; lessico DEI nei report.
Legge 01a_passaggi_misure.csv (e il testo dei passaggi solo per H2, parole distintive e DEI).
"""
import math
import random
import re
import sys
from collections import Counter

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

sys.path.insert(0, ".")  # rende importabili i moduli di questa cartella (strumenti.py, lessico.py)
import lessico
import strumenti
from strumenti import IMPRESE, NOMI_TEMI, TEMI, TRIENNI, nota

validi = strumenti.carica_validi()
con_tema = validi[validi[TEMI].sum(axis=1) > 0]  # i passaggi con almeno uno dei sette temi


# 1. Quote di E, S e G (dalla valutazione di Claude): su 100 passaggi ESG, quanti per pilastro
pilastri = pd.crosstab(validi["fonte_2"], validi["tema_codice"], normalize="index")
pilastri = (pilastri * 100).round(1)
pilastri.to_csv("03a_pilastri_fonte.csv")
print("1. Quote E, S, G (%), report e stampa:")
print(pilastri)

pilastri_anno = pd.crosstab([validi["fonte_2"], validi["anno"]], validi["tema_codice"], normalize="index")
pilastri_anno = (pilastri_anno * 100).round(1)
pilastri_anno.to_csv("03b_pilastri_anno.csv")

pilastri_cella = pd.crosstab([validi["fonte_2"], validi["impresa"], validi["triennio"]],
                             validi["tema_codice"], normalize="index")
pilastri_cella = (pilastri_cella * 100).round(1)
pilastri_cella["passaggi"] = validi.groupby(["fonte_2", "impresa", "triennio"]).size()
pilastri_cella["nota"] = pilastri_cella["passaggi"].apply(nota)
pilastri_cella.to_csv("03c_pilastri_impresa_triennio.csv")


# 2. I sette temi della Tabella 2.5: su 100 passaggi con un tema, quanto pesa ogni tema
def quote_temi(df):
    """Somma i pesi di ogni tema (colonne E1 ... G1) e li trasforma in percentuali."""
    somme = df[TEMI].sum()
    return (100 * somme / somme.sum()).round(1)


righe = []
for fonte in ["Report", "Stampa"]:
    for triennio in TRIENNI + ["2017-25"]:
        df = con_tema[con_tema["fonte_2"] == fonte]
        if triennio != "2017-25":
            df = df[df["triennio"] == triennio]
        righe.append({"fonte": fonte, "triennio": triennio, **quote_temi(df), "passaggi": len(df)})
temi_fonte = pd.DataFrame(righe)
temi_fonte.to_csv("03d_temi_fonte_triennio.csv", index=False)
print()
print("2. Temi della Tabella 2.5 (%), per fonte e triennio:")
print(temi_fonte.to_string(index=False))

righe = []
for fonte in ["Report", "Stampa"]:
    for impresa in IMPRESE:
        for triennio in TRIENNI:
            df = con_tema[(con_tema["fonte_2"] == fonte) & (con_tema["impresa"] == impresa)
                          & (con_tema["triennio"] == triennio)]
            if len(df) > 0:
                righe.append({"fonte": fonte, "impresa": impresa, "triennio": triennio, **quote_temi(df),
                              "passaggi": len(df), "nota": nota(len(df))})
temi_cella = pd.DataFrame(righe)
temi_cella.to_csv("03e_temi_impresa_triennio.csv", index=False)

# Per impresa su tutto il periodo (per la griglia dell'agenda)
righe = []
for fonte in ["Report", "Stampa"]:
    for impresa in IMPRESE + ["Tutte"]:
        df = con_tema[con_tema["fonte_2"] == fonte]
        if impresa != "Tutte":
            df = df[df["impresa"] == impresa]
        righe.append({"fonte": fonte, "impresa": impresa, **quote_temi(df), "passaggi": len(df)})
temi_impresa = pd.DataFrame(righe)
temi_impresa.to_csv("03f_temi_impresa.csv", index=False)

# Anno per anno solo Disney e Netflix
righe = []
for fonte in ["Report", "Stampa"]:
    for impresa in ["Disney", "Netflix"]:
        for anno in range(2017, 2026):
            df = con_tema[(con_tema["fonte_2"] == fonte) & (con_tema["impresa"] == impresa)
                          & (con_tema["anno"] == anno)]
            if len(df) > 0:
                righe.append({"fonte": fonte, "impresa": impresa, "anno": anno, **quote_temi(df),
                              "passaggi": len(df), "nota": nota(len(df))})
temi_anno = pd.DataFrame(righe)
temi_anno.to_csv("03g_temi_anno_disney_netflix.csv", index=False)


# 3. Tema più e meno trattato in ogni cella (per impresa e triennio, e per Disney e Netflix per anno)
def piu_e_meno(riga):
    """Il tema con la quota più alta e quello (o quelli, se a pari merito) con la quota più bassa."""
    quote = riga[TEMI]
    piu = quote.idxmax()
    meno = [tema for tema in TEMI if quote[tema] == quote.min()]
    return pd.Series({"più trattato": f"{piu} ({quote[piu]}%)", "meno trattato": ", ".join(meno) + f" ({quote.min()}%)"})


estremi = pd.concat([temi_cella[["fonte", "impresa", "triennio", "passaggi", "nota"]],
                     temi_cella.apply(piu_e_meno, axis=1)], axis=1)
estremi.to_csv("03h_piu_e_meno_trattato.csv", index=False)
estremi_anno = pd.concat([temi_anno[["fonte", "impresa", "anno", "passaggi", "nota"]],
                          temi_anno.apply(piu_e_meno, axis=1)], axis=1)
estremi_anno.to_csv("03i_piu_e_meno_trattato_anno.csv", index=False)
print()
print("3. Tema più e meno trattato, per impresa e triennio:")
print(estremi.to_string(index=False))


# 4. La distanza tra le agende (indice di dissimilarità) è calcolata in 07_dissimilarita.py


# 5. H1: i report insistono su clima e inclusione, la stampa su lavoro, discriminazioni e contenuti?
righe = []
for triennio in TRIENNI + ["2017-25"]:
    report = temi_fonte[(temi_fonte["fonte"] == "Report") & (temi_fonte["triennio"] == triennio)].iloc[0]
    stampa = temi_fonte[(temi_fonte["fonte"] == "Stampa") & (temi_fonte["triennio"] == triennio)].iloc[0]
    for tema in TEMI:
        righe.append({"triennio": triennio, "tema": tema, "nome": NOMI_TEMI[tema], "% report": report[tema],
                      "% stampa": stampa[tema], "stampa − report (punti)": round(stampa[tema] - report[tema], 1)})
h1 = pd.DataFrame(righe)
h1.to_csv("03k_h1.csv", index=False)
print()
print("5. H1, tutto il periodo (punti positivi = il tema pesa di più nella stampa):")
print(h1[h1["triennio"] == "2017-25"].to_string(index=False))


# 6. H2: i report parlano dei dipendenti (S1), la stampa di troupe e freelance (S2)?
# Due codifiche: S2 come nel dizionario, e S2 ristretto a troupe, freelance e sindacati
# (senza fornitori, intelligenza artificiale e lavoro forzato nella catena di fornitura).
TROUPE = {"writers' strike", "actors' strike", "Hollywood strike", "striking writers", "striking actors", "WGA",
          "Writers Guild", "SAG-AFTRA", "Screen Actors Guild", "IATSE", "Bectu", "freelancers", "crew members",
          "film crews", "VFX workers", "VFX artists", "visual effects workers", "digital replicas"}
testi = pd.read_csv("../B_Valutazioni/B.1_Passaggi/01a_passaggi.csv")[["id", "testo"]]
con_testo = con_tema.merge(testi, on="id")


def s2_troupe(testo):
    """Il peso di S2 contando solo i termini di troupe, freelance e sindacati."""
    totale = 0
    troupe = 0
    for pilastro, tema, termine, volte in lessico.termini_esg(testo):
        if tema in TEMI:
            totale += volte
            if termine in TROUPE:
                troupe += volte
    return troupe / totale if totale else 0.0


con_testo["S2_troupe"] = con_testo["testo"].apply(s2_troupe)
righe = []
for fonte in ["Report", "Stampa"]:
    for triennio in TRIENNI + ["2017-25"]:
        df = con_testo[con_testo["fonte_2"] == fonte]
        if triennio != "2017-25":
            df = df[df["triennio"] == triennio]
        s1 = 100 * df["S1"].sum() / len(df)
        s2 = 100 * df["S2"].sum() / len(df)
        s2t = 100 * df["S2_troupe"].sum() / len(df)
        righe.append({"fonte": fonte, "triennio": triennio, "% S1": round(s1, 1), "% S2": round(s2, 1),
                      "S2 / S1": round(s2 / s1, 2), "% S2 solo troupe": round(s2t, 1),
                      "S2 solo troupe / S1": round(s2t / s1, 2)})
h2 = pd.DataFrame(righe)
h2.to_csv("03l_h2.csv", index=False)
print()
print("6. H2: S1 e S2 nelle due codifiche:")
print(h2.to_string(index=False))


# 7. Parole distintive: le parole più tipiche dei report rispetto alla stampa, e viceversa
# Tolgo le parole vuote dell'inglese (the, and, of...) e i nomi delle imprese e dei marchi: dicono chi, non di cosa.
NOMI = {parola.lower() for nomi in lessico.ALIAS.values() for nome, dal, al in nomi
        for parola in re.findall(r"[A-Za-z]+", nome)}
NOMI |= {"wbd", "cbs", "nbc", "nbcu", "abc", "espn", "cnn", "hulu", "peacock", "sky", "fox", "studios", "pictures",
         "century", "media", "brothers", "bros", "discovery", "att", "showtime", "mtv", "turner"}
DA_TOGLIERE = set(ENGLISH_STOP_WORDS) | NOMI
testi_validi = validi.merge(testi, on="id")


def parole_di(testo):
    """Le parole di un testo: minuscole, almeno tre lettere, senza parole vuote e nomi."""
    parole = re.findall(r"[a-z]+", testo.lower().replace("’", "'").replace("'s ", " "))
    return [p for p in parole if len(p) >= 3 and p not in DA_TOGLIERE]


def distintive(testi_a, testi_b, quante=15, minimo=10):
    """Log-odds ratio con un piccolo correttivo (+0,5) e il suo punteggio z.

    Per ogni parola confronto quanto è frequente in A e in B. z > 0: più tipica di A; z < 0: più tipica di B.
    Tengo solo le parole che compaiono almeno `minimo` volte in tutto.
    """
    conta_a = Counter(p for t in testi_a for p in parole_di(t))
    conta_b = Counter(p for t in testi_b for p in parole_di(t))
    totale_a = sum(conta_a.values())
    totale_b = sum(conta_b.values())
    righe = []
    for parola in set(conta_a) | set(conta_b):
        a = conta_a[parola] + 0.5
        b = conta_b[parola] + 0.5
        if a + b - 1 < minimo:
            continue
        log_odds = math.log(a / (totale_a - a)) - math.log(b / (totale_b - b))
        z = log_odds / math.sqrt(1 / a + 1 / b)
        righe.append({"parola": parola, "volte report": int(a - 0.5), "volte stampa": int(b - 0.5), "z": round(z, 1)})
    # a parità di z, ordine alfabetico: senza questa regola le parole con lo stesso z cambiano posto a ogni esecuzione
    tabella = pd.DataFrame(righe).sort_values(["z", "parola"], ascending=[False, True], kind="mergesort")
    return tabella.head(quante), tabella.tail(quante).iloc[::-1]


elenchi = []
for impresa in ["Tutte"] + IMPRESE:
    df = testi_validi if impresa == "Tutte" else testi_validi[testi_validi["impresa"] == impresa]
    report, stampa = distintive(df[df["fonte_2"] == "Report"]["testo"], df[df["fonte_2"] == "Stampa"]["testo"])
    elenchi.append(report.assign(impresa=impresa, tipica_di="report"))
    elenchi.append(stampa.assign(impresa=impresa, tipica_di="stampa"))
parole_distintive = pd.concat(elenchi)
parole_distintive.to_csv("03m_parole_distintive.csv", index=False)
tutte = parole_distintive[parole_distintive["impresa"] == "Tutte"]
print()
print("7. Parole distintive, tutte le imprese:")
print("report:", ", ".join(tutte[tutte["tipica_di"] == "report"]["parola"]))
print("stampa:", ", ".join(tutte[tutte["tipica_di"] == "stampa"]["parola"]))


# 8. Lessico DEI nei report: quante volte ogni 10.000 parole, per impresa ed esercizio (reticenza)
VOCI_DEI = {"diversity": r"\bdiversity\b", "inclusion, inclusive": r"\binclusi(?:on|ve)\b",
            "DEI, DE&I, D&I": r"(?<![\w&])(?:DEI|DE&I|D&I)(?![\w&])"}
tutti = pd.read_csv("../B_Valutazioni/B.1_Passaggi/01a_passaggi.csv")
tutti_report = tutti[tutti["fonte"] == "Report"].copy()
tutti_report["impresa"] = tutti_report["impresa"].replace(
    {"disney": "Disney", "comcast": "Comcast", "warner": "Warner Bros.", "paramount": "Paramount", "netflix": "Netflix"})
righe = []
for (impresa, anno), df in tutti_report.groupby(["impresa", "anno"]):
    testo = " ".join(df["testo"])
    parole = len(testo.split())
    riga = {"impresa": impresa, "esercizio": anno, "parole": parole}
    for voce, regola in VOCI_DEI.items():
        maiuscole = 0 if voce.startswith("DEI") else re.IGNORECASE  # le sigle solo in maiuscolo
        riga[voce] = round(10000 * len(re.findall(regola, testo, maiuscole)) / parole, 1)
    riga["DEI totale"] = round(riga["diversity"] + riga["inclusion, inclusive"] + riga["DEI, DE&I, D&I"], 1)
    righe.append(riga)
dei = pd.DataFrame(righe)
dei.to_csv("03n_lessico_dei.csv", index=False)
print()
print("8. Lessico DEI nei report (volte ogni 10.000 parole):")
print(dei.pivot(index="esercizio", columns="impresa", values="DEI totale"))


# 9. Valori assoluti per le tabelle in appendice (dati delle figure, non cambiano le misure qui sopra)
# Agenda dei sette temi per impresa: passaggi pesati (ogni passaggio vale 1, diviso tra i suoi temi) e quote
righe = []
for fonte in ["Report", "Stampa"]:
    for impresa in IMPRESE + ["Tutte"]:
        df = con_tema[con_tema["fonte_2"] == fonte]
        if impresa != "Tutte":
            df = df[df["impresa"] == impresa]
        somma = df[TEMI].sum()
        riga = {"fonte": fonte, "impresa": impresa, "passaggi con un tema": len(df)}
        riga.update({f"{t} pesati": round(somma[t], 1) for t in TEMI})
        riga.update({f"{t} %": round(100 * somma[t] / somma.sum(), 1) for t in TEMI})
        righe.append(riga)
pd.DataFrame(righe).to_csv("03o_temi_impresa_assoluti.csv", index=False)

# Lessico DEI: quante volte compaiono le parole nei report (i valori assoluti dietro le occorrenze ogni 10.000 parole)
righe = []
for (impresa, anno), df in tutti_report.groupby(["impresa", "anno"]):
    testo = " ".join(df["testo"])
    riga = {"impresa": impresa, "esercizio": anno, "parole": len(testo.split())}
    for voce, regola in VOCI_DEI.items():
        riga[f"{voce} (volte)"] = len(re.findall(regola, testo, 0 if voce.startswith("DEI") else re.IGNORECASE))
    riga["totale (volte)"] = riga["diversity (volte)"] + riga["inclusion, inclusive (volte)"] + riga["DEI, DE&I, D&I (volte)"]
    righe.append(riga)
pd.DataFrame(righe).to_csv("03q_lessico_dei_conteggi.csv", index=False)
