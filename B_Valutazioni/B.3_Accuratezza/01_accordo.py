"""Accuratezza della valutazione del modello: confronto con la verifica dell'autrice sui 457 passaggi.

Scrive: 01a_accordo_valutazione.csv (Tabella 3.1), 01b_accordo_pilastro.csv (Tabella 3.2),
01c_matrice_confusione.csv (Figura 3.4), 01d_filtro_dizionari.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from funzioni_accordo import SOGLIA, alfa_nominale, alfa_ordinale, numero
from unisci_valutazioni import tabella_457

B2 = Path(__file__).resolve().parent.parent / "B.2_Valutazioni"
B = 2000      # ricampionamenti del bootstrap
SEME = 2026

d = tabella_457()
d["fonte2"] = np.where(d["Fonte"].astype(str).str.lower().str.startswith("report"), "Report", "Stampa")
d["tema_lucia"] = d["Tema"].str[0]          # E, S, G, N (da "Non ESG")
d["tema_claude"] = d["tema_codice"]
print(len(d), "passaggi,", int(d["controllo"].sum()), "di controllo")

# Tono: alfa ordinale, accordo esatto, intervalli bootstrap
e = d[d["Valutazione"].notna() & d["valutazione_num"].notna()].copy()
e["lucia"] = e["Valutazione"].map(numero)
e["claude"] = e["valutazione_num"].map(numero)
esg = e[~e["controllo"]]


def riga(nome, p):
    a, b = p["lucia"].to_numpy(), p["claude"].to_numpy()
    rng = np.random.default_rng(SEME)
    alfe = []
    while len(alfe) < B:
        i = rng.integers(0, len(p), len(p))
        if len(set(a[i]) | set(b[i])) > 1:
            alfe.append(alfa_ordinale(a[i], b[i]))
    return {"parte": nome, "n": len(p), "accordo_esatto": (a == b).mean(),
            "alfa": alfa_ordinale(a, b),
            "alfa_basso": np.quantile(alfe, 0.025), "alfa_alto": np.quantile(alfe, 0.975)}


parti = [("Totale", esg), ("Report", esg[esg["fonte2"] == "Report"]),
         ("Stampa", esg[esg["fonte2"] == "Stampa"])]
sintesi = pd.DataFrame([riga(n, p) for n, p in parti])
sintesi["soglia_superata"] = sintesi["alfa"] >= SOGLIA
sintesi.to_csv("01a_accordo_valutazione.csv", index=False)

# Matrice di confusione del tono
VALORI = [0.0, 0.5, 1.0]
matrici = []
for nome, p in parti[:3]:
    t = pd.crosstab(p["lucia"], p["claude"]).reindex(index=VALORI, columns=VALORI, fill_value=0)
    matrici.append(t.stack().rename("n").reset_index().assign(parte=nome))
pd.concat(matrici).to_csv("01c_matrice_confusione.csv", index=False)


# Pilastro: alfa nominale e accordo esatto
def riga_tema(nome, p):
    a, b = p["tema_lucia"].to_numpy(), p["tema_claude"].to_numpy()
    rng = np.random.default_rng(SEME)
    alfe = []
    for _ in range(B):
        i = rng.integers(0, len(p), len(p))
        alfe.append(alfa_nominale(a[i], b[i]))
    return {"parte": nome, "n": len(p), "accordo_esatto": (a == b).mean(),
            "alfa": alfa_nominale(a, b),
            "alfa_basso": np.nanquantile(alfe, 0.025), "alfa_alto": np.nanquantile(alfe, 0.975)}


principali = d[~d["controllo"]]
parti_tema = [("Totale (427)", principali),
              ("Report", principali[principali["fonte2"] == "Report"]),
              ("Stampa", principali[principali["fonte2"] == "Stampa"]),
              ("Controllo (30)", d[d["controllo"]])]
pd.DataFrame([riga_tema(n, p) for n, p in parti_tema]).to_csv("01b_accordo_pilastro.csv", index=False)

# Quanti passaggi i dizionari segnano come ESG ma non lo sono (e viceversa, nei 30 di controllo)
tutti = pd.read_csv(B2 / "01a_valutazioni_tutti_v1.csv", usecols=["tipo", "tema_codice"])
righe = []
for fonte, p in principali.groupby("fonte2"):
    righe.append({"insieme": f"427 verifica, {fonte}", "n": len(p),
                  "non_esg_lucia": (p["tema_lucia"] == "N").mean(),
                  "non_esg_modello": (p["tema_claude"] == "N").mean(),
                  "non_esg_entrambi": ((p["tema_lucia"] == "N") & (p["tema_claude"] == "N")).mean()})
for tipo, p in tutti.groupby("tipo"):
    righe.append({"insieme": f"6.525 corpus, {tipo}", "n": len(p), "non_esg_modello": (p["tema_codice"] == "N").mean()})
for fonte, p in d[d["controllo"]].groupby("fonte2"):
    righe.append({"insieme": f"30 controllo, {fonte}", "n": len(p),
                  "esg_lucia": (p["tema_lucia"] != "N").mean(), "esg_modello": (p["tema_claude"] != "N").mean()})
pd.DataFrame(righe).to_csv("01d_filtro_dizionari.csv", index=False)
print("scritti 01a-01d")
