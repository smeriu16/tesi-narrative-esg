"""Misure descrittive (blocco A): lunghezza dei report, articoli, peso dell'ESG, confronto tra le imprese."""
from pathlib import Path
import json


import pandas as pd


# Da qui in poi conto solo la stampa ESG valida: i passaggi che Claude giudica E, S o G.
# I Non ESG restano nei file (servono al metodo), ma non entrano nelle tabelle.
misure = pd.read_csv("01a_passaggi_misure.csv")
validi = misure[misure["tema_codice"].isin(["E", "S", "G"])].copy()

# Una coppia articolo-impresa è ESG se almeno uno dei suoi passaggi è ESG valido
stampa = validi[validi["fonte"] != "Report"]
coppie_esg = stampa.drop_duplicates(["fonte", "documento", "impresa"])
articoli_esg = coppie_esg.drop_duplicates(["fonte", "documento"])  # un articolo su due imprese è una notizia

# 2. L'imbuto della stampa: l'unica tabella con i Non ESG, per il paragrafo sul metodo
righe = []
with open("../A_Corpus/A.3_Stampa/02a_selezione.jsonl", encoding="utf-8") as file:
    for riga in file:
        voce = json.loads(riga)
        righe.append({"fonte": voce["fonte"], "id": voce["id"], "impresa": voce["impresa"]})
selezione = pd.DataFrame(righe)  # le coppie articolo-impresa tenute dal filtro a dizionario

imbuto = pd.DataFrame({
    "coppie articolo-impresa": [len(selezione), len(coppie_esg)],
    "articoli": [len(selezione.drop_duplicates(["fonte", "id"])), len(articoli_esg)],
}, index=["tenute dal filtro a dizionario", "con almeno un passaggio ESG valido (Claude)"])
imbuto.to_csv("02a_imbuto_stampa.csv")
print()
print("Imbuto della stampa:")
print(imbuto)

# Articoli ESG per anno e testata
per_anno = pd.crosstab(articoli_esg["anno"], articoli_esg["fonte"], margins=True, margins_name="Totale")
per_anno.to_csv("02b_articoli_esg_per_anno.csv")
print()
print("Articoli ESG per anno:")
print(per_anno)

# Coppie ESG per impresa e anno: quanto è seguita ogni impresa
per_impresa = pd.crosstab(coppie_esg["anno"], coppie_esg["impresa"], margins=True, margins_name="Totale")
per_impresa.to_csv("02c_coppie_esg_per_impresa_anno.csv")
print()
print("Coppie articolo-impresa ESG per anno:")
print(per_impresa)


# 3. Articoli ESG per impresa e triennio
esg_triennio = pd.crosstab(coppie_esg["impresa"], coppie_esg["triennio"], margins=True, margins_name="Totale")
esg_triennio.to_csv("02d_articoli_esg_triennio.csv")
print("Per impresa e triennio:")
print(esg_triennio)

esg_testata = pd.crosstab(coppie_esg["impresa"], coppie_esg["fonte"], margins=True, margins_name="Totale")
esg_testata.to_csv("02e_articoli_esg_testata.csv")
print("Per impresa e testata:")
print(esg_testata)

# Anno per anno solo Disney e Netflix, le uniche con abbastanza articoli
disney_netflix = coppie_esg[coppie_esg["impresa"].isin(["Disney", "Netflix"])]
esg_anno = pd.crosstab(disney_netflix["anno"], disney_netflix["impresa"])
esg_anno.to_csv("02f_articoli_esg_anno_disney_netflix.csv")
print("Disney e Netflix, per anno:")
print(esg_anno)

# Le basi di tutte le misure: passaggi ESG validi per fonte, impresa e triennio
validi["fonte_2"] = validi["fonte"].where(validi["fonte"] == "Report", "Stampa")  # Guardian e NYT = Stampa
basi = pd.crosstab([validi["fonte_2"], validi["impresa"]], validi["triennio"])
basi.to_csv("02g_basi_passaggi.csv")
print()
print("Passaggi ESG validi per cella:")
print(basi)
celle = basi.stack()  # da tabella a elenco: una riga per cella
print("Celle con meno di 20 passaggi (vanno con la nota):")
print(celle[celle < 20])
