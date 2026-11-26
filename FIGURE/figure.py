"""Figure del capitolo 3. Ogni figura legge il suo Excel Appendice_ dalle cartelle A_, B_ e C_ e salva un PNG in questa cartella.

Per cambiare l'aspetto basta modificare la parte IMPOSTAZIONI qui sotto (colori, caratteri, dimensioni).
Uso:  python figure.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent

# ---------------- IMPOSTAZIONI ----------------
CARATTERE = ["Times New Roman", "Times", "Liberation Serif", "Nimbus Roman", "DejaVu Serif"]  # Liberation e Nimbus hanno le stesse misure del Times
TESTO = 11          # punti, alla larghezza reale in pagina (LARGHEZZA)
LEGENDA = 10        # dimensione della legenda
RISOLUZIONE = 300   # punti per pollice del PNG
LARGHEZZA = 6.3     # pollici = 16 cm, la larghezza del testo in pagina: inserire la figura in Word a 16 cm
IMPRESE = ["Disney", "Comcast", "Warner Bros.", "Paramount", "Netflix"]
ANNI = list(range(2017, 2026))

# Figura 3.1: un colore per tipo di documento (codici esadecimali, si scelgono ad esempio su htmlcolorcodes.com)
COLORI_3_1 = {
    "report completo": "#1F4E9C",             # blu scuro
    "sito web ricostruito": "#2A9D8F",        # verde acqua
    "documento breve o parziale": "#F4A261",  # arancione
    "nessun report": "#E6E6E6",               # grigio chiaro
}
TESTO_CELLA_3_1 = {"report completo": "white", "sito web ricostruito": "white",
                   "documento breve o parziale": "black", "nessun report": "#555555"}
CELLA_3_1 = 7.5       # dimensione dei nomi nelle celle
A_CAPO = {"Time Warner": "Time\nWarner", "ViacomCBS": "Viacom\nCBS", "Paramount Global": "Paramount\nGlobal", "Paramount Skydance": "Paramount\nSkydance"}
# Un colore e un simbolo per impresa, usati in tutte le figure per impresa
COLORI_IMPRESE = {"Disney": "#2A78D6", "Comcast": "#EB6834", "Warner Bros.": "#1BAF7A", "Paramount": "#EDA100", "Netflix": "#E87BA4"}
SIMBOLI_IMPRESE = {"Disney": "o", "Comcast": "s", "Warner Bros.": "^", "Paramount": "D", "Netflix": "v"}
# ----------------------------------------------

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = CARATTERE
plt.rcParams["font.size"] = TESTO


def salva(fig, nome):
    fig.savefig(QUI / nome, dpi=RISOLUZIONE, bbox_inches="tight")
    plt.close(fig)
    print("salvata", nome)


# Figura 3.1  Report disponibili per impresa ed esercizio
# Dati: A_Corpus/A.1_Report/Appendice_Figura_3_1_report_disponibili.xlsx, foglio Dati (da 08_report_disponibili.py)
d = pd.read_excel(RADICE / "A_Corpus" / "A.1_Report" / "Appendice_Figura_3_1_report_disponibili.xlsx", sheet_name="Dati")
fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.1))
for riga, impresa in enumerate(IMPRESE):
    for colonna, anno in enumerate(ANNI):
        r = d[(d["impresa"] == impresa) & (d["esercizio"] == anno)].iloc[0]
        ax.add_patch(plt.Rectangle((colonna + 0.03, riga + 0.05), 0.94, 0.9, color=COLORI_3_1[r["documento"]]))
        ax.text(colonna + 0.5, riga + 0.5, A_CAPO.get(r["chi pubblica"], r["chi pubblica"]),
                ha="center", va="center", fontsize=CELLA_3_1, color=TESTO_CELLA_3_1[r["documento"]])
ax.set_xlim(0, len(ANNI))
ax.set_ylim(len(IMPRESE), 0)
ax.set_xticks([c + 0.5 for c in range(len(ANNI))], ANNI)
ax.set_yticks([r + 0.5 for r in range(len(IMPRESE))], IMPRESE)
ax.tick_params(length=0)
for lato in ax.spines.values():
    lato.set_visible(False)
ax.set_xlabel("Esercizio")
ax.legend(handles=[Patch(color=c, label=t) for t, c in COLORI_3_1.items()], frameon=False, ncol=2,
          fontsize=LEGENDA, loc="upper center", bbox_to_anchor=(0.5, -0.2))
salva(fig, "Figura_3_1_report_disponibili.png")


# Figura 3.2  Lunghezza dei report (parole del testo estratto)
# Dati: A_Corpus/A.1_Report/Appendice_lunghezza_report_Figura_3_2.xlsx, foglio Parole (da 07_lunghezza_report.py)
l = pd.read_excel(RADICE / "A_Corpus" / "A.1_Report" / "Appendice_lunghezza_report_Figura_3_2.xlsx", sheet_name="Parole", index_col="esercizio")
l = l.rename(columns={"disney": "Disney", "comcast": "Comcast", "warner": "Warner Bros.", "paramount": "Paramount", "netflix": "Netflix"})
fig, ax = plt.subplots(figsize=(LARGHEZZA, 2.8))
for impresa in IMPRESE:
    serie = l[impresa].reindex(ANNI) / 1000
    ax.plot(ANNI, serie, marker=SIMBOLI_IMPRESE[impresa], color=COLORI_IMPRESE[impresa], label=impresa, linewidth=1.6, markersize=5)
ax.set_xticks(ANNI)
ax.set_xlabel("Esercizio")
ax.set_ylabel("Migliaia di parole")
ax.set_ylim(0, None)
ax.grid(axis="y", color="#DDDDDD", linewidth=0.6)
ax.set_axisbelow(True)
for lato in ["top", "right"]:
    ax.spines[lato].set_visible(False)
ax.legend(frameon=False, ncol=5, fontsize=LEGENDA, loc="upper center", bbox_to_anchor=(0.5, -0.2), handlelength=1.5, columnspacing=1)
salva(fig, "Figura_3_2_lunghezza_report.png")


# Figura 3.3  Matrice di confusione del tono: autrice (righe) e modello (colonne), report e stampa
# Dati: B_Valutazioni/B.3_Accuratezza/Appendice_Figura_3_3_matrice_confusione.xlsx, foglio Matrice (da 01_accordo.py)
mc = pd.read_excel(RADICE / "B_Valutazioni" / "B.3_Accuratezza" / "Appendice_Figura_3_3_matrice_confusione.xlsx", sheet_name="Matrice")
VALORI = [0.0, 0.5, 1.0]
ETICHETTE_TONO = ["0\nin torto", "0,5\nneutra", "1\nvirtuosa"]
fig, assi = plt.subplots(1, 2, figsize=(LARGHEZZA, 3.0))
for ax, parte in zip(assi, ["Report", "Stampa"]):
    m = mc[mc["parte"] == parte].pivot(index="lucia", columns="claude", values="n").reindex(index=VALORI, columns=VALORI).fillna(0).to_numpy()
    quote = m / m.sum()
    ax.imshow(quote, cmap="Blues", vmin=0, vmax=0.8)
    for i in range(3):
        for j in range(3):
            ax.text(j, i, int(m[i, j]), ha="center", va="center", fontsize=TESTO, color="white" if quote[i, j] > 0.45 else "black")
    ax.set_xticks(range(3), ETICHETTE_TONO, fontsize=TESTO - 2)
    ax.set_yticks(range(3), ETICHETTE_TONO, fontsize=TESTO - 2)
    ax.set_xlabel("Valutazione del modello")
    ax.set_ylabel("Valutazione dell'autrice")
    ax.set_title(f"{parte} ({int(m.sum())} passaggi)", fontsize=TESTO)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(1, 3)], minor=True)
    ax.set_yticks([x - 0.5 for x in range(1, 3)], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="both", length=0)
fig.tight_layout(w_pad=2)
salva(fig, "Figura_3_3_matrice_confusione.png")


# Da qui le figure dalle misure (cartella C_Misure): ogni figura legge il suo Excel Appendice_Figura_...
CM = RADICE / "C_Misure"
TRIENNI = ["2017-19", "2020-22", "2023-25"]
TEMI = ["E1", "E5", "S1", "S2", "S3", "S4", "G1"]
COLORI_TESTATE = {"Guardian": "#2A78D6", "NYT": "#EB6834"}  # blu e arancione


def assi_puliti(ax):
    ax.grid(axis="y", color="#DDDDDD", linewidth=0.6)
    ax.set_axisbelow(True)
    for lato in ["top", "right"]:
        ax.spines[lato].set_visible(False)


# Figura 3.4  Articoli ESG per anno e testata, con gli avvenimenti di contesto
# Dati: C_Misure/Appendice_Figura_3_4_articoli_esg_per_anno.xlsx (02_descrittive.py; avvenimenti scelti dall'autrice)
art = pd.read_excel(CM / "Appendice_Figura_3_4_articoli_esg_per_anno.xlsx", sheet_name="Articoli")
art = art[art["anno"].astype(str) != "Totale"].astype({"anno": int}).set_index("anno").reindex(ANNI).fillna(0)
avv = pd.read_excel(CM / "Appendice_Figura_3_4_articoli_esg_per_anno.xlsx", sheet_name="Avvenimenti").set_index("anno")["avvenimento"]
fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.4))
ax.bar(ANNI, art["Guardian"], color=COLORI_TESTATE["Guardian"], label="The Guardian", width=0.88)
ax.bar(ANNI, art["NYT"], bottom=art["Guardian"], color=COLORI_TESTATE["NYT"], label="The New York Times", width=0.88)
totale = art["Guardian"] + art["NYT"]
legenda_avv = []
for anno, valore in zip(ANNI, totale):
    ax.text(anno, valore + 2, f"{int(valore)}", ha="center", va="bottom", fontsize=TESTO - 2)
    if anno in avv.index:
        # numero cerchiato sopra la barra; il testo dell'avvenimento va nella legenda sotto il grafico
        n = len(legenda_avv) + 1
        ax.text(anno, valore + 22, str(n), ha="center", va="center", fontsize=TESTO - 3, color="#333333",
                bbox=dict(boxstyle="circle,pad=0.25", facecolor="white", edgecolor="#888888", linewidth=0.7))
        legenda_avv.append(f"{n} {avv[anno]} ({anno})")
ax.set_ylim(0, 175)
ax.set_yticks(range(0, 176, 25))
ax.set_xticks(ANNI)
ax.set_xlabel("Anno di pubblicazione")
ax.set_ylabel("Articoli ESG")
assi_puliti(ax)
ax.legend(frameon=False, ncol=2, fontsize=LEGENDA, loc="upper center", bbox_to_anchor=(0.5, -0.22))
righe = ["   ".join(legenda_avv[:3]), "   ".join(legenda_avv[3:])]
fig.text(0.5, -0.2, "\n".join(righe), ha="center", va="top", fontsize=TESTO - 3, color="#333333")
salva(fig, "Figura_3_4_articoli_esg_per_anno.png")


# Figura 3.5  Articoli con almeno un passaggio ESG valido, per impresa e anno (coppie articolo-impresa)
# Dati: C_Misure/Appendice_Figura_3_5_coppie_impresa_anno.xlsx (02_descrittive.py)
cop = pd.read_excel(CM / "Appendice_Figura_3_5_coppie_impresa_anno.xlsx", sheet_name="Dati")
cop = cop[cop["anno"].astype(str) != "Totale"].astype({"anno": int}).set_index("anno").reindex(ANNI).fillna(0)
fig, ax = plt.subplots(figsize=(LARGHEZZA, 2.9))
for impresa in IMPRESE:
    ax.plot(ANNI, cop[impresa], marker=SIMBOLI_IMPRESE[impresa], color=COLORI_IMPRESE[impresa], label=impresa, linewidth=1.6, markersize=5)
ax.set_xticks(ANNI)
ax.set_xlabel("Anno di pubblicazione")
ax.set_ylabel("Coppie articolo-impresa")
ax.set_ylim(0, 80)
ax.set_yticks(range(0, 81, 10))
assi_puliti(ax)
ax.legend(frameon=False, ncol=5, fontsize=LEGENDA, loc="upper center", bbox_to_anchor=(0.5, -0.2), handlelength=1.5, columnspacing=1)
salva(fig, "Figura_3_5_coppie_impresa_anno.png")


# Figura 3.6  Passaggi ESG validi per fonte, impresa e triennio (le basi di tutte le misure)
# Dati: C_Misure/Appendice_Figura_3_6_passaggi_per_cella.xlsx (02_descrittive.py)
bas = pd.read_excel(CM / "Appendice_Figura_3_6_passaggi_per_cella.xlsx", sheet_name="Dati").set_index(["fonte_2", "impresa"])
from matplotlib.colors import to_rgb
SFUMATURE = [0.35, 0.65, 1.0]  # più chiaro il primo triennio, pieno l'ultimo


def sfuma(colore, quanto):
    """Mescola il colore con il bianco: quanto = 1 colore pieno, valori più bassi più chiaro."""
    return tuple(1 - quanto * (1 - c) for c in to_rgb(colore))


fig, assi = plt.subplots(1, 2, figsize=(LARGHEZZA, 3.0), sharey=True)
for ax, fonte in zip(assi, ["Report", "Stampa"]):
    d = bas.loc[fonte].reindex(IMPRESE)
    for i, impresa in enumerate(IMPRESE):
        for j, triennio in enumerate(TRIENNI):
            xi = i + (j - 1) * 0.27
            valore = d.loc[impresa, triennio]
            ax.bar(xi, valore, width=0.27, color=sfuma(COLORI_IMPRESE[impresa], SFUMATURE[j]), edgecolor="white", linewidth=0.4)
            if valore < 20:
                ax.text(xi, valore + 8, "*", ha="center", fontsize=TESTO)
    ax.set_xticks(range(len(IMPRESE)), ["Disney", "Comcast", "Warner", "Paramount", "Netflix"], fontsize=TESTO - 3, rotation=30)
    ax.set_title(fonte, fontsize=TESTO)
    assi_puliti(ax)
assi[0].set_ylabel("Passaggi ESG validi")
assi[1].legend(handles=[Patch(color=sfuma("#555555", q), label=t) for q, t in zip(SFUMATURE, TRIENNI)],
               frameon=False, fontsize=LEGENDA - 1, title="Triennio", title_fontsize=LEGENDA - 1)
fig.tight_layout()
salva(fig, "Figura_3_6_passaggi_per_cella.png")


# Figura 3.7  Pilastri ESG per anno, report e stampa (nuova figura, dopo la Tabella 3.3)
# Dati: C_Misure/Appendice_Figura_3_7_pilastri_per_anno.xlsx (03_agende.py)
pil = pd.read_excel(CM / "Appendice_Figura_3_7_pilastri_per_anno.xlsx", sheet_name="Dati")
PILASTRI = {"ambiente (E) %": ("Ambiente (E)", "#1BAF7A", "o"), "sociale (S) %": ("Sociale (S)", "#2A78D6", "s"),
            "governance (G) %": ("Governance (G)", "#EB6834", "^")}
fig, assi = plt.subplots(1, 2, figsize=(LARGHEZZA, 3.0), sharey=True)
for ax, fonte in zip(assi, ["Report", "Stampa"]):
    df = pil[pil["fonte"] == fonte]
    for col, (etichetta, colore, simbolo) in PILASTRI.items():
        ax.plot(df["anno"], df[col], color=colore, marker=simbolo, markersize=4, linewidth=1.6, label=etichetta)
    ax.set_title(fonte, fontsize=TESTO)
    ax.set_xticks(ANNI)
    ax.set_xticklabels([str(a)[2:] if a != 2017 else "2017" for a in ANNI])
    ax.set_ylim(0, 100)
    assi_puliti(ax)
assi[0].set_ylabel("% dei passaggi ESG validi")
fig.legend(*assi[0].get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=LEGENDA, frameon=False, bbox_to_anchor=(0.5, -0.06))
fig.tight_layout(rect=(0, 0.06, 1, 1))
salva(fig, "Figura_3_7_pilastri_per_anno.png")


# Figura 3.7  Peso dei sette temi ESRS nei report e nella stampa, per impresa, 2017-2025 (% dei passaggi pesati)
# Dati: C_Misure/Appendice_Figura_3_7_temi_per_impresa.xlsx (03_agende.py)
tem = pd.read_excel(CM / "Appendice_Figura_3_7_temi_per_impresa.xlsx", sheet_name="Dati")
fig, assi = plt.subplots(1, 2, figsize=(LARGHEZZA, 3.1))
for ax, fonte in zip(assi, ["Report", "Stampa"]):
    d = tem[tem["fonte"] == fonte].set_index("impresa").loc[IMPRESE + ["Tutte"], [f"{t} %" for t in TEMI]]
    ax.imshow(d.values, cmap="Blues", vmin=0, vmax=60, aspect="auto")
    for i in range(d.shape[0]):
        for j in range(d.shape[1]):
            v = d.values[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=TESTO - 3, color="white" if v > 35 else "black")
    ax.set_xticks(range(len(TEMI)), TEMI, fontsize=TESTO - 2)
    ax.set_yticks(range(len(d)), ["Disney", "Comcast", "Warner", "Paramount", "Netflix", "Tutte"], fontsize=TESTO - 2)
    ax.axhline(len(IMPRESE) - 0.5, color="white", linewidth=3)  # separa la riga «Tutte»
    ax.tick_params(length=0)
    for lato in ax.spines.values():
        lato.set_visible(False)
    ax.set_title(fonte, fontsize=TESTO)
fig.tight_layout()
salva(fig, "Figura_3_7_temi_per_impresa.png")


# Figura 3.8  Distanza tra l'agenda dei report e quella della stampa, per impresa e triennio
# Indice di dissimilarità, con e senza la soglia del caso (in tesi la versione senza)
# Dati: C_Misure/Appendice_Figura_3_8_dissimilarita.xlsx (07_dissimilarita.py)
def figura_distanza(dati, colonna, colonna_soglia, etichetta_y, nome, con_soglia=True):
    fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.0))
    for i, impresa in enumerate(IMPRESE):
        d = dati[dati["impresa"] == impresa]
        x = [TRIENNI.index(t) + (i - 2) * 0.06 for t in d["triennio"]]  # sposto un po' ogni impresa per non sovrapporle
        ax.plot(x, d[colonna], color=COLORI_IMPRESE[impresa], linewidth=1.4)
        for xi, (_, r) in zip(x, d.iterrows()):
            # trattino grigio: la soglia del caso di quella cella (il valore sotto cui la distanza potrebbe essere dovuta al caso)
            if con_soglia:
                ax.plot([xi, xi], [r[colonna_soglia], r[colonna]], color=COLORI_IMPRESE[impresa], linewidth=0.8, linestyle=":")
                ax.plot([xi - 0.03, xi + 0.03], [r[colonna_soglia]] * 2, color=COLORI_IMPRESE[impresa], linewidth=2, solid_capstyle="butt")
            piena = pd.isna(r["nota"]) or r["nota"] == ""
            ax.plot(xi, r[colonna], marker=SIMBOLI_IMPRESE[impresa], color=COLORI_IMPRESE[impresa], markersize=6,
                    markerfacecolor=COLORI_IMPRESE[impresa] if piena else "white", linestyle="none")
        ax.plot([], [], marker=SIMBOLI_IMPRESE[impresa], color=COLORI_IMPRESE[impresa], label=impresa)
    tutte = dati[dati["impresa"] == "Tutte"]
    ax.plot([TRIENNI.index(t) for t in tutte["triennio"]], tutte[colonna], color="black", linestyle="--", linewidth=1.2, label="Tutte le imprese")
    ax.plot([], [], marker="o", color="grey", markerfacecolor="white", linestyle="none", label="meno di 20 passaggi")
    if con_soglia:
        ax.plot([], [], color="#555555", linewidth=2, label="soglia del caso")
    ax.set_xticks(range(3), TRIENNI)
    ax.set_xlim(-0.4, 2.4)
    ax.set_ylim(0, None)
    ax.set_ylabel(etichetta_y)
    ax.grid(axis="y", color="#DDDDDD", linewidth=0.6)
    ax.set_axisbelow(True)
    for lato in ["top", "right"]:
        ax.spines[lato].set_visible(False)
    ax.legend(frameon=False, ncol=4, fontsize=LEGENDA - 1, loc="upper center", bbox_to_anchor=(0.5, -0.12),
              handlelength=1.5, columnspacing=1)
    salva(fig, nome)


CM = RADICE / "C_Misure"
dis_dati = pd.read_excel(CM / "Appendice_Figura_3_8_dissimilarita.xlsx", sheet_name="Dati").fillna({"nota": ""})
for con_soglia, fine in [(True, "_con_soglia"), (False, "")]:
    figura_distanza(dis_dati, "dissimilarità %", "soglia del caso %", "Dissimilarità (%)", f"Figura_3_8_dissimilarita{fine}.png", con_soglia)


from matplotlib.lines import Line2D

# Figura 3.9  Lessico DEI nei report: diversity, inclusion/inclusive, DEI, per impresa ed esercizio
# Dati: C_Misure/Appendice_Figura_3_9_lessico_dei.xlsx, foglio «Ogni 10000 parole» (03_agende.py)
dei = pd.read_excel(CM / "Appendice_Figura_3_9_lessico_dei.xlsx", sheet_name="Ogni 10000 parole")
fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.0))
for impresa in IMPRESE:
    d = dei[dei["impresa"] == impresa].set_index("esercizio")["DEI totale"].reindex(ANNI)
    ax.plot(ANNI, d, marker=SIMBOLI_IMPRESE[impresa], color=COLORI_IMPRESE[impresa], label=impresa, linewidth=1.6, markersize=5)
ax.set_xticks(ANNI)
ax.set_xlabel("Esercizio")
ax.set_ylabel("Occorrenze ogni 10.000 parole\ndei passaggi dei report", fontsize=TESTO - 1)
ax.set_ylim(0, None)
assi_puliti(ax)
ax.legend(frameon=False, ncol=5, fontsize=LEGENDA, loc="upper center", bbox_to_anchor=(0.5, -0.2), handlelength=1.5, columnspacing=1)
salva(fig, "Figura_3_9_lessico_dei.png")


def legenda_valutazione(fig, extra=None):
    """Legenda comune alle figure della valutazione: pieno = report, vuoto = stampa, linee e riferimenti."""
    voci = [Line2D([], [], marker="o", color="#555555", linestyle="none", markersize=6, label="Report"),
            Line2D([], [], marker="o", color="#555555", markerfacecolor="white", linestyle="none", markersize=6, label="Stampa"),
            Line2D([], [], color="#555555", linewidth=1.2, label="Intervallo al 95%"),
            Line2D([], [], color="#D5D3CD", linewidth=4, label="Scarto report-stampa"),
            Line2D([], [], color="#52514E", linewidth=0.8, linestyle=":", label="0,5 = valutazione neutra")]
    voci += extra or []
    fig.legend(handles=voci, frameon=False, ncol=3, fontsize=LEGENDA - 1, loc="lower center", bbox_to_anchor=(0.5, -0.02))


# Figura 3.10  Valutazione di report e stampa per impresa e triennio
# Dati: C_Misure/Appendice_Figura_3_10_valutazione_impresa_triennio.xlsx (04_tono.py)
val = pd.read_excel(CM / "Appendice_Figura_3_10_valutazione_impresa_triennio.xlsx", sheet_name="Dati")
fig, assi = plt.subplots(1, 3, figsize=(LARGHEZZA, 3.5), sharey=True)
for ax, triennio in zip(assi, TRIENNI):
    for y, impresa in enumerate(IMPRESE[::-1]):
        r = val[(val["impresa"] == impresa) & (val["triennio"] == triennio)].set_index("fonte")
        rep, sta = r.loc["Report"], r.loc["Stampa"]
        colore = COLORI_IMPRESE[impresa]
        ax.plot([sta["media"], rep["media"]], [y, y], color="#D5D3CD", linewidth=4, solid_capstyle="butt")
        ax.plot([rep["IC 95% basso"], rep["IC 95% alto"]], [y + 0.17] * 2, color=colore, linewidth=1.2)
        ax.plot([sta["IC 95% basso"], sta["IC 95% alto"]], [y - 0.17] * 2, color=colore, linewidth=1.2)
        ax.plot(rep["media"], y + 0.17, "o", color=colore, markersize=5)
        ax.plot(sta["media"], y - 0.17, "o", markerfacecolor="white", markeredgecolor=colore, markersize=5)
        if min(rep["passaggi"], sta["passaggi"]) < 20:
            ax.text(1.04, y, "*", va="center", fontsize=TESTO)
    ax.set_yticks(range(len(IMPRESE)), ["Netflix", "Paramount", "Warner", "Comcast", "Disney"], fontsize=TESTO - 2)
    ax.set_xlim(0, 1.1)
    ax.set_xticks([0, 0.5, 1], ["0", "0,5", "1"], fontsize=TESTO - 2)
    ax.axvline(0.5, color="#52514E", linewidth=0.8, linestyle=":")
    ax.set_title(triennio, fontsize=TESTO)
    for lato in ["top", "right"]:
        ax.spines[lato].set_visible(False)
assi[1].set_xlabel("Valutazione media (0 in torto, 1 virtuosa)", fontsize=TESTO - 1)
legenda_valutazione(fig, [Line2D([], [], marker="$*$", color="black", linestyle="none", markersize=7, label="meno di 20 passaggi")])
fig.tight_layout(rect=(0, 0.17, 1, 1))
salva(fig, "Figura_3_10_valutazione_impresa_triennio.png")


# Figura 3.11  Valutazione dei temi ESRS nei report e nella stampa, per triennio
# Dati: C_Misure/Appendice_Figura_3_11_valutazione_temi.xlsx (04_tono.py)
vt = pd.read_excel(CM / "Appendice_Figura_3_11_valutazione_temi.xlsx", sheet_name="Dati")
NOMI_BREVI = {"E1": "E1 Emissioni", "E5": "E5 Materiali", "S1": "S1 Dipendenti", "S2": "S2 Lavoro su progetto",
              "S3": "S3 Territori", "S4": "S4 Pubblico", "G1": "G1 Governance"}
COLORE_REPORT, COLORE_STAMPA = "#2A78D6", "#EB6834"
fig, assi = plt.subplots(1, 3, figsize=(LARGHEZZA, 3.5), sharey=True)
for ax, triennio in zip(assi, TRIENNI):
    d = vt[vt["triennio"] == triennio].set_index("tema").reindex(TEMI[::-1])
    for y, (tema, r) in enumerate(d.iterrows()):
        if pd.isna(r["report"]) or pd.isna(r["stampa"]):
            continue
        a = 1 if r["trattato da entrambe"] == "sì" else 0.35  # tenue: tema sotto il 5% dell'agenda di una delle due fonti
        ax.plot([r["stampa"], r["report"]], [y, y], color="#D5D3CD", linewidth=4, alpha=a, solid_capstyle="butt")
        ax.plot(r["report"], y, "o", color=COLORE_REPORT, markersize=6, alpha=a)
        ax.plot(r["stampa"], y, "o", markerfacecolor="white", markeredgecolor=COLORE_STAMPA, markeredgewidth=1.5, markersize=6, alpha=a)
    ax.set_yticks(range(len(TEMI)), [NOMI_BREVI[t] for t in TEMI[::-1]], fontsize=TESTO - 3)
    ax.set_xlim(0, 1.05)
    ax.set_xticks([0, 0.5, 1], ["0", "0,5", "1"], fontsize=TESTO - 2)
    ax.axvline(0.5, color="#52514E", linewidth=0.8, linestyle=":")
    ax.set_title(triennio, fontsize=TESTO)
    for lato in ["top", "right"]:
        ax.spines[lato].set_visible(False)
assi[1].set_xlabel("Valutazione media (0 in torto, 1 virtuosa)", fontsize=TESTO - 1)
voci = [Line2D([], [], marker="o", color=COLORE_REPORT, linestyle="none", markersize=6, label="Report"),
        Line2D([], [], marker="o", color=COLORE_STAMPA, markerfacecolor="white", markeredgewidth=1.5, linestyle="none", markersize=6, label="Stampa"),
        Line2D([], [], color="#D5D3CD", linewidth=4, label="Scarto report-stampa"),
        Line2D([], [], color="#52514E", linewidth=0.8, linestyle=":", label="0,5 = valutazione neutra"),
        Line2D([], [], marker="o", color=COLORE_REPORT, alpha=0.35, linestyle="none", markersize=6, label="Colore tenue: tema sotto il 5% di una fonte")]
fig.legend(handles=voci, frameon=False, ncol=3, fontsize=LEGENDA - 1, loc="lower center", bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.17, 1, 1))
salva(fig, "Figura_3_11_valutazione_temi.png")


# Figura 3.12  Valutazione anno per anno di Disney e Netflix, report e stampa
# Dati: C_Misure/Appendice_Figura_3_12_valutazione_anno_disney_netflix.xlsx (04_tono.py)
va = pd.read_excel(CM / "Appendice_Figura_3_12_valutazione_anno_disney_netflix.xlsx", sheet_name="Dati")
fig, assi = plt.subplots(1, 2, figsize=(LARGHEZZA, 3.0), sharey=True)
for ax, impresa in zip(assi, ["Disney", "Netflix"]):
    colore = COLORI_IMPRESE[impresa]
    for fonte, stile in [("Report", "-"), ("Stampa", "--")]:
        d = va[(va["impresa"] == impresa) & (va["fonte"] == fonte)]
        ax.fill_between(d["anno"], d["IC 95% basso"], d["IC 95% alto"], color=colore, alpha=0.15, linewidth=0)
        ax.plot(d["anno"], d["media"], stile, marker="o", color=colore, markersize=4,
                markerfacecolor=colore if fonte == "Report" else "white")
    ax.axhline(0.5, color="#52514E", linewidth=0.8, linestyle=":")
    ax.set_xticks(ANNI, [str(a)[2:] for a in ANNI], fontsize=TESTO - 2)
    ax.set_ylim(0, 1)
    ax.set_title(impresa, fontsize=TESTO)
    assi_puliti(ax)
assi[0].set_ylabel("Valutazione media")
voci = [Line2D([], [], color="#555555", marker="o", markersize=4, label="Report"),
        Line2D([], [], color="#555555", linestyle="--", marker="o", markerfacecolor="white", markersize=4, label="Stampa"),
        Patch(color="#555555", alpha=0.15, label="Intervallo al 95%"),
        Line2D([], [], color="#52514E", linewidth=0.8, linestyle=":", label="0,5 = neutra")]
fig.legend(handles=voci, frameon=False, ncol=4, fontsize=LEGENDA - 1, loc="lower center", bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.09, 1, 1))
salva(fig, "Figura_3_12_valutazione_anno_disney_netflix.png")


# Figura 3.13  Copertura negativa: % di articoli negativi per impresa e anno
# Dati: C_Misure/Appendice_Figura_3_13_copertura_negativa.xlsx (04_tono.py)
neg = pd.read_excel(CM / "Appendice_Figura_3_13_copertura_negativa.xlsx", sheet_name="Dati")
fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.3))
t = neg[neg["impresa"] == "Tutte"].set_index("anno").reindex(ANNI)
ax.plot(ANNI, t["% negativi"], color="black", linewidth=2.4, marker="o", markersize=5, label="Tutte le imprese (media)")
for impresa in IMPRESE:
    d = neg[neg["impresa"] == impresa].set_index("anno").reindex(ANNI)
    colore = COLORI_IMPRESE[impresa]
    ax.plot(ANNI, d["% negativi"], color=colore, linewidth=1.2, alpha=0.8)
    for anno, valore, n in zip(ANNI, d["% negativi"], d["articoli"]):
        if not pd.isna(valore):  # simbolo vuoto se l'anno ha meno di 5 articoli
            ax.plot(anno, valore, marker=SIMBOLI_IMPRESE[impresa], color=colore, markersize=5,
                    markerfacecolor=colore if n >= 5 else "white")
    ax.plot([], [], marker=SIMBOLI_IMPRESE[impresa], color=colore, label=impresa)
ax.plot([], [], marker="o", color="#555555", markerfacecolor="white", linestyle="none", label="meno di 5 articoli")
ax.set_xticks(ANNI)
ax.set_xlabel("Anno di pubblicazione")
ax.set_ylim(0, 105)
ax.set_ylabel("% di articoli negativi")
assi_puliti(ax)
ax.legend(frameon=False, ncol=4, fontsize=LEGENDA - 1, loc="upper center", bbox_to_anchor=(0.5, -0.2), handlelength=1.5, columnspacing=1)
salva(fig, "Figura_3_13_copertura_negativa.png")


# Figura 3.14  Articoli negativi, neutri e positivi per anno, tutte le imprese (barre al 100%)
# Dati: C_Misure/Appendice_Figura_3_14_articoli_per_valutazione.xlsx (04_tono.py, righe «Tutte» di 04o)
neg = pd.read_excel(CM / "Appendice_Figura_3_14_articoli_per_valutazione.xlsx", sheet_name="Dati")
CLASSI = {"negativo": ("Negativi", "#D1495B"), "neutro": ("Neutri", "#BDBDBD"), "positivo": ("Positivi", "#1BAF7A")}
fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.2))
base = [0] * len(neg)
for col, (etichetta, colore) in CLASSI.items():
    quota = 100 * neg[col] / neg["articoli"]
    ax.bar(neg["anno"], quota, bottom=base, color=colore, width=0.7, label=etichetta, edgecolor="white", linewidth=0.5)
    for x, b, q in zip(neg["anno"], base, quota):
        if q >= 8:
            ax.text(x, b + q / 2, f"{q:.0f}", ha="center", va="center", fontsize=8.5, color="white" if col != "neutro" else "black")
    base = [b + q for b, q in zip(base, quota)]
for x, n in zip(neg["anno"], neg["articoli"]):
    ax.text(x, 102, f"n = {n}", ha="center", va="bottom", fontsize=8.5)
ax.set_xticks(ANNI)
ax.set_ylim(0, 110)
ax.set_yticks(range(0, 101, 20))
ax.set_ylabel("% degli articoli")
for lato in ["top", "right"]:
    ax.spines[lato].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False, fontsize=LEGENDA)
fig.tight_layout()
salva(fig, "Figura_3_14_articoli_per_valutazione.png")


# Figura 3.14  Matrice di lettura: come report e stampa trattano ogni tema, per impresa, 2017-2025
# Dati: C_Misure/Appendice_Figura_3_14_matrice_di_lettura.xlsx (04_tono.py)
mat = pd.read_excel(CM / "Appendice_Figura_3_14_matrice_di_lettura.xlsx", sheet_name="Dati")
COLORE_LETTURA = {"solo report": "#2A78D6", "solo stampa": "#EB6834", "tono opposto": "#B03A2E",
                  "tono diverso": "#F4A261", "convergenza": "#1BAF7A", "base ridotta": "#D5D8DC", "poco presente": "#F2F3F4"}
SCURI = {"solo report", "solo stampa", "tono opposto", "convergenza"}
fig, ax = plt.subplots(figsize=(LARGHEZZA, 3.0))
for riga, impresa in enumerate(IMPRESE):
    for colonna, tema in enumerate(TEMI):
        lettura = mat[(mat["impresa"] == impresa) & (mat["tema"] == tema)]["lettura"].iloc[0]
        ax.add_patch(plt.Rectangle((colonna + 0.03, riga + 0.05), 0.94, 0.9, color=COLORE_LETTURA[lettura]))
        ax.text(colonna + 0.5, riga + 0.5, lettura.replace(" ", "\n"), ha="center", va="center", fontsize=TESTO - 2,
                color="white" if lettura in SCURI else "black")
ax.set_xlim(0, len(TEMI))
ax.set_ylim(len(IMPRESE), 0)
ax.set_xticks([c + 0.5 for c in range(len(TEMI))], TEMI, fontsize=TESTO - 1)
ax.set_yticks([r + 0.5 for r in range(len(IMPRESE))], IMPRESE, fontsize=TESTO - 2)
ax.tick_params(length=0)
for lato in ax.spines.values():
    lato.set_visible(False)
salva(fig, "Figura_3_14_matrice_di_lettura.png")
