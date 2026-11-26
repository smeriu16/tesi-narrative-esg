"""Figura: matrice di confusione della valutazione del tono (autrice contro modello), report e stampa.

Dati da 01c_matrice_confusione.csv (01_accordo.py).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ETICHETTE = ["0\nin torto", "0,5\nneutra", "1\nvirtuosa"]
import pandas as pd

# I numeri si leggono dalla tabella scritta da 01_accordo.py
mc = pd.read_csv("01c_matrice_confusione.csv")
VALORI = [0.0, 0.5, 1.0]
DATI = {}
for parte in ["Report", "Stampa"]:
    t = mc[mc["parte"] == parte].pivot(index="lucia", columns="claude", values="n").reindex(index=VALORI, columns=VALORI)
    DATI[f"{parte} ({int(t.values.sum())} passaggi)"] = t.to_numpy()

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "Times", "DejaVu Serif"]
fig, assi = plt.subplots(1, 2, figsize=(9, 4.2))
for ax, (titolo, m) in zip(assi, DATI.items()):
    quote = m / m.sum()
    ax.imshow(quote, cmap="Blues", vmin=0, vmax=0.8)
    for i in range(3):
        for j in range(3):
            colore = "white" if quote[i, j] > 0.45 else "black"
            ax.text(j, i, m[i, j], ha="center", va="center", fontsize=13, color=colore)
    ax.set_xticks(range(3), ETICHETTE)
    ax.set_yticks(range(3), ETICHETTE)
    ax.set_xlabel("Valutazione del modello")
    ax.set_ylabel("Valutazione dell'autrice")
    ax.set_title(titolo, fontsize=12)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, 3, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 3, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="both", length=0)
fig.tight_layout()
fig.savefig("02a_figura_3_4_matrice_confusione.png", dpi=200)
