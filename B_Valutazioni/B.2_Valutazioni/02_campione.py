"""Campione per la verifica della valutazione del modello e file da valutare alla cieca.

Selezione (dai passaggi di B.1, seme 2026), per ognuna delle 30 celle fonte × impresa × triennio:
- prima 5 passaggi ESG a caso, preferendo documenti diversi (un passaggio per documento, poi gli altri);
- poi altri passaggi ESG fino a 10 per cella nei report e 20 nella stampa (tutti, se ce ne sono meno).
In più 30 passaggi di controllo senza termini ESG (15 report, 15 stampa), letti da 00c_passaggi_controllo.csv:
sono stati estratti a caso il 24/10/2026, quando il dizionario era ancora in costruzione, e non si possono
riestrarre uguali dai passaggi attuali.
Totale: 427 passaggi ESG + 30 di controllo = 457.

Ogni passaggio riceve un codice anonimo (V001…), in ordine casuale stratificato per fonte, impresa e triennio,
così il codice non dice nulla su fonte, campione o valutazione del modello.
Scrive 02a_campione_chiave.csv (codice → passaggio) e 02b_campione_da_valutare.xlsx.
"""
import pathlib
import random

import numpy as np

import pandas as pd
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ANNOTAZIONE = pathlib.Path(__file__).resolve().parent
FILE = ANNOTAZIONE / "02b_campione_da_valutare.xlsx"
CHIAVE = ANNOTAZIONE / "02a_campione_chiave.csv"
PASSAGGI = ANNOTAZIONE.parent / "B.1_Passaggi" / "01a_passaggi.csv"
CONTROLLO = ANNOTAZIONE / "00c_passaggi_controllo.csv"
PER_CELLA = 5                               # primo passo: passaggi ESG per fonte × impresa × triennio
OBIETTIVO = {"stampa": 20, "report": 10}    # passaggi ESG per cella alla fine

SEME = 2026
TEMI = ["E - Ambiente", "S - Sociale", "G - Governance", "Non ESG"]
VALUTAZIONI = ["0 - negativa", "0,5 - neutra", "1 - positiva"]
ISTRUZIONI = [
    "Verifica alla cieca: 457 passaggi",
    "",
    "1. Leggi il foglio Codebook: sono le stesse istruzioni usate dal modello (versione 1, 28/10/2026).",
    "2. Nel foglio Passaggi, per ogni riga scegli Tema e Valutazione dai menu delle celle gialle. Se il tema è Non ESG, lascia vuota la Valutazione.",
    "3. Se sei incerta, scegli l'etichetta più probabile e scegli Sì in Dubbio. Le Note sono libere, e non obbligatorie.",
    "4. Giudica solo il testo del passaggio, con il codebook. Non guardare le valutazioni del modello prima di aver finito.",
    "",
    "I passaggi della stampa sono estratti brevi del Guardian e del New York Times: servono solo alla verifica e non si condividono.",
]


def triennio(anno):
    return "2017–19" if anno <= 2019 else "2020–22" if anno <= 2022 else "2023–25"


def codebook():
    """Le righe del foglio Codebook: dalle istruzioni v1, senza la parte sul formato per il computer."""
    testo = (ANNOTAZIONE / "00a_istruzioni_valutazione_v1.md").read_text(encoding="utf-8")
    testo = testo.split("## Etichetta 1", 1)[1].split("## Per chi valuta con il computer", 1)[0]
    righe = [["Etichetta 1: Tema"]]
    for blocco in ("## Etichetta 1" + testo).split("\n\n")[1:]:
        linee = [l.strip() for l in blocco.strip().splitlines() if l.strip()]
        if linee and linee[0].startswith("|"):
            righe += [[x.strip() for x in l.strip("|").split("|")] for l in linee if not l.startswith("|---")]
        else:
            voci = []
            for l in linee:
                if l.startswith(("- ", "1. ", "2. ", "3. ", "## ")) or not voci:
                    voci.append(l)
                else:
                    voci[-1] += " " + l
            righe += [[v] for v in voci]
        righe.append([""])
    return righe


def foglio_passaggi(wb, nome, df):
    ws = wb.create_sheet(nome)
    intestazione = ["Codice", "Fonte", "Impresa", "Anno", "Passaggio", "Tema", "Valutazione", "Dubbio", "Note"]
    da_compilare = PatternFill("solid", fgColor="FFF2CC")
    for j, h in enumerate(intestazione, 1):
        ws.cell(1, j, h).font = Font(name="Arial", size=10, bold=True)
    for i, r in enumerate(df[["Codice", "Fonte", "Impresa", "Anno", "Passaggio"]].itertuples(index=False), 2):
        for j, v in enumerate(r, 1):
            c = ws.cell(i, j, v)
            c.font = Font(name="Arial", size=10)
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for j in range(6, 10):
            ws.cell(i, j).fill = da_compilare
            ws.cell(i, j).font = Font(name="Arial", size=10)
            ws.cell(i, j).alignment = Alignment(wrap_text=True, vertical="top")
    ultima = len(df) + 1
    # Le voci dei menu stanno nel foglio nascosto Liste: «0,5» in un elenco scritto a mano verrebbe spezzato dalla virgola.
    for colonna, lettera, voci in [("F", "A", TEMI), ("G", "B", VALUTAZIONI), ("H", "C", ["Sì"])]:
        dv = DataValidation(type="list", formula1=f"Liste!${lettera}$1:${lettera}${len(voci)}", allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{colonna}2:{colonna}{ultima}")
    for colonna, larghezza in zip("ABCDEFGHI", [8, 9, 13, 7, 90, 16, 14, 8, 40]):
        ws.column_dimensions[colonna].width = larghezza
    for i, testo in enumerate(df["Passaggio"], 2):
        ws.row_dimensions[i].height = 13 * (len(testo) // 95 + 1) + 4
    ws.freeze_panes = "A2"


def estrai(df, n, seme):
    mescolati = df.sample(frac=1, random_state=seme)
    primi = mescolati.drop_duplicates("documento")
    return pd.concat([primi, mescolati.drop(primi.index)]).head(n)


def main():
    p = pd.read_csv(PASSAGGI, dtype={"documento": str, "id": str})
    p["tipo"] = p["fonte"].map(lambda f: "report" if f == "Report" else "stampa")
    p["impresa"] = p["impresa"].replace({"disney": "Disney", "comcast": "Comcast", "warner": "Warner Bros.",
                                         "paramount": "Paramount", "netflix": "Netflix"})
    p["triennio"] = p["anno"].map(triennio)

    # Primo passo: 5 passaggi ESG per cella
    esg = p[p["esg"]]
    parti = [estrai(cella, PER_CELLA, SEME + i)
             for i, (_, cella) in enumerate(esg.groupby(["tipo", "impresa", "triennio"], sort=True))]
    primo = pd.concat(parti)
    # codici P: ordine casuale dei 180 passaggi del primo passo (150 ESG + 30 di controllo)
    controllo = pd.read_csv(CONTROLLO)
    posizioni = np.random.RandomState(SEME).permutation(len(primo) + len(controllo))
    codice_p = {int(pos): f"P{r + 1:03d}" for r, pos in enumerate(posizioni)}
    primo["ID"] = [codice_p[k] for k in range(len(primo))]
    controllo = controllo.merge(p, left_on="id_passaggio", right_on="id", suffixes=("", "_p"))

    # Secondo passo: fino a 10 (report) o 20 (stampa) passaggi ESG per cella
    ordinati = p.sort_values("id").reset_index(drop=True)
    gia = set(primo["id"]) | set(controllo["id"])
    per_cella = primo.groupby(["tipo", "impresa", "triennio"]).size()
    candidati = ordinati[ordinati["esg"] & ~ordinati["id"].isin(gia)]
    parti = [estrai(cella, max(0, OBIETTIVO[t] - per_cella.get((t, imp, tri), 0)), SEME + 200 + i)
             for i, ((t, imp, tri), cella) in enumerate(candidati.groupby(["tipo", "impresa", "triennio"], sort=True))]
    secondo = pd.concat(parti).sample(frac=1, random_state=SEME + 300).reset_index(drop=True)
    secondo["ID"] = [f"Q{i + 1:03d}" for i in range(len(secondo))]

    d = pd.concat([primo.assign(gruppo="ESG"), controllo.assign(gruppo="controllo"), secondo.assign(gruppo="ESG")])
    d["Fonte"] = d["tipo"].map({"report": "Report", "stampa": "Stampa"})
    d = d.rename(columns={"impresa": "Impresa", "anno": "Anno", "testo": "Passaggio"})
    d = d.sort_values("ID").reset_index(drop=True)
    # Quattro passaggi dei report hanno caratteri di controllo rimasti dal PDF, che Excel non accetta.
    d["Passaggio"] = [" ".join(ILLEGAL_CHARACTERS_RE.sub(" ", t).split()) for t in d["Passaggio"]]
    # Codici anonimi in ordine casuale, stratificato per fonte, impresa e triennio
    rng = random.Random(SEME)
    d["caso"] = [rng.random() for _ in range(len(d))]
    d["strato"] = d["Fonte"] + " " + d["Impresa"] + " " + d["Anno"].map(triennio)
    d = d.sort_values(["strato", "caso"])
    d["blocco"] = [1 if i % 3 == 0 else 2 for i in d.groupby("strato").cumcount()]
    d = d.sort_values(["blocco", "caso"]).reset_index(drop=True)
    d["Codice"] = [f"V{i:03d}" for i in range(1, len(d) + 1)]

    wb = Workbook()
    ist = wb.active
    ist.title = "Istruzioni"
    for i, t in enumerate(ISTRUZIONI, 1):
        ist.cell(i, 1, t).font = Font(name="Arial", size=11, bold=(i == 1))
        ist.cell(i, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ist.column_dimensions["A"].width = 120
    cb = wb.create_sheet("Codebook")
    for i, celle in enumerate(codebook(), 1):
        for j, v in enumerate(celle, 1):
            c = cb.cell(i, j, v.replace("**", "").replace("`", "").replace("## ", "") or None)
            c.font = Font(name="Arial", size=10, bold=v.startswith(("**", "## ")) or i == 1)
            c.alignment = Alignment(wrap_text=True, vertical="top")
    cb.column_dimensions["A"].width = 60
    cb.column_dimensions["B"].width = 90
    foglio_passaggi(wb, "Passaggi", d.sort_values("Codice"))
    liste = wb.create_sheet("Liste")
    for j, voci in enumerate([TEMI, VALUTAZIONI, ["Sì"]], 1):
        for i, v in enumerate(voci, 1):
            liste.cell(i, j, v)
    liste.sheet_state = "hidden"
    wb.active = 0
    wb.save(FILE)
    d.sort_values("Codice")[["Codice", "id", "gruppo", "tipo", "Impresa", "Anno", "triennio"]] \
        .rename(columns={"id": "id_passaggio", "Impresa": "impresa", "Anno": "anno"}).to_csv(CHIAVE, index=False)
    print(f"{len(d)} passaggi: {int((d['gruppo'] == 'ESG').sum())} ESG e {int((d['gruppo'] == 'controllo').sum())} di controllo")


if __name__ == "__main__":
    main()
