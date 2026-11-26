"""Funzioni comuni per l'accuratezza: alfa di Krippendorff ordinale e nominale, lettura dei valori, soglia.
"""
from pathlib import Path

import pandas as pd

CARTELLA = Path(__file__).resolve().parent.parent / "B.2_Valutazioni"
SOGLIA = 0.667  # soglia di accettazione dell'alfa, fissata dall'autrice prima del calcolo


def alfa_ordinale(a, b):
    """Alfa di Krippendorff ordinale per due valutatori, senza valori mancanti.

    Alfa = 1 - disaccordo osservato / disaccordo atteso per caso.
    """
    categorie = sorted(set(a) | set(b))
    # Tabella delle coincidenze: ogni passaggio conta come due coppie, (a, b) e (b, a).
    conta = {(c, d): 0 for c in categorie for d in categorie}
    for x, y in zip(a, b):
        conta[(x, y)] += 1
        conta[(y, x)] += 1
    # Quante volte è stata usata ogni categoria, sommando i due valutatori.
    totali = {c: sum(conta[(c, d)] for d in categorie) for c in categorie}
    n = sum(totali.values())

    def distanza(c, d):
        # Distanza ordinale: conta quanti giudizi stanno tra le due categorie,
        # così 0 contro 1 pesa più di 0,5 contro 1.
        i, j = sorted((categorie.index(c), categorie.index(d)))
        tra = sum(totali[categorie[k]] for k in range(i, j + 1))
        return (tra - (totali[categorie[i]] + totali[categorie[j]]) / 2) ** 2

    osservato = sum(conta[(c, d)] * distanza(c, d) for c in categorie for d in categorie)
    atteso = sum(totali[c] * totali[d] * distanza(c, d) for c in categorie for d in categorie)
    return 1 - (n - 1) * osservato / atteso


def alfa_nominale(a, b):
    """Alfa di Krippendorff nominale per due valutatori (categorie senza ordine, come il pilastro).

    Come l'alfa ordinale, ma ogni disaccordo pesa 1, qualunque siano le due categorie.
    """
    valori = list(a) + list(b)
    n = len(valori)
    totali = {c: valori.count(c) for c in set(valori)}
    disaccordi = 2 * sum(x != y for x, y in zip(a, b))   # coppie (a, b) e (b, a)
    atteso = n * n - sum(t * t for t in totali.values())
    return 1 - (n - 1) * disaccordi / atteso


def numero(testo):
    """Trasforma '0,5 - neutra' (Excel dell'autrice) o 0.5 (file del modello) in un numero."""
    return float(str(testo).split(" ")[0].replace(",", "."))
