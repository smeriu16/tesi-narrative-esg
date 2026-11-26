"""Media e disclosure (blocco D): a più stampa negativa corrisponde più disclosure ESG nei report? (H3 e H4)

Misure descrittive, senza valori p:
- stampa: per impresa e anno di pubblicazione, il numero di passaggi negativi (valutazione 0 di Claude);
- report: per impresa ed esercizio, le parole dei passaggi ESG, in assoluto e come quota delle parole del report;
- H3 sull'ESG in totale, H4 per pilastro (E, S, G) e per i tre temi più trattati negativamente;
- allineamento (scelta dell'autrice): stesso anno = stampa dell'anno t con il report dell'esercizio t;
  con ritardo = stampa dell'anno t con il report dell'esercizio t+1;
- correlazione di Spearman per impresa, sui livelli e sulle differenze anno su anno, e su tutte le imprese
  insieme dopo aver tolto a ogni impresa la sua media.
"""
import sys

import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, ".")  # rende importabili i moduli di questa cartella (strumenti.py, lessico.py)
import strumenti
from strumenti import IMPRESE, TEMI

validi = strumenti.carica_validi()
tutti = pd.read_csv("01a_passaggi_misure.csv")  # anche i non ESG: servono per la lunghezza dei report


# 1. La stampa negativa: passaggi con valutazione 0, per impresa e anno
stampa = validi[validi["fonte_2"] == "Stampa"].copy()
stampa["negativo"] = (stampa["valutazione_num"] == 0).astype(float)  # 1 se negativo, 0 altrimenti

# I tre temi con più passaggi negativi su tutto il periodo (regola fissata prima di guardare le correlazioni)
negativi_per_tema = {tema: (stampa["negativo"] * stampa[tema]).sum() for tema in TEMI}
TEMI_CRITICATI = sorted(negativi_per_tema, key=negativi_per_tema.get, reverse=True)[:3]
print("Passaggi negativi per tema (pesati):", {t: round(float(n), 1) for t, n in negativi_per_tema.items()})
print("I tre temi più trattati negativamente:", TEMI_CRITICATI)

righe = []
for impresa in IMPRESE:
    for anno in range(2017, 2026):
        df = stampa[(stampa["impresa"] == impresa) & (stampa["anno"] == anno)]
        riga = {"impresa": impresa, "anno": anno, "ESG": df["negativo"].sum()}
        for pilastro in ["E", "S", "G"]:
            riga[pilastro] = df.loc[df["tema_codice"] == pilastro, "negativo"].sum()
        for tema in TEMI_CRITICATI:
            riga[tema] = round((df["negativo"] * df[tema]).sum(), 2)
        righe.append(riga)
negativi = pd.DataFrame(righe)
negativi.to_csv("05a_stampa_negativa.csv", index=False)


# 2. La disclosure: parole dei passaggi ESG dei report, per impresa ed esercizio
report = validi[validi["fonte_2"] == "Report"]
lunghezza = tutti[tutti["fonte"] == "Report"].groupby(["impresa", "anno"])["parole"].sum()
righe = []
for (impresa, anno), df in report.groupby(["impresa", "anno"]):
    riga = {"impresa": impresa, "anno": anno, "parole report": lunghezza[(impresa, anno)], "ESG": df["parole"].sum()}
    for pilastro in ["E", "S", "G"]:
        riga[pilastro] = df.loc[df["tema_codice"] == pilastro, "parole"].sum()
    for tema in TEMI_CRITICATI:
        riga[tema] = round((df["parole"] * df[tema]).sum(), 1)  # le parole del passaggio, divise tra i temi
    righe.append(riga)
disclosure = pd.DataFrame(righe)
MISURE_H = ["ESG", "E", "S", "G"] + TEMI_CRITICATI
for misura in MISURE_H:  # la stessa disclosure come % delle parole del report
    disclosure[misura + " %"] = (100 * disclosure[misura] / disclosure["parole report"]).round(2)
disclosure.to_csv("05b_disclosure_report.csv", index=False)


# 3. Le coppie stampa-report da correlare
def tabella_unita(ritardo):
    """Una riga per impresa e anno t: la stampa dell'anno t accanto al report dell'esercizio t (+1 se ritardo)."""
    report_spostato = disclosure.copy()
    report_spostato["anno"] = report_spostato["anno"] - ritardo  # il report t+1 va sulla riga dell'anno t
    return negativi.merge(report_spostato, on=["impresa", "anno"], suffixes=(" stampa", " report"))


def rho(x, y):
    """Spearman con almeno 4 punti; altrimenti vuoto."""
    coppie = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(coppie) < 4 or coppie["x"].nunique() < 2 or coppie["y"].nunique() < 2:
        return None, len(coppie)
    return round(spearmanr(coppie["x"], coppie["y"])[0], 2), len(coppie)


righe = []
for nome_allineamento, ritardo in [("stesso anno", 0), ("con ritardo", 1)]:
    unita = tabella_unita(ritardo).sort_values(["impresa", "anno"])
    for misura in MISURE_H:
        for forma, colonna_report in [("parole", misura + " report"), ("quota", misura + " %")]:
            x = unita[misura + " stampa"]
            y = unita[colonna_report]
            # Differenze anno su anno, solo tra anni consecutivi (es. 2020 − 2019) della stessa impresa
            consecutivo = unita.groupby("impresa")["anno"].diff() == 1
            dx = unita.groupby("impresa")[misura + " stampa"].diff().where(consecutivo)
            dy = unita.groupby("impresa")[colonna_report].diff().where(consecutivo)
            for livello, xx, yy in [("livelli", x, y), ("differenze", dx, dy)]:
                riga = {"allineamento": nome_allineamento, "misura": misura, "forma": forma, "su": livello}
                for impresa in IMPRESE:
                    tieni = unita["impresa"] == impresa
                    r, n = rho(xx[tieni], yy[tieni])
                    riga[impresa] = r
                    riga[impresa + " n"] = n
                # Tutte le imprese insieme, togliendo a ogni impresa la sua media
                cx = xx - xx.groupby(unita["impresa"]).transform("mean")
                cy = yy - yy.groupby(unita["impresa"]).transform("mean")
                r, n = rho(cx, cy)
                riga["Tutte (senza media)"] = r
                riga["Tutte n"] = n
                righe.append(riga)
correlazioni = pd.DataFrame(righe)
correlazioni.to_csv("05c_correlazioni_h3_h4.csv", index=False)

print()
print("Correlazioni di Spearman tra passaggi negativi in stampa e disclosure (quota sulle parole del report).")
print("Tabella sul modello di Islam e Deegan (2010). Vuoto = meno di 4 anni confrontabili.")
colonne = ["misura"] + IMPRESE + ["Tutte (senza media)", "Tutte n"]
for allineamento in ["stesso anno", "con ritardo"]:
    for livello in ["livelli", "differenze"]:
        parte = correlazioni[(correlazioni["allineamento"] == allineamento) & (correlazioni["su"] == livello)
                             & (correlazioni["forma"] == "quota")]
        print()
        print(f"{allineamento}, {livello}:")
        print(parte[colonne].to_string(index=False))
