import pandas as pd

arquivos = [
    "parquet/PARTICIPANTES_2024.parquet",
    "parquet/RESULTADOS_2024.parquet",
]

for arquivo in arquivos:
    df = pd.read_parquet(arquivo)
    print("\n" + "=" * 60)
    print(f"ARQUIVO: {arquivo}")
    print(f"Colunas: {len(df.columns)}  |  Linhas: {len(df):,}")
    print("=" * 60)
    primeiro = df.iloc[0]
    for col in df.columns:
        print(f"{col}: {primeiro[col]}")