"""Unisce, per i 457 passaggi del campione, la valutazione dell'autrice e quella del modello."""
from pathlib import Path

import pandas as pd

B2 = Path(__file__).resolve().parent.parent / "B.2_Valutazioni"


def tabella_457():
    autrice = pd.read_excel(B2 / "03a_campione_valutato_autrice.xlsx", sheet_name="Passaggi")
    non_esg = autrice["Tema"].eq("Non ESG")
    assert len(autrice) == 457 and autrice["Codice"].is_unique, "Non sono 457 codici unici"
    assert autrice["Tema"].notna().all(), "Ci sono passaggi senza tema"
    assert autrice.loc[non_esg, "Valutazione"].isna().all(), "Non ESG con valutazione"
    assert autrice.loc[~non_esg, "Valutazione"].notna().all(), "ESG senza valutazione"
    chiave = pd.read_csv(B2 / "02a_campione_chiave.csv", usecols=["Codice", "id_passaggio"])
    colonne = ["id_passaggio", "tema_codice", "valutazione_num"]
    modello = pd.concat([
        pd.read_csv(B2 / "01a_valutazioni_tutti_v1.csv", usecols=colonne).assign(controllo=False),
        pd.read_csv(B2 / "01b_valutazioni_controllo_v1.csv", usecols=colonne).assign(controllo=True),
    ])
    d = autrice.merge(chiave, on="Codice").merge(modello, on="id_passaggio", how="left")
    assert d["tema_codice"].notna().all(), "Passaggi senza valutazione del modello"
    return d
