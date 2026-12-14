# Exercício 4 — Quantidade por Produto


# Calcule o total de unidades por produto e ordene do maior para o menor. Qual produto lidera?

from pathlib import Path

import pandas as pd


base_dir = Path(__file__).resolve().parent
csv_path = base_dir / "vendas.csv"

df = pd.read_csv(csv_path, encoding="utf-8")

quantidade_por_produto = (
    df.groupby("produto", as_index=False)["quantidade"]
    .sum()
    .sort_values("quantidade", ascending=False)
)

print("Quantidade total por produto:")
print(quantidade_por_produto)

if not quantidade_por_produto.empty:
    produto_lider = quantidade_por_produto.iloc[0]
    print(
        "\nProduto líder:",
        produto_lider["produto"],
        "com",
        produto_lider["quantidade"],
        "unidades",
    )