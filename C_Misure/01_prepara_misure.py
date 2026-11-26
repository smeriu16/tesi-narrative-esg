"""Prepara la tabella unica delle misure: una riga per passaggio, con tutto quello che serve dopo.

Legge i passaggi (B.1_Passaggi/01a_passaggi.csv) e le valutazioni del modello (B.2_Valutazioni/01a_valutazioni_tutti_v1.csv), aggiunge temi e tono
e salva 01a_passaggi_misure.csv, senza il testo. Tutti i codici delle misure leggono solo quel file.
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, ".")
import lessico

# 1. Leggo i passaggi e le valutazioni di Claude
passaggi = pd.read_csv("../B_Valutazioni/B.1_Passaggi/01a_passaggi.csv")
valutazioni = pd.read_csv("../B_Valutazioni/B.2_Valutazioni/01a_valutazioni_tutti_v1.csv")

# 2. Scrivo le imprese dei report con lo stesso nome usato per la stampa
nomi = {"disney": "Disney", "comcast": "Comcast", "warner": "Warner Bros.",
        "paramount": "Paramount", "netflix": "Netflix"}
passaggi["impresa"] = passaggi["impresa"].replace(nomi)


# 3. A quale triennio appartiene ogni anno
def triennio(anno):
    if anno <= 2019:
        return "2017-19"
    if anno <= 2022:
        return "2020-22"
    return "2023-25"


passaggi["triennio"] = passaggi["anno"].apply(triennio)

# 4. Attacco a ogni passaggio la valutazione di Claude, usando il codice id:
#    - tema_codice: il pilastro E, S, G, oppure N (Non ESG). Le misure su E, S e G usano questa colonna;
#    - valutazione_num: il tono principale, 0 (in torto), 0,5 (neutra), 1 (virtuosa).
#    I passaggi senza termini ESG non sono stati valutati: restano vuoti.
valutazioni = valutazioni[["id_passaggio", "tema_codice", "valutazione_num"]]
passaggi = passaggi.merge(valutazioni, left_on="id", right_on="id_passaggio", how="left")
passaggi = passaggi.drop(columns="id_passaggio")

# 5. Quante parole ha ogni passaggio (serve per la disclosure di H3 e H4)
passaggi["parole"] = passaggi["testo"].str.split().str.len()

# 6. I sette temi della Tabella 2.5 (ESRS), dal dizionario unico dizionario_esg.csv.
#    Non toglie niente: aggiunge sette colonne (E1 ... G1) con quanto pesa ogni tema nel passaggio.
#    Servono per le misure sui temi ESRS: agenda dei temi, distanza tra le agende, H1 e H2.
#    Il pilastro E, S, G non si calcola qui: viene dalla valutazione di Claude (punto 4).
TEMI = ["E1", "E5", "S1", "S2", "S3", "S4", "G1"]


def pesi_temi(testo):
    """Divide il passaggio tra i temi in proporzione ai termini trovati (2 di S1 e 1 di G1 = 2/3 e 1/3)."""
    conta = dict.fromkeys(TEMI, 0)
    for pilastro, tema, termine, volte in lessico.termini_esg(testo):
        if tema in conta:  # i termini senza tema (per esempio «Sustainability») non contano qui
            conta[tema] += volte
    totale = sum(conta.values())
    if totale == 0:
        return conta
    return {tema: n / totale for tema, n in conta.items()}


pesi = passaggi["testo"].apply(pesi_temi).apply(pd.Series)
passaggi = pd.concat([passaggi, pesi], axis=1)

# 7. Salvo la tabella unica, senza il testo
passaggi.drop(columns="testo").to_csv("01a_passaggi_misure.csv", index=False)

print(len(passaggi), "passaggi salvati in 01a_passaggi_misure.csv")
print(passaggi["tema_codice"].value_counts(dropna=False))

# 8. I numeri dei sette temi ESRS, sui passaggi ESG validi (quelli che Claude giudica E, S o G)
validi = passaggi[passaggi["tema_codice"].isin(["E", "S", "G"])]
print()
print(len(validi), "passaggi ESG validi")
print("Passaggi che toccano ogni tema (un passaggio può toccarne più di uno):")
print((validi[TEMI] > 0).sum())
print("Peso di ogni tema (ogni passaggio vale 1, diviso tra i suoi temi):")
print(validi[TEMI].sum().round(1))
print((validi[TEMI].sum(axis=1) == 0).sum(), "passaggi ESG validi senza nessuno dei sette temi")
