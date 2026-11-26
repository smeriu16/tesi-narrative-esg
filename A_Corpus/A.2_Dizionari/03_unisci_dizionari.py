"""Unisce i termini di Davidescu et al. (2026) e il dizionario ESRS, togliendo i termini esclusi.

Non toglie i termini che non compaiono nei testi: è il dizionario usato per filtrare la stampa (A.3)
e per segnare i passaggi ESG (A.4).
"""
import pandas as pd

davidescu = pd.read_csv("01a_termini_davidescu.csv")
davidescu["tema"] = ""
davidescu["fonte"] = "Davidescu et al. (2026)"

esrs = pd.read_csv("02a_dizionario_ESRS.csv", keep_default_na=False).rename(columns={"esrs": "tema"})
esrs["fonte"] = "ESRS audiovisivo"

colonne = ["fonte", "pilastro", "tema", "termine"]
unito = pd.concat([davidescu[colonne], esrs[colonne]], ignore_index=True)
esclusi = set(pd.read_csv("02b_esclusi.csv")["termine"])
unito = unito[~unito["termine"].isin(esclusi)]

unito.to_csv("03a_dizionario_unito.csv", index=False)
print(len(unito), "termini nel dizionario unito")
print(unito.groupby(["fonte", "pilastro"]).size())
