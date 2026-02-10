import pandas as pd

# Carregar CSV
df = pd.read_csv("data/sinan_acidente_trabalho_mg_2025.csv", low_memory=False)
total = len(df)

# Remover linhas sem CNAE
df = df[df["CNAE"].notna() & (df["CNAE"].astype(str).str.strip() != "")]
filtrado = len(df)

print(f"Total original: {total:,}")
print(f"Com CNAE: {filtrado:,}")
print(f"Removidos: {total - filtrado:,}")

# Salvar
df.to_csv("data/sinan_acidente_trabalho_mg_2025_filtrado.csv", index=False, encoding="utf-8-sig")
print("Salvo em: data/sinan_acidente_trabalho_mg_2025_filtrado.csv")
