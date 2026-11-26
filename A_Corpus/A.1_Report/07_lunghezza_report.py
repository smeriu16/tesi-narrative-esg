"""Lunghezza dei report: quante parole ha il testo pulito di ogni report (passi 03 e 06), per impresa ed esercizio.

Stessa regola di C_Misure/02_descrittive.py: parole = elementi del testo separati da spazi.
"""
from pathlib import Path

import pandas as pd

A1 = Path(".")
file_testo = sorted((A1 / "03a_TESTI REPORT").glob("*.txt")) + sorted((A1 / "06a_TESTI COMCAST").glob("*.txt"))
righe = []
for file in file_testo:
    impresa, esercizio = file.stem.rsplit("_", 1)  # "disney_2017" → "disney" e "2017"
    righe.append({"impresa": impresa, "esercizio": int(esercizio), "parole": len(file.read_text(encoding="utf-8").split())})

tabella = pd.DataFrame(righe).pivot(index="esercizio", columns="impresa", values="parole")
tabella.to_csv("07a_lunghezza_report.csv")
print(tabella)
