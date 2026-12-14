# Utilize o CSV fornecido.
# Preencha a categoria ausente e crie valor_total antes dos exercícios que precisam dessas informações.

from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"
df = pd.read_csv(csv_path, encoding="utf-8")

df["categoria"] = df["categoria"].fillna("Não informada")
df["valor_total"] = df["quantidade"] * df["preco_unitario"]

# Exercício 1 — Explorando a Tabela

# Mostre as três primeiras linhas, a quantidade de registros e os nomes das colunas.
print("Três primeiras linhas:")
print(df.head(3))

print("\nQuantidade de registros:", len(df))
print("Nomes das colunas:", list(df.columns))

# Quantos produtos diferentes existem?
print("Produtos diferentes:", df["produto"].nunique())


