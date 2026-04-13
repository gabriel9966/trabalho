"""
Conversor de Microdados ENEM 2024 → Parquet
============================================
Converte os três arquivos principais mantendo estrutura original.

Dependências:
    pip install pandas pyarrow tqdm

Uso:
    Coloque este script na mesma pasta dos arquivos .csv e execute:
    python converter_enem_parquet.py

    Ou defina INPUT_DIR e OUTPUT_DIR para caminhos customizados.
"""

import os
import time
import pandas as pd
from tqdm import tqdm

# ─── CONFIGURAÇÃO ────────────────────────────────────────────────────────────

INPUT_DIR  = "."          # pasta onde estão os .csv  (altere se necessário)
OUTPUT_DIR = "./parquet"  # pasta de destino dos .parquet

ARQUIVOS = [
    "PARTICIPANTES_2024.csv",
    "RESULTADOS_2024.csv",
    "ITENS_PROVA_2024.csv",
]

# Parâmetros de leitura padrão dos microdados ENEM
READ_PARAMS = dict(
    sep      = ";",
    encoding = "latin-1",
    low_memory = False,
)

# Tamanho do chunk em linhas (ajuste conforme RAM disponível)
# 500k linhas ≈ 1–2 GB RAM por chunk dependendo do arquivo
CHUNKSIZE = 500_000

# ─── FUNÇÕES ─────────────────────────────────────────────────────────────────

def converter_arquivo(nome_csv: str, input_dir: str, output_dir: str) -> None:
    caminho_csv     = os.path.join(input_dir, nome_csv)
    nome_parquet    = nome_csv.replace(".csv", ".parquet")
    caminho_parquet = os.path.join(output_dir, nome_parquet)

    if not os.path.exists(caminho_csv):
        print(f"  [AVISO] Arquivo não encontrado: {caminho_csv}")
        return

    tamanho_mb = os.path.getsize(caminho_csv) / (1024 ** 2)
    print(f"\n{'─'*60}")
    print(f"  Arquivo : {nome_csv}  ({tamanho_mb:.1f} MB)")
    print(f"  Destino : {caminho_parquet}")
    print(f"{'─'*60}")

    inicio = time.time()

    # Leitura em chunks para não estourar RAM
    chunks = []
    leitor = pd.read_csv(caminho_csv, chunksize=CHUNKSIZE, **READ_PARAMS)

    # Conta total de linhas para barra de progresso (leitura rápida)
    print("  Contando linhas...")
    with open(caminho_csv, encoding="latin-1") as f:
        total_linhas = sum(1 for _ in f) - 1  # desconta header

    total_chunks = (total_linhas // CHUNKSIZE) + 1
    print(f"  Total de linhas: {total_linhas:,}  |  Chunks: {total_chunks}")

    with tqdm(total=total_chunks, desc="  Lendo", unit="chunk") as barra:
        for chunk in leitor:
            chunks.append(chunk)
            barra.update(1)

    print("  Concatenando chunks...")
    df = pd.concat(chunks, ignore_index=True)

    print(f"  Shape final: {df.shape[0]:,} linhas × {df.shape[1]} colunas")
    print("  Salvando em Parquet...")

    df.to_parquet(
        caminho_parquet,
        engine      = "pyarrow",
        index       = False,
        compression = "snappy",   # boa relação velocidade/tamanho
    )

    duracao = time.time() - inicio
    tam_parquet = os.path.getsize(caminho_parquet) / (1024 ** 2)
    reducao     = (1 - tam_parquet / tamanho_mb) * 100

    print(f"  ✓ Concluído em {duracao:.1f}s")
    print(f"  Tamanho: {tamanho_mb:.1f} MB → {tam_parquet:.1f} MB  ({reducao:.0f}% menor)")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("\n" + "═"*60)
    print("  CONVERSOR MICRODADOS ENEM 2024 → PARQUET")
    print("═"*60)
    print(f"  Input : {os.path.abspath(INPUT_DIR)}")
    print(f"  Output: {os.path.abspath(OUTPUT_DIR)}")

    inicio_total = time.time()

    for arquivo in ARQUIVOS:
        converter_arquivo(arquivo, INPUT_DIR, OUTPUT_DIR)

    duracao_total = time.time() - inicio_total
    print(f"\n{'═'*60}")
    print(f"  Todos os arquivos convertidos em {duracao_total:.1f}s")
    print("═"*60 + "\n")


if __name__ == "__main__":
    main()