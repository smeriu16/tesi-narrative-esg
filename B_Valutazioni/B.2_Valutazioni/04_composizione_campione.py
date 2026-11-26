"""Composizione del campione della verifica: passaggi per gruppo (ESG o controllo), fonte, impresa e triennio."""
import pandas as pd

c = pd.read_csv("02a_campione_chiave.csv")
t = pd.crosstab([c["gruppo"], c["tipo"], c["impresa"]], c["triennio"], margins=True, margins_name="totale")
t.to_csv("04a_composizione_campione.csv")
print(t)
