# Exercício 2 — Selecionando Informações


# Exiba somente produto e valor_total.

from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"

df = pd.read_csv(csv_path, encoding="utf-8")
df["valor_total"] = df["quantidade"] * df["preco_unitario"]

informacoes = df[["produto", "valor_total"]]
print(informacoes)

