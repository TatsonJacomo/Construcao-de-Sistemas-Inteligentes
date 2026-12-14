import pandas as pd

df = pd.read_csv("vendas.csv", encoding="utf-8")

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

df.to_csv("vendas_analisadas.csv", index=False, encoding="utf-8-sig")
print("\nArquivo vendas_analisadas.csv salvo.")