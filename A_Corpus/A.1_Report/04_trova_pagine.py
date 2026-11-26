"""Elenca, con il servizio CDX di Internet Archive, le pagine del report Comcast conservate in archivio
e salva l'elenco (indirizzo e data) in un file CSV, da cui le pagine vengono poi scaricate.
"""
import requests
import csv

# Servizio di Web Archive che elenca le pagine salvate
indirizzo = "https://web.archive.org/cdx/search/cdx"

# Cosa mi serve
domanda = {
    "url": "corporate.comcast.com/values/report/2019*",
    "output": "json",
    "fl": "original,timestamp",
    "collapse": "urlkey",
    "filter": ["statuscode:200", "mimetype:text/html"],
}

intestazione = {"User-Agent": "Mozilla/5.0"} #il mio programma risulta come un browser

risposta = requests.get(indirizzo, params=domanda, headers=intestazione, timeout=120) #invia la domanda e aspetta massimo 120 secondi

print(risposta.status_code) #mi stampa lo stato del codice della risposta, ovvero se tutto va bene mi dà 200

righe = risposta.json() #mi ridà la risposta in dati strutturati
print(len(righe) - 1) #mi dà tutte le righe tranne l'intestazione

# Teniamo le pagine, saltando gli indirizzi con il punto di domanda
pagine = []

for riga in righe[1:]:
    url = riga[0]
    data = riga[1]
    if "?" not in url:
        pagine.append([url, data])

print(len(pagine))
print(pagine[0])

# Salviamo l'elenco in una tabella
with open("04b_pagine_2018.csv", "w", newline="", encoding="utf-8") as file:
    scrittore = csv.writer(file)
    scrittore.writerow(["url", "data"])
    scrittore.writerows(pagine)

print("Elenco salvato")