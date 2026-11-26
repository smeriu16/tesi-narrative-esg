"""Valutazione di tutti i passaggi ESG con le istruzioni congelate (annotazione/istruzioni_valutazione_v1.md).

La fanno sessioni di Claude (Claude Opus 5.5) in Claude Code, senza API: ognuna riceve un blocco di
passaggi mescolati e le istruzioni, e scrive una riga di risposta per passaggio. Tre comandi:

    uv run python -I valutazione_tutti.py prepara
        Divide in blocchi da valutare i 6.525 passaggi ESG di dati/passaggi/passaggi_03.jsonl, più i
        30 passaggi di controllo senza termini ESG del primo campione: sono tra i 457 della verifica
        dell'autrice, e così tutti i 457 hanno una valutazione v1 con cui confrontarsi. Ordine mescolato
        (seme 2026), codici T0001… che non dicono niente su fonte, dizionari o campione.
        Scrive dati/valutazione_tutti/blocchi/blocco_NN.txt e la chiave dati/valutazione_tutti/chiave.csv.
        Non riscrive niente se la chiave esiste già.

    uv run python -I valutazione_tutti.py messaggio NN
        Stampa il messaggio per la sessione che valuta il blocco NN: annotazione/prompt_valutazione_v1.md
        con percorsi, codici e righe del blocco al posto dei segnaposto.

    uv run python -I valutazione_tutti.py unisci
        Controlla le risposte in dati/valutazione_tutti/risposte/blocco_NN_parteK.txt (tre parti per
        blocco, lette in ordine; ogni codice una volta, valori ammessi) e dice a che punto si è. Quando
        tutti i blocchi sono completi scrive, senza il testo dei passaggi,
        annotazione/valutazioni_tutti_v1.csv (i 6.525 passaggi ESG, quelli delle analisi) e
        annotazione/valutazioni_controllo_v1.csv (i 30 di controllo, che servono solo alla verifica).

I blocchi contengono il testo della stampa, quindi restano in dati/, come gli articoli.
"""
import csv
import datetime
import hashlib
import json
import pathlib
import random
import sys
import textwrap

ANALISI = pathlib.Path(__file__).resolve().parent
DATI = ANALISI.parent / "dati"
PASSAGGI = DATI / "passaggi" / "passaggi_03.jsonl"
CARTELLA = DATI / "valutazione_tutti"
BLOCCHI, RISPOSTE, CHIAVE = CARTELLA / "blocchi", CARTELLA / "risposte", CARTELLA / "chiave.csv"
ANNOTAZIONE = ANALISI
ISTRUZIONI = ANNOTAZIONE / "00a_istruzioni_valutazione_v1.md"
PROMPT = ANNOTAZIONE / "00b_prompt_valutazione_v1.md"
USCITA = ANNOTAZIONE / "01a_valutazioni_tutti_v1.csv"
USCITA_CONTROLLO = ANNOTAZIONE / "01b_valutazioni_controllo_v1.csv"
SEME, N_BLOCCHI, N_PARTI, RIGA_MAX = 2026, 15, 3, 1000
ANNOTATORE = "Claude Opus 5.5 (claude-opus-5-5), in sessione di Claude Code, istruzioni v1"
TEMI, VALUTAZIONI = {"E", "S", "G", "N"}, {"0": 0.0, "0.5": 0.5, "1": 1.0, "-": None}


def prepara():
    if CHIAVE.exists():
        sys.exit(f"{CHIAVE} esiste già: i blocchi non si riscrivono (le risposte vi fanno riferimento).")
    with (ANNOTAZIONE / "00c_passaggi_controllo.csv").open(encoding="utf-8-sig") as f:
        controllo = {r["id_passaggio"] for r in csv.DictReader(f)}
    righe = [json.loads(r) for r in PASSAGGI.open(encoding="utf-8")]
    scelti = sorted((r for r in righe if r["esg"] or r["id"] in controllo), key=lambda r: r["id"])
    assert sum(r["id"] in controllo for r in scelti) == len(controllo) == 30
    random.Random(SEME).shuffle(scelti)
    BLOCCHI.mkdir(parents=True)
    RISPOSTE.mkdir()
    chiave = []
    dimensione = -(-len(scelti) // N_BLOCCHI)
    for b in range(N_BLOCCHI):
        parte = scelti[b * dimensione:(b + 1) * dimensione]
        testo = [f"# Blocco {b + 1:02d} di {N_BLOCCHI}: {len(parte)} passaggi. Istruzioni: {ISTRUZIONI.name}\n"]
        for i, r in enumerate(parte, b * dimensione + 1):
            codice = f"T{i:04d}"
            # A capo ogni 1.000 caratteri al massimo: lo strumento Read di Claude Code può troncare le righe lunghe.
            testo.append(f"=== {codice} | {r['fonte'] if r['tipo'] == 'report' else 'Stampa'} | {r['impresa']} | {r['anno']}\n"
                         + "\n".join(textwrap.wrap(" ".join(r["testo"].split()), RIGA_MAX)) + "\n")
            chiave.append({"codice": codice, "blocco": b + 1, "id_passaggio": r["id"], "esg": bool(r["esg"]),
                           "tipo": r["tipo"], "fonte": r["fonte"], "impresa": r["impresa"], "anno": r["anno"],
                           "triennio": r["triennio"]})
        (BLOCCHI / f"blocco_{b + 1:02d}.txt").write_text("\n".join(testo), encoding="utf-8")
    with CHIAVE.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(chiave[0]))
        w.writeheader()
        w.writerows(chiave)
    print(f"{len(scelti)} passaggi ({len(scelti) - len(controllo)} ESG e {len(controllo)} di controllo) "
          f"in {N_BLOCCHI} blocchi da {dimensione} (l'ultimo meno) in {BLOCCHI}")


def messaggio(nn):
    """Il messaggio per la sessione del blocco nn. Le parti si tagliano tra un passaggio e l'altro: ogni
    parte finisce sulla riga vuota prima dell'intestazione del passaggio con cui comincia la successiva."""
    nn = int(nn)
    with CHIAVE.open(encoding="utf-8") as f:
        codici = [r["codice"] for r in csv.DictReader(f) if int(r["blocco"]) == nn]
    righe = (BLOCCHI / f"blocco_{nn:02d}.txt").read_text(encoding="utf-8").splitlines()
    intestazioni = [i for i, r in enumerate(righe, 1) if r.startswith("=== ")]
    assert [righe[i - 1].split()[1] for i in intestazioni] == codici
    n = len(codici)
    tagli = [round(k * n / N_PARTI) for k in range(N_PARTI + 1)]
    valori = {"ANALISI": ANALISI.as_posix(), "DATI": DATI.as_posix(), "NN": f"{nn:02d}", "N": str(n),
              "PRIMO": codici[0], "ULTIMO": codici[-1]}
    for k in range(N_PARTI):
        da, a = tagli[k], tagli[k + 1]
        valori |= {f"P{k + 1}_DA": codici[da], f"P{k + 1}_A": codici[a - 1],
                   f"R{k + 1}_DA": str(1 if k == 0 else intestazioni[da]),
                   f"R{k + 1}_A": str(len(righe) if a == n else intestazioni[a] - 1)}
    testo = PROMPT.read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()
    for nome, valore in valori.items():
        testo = testo.replace("{" + nome + "}", valore)
    assert "{" not in testo, testo
    sys.stdout.reconfigure(encoding="utf-8")  # su Windows la console non è UTF-8, e con -I PYTHONIOENCODING non vale
    print(testo)


def leggi_risposte(parti, attesi):
    """Le risposte di un blocco, dalle sue parti, controllate. Restituisce (valutazioni per codice, problemi)."""
    valutazioni, problemi = {}, []
    righe = [r for p in parti for r in p.read_text(encoding="utf-8").splitlines()]
    for n, riga in enumerate(righe, 1):
        if not riga.strip():
            continue
        campi = [c.strip() for c in riga.split("|", 4)]
        if len(campi) != 5:
            problemi.append(f"riga {n}: {len(campi)} campi invece di 5")
            continue
        codice, tema, valutazione, dubbio, nota = campi
        if codice not in attesi:
            problemi.append(f"riga {n}: codice {codice} non è di questo blocco")
        elif codice in valutazioni:
            problemi.append(f"riga {n}: {codice} ripetuto")
        elif tema not in TEMI or valutazione not in VALUTAZIONI or dubbio not in ("si", "no"):
            problemi.append(f"riga {n}: valori non ammessi ({tema}|{valutazione}|{dubbio})")
        elif (tema == "N") != (valutazione == "-"):
            problemi.append(f"riga {n}: {codice} ha tema {tema} e valutazione {valutazione}")
        else:
            valutazioni[codice] = {"tema_codice": tema, "valutazione_num": VALUTAZIONI[valutazione],
                                   "dubbio": dubbio == "si", "note": nota}
    mancanti = sorted(attesi - set(valutazioni))
    if mancanti:
        problemi.append(f"{len(mancanti)} codici senza risposta (primo: {mancanti[0]})")
    return valutazioni, problemi


def unisci():
    with CHIAVE.open(encoding="utf-8") as f:
        chiave = list(csv.DictReader(f))
    per_blocco = {}
    for r in chiave:
        per_blocco.setdefault(int(r["blocco"]), set()).add(r["codice"])
    tutte, completi = {}, 0
    for b, attesi in sorted(per_blocco.items()):
        parti = sorted(RISPOSTE.glob(f"blocco_{b:02d}_parte*.txt"))
        if not parti:
            print(f"blocco {b:02d}: da fare")
            continue
        valutazioni, problemi = leggi_risposte(parti, attesi)
        data = datetime.date.fromtimestamp(max(p.stat().st_mtime for p in parti)).isoformat()
        for v in valutazioni.values():
            v["data"] = data
        print(f"blocco {b:02d}: {len(valutazioni)} su {len(attesi)}" + (" — " + "; ".join(problemi[:5]) if problemi else ", completo"))
        if not problemi:
            completi += 1
            tutte.update(valutazioni)
    print(f"Blocchi completi: {completi} su {len(per_blocco)}")
    if completi < len(per_blocco):
        return
    import pandas as pd
    from sklearn.metrics import cohen_kappa_score
    d = pd.DataFrame(chiave).assign(**{k: [tutte[c][k] for c in (r["codice"] for r in chiave)]
                                       for k in ("tema_codice", "valutazione_num", "dubbio", "note", "data")})
    d["annotatore"] = ANNOTATORE
    d = d.sort_values("id_passaggio")
    esg = d["esg"] == "True"
    d[esg].drop(columns=["codice", "esg"]).to_csv(USCITA, index=False, encoding="utf-8")
    d[~esg].drop(columns=["codice", "esg"]).to_csv(USCITA_CONTROLLO, index=False, encoding="utf-8")
    righe = [f"{USCITA.name}: {int(esg.sum())} passaggi ESG. Temi: {d[esg]['tema_codice'].value_counts().to_dict()}, "
             f"dubbi {100 * d[esg]['dubbio'].mean():.0f}%",
             f"{USCITA_CONTROLLO.name}: {int((~esg).sum())} passaggi di controllo. "
             f"Temi: {d[~esg]['tema_codice'].value_counts().to_dict()}"]
    print("\n".join(righe))
    print(f"Scritti {USCITA.name} e {USCITA_CONTROLLO.name}")


if __name__ == "__main__":
    {"prepara": prepara, "messaggio": messaggio, "unisci": unisci}[sys.argv[1]](*sys.argv[2:])
