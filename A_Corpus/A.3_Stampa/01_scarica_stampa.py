"""Scarica gli articoli di The Guardian e The New York Times sulle cinque imprese, 2017–2025.

Gli articoli restano in dati\\stampa\\, su questa macchina: non si versionano e non si passano ad
altri (termini d'uso di Guardian e NYT; si procede con l'art. 70-ter, via libera della relatrice).

NYT, Archive API: una chiamata per mese (108 in tutto), 12 secondi tra una e l'altra. Si tengono
solo gli articoli che nominano un'impresa (titolo, sommario, primo paragrafo, parole chiave); il
totale del mese va in nyt\\totali.csv come denominatore.

Guardian, Content API: per impresa e anno, una chiamata che conta gli articoli che nominano
l'impresa (denominatore), poi le pagine degli articoli che la nominano insieme ad almeno una
parola ESG, con il testo integrale. Limite della chiave gratuita: 500 chiamate al giorno.

Lo script riprende da dove si è fermato: ogni mese o pagina scaricata viene segnata in
stato.json, e un 429 (quota del giorno esaurita) lo ferma senza perdere niente.

Uso:  python -I scarica_stampa.py nyt
      python -I scarica_stampa.py guardian
"""
import csv
import http.client
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

QUI = pathlib.Path(__file__).resolve().parent
STAMPA = QUI / "01a_STAMPA"
ANNI = range(2017, 2026)

# Nomi con cui la stampa indica i gruppi e i loro studi. Volutamente larghi: il filtro preciso
# (per esempio AT&T solo negli anni in cui possiede Warner) lo fa 02_filtro_stampa.py.
ALIAS = {
    "Disney": ["Disney", "Pixar", "Lucasfilm", "Marvel Studios", "20th Century Studios", "Searchlight Pictures"],
    "Comcast": ["Comcast", "NBCUniversal", "NBC Universal", "Universal Pictures", "DreamWorks Animation", "Focus Features"],
    "Warner Bros.": ["Warner Bros", "Warner Brothers", "WarnerMedia", "Warner Media", "Time Warner", "HBO"],
    "Paramount": ["Paramount", "Viacom", "ViacomCBS", "Skydance"],
    "Netflix": ["Netflix"],
}
# Parole ESG per il filtro del Guardian: più larghe dei dizionari del paper, che si applicano dopo.
ESG = ["climate", "carbon", "emissions", "sustainability", "sustainable", "environmental", "renewable",
       "net zero", "recycling", "waste", "plastic", "diversity", "inclusion", "representation", "pay gap",
       "equal pay", "harassment", "MeToo", "discrimination", "racism", "union", "unions", "strike",
       "workers", "labour", "labor", "human rights", "supply chain", "governance", "board",
       "executive pay", "shareholders", "lobbying", "bribery", "corruption", "privacy", "ESG",
       "greenwashing", "social responsibility", "philanthropy", "charity", "LGBT", "accessibility"]


def leggi_env():
    env = {}
    p = QUI / ".env"
    if p.exists():
        for riga in p.read_text(encoding="utf-8-sig").splitlines():
            riga = riga.strip()
            if riga and not riga.startswith("#") and "=" in riga:
                k, v = riga.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def get_json(url, params, chiave, tentativi=4):
    """Una chiamata all'API. Errori di rete e 5xx si riprovano; 429 e 4xx passano a chi chiama."""
    q = urllib.parse.urlencode(dict(params, **{"api-key": chiave}))
    req = urllib.request.Request(url + "?" + q, headers={"User-Agent": "tesi-lucia (ricerca universitaria)"})
    for n in range(tentativi):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code < 500 or n == tentativi - 1:
                raise
            motivo = e.code
        except (urllib.error.URLError, http.client.IncompleteRead, ConnectionError, TimeoutError) as e:
            if n == tentativi - 1:
                raise
            motivo = type(e).__name__
        print(f"    {motivo}: riprovo fra {30 * (n + 1)} s", flush=True)
        time.sleep(30 * (n + 1))


def carica_stato(fonte):
    p = STAMPA / fonte / "stato.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def salva_stato(fonte, stato):
    (STAMPA / fonte / "stato.json").write_text(json.dumps(stato, indent=1), encoding="utf-8")


def imprese_citate(testo):
    # Maiuscole rispettate: «Paramount» sì, «of paramount importance» no.
    return [imp for imp, nomi in ALIAS.items() if any(n in testo for n in nomi)]


def nyt(chiave):
    cartella = STAMPA / "nyt"
    cartella.mkdir(parents=True, exist_ok=True)
    stato = carica_stato("nyt")
    totali = cartella / "totali.csv"
    for anno in ANNI:
        for mese in range(1, 13):
            k = f"{anno}-{mese:02d}"
            if k in stato:
                continue
            try:
                dati = get_json(f"https://api.nytimes.com/svc/archive/v1/{anno}/{mese}.json", {}, chiave)
            except urllib.error.HTTPError as e:
                print(f"{k}: errore {e.code}" + (" (quota esaurita: riprova domani)" if e.code == 429 else ""))
                return
            docs = dati["response"]["docs"]
            tenuti = []
            for d in docs:
                campi = " ".join([(d.get("headline") or {}).get("main") or "", d.get("abstract") or "",
                                  d.get("snippet") or "", d.get("lead_paragraph") or "",
                                  " ".join(kw.get("value") or "" for kw in d.get("keywords") or [])])
                citate = imprese_citate(campi)
                if citate:
                    d["_imprese"] = citate
                    tenuti.append(d)
            with (cartella / f"nyt_{k}.jsonl").open("w", encoding="utf-8") as f:
                for d in tenuti:
                    f.write(json.dumps(d, ensure_ascii=False) + "\n")
            nuovo = not totali.exists()
            with totali.open("a", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                if nuovo:
                    w.writerow(["mese", "articoli_totali", "articoli_con_imprese"])
                w.writerow([k, len(docs), len(tenuti)])
            stato[k] = len(tenuti)
            salva_stato("nyt", stato)
            print(f"{k}: {len(docs)} articoli, {len(tenuti)} sulle imprese", flush=True)
            time.sleep(12)


def guardian(chiave):
    cartella = STAMPA / "guardian"
    cartella.mkdir(parents=True, exist_ok=True)
    stato = carica_stato("guardian")
    url = "https://content.guardianapis.com/search"
    filtro_esg = " OR ".join(f'"{p}"' if " " in p else p for p in ESG)
    for impresa, nomi in ALIAS.items():
        filtro_impresa = " OR ".join(f'"{n}"' for n in nomi)
        for anno in ANNI:
            k = f"{impresa}|{anno}"
            s = stato.setdefault(k, {})
            base = {"from-date": f"{anno}-01-01", "to-date": f"{anno}-12-31", "order-by": "oldest"}
            try:
                if "totale" not in s:
                    d = get_json(url, dict(base, q=filtro_impresa, **{"page-size": 1}), chiave)["response"]
                    s["totale"] = d["total"]
                    salva_stato("guardian", stato)
                    time.sleep(1.2)
                pagina = s.get("pagine_fatte", 0) + 1
                while pagina <= s.get("pagine", pagina):
                    d = get_json(url, dict(base, q=f"({filtro_impresa}) AND ({filtro_esg})", page=pagina,
                                           **{"page-size": 200, "show-fields": "headline,trailText,bodyText,byline,wordcount",
                                              "show-tags": "keyword"}), chiave)["response"]
                    with (cartella / f"guardian_{impresa.split()[0].lower()}_{anno}.jsonl").open("a", encoding="utf-8") as f:
                        for r in d["results"]:
                            f.write(json.dumps(r, ensure_ascii=False) + "\n")
                    s.update(pagine=d["pages"], pagine_fatte=pagina, con_esg=d["total"])
                    salva_stato("guardian", stato)
                    print(f"{impresa} {anno}: pagina {pagina}/{d['pages']} ({d['total']} articoli con ESG su {s['totale']})", flush=True)
                    pagina += 1
                    time.sleep(1.2)
            except urllib.error.HTTPError as e:
                print(f"{impresa} {anno}: errore {e.code}" + (" (quota esaurita: riprova domani)" if e.code == 429 else ""))
                return


def main():
    fonte = sys.argv[1] if len(sys.argv) > 1 else ""
    env = leggi_env()
    nome = {"nyt": "NYT_API_KEY", "guardian": "GUARDIAN_API_KEY"}.get(fonte)
    if not nome:
        print(__doc__)
        return
    if not env.get(nome):
        print(f"Manca {nome} in {QUI / '.env'}")
        return
    (nyt if fonte == "nyt" else guardian)(env[nome])


if __name__ == "__main__":
    main()
