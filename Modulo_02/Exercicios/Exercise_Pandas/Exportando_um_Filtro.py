# Exercício 6 — Exportando um Filtro


# Salve as vendas com valor total superior a R$ 20 em vendas_acima_20.csv, sem exportar o índice.

from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"

df = pd.read_csv(csv_path, encoding="utf-8")
df["categoria"] = df["categoria"].fillna("Não informada")
df["valor_total"] = df["quantidade"] * df["preco_unitario"]

vendas_acima_20 = df[df["valor_total"] > 20]
output_path = base_dir / "vendas_acima_20.csv"
vendas_acima_20.to_csv(output_path, index=False, encoding="utf-8-sig")

print(f"Arquivo exportado: {output_path}")
print(f"Quantidade de vendas: {len(vendas_acima_20)}")

