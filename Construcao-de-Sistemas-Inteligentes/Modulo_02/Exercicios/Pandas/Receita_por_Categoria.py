# Exercício 5 — Receita por Categoria


# Calcule o faturamento de cada categoria, incluindo Não informada.

from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"

df = pd.read_csv(csv_path, encoding="utf-8")

df["categoria"] = df["categoria"].fillna("Não informada")
df["valor_total"] = df["quantidade"] * df["preco_unitario"]

receita_por_categoria = (
    df.groupby("categoria", as_index=False)["valor_total"]
    .sum()
    .sort_values("valor_total", ascending=False)
)

print("Faturamento por categoria:")
print(receita_por_categoria)

