"""Estrae i dizionari ambientale, sociale e governance (Appendici A.2–A.4) da Davidescu et al. (2026).

Legge il testo del PDF già estratto (riferimenti\\davidescu-2026-greenwashing-cee\\*.txt), toglie
intestazioni e piè di pagina della rivista, ricompone le parole spezzate a fine riga e scrive un
termine per riga in paper_E.txt, paper_S.txt, paper_G.txt. Controlla che siano 122 per dizionario,
come dichiara il paper. Va lanciato una volta sola: i tre file sono il dato, e si versionano.

Uso:  python -I estrai_paper.py
"""
import csv
import pathlib
import re

QUI = pathlib.Path(__file__).resolve().parent
TESTO = QUI / "00b_davidescu_2026_testo.txt"
SEZIONI = {"E": "Appendix A.2.", "S": "Appendix A.3.", "G": "Appendix A.4."}
# Prefissi che restano con il trattino quando la parola va a capo («Anti-\ndiscrimination»);
# gli altri trattini a fine riga sono sillabazione («Envi-\nronmental»).
PREFISSI = ("Anti", "Non", "Low", "Waste", "Work", "Eco", "Well")


def blocco(righe, inizio, fine):
    i = next(n for n, r in enumerate(righe) if r.startswith(inizio))
    j = next(n for n, r in enumerate(righe) if n > i and r.startswith(fine))
    tenute = [r for r in righe[i + 1:j]
              if not (r.startswith("https://doi.org") or r.startswith("=== PAGINA") or r.startswith("Sustainability 2026")
                      or re.fullmatch(r"\d+ of \d+", r.strip()))]
    testo = ""
    for r in tenute:
        r = re.sub(r"\s+", " ", r).strip()
        if not r:
            continue
        if testo.endswith("-"):
            ultima = re.search(r"([A-Za-z]+)-$", testo).group(1)
            testo = testo if ultima in PREFISSI else testo[:-1]
            testo += r
        else:
            testo += (" " if testo else "") + r
    return testo.rstrip(".")


def termini(testo):
    # Le voci tra virgolette contengono virgole: si proteggono prima di dividere.
    protette = re.findall(r"“([^”]+)”", testo)
    for n, p in enumerate(protette):
        testo = testo.replace(f"“{p}”", f"@@{n}@@")
    voci = [v.strip() for v in testo.split(",") if v.strip()]
    return [re.sub(r"@@(\d+)@@", lambda m: protette[int(m.group(1))], v) for v in voci]


def main():
    righe = TESTO.read_text(encoding="utf-8").splitlines()
    fini = {"E": "Appendix A.3.", "S": "Appendix A.4.", "G": "References"}
    tutti = []
    for pilastro, inizio in SEZIONI.items():
        voci = termini(blocco(righe, inizio, fini[pilastro]))
        tutti += [(pilastro, v) for v in voci]
        print(f"{pilastro}: {len(voci)} termini" + ("" if len(voci) == 122 else "  <-- il paper ne dichiara 122"))
    with open(QUI / "01a_termini_davidescu.csv", "w", newline="", encoding="utf-8") as file:
        scrittore = csv.writer(file)
        scrittore.writerow(["pilastro", "termine"])
        scrittore.writerows(tutti)
    print(len(tutti), "termini in 01a_termini_davidescu.csv")


if __name__ == "__main__":
    main()
