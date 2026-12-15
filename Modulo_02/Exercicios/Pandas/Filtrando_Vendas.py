# Exercício 3 — Filtrando Vendas


# Mostre os registros com valor total superior a R$ 20. Depois, filtre apenas os registros de caneta.

from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"

df = pd.read_csv(csv_path, encoding="utf-8")
df["categoria"] = df["categoria"].fillna("Não informada")
df["valor_total"] = df["quantidade"] * df["preco_unitario"]

vendas_acima_20 = df[df["valor_total"] > 20]
print("Vendas com valor total superior a R$ 20:")
print(vendas_acima_20)

vendas_caneta = df[df["produto"].str.lower() == "caneta"]
print("\nRegistros de caneta:")
print(vendas_caneta)



