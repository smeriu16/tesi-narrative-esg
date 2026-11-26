"""Strumenti comuni ai codici di selezione della stampa, divisione in passaggi e misure: chi è nominato in un testo e quali termini ESG contiene.

- IMPRESE e ALIAS: con quali nomi la stampa indica ciascuna impresa, e da quando a quando un nome
  vale (Skydance è di Paramount solo dall'accordo del 2024, 20th Century Fox di Disney solo dopo
  l'acquisizione del 2019). Le maiuscole contano: «Paramount» sì, «of paramount importance» no.
- dizionari(): il dizionario ESG unico, dizionario_esg.csv, scritto da unisci_dizionari.py: i termini
  ESRS per l'audiovisivo (Tabella 2.5) più i termini di Davidescu et al. (2026) presenti nei passaggi,
  con il tema assegnato dall'autrice, tolti quelli in esclusi.csv.
- Ogni termine diventa un'espressione regolare: maiuscole e minuscole indifferenti, tranne per le
  sigle (CSR, WGA, SAG-AFTRA), che restano sensibili; spazio e trattino equivalenti; plurale in -s
  o -es ammesso; apostrofo dritto o curvo.
- frasi(), frasi_di_prosa() e blocchi(): dal testo alle frasi e ai passaggi di tre frasi, l'unità di
  analisi di tutta la ricerca.
"""
import datetime
import functools
import pathlib
import re

import pandas as pd

QUI = pathlib.Path(__file__).resolve().parent
DIZIONARI = QUI / "dizionari"
IMPRESE = ["Disney", "Comcast", "Warner Bros.", "Paramount", "Netflix"]

# (nome, valido dal, valido fino al): None = senza limite.
ALIAS = {
    "Disney": [("Disney", None, None), ("Pixar", None, None), ("Lucasfilm", None, None),
               ("Marvel Studios", None, None), ("20th Century Studios", None, None),
               ("Searchlight Pictures", None, None),
               ("20th Century Fox", "2019-03-20", None), ("Fox Searchlight", "2019-03-20", None)],
    "Comcast": [("Comcast", None, None), ("NBCUniversal", None, None), ("NBC Universal", None, None),
                ("Universal Pictures", None, None), ("DreamWorks Animation", None, None), ("Focus Features", None, None)],
    "Warner Bros.": [("Warner Bros", None, None), ("Warner Brothers", None, None), ("WarnerMedia", None, None),
                     ("Warner Media", None, None), ("Time Warner", None, "2018-06-14"), ("HBO", None, None)],
    "Paramount": [("Paramount", None, None), ("Viacom", None, None), ("ViacomCBS", None, None),
                  ("Skydance", "2024-07-07", None)],
    "Netflix": [("Netflix", None, None)],
}
# Nomi che contengono un alias ma indicano un'altra impresa.
FALSI_ALIAS = [r"Time Warner Cable"]


def _regex_alias(nome):
    return re.compile(r"(?<![\w])" + re.escape(nome).replace(r"\ ", r"\s+") + r"(?![\w])")


_ALIAS_RE = {imp: [(_regex_alias(n), dal, al) for n, dal, al in voci] for imp, voci in ALIAS.items()}
_FALSI_RE = re.compile("|".join(FALSI_ALIAS))


def menzioni(testo, data):
    """Quante volte ogni impresa è nominata nel testo, con i nomi validi alla data (AAAA-MM-GG)."""
    testo = _FALSI_RE.sub(" ", testo or "")
    conta = {}
    for imp, voci in _ALIAS_RE.items():
        n = sum(len(r.findall(testo)) for r, dal, al in voci
                if (dal is None or data >= dal) and (al is None or data <= al))
        if n:
            conta[imp] = n
    return conta


def _e_sigla(token):
    t = re.sub(r"[^A-Za-z]", "", token)
    return len(t) >= 2 and (t.isupper() or any(c.isupper() for c in t[1:]))


def regex_termine(termine):
    pezzi = []
    for token in re.split(r"[\s\-]+", termine.strip()):
        esc = re.escape(token).replace("'", "['’]?")
        pezzi.append(esc if _e_sigla(token) else f"(?i:{esc})")
    corpo = r"[\s\-]+".join(pezzi)
    plurale = "" if _e_sigla(termine.split()[-1]) else "(?i:s|es)?"
    return r"(?<![\w])" + corpo + plurale + r"(?![\w])"


@functools.lru_cache(maxsize=1)
def dizionari():
    """Il dizionario ESG unico (dizionario_esg.csv): fonte, pilastro, tema, termine, e la regex di ogni termine."""
    tab = pd.read_csv(QUI.parent.parent / "A_Corpus" / "A.4_Dizionario_definitivo" / "01a_dizionario_definitivo.csv", keep_default_na=False)
    tab["regex"] = tab["termine"].map(lambda t: re.compile(regex_termine(t)))
    return tab


@functools.lru_cache(maxsize=1)
def _regex_unica():
    return re.compile("|".join(sorted({r.pattern for r in dizionari()["regex"]}, key=len, reverse=True)))


def termini_esg(testo):
    """Elenco dei termini trovati: (pilastro, tema, termine, quante volte)."""
    if not testo or not _regex_unica().search(testo):
        return []
    trovati = []
    for r in dizionari().itertuples():
        n = len(r.regex.findall(testo))
        if n:
            trovati.append((r.pilastro, r.tema, r.termine, n))
    return trovati


_FINE_FRASE = re.compile(r"(?<=[.!?…])[\"”’)]?\s+(?=[\"“‘(]?[A-Z0-9])")
_ABBREVIAZIONE = re.compile(r"(?:^|\s)(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Inc|Co|Corp|Ltd|vs|No|U\.S|U\.K|[A-Z])\.$")


def frasi(testo):
    pezzi = [f.strip() for f in _FINE_FRASE.split(testo or "") if f.strip()]
    uniti = []
    for p in pezzi:
        if uniti and _ABBREVIAZIONE.search(uniti[-1]):
            uniti[-1] += " " + p  # «Mr. Iger», «Walt Disney Co. said», «J. Smith»
        else:
            uniti.append(p)
    return uniti


_CHIUSURA_RIGA = re.compile(r"[.!?…:;,\"”’)]$")
_CHIUSURA_FRASE = re.compile(r"[.!?…][\"”’)]?$")


def _e_titolo(riga):
    """Una riga breve, senza punteggiatura finale e quasi tutta in maiuscolo iniziale: un titolo,
    una voce d'indice o di menu, non un pezzo di frase."""
    parole = riga.split()
    if not parole or len(parole) > 8 or _CHIUSURA_RIGA.search(riga) or riga.endswith(("-", "–", "&")):
        return False
    return sum(p[0].isupper() or not p[0].isalpha() for p in parole) / len(parole) >= 0.6


def frasi_di_prosa(testo, minimo=6, massimo=100, quota_numeri=0.25):
    """Le frasi di un report, ricomposte dalle righe del PDF, senza titoli, tabelle e indici.

    Le righe che sembrano titoli chiudono la frase in corso e si scartano; le altre si uniscono
    (con le parole spezzate dal trattino a fine riga). Poi si tengono solo le frasi che finiscono
    con un punto, hanno da `minimo` a `massimo` parole e non più di `quota_numeri` di token senza
    lettere (le righe delle tabelle)."""
    flusso = []
    for riga in (r.strip() for r in (testo or "").splitlines()):
        if not riga:
            continue
        if _e_titolo(riga):
            flusso.append("\n")
        elif flusso and flusso[-1].endswith("-") and riga[:1].islower():
            flusso[-1] = flusso[-1][:-1] + riga
        else:
            flusso.append(riga)
    tenute = []
    for paragrafo in " ".join(flusso).split("\n"):
        for f in frasi(paragrafo.strip()):
            parole = f.split()
            numeri = sum(1 for p in parole if not re.search(r"[A-Za-z]{2}", p))
            if minimo <= len(parole) <= massimo and numeri / len(parole) <= quota_numeri and _CHIUSURA_FRASE.search(f):
                tenute.append(f)
    return tenute


def blocchi(elenco, n=3):
    """Frasi consecutive raggruppate a `n` a `n`: l'unità di analisi, uguale per report e stampa."""
    return [" ".join(elenco[i:i + n]) for i in range(0, len(elenco), n)]


def finestre(testo, data, impresa, ampiezza=1):
    """I passaggi attorno alle menzioni dell'impresa: la frase che la nomina più `ampiezza` frasi
    prima e dopo. Le finestre che si toccano si uniscono."""
    elenco = frasi(testo)
    centri = [i for i, f in enumerate(elenco) if impresa in menzioni(f, data)]
    blocchi = []
    for c in centri:
        a, b = max(0, c - ampiezza), min(len(elenco), c + ampiezza + 1)
        if blocchi and a <= blocchi[-1][1]:
            blocchi[-1][1] = max(blocchi[-1][1], b)
        else:
            blocchi.append([a, b])
    return [" ".join(elenco[a:b]) for a, b in blocchi]


def oggi():
    return datetime.date.today().isoformat()
