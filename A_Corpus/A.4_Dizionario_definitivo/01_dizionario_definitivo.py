"""Dizionario definitivo: i termini del dizionario unito (A.2) che compaiono nei testi analizzati,
con il tema ESRS assegnato dall'autrice ai termini di Davidescu et al. (2026).

Testi: le frasi di prosa dei report (A.1: 03a_TESTI REPORT, 06a_TESTI COMCAST) e i brani degli articoli selezionati (A.3).
Un termine è presente se compare almeno una volta, con le stesse regole di ricerca del filtro (lessico.py).
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
import lessico

A = Path("..")
file_report = sorted((A / "A.1_Report" / "03a_TESTI REPORT").glob("*.txt")) + sorted((A / "A.1_Report" / "06a_TESTI COMCAST").glob("*.txt"))
# dei report si considerano solo le frasi di prosa, le stesse da cui nasceranno i passaggi (A.5)
testi = [" ".join(lessico.frasi_di_prosa(f.read_text(encoding="utf-8"))) for f in file_report]
for riga in open(A / "A.3_Stampa" / "02a_selezione.jsonl", encoding="utf-8"):
    testi += json.loads(riga)["brani"]

conta = {}
for testo in testi:
    for pilastro, tema, termine, volte in lessico.termini_esg(testo):
        conta[termine] = conta.get(termine, 0) + volte

unito = pd.read_csv("../A.2_Dizionari/03a_dizionario_unito.csv", keep_default_na=False)
unito["occorrenze"] = unito["termine"].map(conta).fillna(0).astype(int)
presenti = unito[unito["occorrenze"] > 0].copy()

valutati = pd.read_csv("00_temi_davidescu_valutati.csv", keep_default_na=False)
tema_autrice = dict(zip(valutati["termine"], valutati["tema"]))
da_davidescu = presenti["fonte"].str.startswith("Davidescu")
presenti.loc[da_davidescu, "tema"] = presenti.loc[da_davidescu, "termine"].map(tema_autrice).fillna("")

# alcuni termini compaiono in due appendici di Davidescu (S e G): si tiene il pilastro scelto dall'autrice
pilastro_autrice = dict(zip(valutati["termine"], valutati["pilastro_davidescu"]))
doppio = da_davidescu & presenti["termine"].duplicated(keep=False)
presenti = presenti[~(doppio & (presenti["pilastro"] != presenti["termine"].map(pilastro_autrice)))]
da_davidescu = presenti["fonte"].str.startswith("Davidescu")

senza_valutazione = presenti[da_davidescu & ~presenti["termine"].isin(tema_autrice)]
presenti.to_csv("01a_dizionario_definitivo.csv", index=False)
print(len(unito), "termini nel dizionario unito;", len(presenti), "presenti nei testi")
print(presenti.groupby("fonte").size().to_string())
print(len(senza_valutazione), "termini di Davidescu presenti ma senza tema assegnato:", list(senza_valutazione["termine"]))
