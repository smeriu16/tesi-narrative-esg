"""Tono e copertura negativa (blocco C): come report e stampa presentano l'impresa.

Valutazione media di Claude (0 in torto, 0,5 neutra, 1 virtuosa); scarto
report − stampa, anche per tema; Disney e Netflix anno per anno; copertura negativa degli articoli;
il tono di controllo di Loughran-McDonald e quanto segue la valutazione di Claude.
"""
import json
import sys

import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, ".")  # rende importabili i moduli di questa cartella (strumenti.py, lessico.py)
import strumenti
from strumenti import IMPRESE, NOMI_TEMI, TEMI, TRIENNI, intervallo, media_con_intervallo, nota, repliche

validi = strumenti.carica_validi()


def arrotonda(x):
    return None if x is None else round(x, 2)


# 1. Valutazione media, con l'intervallo al 95%
print("1. Valutazione media (0 in torto, 0,5 neutra, 1 virtuosa):")
righe = []
for fonte in ["Report", "Stampa"]:
    for pilastro in ["Tutti", "E", "S", "G"]:
        df = validi[validi["fonte_2"] == fonte]
        if pilastro != "Tutti":
            df = df[df["tema_codice"] == pilastro]
        media, basso, alto = media_con_intervallo(df)
        righe.append({"fonte": fonte, "pilastro": pilastro, "media": arrotonda(media), "basso": arrotonda(basso),
                      "alto": arrotonda(alto), "passaggi": len(df)})
tono_fonte = pd.DataFrame(righe)
tono_fonte.to_csv("04a_valutazione_fonte_pilastro.csv", index=False)
print(tono_fonte.to_string(index=False))

# Per impresa e triennio, con lo scarto report − stampa
righe = []
for impresa in IMPRESE + ["Tutte"]:
    for triennio in TRIENNI:
        cella = validi[validi["triennio"] == triennio]
        if impresa != "Tutte":
            cella = cella[cella["impresa"] == impresa]
        report = cella[cella["fonte_2"] == "Report"]
        stampa = cella[cella["fonte_2"] == "Stampa"]
        r, r_basso, r_alto = media_con_intervallo(report)
        s, s_basso, s_alto = media_con_intervallo(stampa)
        riga = {"impresa": impresa, "triennio": triennio,
                "report": arrotonda(r), "report basso": arrotonda(r_basso), "report alto": arrotonda(r_alto),
                "stampa": arrotonda(s), "stampa basso": arrotonda(s_basso), "stampa alto": arrotonda(s_alto),
                "passaggi report": len(report), "passaggi stampa": len(stampa),
                "nota": nota(min(len(report), len(stampa)))}
        if len(report) > 0 and len(stampa) > 0:
            # lo scarto, ripetuto su ogni coppia di repliche: l'intervallo dice quanto è sicuro
            scarti = [a - b for a, b in zip(repliche(report, seme=1), repliche(stampa, seme=2))]
            basso, alto = intervallo(scarti)
            riga.update({"scarto": arrotonda(r - s), "scarto basso": arrotonda(basso), "scarto alto": arrotonda(alto)})
        righe.append(riga)
tono_cella = pd.DataFrame(righe)
tono_cella.to_csv("04b_valutazione_impresa_triennio.csv", index=False)
print()
print("Per impresa e triennio:")
print(tono_cella[["impresa", "triennio", "report", "stampa", "scarto", "scarto basso", "scarto alto", "nota"]]
      .to_string(index=False))


# 2. Valutazione per tema della Tabella 2.5, sui temi trattati da entrambe le fonti
def media_pesata(df, tema):
    """Media della valutazione pesata con il peso del tema: un passaggio diviso tra due temi conta metà."""
    if df[tema].sum() == 0:
        return None
    return (df["valutazione_num"] * df[tema]).sum() / df[tema].sum()


righe = []
for triennio in TRIENNI + ["2017-25"]:
    df = validi if triennio == "2017-25" else validi[validi["triennio"] == triennio]
    report = df[df["fonte_2"] == "Report"]
    stampa = df[df["fonte_2"] == "Stampa"]
    for tema in TEMI:
        quota_r = 100 * report[tema].sum() / report[TEMI].sum().sum()
        quota_s = 100 * stampa[tema].sum() / stampa[TEMI].sum().sum()
        r = media_pesata(report, tema)
        s = media_pesata(stampa, tema)
        entrambe = quota_r >= 5 and quota_s >= 5  # «trattato» = almeno il 5% dell'agenda di quella fonte
        righe.append({"triennio": triennio, "tema": tema, "nome": NOMI_TEMI[tema],
                      "% report": round(quota_r, 1), "% stampa": round(quota_s, 1), "report": arrotonda(r),
                      "stampa": arrotonda(s), "passaggi report": round(report[tema].sum(), 1),
                      "passaggi stampa": round(stampa[tema].sum(), 1),  # passaggi pesati sul tema
                      "scarto": arrotonda(r - s) if entrambe else None,
                      "trattato da entrambe": "sì" if entrambe else "no"})
tono_temi = pd.DataFrame(righe)
tono_temi.to_csv("04c_valutazione_temi.csv", index=False)
print()
print("2. Valutazione per tema, tutto il periodo (scarto solo dove il tema è trattato da entrambe):")
print(tono_temi[tono_temi["triennio"] == "2017-25"].to_string(index=False))


# Matrice di lettura: per impresa e tema, le due fonti ne parlano? E con quale valutazione?
# Regole (fissate prima di guardare la matrice):
# - un tema è presente in una fonte se pesa almeno il 5% della sua agenda per quell'impresa;
# - presente in una sola fonte: «solo report» o «solo stampa»; in nessuna: «poco presente»;
# - presente in entrambe, ma con meno di 20 passaggi di stampa (pesati) sul tema: «base ridotta»;
# - altrimenti si guarda lo scarto di valutazione: fino a 0,25 «convergenza»; oltre, «tono opposto»
#   se il report è sopra la neutralità (0,5) e la stampa sotto, «tono diverso» negli altri casi.
def categoria(quota_r, quota_s, peso_s, r, s):
    if quota_r < 5 and quota_s < 5:
        return "poco presente"
    if quota_s < 5:
        return "solo report"
    if quota_r < 5:
        return "solo stampa"
    if peso_s < 20:
        return "base ridotta"
    if abs(r - s) <= 0.25:
        return "convergenza"
    if r > 0.5 > s:
        return "tono opposto"
    return "tono diverso"


righe = []
for impresa in IMPRESE:
    report = validi[(validi["impresa"] == impresa) & (validi["fonte_2"] == "Report")]
    stampa = validi[(validi["impresa"] == impresa) & (validi["fonte_2"] == "Stampa")]
    for tema in TEMI:
        quota_r = 100 * report[tema].sum() / report[TEMI].sum().sum()
        quota_s = 100 * stampa[tema].sum() / stampa[TEMI].sum().sum()
        r = media_pesata(report, tema)
        s = media_pesata(stampa, tema)
        righe.append({"impresa": impresa, "tema": tema, "% report": round(quota_r, 1), "% stampa": round(quota_s, 1),
                      "report": arrotonda(r), "stampa": arrotonda(s), "passaggi stampa": round(stampa[tema].sum(), 1),
                      "lettura": categoria(quota_r, quota_s, stampa[tema].sum(), r or 0, s or 0)})
matrice = pd.DataFrame(righe)
matrice.to_csv("04d_matrice_di_lettura.csv", index=False)
print()
print("Matrice di lettura (per impresa e tema):")
print(matrice.pivot(index="impresa", columns="tema", values="lettura").loc[IMPRESE, TEMI])


# 3. Disney e Netflix anno per anno
righe = []
for impresa in ["Disney", "Netflix"]:
    for anno in range(2017, 2026):
        for fonte in ["Report", "Stampa"]:
            df = validi[(validi["impresa"] == impresa) & (validi["anno"] == anno) & (validi["fonte_2"] == fonte)]
            if len(df) > 0:
                media, basso, alto = media_con_intervallo(df)
                righe.append({"impresa": impresa, "anno": anno, "fonte": fonte, "media": arrotonda(media),
                              "basso": arrotonda(basso), "alto": arrotonda(alto), "passaggi": len(df),
                              "nota": nota(len(df))})
tono_anno = pd.DataFrame(righe)
tono_anno.to_csv("04e_valutazione_anno_disney_netflix.csv", index=False)
print()
print("3. Disney e Netflix per anno:")
print(tono_anno.pivot_table(index="anno", columns=["impresa", "fonte"], values="media"))


# 4. Copertura negativa: un articolo è negativo se la media dei suoi passaggi è sotto 0,5
stampa = validi[validi["fonte_2"] == "Stampa"]
articoli = stampa.groupby("coppia").agg(fonte=("fonte", "first"), impresa=("impresa", "first"),
                                        anno=("anno", "first"), triennio=("triennio", "first"),
                                        documento=("documento", "first"), media=("valutazione_num", "mean"),
                                        passaggi=("id", "count")).reset_index()


def classe(media):
    if media < 0.5:
        return "negativo"
    if media == 0.5:
        return "neutro"
    return "positivo"


articoli["classe"] = articoli["media"].apply(classe)
print()
print("4. Copertura negativa:", len(articoli), "coppie articolo-impresa;",
      articoli["classe"].value_counts().to_dict())

negativa = pd.crosstab([articoli["impresa"], articoli["triennio"]], articoli["classe"], normalize="index")
negativa = (100 * negativa).round(1)
negativa["articoli"] = articoli.groupby(["impresa", "triennio"]).size()
negativa.to_csv("04f_copertura_negativa_impresa_triennio.csv")
print("% di articoli negativi, neutri e positivi, per impresa e triennio:")
print(negativa)

negativa_anno = pd.crosstab(articoli["anno"], articoli["classe"], normalize="index")
negativa_anno = (100 * negativa_anno).round(1)
negativa_anno["articoli"] = articoli.groupby("anno").size()
negativa_anno.to_csv("04g_copertura_negativa_anno.csv")
print("Per anno, tutte le imprese:")
print(negativa_anno)

negativa_dn = pd.crosstab([articoli["impresa"], articoli["anno"]], articoli["classe"], normalize="index")
negativa_dn = (100 * negativa_dn).round(1).loc[["Disney", "Netflix"]]
negativa_dn.to_csv("04h_copertura_negativa_anno_disney_netflix.csv")

# La stessa cosa per tutte le imprese, con il numero di articoli (per la figura con una linea per impresa)
negativa_imprese = pd.crosstab([articoli["impresa"], articoli["anno"]], articoli["classe"], normalize="index")
negativa_imprese = (100 * negativa_imprese).round(1)
negativa_imprese["articoli"] = articoli.groupby(["impresa", "anno"]).size()
negativa_imprese.to_csv("04i_copertura_negativa_impresa_anno.csv")

# Di quali temi parlano gli articoli negativi e quelli positivi?
stampa = stampa.merge(articoli[["coppia", "classe"]], on="coppia")
temi_classe = stampa.groupby("classe")[TEMI].sum()
temi_classe = (100 * temi_classe.div(temi_classe.sum(axis=1), axis=0)).round(1)
temi_classe.to_csv("04j_temi_per_classe.csv")
print("Temi (%) negli articoli negativi, neutri e positivi:")
print(temi_classe)

# Quota di passaggi negativi (valutazione 0) per impresa e tema, con i pesi dei temi
stampa["negativo"] = (stampa["valutazione_num"] == 0).astype(float)
righe = []
for impresa in IMPRESE + ["Tutte"]:
    df = stampa if impresa == "Tutte" else stampa[stampa["impresa"] == impresa]
    riga = {"impresa": impresa}
    for tema in TEMI:
        riga[tema] = round(100 * (df["negativo"] * df[tema]).sum() / df[tema].sum(), 1) if df[tema].sum() else None
    righe.append(riga)
negativi_tema = pd.DataFrame(righe)
negativi_tema.to_csv("04k_passaggi_negativi_per_tema.csv", index=False)
print("% di passaggi negativi per impresa e tema:")
print(negativi_tema.to_string(index=False))

# I titoli degli articoli negativi, per il capitolo 4 (restano sul Mac: non si pubblicano interi)
titoli = []
with open("../A_Corpus/A.3_Stampa/02a_selezione.jsonl", encoding="utf-8") as file:
    for riga in file:
        voce = json.loads(riga)
        titoli.append({"coppia": voce["fonte"] + ":" + voce["id"] + ":" + voce["impresa"],
                       "data": voce["data"], "titolo": voce["titolo"]})
elenco = articoli[articoli["classe"] == "negativo"].merge(pd.DataFrame(titoli), on="coppia")
elenco = elenco.sort_values(["impresa", "data"])[["impresa", "fonte", "data", "titolo", "media", "passaggi"]]
elenco.to_csv("04l_articoli_negativi.csv", index=False)
print(len(elenco), "titoli di articoli negativi salvati in 04l_articoli_negativi.csv")


# 5. Valori assoluti per le tabelle in appendice (dati delle figure, non cambiano le misure qui sopra)
def conta_tono(df):
    """Quanti passaggi per valore di tono, e la media."""
    v = df["valutazione_num"]
    return {"passaggi": len(df), "in torto (0)": int((v == 0).sum()), "neutri (0,5)": int((v == 0.5).sum()),
            "virtuosi (1)": int((v == 1).sum()), "media": round(v.mean(), 2) if len(df) else None}


# Valutazione per impresa, triennio e fonte, con l'intervallo al 95%
righe = []
for _, c in tono_cella[tono_cella["impresa"] != "Tutte"].iterrows():
    for fonte, chiave in [("Report", "report"), ("Stampa", "stampa")]:
        df = validi[(validi["impresa"] == c["impresa"]) & (validi["triennio"] == c["triennio"]) & (validi["fonte_2"] == fonte)]
        righe.append({"impresa": c["impresa"], "triennio": c["triennio"], "fonte": fonte, **conta_tono(df),
                      "IC 95% basso": c[chiave + " basso"], "IC 95% alto": c[chiave + " alto"]})
pd.DataFrame(righe).to_csv("04m_valutazione_impresa_triennio_conteggi.csv", index=False)

# Disney e Netflix anno per anno
righe = []
for _, c in tono_anno.iterrows():
    df = validi[(validi["impresa"] == c["impresa"]) & (validi["anno"] == c["anno"]) & (validi["fonte_2"] == c["fonte"])]
    righe.append({"impresa": c["impresa"], "anno": c["anno"], "fonte": c["fonte"], **conta_tono(df),
                  "IC 95% basso": c["basso"], "IC 95% alto": c["alto"]})
pd.DataFrame(righe).to_csv("04n_valutazione_anno_disney_netflix_conteggi.csv", index=False)

# Copertura negativa: numero di articoli negativi, neutri e positivi per impresa e anno
righe = []
for impresa in IMPRESE + ["Tutte"]:
    df = articoli if impresa == "Tutte" else articoli[articoli["impresa"] == impresa]
    for anno, g in df.groupby("anno"):
        n = g["classe"].value_counts()
        riga = {"impresa": impresa, "anno": anno, "articoli": len(g)}
        for k in ["negativo", "neutro", "positivo"]:
            riga[k] = int(n.get(k, 0))
        riga["% negativi"] = round(100 * riga["negativo"] / len(g), 1)
        righe.append(riga)
pd.DataFrame(righe).to_csv("04o_copertura_negativa_conteggi.csv", index=False)

# Matrice di lettura, con i passaggi pesati anche dei report
matrice_assoluti = matrice.copy()
matrice_assoluti["passaggi report (pesati)"] = [round(validi[(validi["impresa"] == r["impresa"])
                                                          & (validi["fonte_2"] == "Report")][r["tema"]].sum(), 1)
                                                for _, r in matrice.iterrows()]
matrice_assoluti.to_csv("04p_matrice_di_lettura_assoluti.csv", index=False)
