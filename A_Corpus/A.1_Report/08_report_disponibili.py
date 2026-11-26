"""Report disponibili per impresa ed esercizio (dati della Figura 3.1).

Legge l'inventario (01a) e la lunghezza dei report (07a). Per ogni impresa ed esercizio dà chi pubblica,
il tipo di documento e le parole del testo estratto.
Tipo di documento:
  nessun report       stato "Non pubblicato" nell'inventario
  sito web ricostruito  Comcast 2017 e 2018 (pagine dal Web Archive, passi 04-06)
  documento breve o parziale  stato "Parziale" (Warner 2025, indice TCFD) e tre documenti brevi:
                      Disney 2017 e 2018 (CSR Update di poche pagine), Netflix 2019 (indice SASB)
  report completo     tutti gli altri
"""
import pandas as pd

BREVI = {("Disney", 2017), ("Disney", 2018), ("Netflix", 2019)}
SITO = {("Comcast", 2017), ("Comcast", 2018)}
CHI = {"The Walt Disney Company": "Disney", "Comcast (NBCUniversal)": "Comcast", "Warner Bros. Discovery": "WBD",
       "AT&T (WarnerMedia)": "AT&T", "Paramount Global": "Paramount Global", "Paramount Skydance": "Paramount Skydance"}

inv = pd.read_csv("01a_inventario_report.csv")
inv = inv[inv["ruolo"] == "principale"]
lung = pd.read_csv("07a_lunghezza_report.csv", index_col="esercizio")
righe = []
for _, r in inv.iterrows():
    chiave = (r["impresa"], int(r["esercizio"]))
    if r["stato"] == "Non pubblicato":
        tipo = "nessun report"
    elif chiave in SITO:
        tipo = "sito web ricostruito"
    elif r["stato"] == "Parziale" or chiave in BREVI:
        tipo = "documento breve o parziale"
    else:
        tipo = "report completo"
    col = r["impresa"].split()[0].lower()
    parole = lung.loc[chiave[1], col] if chiave[1] in lung.index else None
    righe.append({"impresa": r["impresa"], "esercizio": chiave[1], "chi pubblica": CHI.get(r["gruppo"], r["gruppo"]),
                  "documento": tipo, "parole": None if pd.isna(parole) else int(parole)})
pd.DataFrame(righe).to_csv("08a_report_disponibili.csv", index=False)
print(pd.DataFrame(righe).groupby("documento").size())
