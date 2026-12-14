from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"
output_path = base_dir / "vendas_analisadas.csv"

df = pd.read_csv(csv_path, encoding="utf-8")

print("=== PRIMEIRAS LINHAS ===")
print(df.head())

print("\n=== VALORES AUSENTES ===")
print(df.isna().sum())

df["categoria"] = df["categoria"].fillna("Não informada")
df["valor_total"] = df["quantidade"] * df["preco_unitario"]

print("\n=== INDICADORES ===")
print(f"Registros de venda: {len(df)}")
print(f"Unidades vendidas: {df['quantidade'].sum()}")
print(f"Faturamento: R$ {df['valor_total'].sum():.2f}")

print("\n=== RECEITA POR PRODUTO ===")
print(
    df.groupby("produto")["valor_total"]
    .sum()
    .sort_values(ascending=False)
)

df.to_csv(output_path, index=False, encoding="utf-8-sig")
print(f"\nArquivo exportado: {output_path}")