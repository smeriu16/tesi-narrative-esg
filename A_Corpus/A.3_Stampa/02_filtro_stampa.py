"""Seleziona gli articoli pertinenti tra quelli scaricati (01a_STAMPA): toglie i doppioni, tiene solo gli
articoli che nominano un'impresa negli anni in cui ne era proprietaria e in cui un termine del dizionario
ESG compare vicino al nome dell'impresa.
"""
import sys
sys.path.insert(0, ".")

import json
import re
from pathlib import Path

stampa = Path("01a_STAMPA")


def senza_tag(testo):
    """Toglie i marcatori HTML, come <p> o <strong>."""
    return re.sub(r"<[^>]+>", "", testo or "").strip()


def leggi_guardian():
    visti = {}
    for file in sorted((stampa / "guardian").glob("guardian_*.jsonl")):
        for riga in file.open(encoding="utf-8"):
            r = json.loads(riga)
            campi = r.get("fields", {})
            articolo = {
                "fonte": "Guardian",
                "id": r["id"],
                "data": r["webPublicationDate"][:10],
                "titolo": campi.get("headline", r.get("webTitle", "")),
                "sommario": senza_tag(campi.get("trailText")),
                "testo": campi.get("bodyText", ""),
                "tipo": r.get("type", ""),
                "organizzazioni": "",
            }
            # setdefault tiene solo la prima copia di ogni articolo
            visti.setdefault(articolo["id"], articolo)
    return list(visti.values())


def leggi_nyt():
    visti = {}
    for file in sorted((stampa / "nyt").glob("nyt_*.jsonl")):
        for riga in file.open(encoding="utf-8"):
            d = json.loads(riga)

            # Il NYT indica le organizzazioni citate tra le parole chiave
            organizzazioni = []
            for parola in d.get("keywords") or []:
                if (parola.get("name") or "").lower() in ("organizations", "organization"):
                    organizzazioni.append(parola.get("value") or "")

            articolo = {
                "fonte": "NYT",
                "id": d.get("_id") or d.get("uri"),
                "data": (d.get("pub_date") or "")[:10],
                "titolo": (d.get("headline") or {}).get("main") or "",
                "sommario": d.get("abstract") or d.get("snippet") or "",
                "testo": "",
                "tipo": d.get("type_of_material") or "",
                "organizzazioni": " | ".join(organizzazioni),
            }
            visti.setdefault(articolo["id"], articolo)
    return list(visti.values())


guardian = leggi_guardian()
nyt = leggi_nyt()

print(len(guardian), "articoli Guardian")
print(len(nyt), "articoli NYT")

# Titoli di recensioni, guide e programmi
TITOLI_ESCLUSI = re.compile(
    r"\b(review|reviews|recap|ranked)\b|\bTV tonight\b|\bwhat to watch\b|\bwhat['’]?s on\b|"
    r"\bbest (TV|shows?|films?|movies?|series|documentar\w+)\b|\bto (stream|watch)\b|\bthis weekend\b|"
    r"\bstreaming\b.*\b(guide|list|picks)\b|\bThe Guide\b|\bon TV this week\b|\bpick of the week\b|"
    r"\b(Sunday|Saturday|Friday|Monday|Tuesday|Wednesday|Thursday)['’]?s best\b|\bcrossword\b|\bquiz\b",
    re.I,
)

# Tipi di contenuto da togliere
TIPI_ESCLUSI = {
    "liveblog", "Review", "Schedule", "Obituary (Obit)", "briefing", "Video",
    "Slideshow", "Correction", "Quote", "List", "Live Blog Post", "Newsletter",
    "Interactive Feature",
}


def va_escluso(articolo):
    """Vero se l'articolo è una recensione, una guida o un altro tipo da togliere."""
    if articolo["tipo"] in TIPI_ESCLUSI:
        return True
    if TITOLI_ESCLUSI.search(articolo["titolo"]):
        return True
    return False


rimasti = []
for articolo in guardian + nyt:
    if not va_escluso(articolo):
        rimasti.append(articolo)

print(len([a for a in rimasti if a["fonte"] == "Guardian"]), "Guardian rimasti")
print(len([a for a in rimasti if a["fonte"] == "NYT"]), "NYT rimasti")

import lessico

selezione = []

for articolo in rimasti:
    data = articolo["data"]

    # Quali imprese sono nominate, e dove
    in_titolo = lessico.menzioni(articolo["titolo"] + " " + articolo["sommario"], data)
    nel_testo = lessico.menzioni(articolo["testo"], data)
    tra_organizzazioni = lessico.menzioni(articolo["organizzazioni"], data)
    imprese = sorted(set(in_titolo) | set(nel_testo) | set(tra_organizzazioni))

    for impresa in imprese:
        if articolo["fonte"] == "NYT":
            protagonista = impresa in in_titolo or impresa in tra_organizzazioni
            brani = [(articolo["titolo"] + " " + articolo["sommario"]).strip()]
        else:
            protagonista = impresa in in_titolo or nel_testo.get(impresa, 0) >= 3
            brani = []
            if impresa in in_titolo:
                brani.append(articolo["titolo"] + ". " + articolo["sommario"])
            # Le frasi vicine al nome dell'impresa
            brani = brani + lessico.finestre(articolo["testo"], data, impresa, 1)

        # C'è almeno un termine ESG in uno dei brani?
        ha_esg = False
        for brano in brani:
            if lessico.termini_esg(brano):
                ha_esg = True

        if protagonista and ha_esg:
            selezione.append({
                "fonte": articolo["fonte"],
                "id": articolo["id"],
                "impresa": impresa,
                "data": data,
                "titolo": articolo["titolo"],
                "brani": brani,
            })

print(len(selezione), "coppie articolo-impresa")
print(len({(s["fonte"], s["id"]) for s in selezione}), "articoli unici")

with Path("02a_selezione.jsonl").open("w", encoding="utf-8") as file:
    for voce in selezione:
        file.write(json.dumps(voce, ensure_ascii=False) + "\n")