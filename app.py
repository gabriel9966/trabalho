"""
=============================================================================
ANÁLISE COMPARATIVA ENEM 2024: PARÁ vs. BRASIL
Aplicação Streamlit — 20 Perguntas de Pesquisa
=============================================================================
Uso: streamlit run app.py
=============================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ENEM 2024 · Pará vs Brasil",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# ESTILOS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    :root {
        --pa-color:  #1A6B3A;
        --br-color:  #1C3A6E;
        --accent:    #F5A623;
        --bg-card:   #F8F9FA;
        --border:    #DEE2E6;
    }
    .hero-header {
        background: linear-gradient(135deg, #1C3A6E 0%, #1A6B3A 100%);
        color: white; padding: 2rem 2.5rem; border-radius: 12px;
        margin-bottom: 1.5rem; box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    .hero-header h1 { font-size: 2rem; margin: 0; font-weight: 700; }
    .hero-header p  { font-size: 1rem; margin: 0.4rem 0 0; opacity: 0.85; }
    .badge-pa { background:#1A6B3A; color:white; border-radius:4px; padding:2px 8px; font-size:0.8rem; }
    .badge-br { background:#1C3A6E; color:white; border-radius:4px; padding:2px 8px; font-size:0.8rem; }
    .interpretacao {
        background: #EFF6FF; border-left: 4px solid #3B82F6; border-radius: 6px;
        padding: 0.9rem 1.2rem; margin-top: 0.75rem; font-size: 0.92rem; color: #1E3A5F;
    }
    .teoria-box {
        background: #FFFBEB; border: 1px solid #FCD34D; border-radius: 8px;
        padding: 1.2rem 1.5rem; margin: 1rem 0; font-size: 0.93rem;
    }
    .alerta-box {
        background: #FFF5F5; border: 1px solid #FCA5A5; border-radius: 8px;
        padding: 0.8rem 1.2rem; margin: 0.5rem 0; font-size: 0.88rem; color: #7F1D1D;
    }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PALETA E TEMA SEABORN
# ─────────────────────────────────────────────────────────────────────────────
COR_PA  = "#1A6B3A"
COR_BR  = "#1C3A6E"
COR_AC  = "#F5A623"
COR_NEG = "#DC2626"
COR_POS = "#16A34A"

sns.set_theme(style="whitegrid", font_scale=1.05)
plt.rcParams.update({
    "font.family":       "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
})

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTES
# ─────────────────────────────────────────────────────────────────────────────
AREAS = {
    "NU_NOTA_CN":      "Ciencias da Natureza",
    "NU_NOTA_CH":      "Ciencias Humanas",
    "NU_NOTA_LC":      "Linguagens e Codigos",
    "NU_NOTA_MT":      "Matematica",
    "NU_NOTA_REDACAO": "Redacao",
}

SM = 1412  # Salário mínimo 2024

MAP_SEXO   = {"M": "Masculino", "F": "Feminino"}
MAP_RACA   = {"0":"Nao decl.","1":"Branca","2":"Preta","3":"Parda","4":"Amarela","5":"Indigena"}
MAP_ESCOLA = {"1":"Nao resp.","2":"Publica","3":"Privada","4":"Exterior"}
MAP_Q001   = {
    "A":"Nunca estudou","B":"Fund. Incomp.","C":"Fund. Comp.",
    "D":"Med. Incomp.","E":"Med. Comp.","F":"Sup. Incomp.",
    "G":"Sup. Comp.","H":"Pos-graduacao",
}

MAP_Q006_LABEL = {
    "A":"Sem renda","B":"< 1 SM","C":"1 SM","D":"1-2 SM","E":"2-3 SM",
    "F":"3-4 SM","G":"4-5 SM","H":"5-6 SM","I":"6-7 SM","J":"7-8 SM",
    "K":"8-9 SM","L":"9-10 SM","M":"10-12 SM","N":"12-15 SM","O":">15 SM","P":"Nao decl.",
}
MAP_Q006_VALOR = {
    "A": 0,       "B": 0.5*SM, "C": 1*SM,   "D": 1.5*SM, "E": 2.5*SM,
    "F": 3.5*SM,  "G": 4.5*SM, "H": 5.5*SM, "I": 6.5*SM, "J": 7.5*SM,
    "K": 8.5*SM,  "L": 9.5*SM, "M": 11*SM,  "N": 13.5*SM,"O": 17*SM,  "P": np.nan,
}

MAP_BEM_BIN = {"A": "Nao tem", "B": "Tem", "C": "Tem", "D": "Tem"}

MAP_ESCOL_ORD = {"A":1,"B":2,"C":3,"D":4,"E":5,"F":6,"G":7,"H":8}
MAP_ESCOL_LABEL = {
    1:"Nunca estudou", 2:"Fund. Incomp.", 3:"Fund. Comp.",
    4:"Med. Incomp.",  5:"Med. Comp.",    6:"Sup. Incomp.",
    7:"Sup. Comp.",    8:"Pos-graduacao",
}

# Colunas de notas a preservar sempre no merge
COLS_NOTAS = [
    "NU_INSCRICAO", "NU_NOTA_CN", "NU_NOTA_CH",
    "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO", "TP_LINGUA",
]


# ─────────────────────────────────────────────────────────────────────────────
# CARGA DE DADOS  — CORRIGIDA: merge por chave + paths dinâmicos
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Cruzando e tratando dados... 🔄")
def carregar_dados(path_part: str, path_res: str) -> pd.DataFrame:
    """
    Estratégia de merge:
      1. Tenta merge por NU_INSCRICAO (ideal).
      2. Se NU_INSCRICAO não existir em RESULTADOS, tenta NU_SEQUENCIAL como chave auxiliar.
      3. Fallback posicional (pd.concat axis=1) com aviso — comportamento original do INEP
         quando os arquivos são exportados na mesma ordem.
    """
    # 1. Leitura
    try:
        df_s = pd.read_parquet(path_part)
    except Exception as e:
        st.error(f"Erro ao ler {path_part}: {e}")
        st.stop()

    try:
        df_n = pd.read_parquet(path_res)
    except Exception as e:
        st.error(f"Erro ao ler {path_res}: {e}")
        st.stop()

    # 2. Normalizar colunas
    df_s.columns = [c.strip().upper() for c in df_s.columns]
    df_n.columns = [c.strip().upper() for c in df_n.columns]

    # 3. Diagnóstico rápido — mostra colunas disponíveis para debug
    cols_res_disp = list(df_n.columns[:20])

    # 4. Determinar estratégia de merge
    chave = None
    if "NU_INSCRICAO" in df_s.columns and "NU_INSCRICAO" in df_n.columns:
        chave = "NU_INSCRICAO"
    elif "NU_SEQUENCIAL" in df_s.columns and "NU_SEQUENCIAL" in df_n.columns:
        chave = "NU_SEQUENCIAL"

    if chave:
        # ── Merge por chave ──────────────────────────────────────────────────
        cols_res_manter = [c for c in df_n.columns if c not in df_s.columns or c == chave]
        for col in COLS_NOTAS:
            if col in df_n.columns and col not in cols_res_manter:
                cols_res_manter.append(col)
        df_n_sel = df_n[list(dict.fromkeys(cols_res_manter))]
        df = df_s.merge(df_n_sel, on=chave, how="left")

        if len(df) == 0:
            st.error(f"DataFrame vazio após merge por {chave}. Verifique os arquivos.")
            st.stop()

        n_sem_nota = df["NU_NOTA_CN"].isna().sum() if "NU_NOTA_CN" in df.columns else 0
        pct        = n_sem_nota / len(df) * 100
        if pct > 50:
            st.warning(
                f"⚠️ {pct:.1f}% dos registros sem nota após merge por `{chave}`. "
                "Verifique se a chave bate entre os arquivos."
            )
        else:
            st.info(f"✅ Merge realizado por `{chave}` — {len(df):,} registros.")

    else:
        # ── Merge posicional — padrão INEP quando arquivos não têm chave comum ──
        if len(df_s) != len(df_n):
            menor = min(len(df_s), len(df_n))
            st.warning(f"Tamanhos diferentes ({len(df_s):,} vs {len(df_n):,}). Truncando para {menor:,}.")
            df_s = df_s.iloc[:menor].reset_index(drop=True)
            df_n = df_n.iloc[:menor].reset_index(drop=True)
        else:
            df_s = df_s.reset_index(drop=True)
            df_n = df_n.reset_index(drop=True)

        cols_dup    = set(df_s.columns) & set(df_n.columns)
        df_n_limpo  = df_n.drop(columns=list(cols_dup), errors="ignore")
        # Reinsere colunas críticas que foram removidas como duplicatas
        for col in COLS_NOTAS:
            if col in df_n.columns and col not in df_n_limpo.columns:
                df_n_limpo[col] = df_n[col].values
        df = pd.concat([df_s, df_n_limpo], axis=1)

    # 7. Engenharia de features
    if "Q006" in df.columns:
        df["RENDA_EST"] = df["Q006"].astype(str).map(MAP_Q006_VALOR)

    # Geladeira — Q011
    if "Q011" in df.columns:
        df["Q011_BIN"] = df["Q011"].astype(str).map(MAP_BEM_BIN)

    # Televisão — Q014 (edições antigas) ou Q019 (edições recentes); usa o que existir
    if "Q019" in df.columns:
        df["TV_BIN"] = df["Q019"].astype(str).map(MAP_BEM_BIN)
    elif "Q014" in df.columns:
        df["TV_BIN"] = df["Q014"].astype(str).map(MAP_BEM_BIN)

    # Veículo — Q022
    if "Q022" in df.columns:
        df["Q022_BIN"] = df["Q022"].astype(str).map(MAP_BEM_BIN)

    # Faixa etária
    if "TP_FAIXA_ETARIA" in df.columns:
        df["FAIXA_ETARIA"] = df["TP_FAIXA_ETARIA"].apply(
            lambda x: ">= 30 anos" if pd.notna(x) and x >= 11 else "< 30 anos"
        )

    # Média geral
    provas   = list(AREAS.keys())
    notas_ok = [p for p in provas if p in df.columns]
    if notas_ok:
        df["NU_NOTA_MEDIA"] = df[notas_ok].mean(axis=1)
    else:
        df["NU_NOTA_MEDIA"] = np.nan

    return df


@st.cache_data(show_spinner=False)
def preparar_subsets(df: pd.DataFrame):
    candidatos_uf = [c for c in df.columns if c in ("SG_UF_PROVA", "SG_UF")]
    if not candidatos_uf:
        st.warning("Coluna de UF não encontrada. Exibindo Brasil sem filtro de Pará.")
        return df.copy(), df.copy()
    coluna_uf = candidatos_uf[0]
    return df[df[coluna_uf] == "PA"].copy(), df.copy()


# ─────────────────────────────────────────────────────────────────────────────
# ESTATÍSTICAS AUXILIARES
# ─────────────────────────────────────────────────────────────────────────────

def mu(s: pd.Series) -> float:
    v = s.dropna()
    return float(v.mean()) if len(v) >= 10 else np.nan


def assimetria_pearson(s: pd.Series) -> float:
    s   = s.dropna()
    std = s.std()
    return 3 * (s.mean() - s.median()) / std if std > 0 else 0.0


def classif_curtose(k: float) -> str:
    if k > 0.5:  return "Leptocurtica"
    if k < -0.5: return "Platicurtica"
    return "Mesocurtica"


def tabela_descritiva(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col, nome in AREAS.items():
        s = df[col].dropna() if col in df.columns else pd.Series(dtype=float)
        if len(s) < 10:
            continue
        moda_v = s.mode()
        iqr    = s.quantile(0.75) - s.quantile(0.25)
        rows.append({
            "Area":       nome,
            "N valido":   f"{len(s):,}",
            "Media":      f"{s.mean():.2f}",
            "Mediana":    f"{s.median():.2f}",
            "Moda":       f"{moda_v.iloc[0]:.1f}" if len(moda_v) else "—",
            "Desv. Pad.": f"{s.std():.2f}",
            "IQR":        f"{iqr:.2f}",
            "Assim. P2":  f"{assimetria_pearson(s):.4f}",
            "Curtose":    f"{s.kurtosis():.4f}",
            "Tipo Curt.": classif_curtose(s.kurtosis()),
        })
    return pd.DataFrame(rows).set_index("Area")


# ─────────────────────────────────────────────────────────────────────────────
# FUNÇÕES DE PLOT
# ─────────────────────────────────────────────────────────────────────────────

def plot_boxplot(df_pa, df_br, col, titulo) -> plt.Figure:
    df_plot = pd.concat([
        pd.DataFrame({"Nota": df_pa[col].dropna(), "Grupo": "Para"}),
        pd.DataFrame({"Nota": df_br[col].dropna(), "Grupo": "Brasil"}),
    ], ignore_index=True)
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.boxplot(data=df_plot, x="Grupo", y="Nota",
                palette={"Para": COR_PA, "Brasil": COR_BR},
                width=0.5, linewidth=1.4, fliersize=3, ax=ax)
    for i, (g, cor) in enumerate([("Para", COR_PA), ("Brasil", COR_BR)]):
        v = df_plot[df_plot["Grupo"] == g]["Nota"].mean()
        ax.text(i, v + 5, f"µ={v:.1f}", ha="center", fontsize=9,
                color=cor, fontweight="bold")
    ax.set_title(titulo, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(""); ax.set_ylabel("Nota")
    fig.tight_layout()
    return fig


def plot_barras_delta(labels, vals_pa, vals_br, titulo, xlabel="Valor") -> plt.Figure:
    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(max(8, len(labels) * 1.4), 5))
    ax.bar(x - w/2, vals_pa, w, label="Para",   color=COR_PA, alpha=0.88)
    ax.bar(x + w/2, vals_br, w, label="Brasil", color=COR_BR, alpha=0.88)
    for i, (vp, vb) in enumerate(zip(vals_pa, vals_br)):
        if np.isnan(vp) or np.isnan(vb):
            continue
        delta = vp - vb
        cor_d = COR_NEG if delta < 0 else COR_POS
        topo  = max(vp, vb)
        ax.annotate(f"D={delta:+.1f}", xy=(i, topo),
                    xytext=(0, 6), textcoords="offset points",
                    ha="center", fontsize=8, color=cor_d, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=25, ha="right", fontsize=9)
    ax.set_ylabel(xlabel)
    ax.set_title(titulo, fontsize=12, fontweight="bold", pad=10)
    ax.legend(frameon=False)
    fig.tight_layout()
    return fig


def plot_bem(df, col_bem_bin, col_nota, titulo):
    if col_bem_bin not in df.columns or col_nota not in df.columns:
        return None
    tmp  = df[[col_bem_bin, col_nota]].dropna()
    if len(tmp) < 10:
        return None
    grp  = tmp.groupby(col_bem_bin)[col_nota].mean()
    cats = ["Nao tem", "Tem"]
    vals = [grp.get(c, np.nan) for c in cats]
    if all(np.isnan(v) for v in vals):
        return None
    delta = (vals[1] - vals[0]) if not any(np.isnan(vals)) else np.nan
    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(cats, vals, color=[COR_NEG, COR_POS], alpha=0.85, width=0.45)
    for bar, v in zip(bars, vals):
        if not np.isnan(v):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 1,
                    f"{v:.1f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
    if not np.isnan(delta):
        ax.set_xlabel(f"D (Tem - Nao tem) = {delta:+.2f}", fontsize=10)
    ax.set_ylabel("Media da Nota")
    ax.set_title(titulo, fontsize=11, fontweight="bold", pad=8)
    fig.tight_layout()
    return fig


def metricas_3col(label_pa, val_pa, label_br, val_br,
                  delta_label="D (PA - BR)", fmt=".2f", maior_e_melhor=True):
    """
    delta_color correto: vermelho quando PA < BR em métricas onde maior = melhor (notas).
    Para renda, usar maior_e_melhor=True também (maior renda = melhor condição).
    """
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Para — {label_pa}",   f"{val_pa:{fmt}}" if not np.isnan(val_pa) else "—")
    c2.metric(f"Brasil — {label_br}", f"{val_br:{fmt}}" if not np.isnan(val_br) else "—")
    if not (np.isnan(val_pa) or np.isnan(val_br)):
        delta = val_pa - val_br
        # delta positivo = PA melhor: verde se maior_e_melhor, vermelho caso contrário
        cor = "normal" if maior_e_melhor else "inverse"
        c3.metric(delta_label, f"{delta:+{fmt}}", delta_color=cor)
    else:
        c3.metric(delta_label, "—")


def areas_medias_df(df_a, df_b) -> tuple:
    areas_ok = [c for c in AREAS if c in df_a.columns and c in df_b.columns]
    labels   = [AREAS[c] for c in areas_ok]
    vals_pa  = [mu(df_a[c]) for c in areas_ok]
    vals_br  = [mu(df_b[c]) for c in areas_ok]
    if "NU_NOTA_MEDIA" in df_a.columns and "NU_NOTA_MEDIA" in df_b.columns:
        labels  += ["Media Geral"]
        vals_pa += [mu(df_a["NU_NOTA_MEDIA"])]
        vals_br += [mu(df_b["NU_NOTA_MEDIA"])]
    return labels, vals_pa, vals_br


def _n_validos(s: pd.Series) -> int:
    return int(s.dropna().count())


# ─────────────────────────────────────────────────────────────────────────────
# 20 PERGUNTAS — DEFINIÇÕES
# ─────────────────────────────────────────────────────────────────────────────
PERGUNTAS = [
    {"id":  1, "titulo": "P01 - Diferenca da escolaridade familiar media entre Brasil e Para",
     "interp": "A escolaridade combinada (pai + mae) em escala ordinal 1-8 representa o capital educacional familiar. Um nivel medio inferior no Para indica menor acumulo de capital cultural intergeracional, preditor comprovado de desempenho academico e de acesso ao ensino superior."},
    {"id":  2, "titulo": "P02 - Diferenca da renda mensal familiar entre Brasil e Para",
     "interp": "A renda familiar (Q006) foi convertida para R$ usando o valor medio de cada faixa (SM = R$ 1.412 em 2024). A diferenca entre PA e BR revela a desigualdade economica regional e seu potencial impacto nos recursos disponiveis para preparacao ao ENEM."},
    {"id":  3, "titulo": "P03 - Diferenca media em Ciencias da Natureza entre Brasil e Para",
     "interp": "CN (Fisica, Quimica, Biologia) exige infraestrutura laboratorial e materiais didaticos que tendem a ser escassos em regioes de menor IDH. Deficits maiores no Para refletem essas lacunas estruturais no ensino de ciencias."},
    {"id":  4, "titulo": "P04 - Diferenca media em Ciencias Humanas entre Brasil e Para",
     "interp": "CH avalia Historia, Geografia, Filosofia e Sociologia. A diferenca regional nessa area indica o alcance do curriculo humanistico nas escolas paraenses em relacao ao padrao nacional."},
    {"id":  5, "titulo": "P05 - Diferenca media em Linguagens e Codigos entre Brasil e Para",
     "interp": "LC engloba Portugues, Literatura e Lingua Estrangeira - base transversal de todas as demais provas. Deficits nessa area impactam o desempenho global e refletem a qualidade do letramento escolar."},
    {"id":  6, "titulo": "P06 - Diferenca media em Matematica entre Brasil e Para",
     "interp": "MT costuma apresentar o maior gap regional. Baixa oferta de professores formados na area, alta taxa de abandono no EM e escassez de material especializado agravam a situacao em estados do Norte."},
    {"id":  7, "titulo": "P07 - Diferenca media na Redacao entre Brasil e Para",
     "interp": "A Redacao e avaliada por competencias textuais e argumentativas. Diferencas expressivas sinalizam desigualdade no letramento escrito, diretamente ligada a qualidade do ensino de Lingua Portuguesa e a exposicao a diferentes generos textuais."},
    {"id":  8, "titulo": "P08 - Diferenca na media geral (todas as areas) entre Brasil e Para",
     "interp": "A media de todas as areas sintetiza o desempenho educacional global. Qualquer diferenca representa a distancia sistemica entre o Para e o padrao nacional - o indicador mais abrangente de equidade regional na educacao basica."},
    {"id":  9, "titulo": "P09 - Diferenca das medias de escolas particulares entre Brasil e Para",
     "interp": "Comparar candidatos de escolas privadas permite isolar o efeito do setor educacional do contexto socioeconomico. Se o gap persiste mesmo no setor privado, fatores regionais afetam ate o ensino pago."},
    {"id": 10, "titulo": "P10 - Diferenca das medias de escolas publicas entre Brasil e Para",
     "interp": "O gap entre escolas publicas do Para e do Brasil e o indicador mais critico para politicas publicas, representando a desigualdade educacional financiada pelo Estado e que afeta a maioria dos candidatos."},
    {"id": 11, "titulo": "P11 - Diferenca media: candidatos que escolheram Ingles - Brasil vs Para",
     "interp": "Candidatos que optam por Ingles tendem a ter maior exposicao cultural e acesso a plataformas digitais. Comparar o desempenho medio desse subgrupo revela se a vantagem linguistica se manifesta diferentemente por estado."},
    {"id": 12, "titulo": "P12 - Diferenca media: candidatos que escolheram Espanhol - Brasil vs Para",
     "interp": "A opcao pelo Espanhol pode estar associada a diferentes perfis socioeconomicos e regionais. Analisar o desempenho medio desse subgrupo no Para vs Brasil permite identificar vieses de selecao de idioma ligados ao contexto regional."},
    {"id": 13, "titulo": "P13 - Desempenho medio de pessoas com >= 30 anos: Brasil vs Para",
     "interp": "Candidatos acima de 30 anos frequentemente buscam certificacao ou reingresso ao ensino superior apos anos fora da escola. A proporcao e o desempenho desse grupo revelam o perfil e o impacto da educacao de adultos em cada contexto."},
    {"id": 14, "titulo": "P14 - Desempenho medio de pessoas com < 30 anos: Brasil vs Para",
     "interp": "Candidatos mais jovens representam o fluxo regular do ensino medio. Comparar o desempenho medio desse grupo entre PA e BR mede diretamente a qualidade do ensino medio convencional em cada regiao."},
    {"id": 15, "titulo": "P15 - Diferenca entre notas de quem tem e nao tem geladeira - Para",
     "interp": "Posse de geladeira e proxy de condicao domestica minima e seguranca alimentar. No Para, a diferenca de nota entre ter e nao ter geladeira mensura o impacto direto da privacao material basica sobre o rendimento educacional."},
    {"id": 16, "titulo": "P16 - Diferenca entre notas de quem tem e nao tem geladeira - Brasil",
     "interp": "No nivel nacional, a diferenca por posse de geladeira tende a ser menor. Comparar o D nacional com o do Para (P15) revela se a privacao material tem impacto amplificado no contexto paraense."},
    {"id": 17, "titulo": "P17 - Diferenca entre notas de quem tem e nao tem televisao - Para",
     "interp": "Embora a TV seja bem comum, em regioes de maior vulnerabilidade sua ausencia pode indicar pobreza extrema. O D de notas no Para por posse de TV mensura essa camada de desigualdade material."},
    {"id": 18, "titulo": "P18 - Diferenca entre notas de quem tem e nao tem televisao - Brasil",
     "interp": "Em nivel nacional, a maioria dos lares tem TV. Uma diferenca significativa sugere que a ausencia de TV esta associada a privacoes mais amplas que afetam o desempenho educacional."},
    {"id": 19, "titulo": "P19 - Diferenca entre notas de quem tem e nao tem veiculo proprio - Para",
     "interp": "Veiculo proprio e proxy de renda media-alta. No Para, onde o transporte publico e precario, mobilidade pode ser fator critico de acesso a escolas de qualidade, tornando o D potencialmente maior do que no contexto nacional."},
    {"id": 20, "titulo": "P20 - Diferenca entre notas de quem tem e nao tem veiculo proprio - Brasil",
     "interp": "No contexto nacional, o veiculo proprio esta associado a classe media. Comparar o D nacional com o do Para (P19) permite identificar se o impacto da renda/mobilidade e mais severo no estado do Para."},
]


# ─────────────────────────────────────────────────────────────────────────────
# RENDERIZADOR DAS 20 PERGUNTAS
# ─────────────────────────────────────────────────────────────────────────────

def render_pergunta(pid: int, df_pa: pd.DataFrame, df_br: pd.DataFrame):
    pq = next(p for p in PERGUNTAS if p["id"] == pid)
    st.markdown(f"### {pq['titulo']}")

    # ── P01 — Escolaridade familiar ──────────────────────────────────────────
    if pid == 1:
        def escol_media(df):
            vals = []
            for q in ["Q001", "Q002"]:
                if q in df.columns:
                    vals.append(df[q].astype(str).map(MAP_ESCOL_ORD))
            return pd.concat(vals).mean() if vals else np.nan

        mu_pa = escol_media(df_pa)
        mu_br = escol_media(df_br)
        metricas_3col("Nivel escolar medio", mu_pa, "Nivel escolar medio", mu_br,
                      fmt=".3f", maior_e_melhor=True)
        st.caption("Escala: 1=Nunca estudou ... 8=Pos-graduacao (media de Q001 + Q002)")

        def dist_escol(df):
            series = []
            for q in ["Q001", "Q002"]:
                if q in df.columns:
                    series.append(df[q].astype(str).map(MAP_ESCOL_ORD))
            if not series:
                return pd.Series(dtype=float)
            ct = pd.concat(series).value_counts(normalize=True).sort_index() * 100
            ct.index = ct.index.map(lambda x: MAP_ESCOL_LABEL.get(int(x), str(x)))
            return ct

        dp    = dist_escol(df_pa)
        db    = dist_escol(df_br)
        ordem = list(MAP_ESCOL_LABEL.values())
        cats  = [l for l in ordem if l in dp.index or l in db.index]
        fig   = plot_barras_delta(cats, [dp.get(c, 0) for c in cats],
                                  [db.get(c, 0) for c in cats],
                                  "Distribuicao de Escolaridade Familiar (%)", "%")
        st.pyplot(fig); plt.close(fig)

    # ── P02 — Renda familiar ─────────────────────────────────────────────────
    elif pid == 2:
        if "RENDA_EST" not in df_br.columns:
            st.warning("Coluna Q006 nao encontrada nos dados.")
            return
        mu_pa_r = mu(df_pa["RENDA_EST"])
        mu_br_r = mu(df_br["RENDA_EST"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Para — Renda media",   f"R$ {mu_pa_r:,.0f}" if not np.isnan(mu_pa_r) else "—")
        c2.metric("Brasil — Renda media", f"R$ {mu_br_r:,.0f}" if not np.isnan(mu_br_r) else "—")
        if not (np.isnan(mu_pa_r) or np.isnan(mu_br_r)):
            delta = mu_pa_r - mu_br_r
            c3.metric("D (PA - BR)", f"R$ {delta:+,.0f}",
                      delta_color="normal")  # positivo = PA tem mais renda = verde
        dp    = df_pa["Q006"].astype(str).map(MAP_Q006_LABEL).value_counts(normalize=True) * 100
        db    = df_br["Q006"].astype(str).map(MAP_Q006_LABEL).value_counts(normalize=True) * 100
        ordem = list(MAP_Q006_LABEL.values())
        cats  = [l for l in ordem if l in dp.index or l in db.index]
        fig   = plot_barras_delta(cats, [dp.get(c, 0) for c in cats],
                                  [db.get(c, 0) for c in cats],
                                  "Distribuicao de Faixas de Renda Familiar (%)", "%")
        st.pyplot(fig); plt.close(fig)

    # ── P03–P07 — Área de conhecimento ──────────────────────────────────────
    elif pid in (3, 4, 5, 6, 7):
        col_map = {3:"NU_NOTA_CN", 4:"NU_NOTA_CH", 5:"NU_NOTA_LC",
                   6:"NU_NOTA_MT", 7:"NU_NOTA_REDACAO"}
        col = col_map[pid]
        if col not in df_br.columns:
            st.warning(f"Coluna {col} nao encontrada no arquivo de resultados.")
            return
        n_pa = _n_validos(df_pa[col])
        n_br = _n_validos(df_br[col])
        st.caption(f"N válidos — Para: {n_pa:,} | Brasil: {n_br:,}")
        metricas_3col("Media", mu(df_pa[col]), "Media", mu(df_br[col]),
                      maior_e_melhor=True)
        fig = plot_boxplot(df_pa, df_br, col, AREAS[col])
        st.pyplot(fig); plt.close(fig)

    # ── P08 — Média geral ────────────────────────────────────────────────────
    elif pid == 8:
        mu_pa_g = mu(df_pa["NU_NOTA_MEDIA"]) if "NU_NOTA_MEDIA" in df_pa.columns else np.nan
        mu_br_g = mu(df_br["NU_NOTA_MEDIA"]) if "NU_NOTA_MEDIA" in df_br.columns else np.nan
        metricas_3col("Media Geral", mu_pa_g, "Media Geral", mu_br_g,
                      maior_e_melhor=True)
        labels, vals_pa, vals_br = areas_medias_df(df_pa, df_br)
        fig = plot_barras_delta(labels, vals_pa, vals_br,
                                "Medias por Area e Geral - PA vs BR", "Nota Media")
        st.pyplot(fig); plt.close(fig)

    # ── P09 / P10 — Tipo de escola ───────────────────────────────────────────
    elif pid in (9, 10):
        if "TP_ESCOLA" not in df_br.columns:
            st.warning("Coluna TP_ESCOLA nao encontrada.")
            return
        cod  = "3" if pid == 9 else "2"
        nome = "Privada" if pid == 9 else "Publica"
        dpa  = df_pa[df_pa["TP_ESCOLA"].astype(str) == cod]
        dbr  = df_br[df_br["TP_ESCOLA"].astype(str) == cod]
        if len(dpa) < 10 or len(dbr) < 10:
            st.warning(f"Poucos registros de escola {nome} para análise confiável.")
            return
        mu_pa_g = mu(dpa["NU_NOTA_MEDIA"])
        mu_br_g = mu(dbr["NU_NOTA_MEDIA"])
        c1, c2, c3 = st.columns(3)
        c1.metric(f"Para — {nome}",   f"N={len(dpa):,}")
        c2.metric(f"Brasil — {nome}", f"N={len(dbr):,}")
        if not (np.isnan(mu_pa_g) or np.isnan(mu_br_g)):
            delta = mu_pa_g - mu_br_g
            c3.metric("D Media Geral (PA-BR)", f"{delta:+.2f}",
                      delta_color="normal")
        labels, vals_pa, vals_br = areas_medias_df(dpa, dbr)
        fig = plot_barras_delta(labels, vals_pa, vals_br,
                                f"Medias por Area - Escola {nome}: PA vs BR", "Nota Media")
        st.pyplot(fig); plt.close(fig)

    # ── P11 / P12 — Idioma ───────────────────────────────────────────────────
    elif pid in (11, 12):
        if "TP_LINGUA" not in df_br.columns:
            st.warning("Coluna TP_LINGUA nao encontrada. Verifique se ela existe em RESULTADOS.parquet.")
            return
        cod  = "0" if pid == 11 else "1"
        nome = "Ingles" if pid == 11 else "Espanhol"
        dpa  = df_pa[df_pa["TP_LINGUA"].astype(str) == cod]
        dbr  = df_br[df_br["TP_LINGUA"].astype(str) == cod]
        if len(dpa) < 10 or len(dbr) < 10:
            st.warning(f"Poucos registros de idioma {nome}.")
            return
        mu_pa_g = mu(dpa["NU_NOTA_MEDIA"])
        mu_br_g = mu(dbr["NU_NOTA_MEDIA"])
        c1, c2, c3 = st.columns(3)
        c1.metric(f"Para — {nome}",   f"N={len(dpa):,}")
        c2.metric(f"Brasil — {nome}", f"N={len(dbr):,}")
        if not (np.isnan(mu_pa_g) or np.isnan(mu_br_g)):
            delta = mu_pa_g - mu_br_g
            c3.metric("D Media Geral (PA-BR)", f"{delta:+.2f}",
                      delta_color="normal")
        labels, vals_pa, vals_br = areas_medias_df(dpa, dbr)
        fig = plot_barras_delta(labels, vals_pa, vals_br,
                                f"Medias por Area - Idioma: {nome} - PA vs BR", "Nota Media")
        st.pyplot(fig); plt.close(fig)

    # ── P13 / P14 — Faixa etária ─────────────────────────────────────────────
    elif pid in (13, 14):
        if "FAIXA_ETARIA" not in df_br.columns:
            st.warning("Coluna TP_FAIXA_ETARIA nao encontrada.")
            return
        faixa = ">= 30 anos" if pid == 13 else "< 30 anos"
        dpa   = df_pa[df_pa["FAIXA_ETARIA"] == faixa]
        dbr   = df_br[df_br["FAIXA_ETARIA"] == faixa]
        mu_pa_g = mu(dpa["NU_NOTA_MEDIA"])
        mu_br_g = mu(dbr["NU_NOTA_MEDIA"])
        c1, c2, c3 = st.columns(3)
        c1.metric(f"Para — {faixa}",   f"N={len(dpa):,}")
        c2.metric(f"Brasil — {faixa}", f"N={len(dbr):,}")
        if not (np.isnan(mu_pa_g) or np.isnan(mu_br_g)):
            delta = mu_pa_g - mu_br_g
            c3.metric("D Media Geral (PA-BR)", f"{delta:+.2f}",
                      delta_color="normal")
        labels, vals_pa, vals_br = areas_medias_df(dpa, dbr)
        fig = plot_barras_delta(labels, vals_pa, vals_br,
                                f"Medias por Area - {faixa}: PA vs BR", "Nota Media")
        st.pyplot(fig); plt.close(fig)
        if "NU_IDADE" in df_br.columns:
            fig2, ax = plt.subplots(figsize=(8, 3.5))
            sns.histplot(df_br["NU_IDADE"].dropna(), bins=40, color=COR_BR,
                         alpha=0.45, label="Brasil", kde=True, ax=ax)
            sns.histplot(df_pa["NU_IDADE"].dropna(), bins=40, color=COR_PA,
                         alpha=0.60, label="Para",   kde=True, ax=ax)
            ax.axvline(30, color=COR_AC, ls="--", lw=1.8, label="Corte: 30 anos")
            ax.set_xlabel("Idade (anos)"); ax.set_ylabel("Frequencia")
            ax.set_title("Distribuicao de Idades - PA vs BR", fontsize=11, fontweight="bold")
            ax.legend(frameon=False); fig2.tight_layout()
            st.pyplot(fig2); plt.close(fig2)

    # ── P15 / P16 — Geladeira ────────────────────────────────────────────────
    elif pid in (15, 16):
        df_alvo  = df_pa if pid == 15 else df_br
        label_uf = "Para" if pid == 15 else "Brasil"
        col_bin  = "Q011_BIN"
        if col_bin not in df_alvo.columns:
            st.warning("Coluna Q011 (geladeira) nao encontrada.")
            return
        areas_ok = [c for c in ["NU_NOTA_MEDIA"] + list(AREAS.keys()) if c in df_alvo.columns]
        nomes    = {"NU_NOTA_MEDIA": "Media Geral", **AREAS}
        colunas  = st.columns(min(3, len(areas_ok)))
        for i, col in enumerate(areas_ok[:6]):
            with colunas[i % 3]:
                fig = plot_bem(df_alvo, col_bin, col,
                               f"{nomes.get(col, col)}\n({label_uf} - Geladeira)")
                if fig:
                    st.pyplot(fig); plt.close(fig)

    # ── P17 / P18 — Televisão ────────────────────────────────────────────────
    elif pid in (17, 18):
        df_alvo  = df_pa if pid == 17 else df_br
        label_uf = "Para" if pid == 17 else "Brasil"
        col_bin  = "TV_BIN"  # corrigido: nome unificado independente de Q014/Q019
        if col_bin not in df_alvo.columns:
            st.warning("Coluna de televisao (Q014 ou Q019) nao encontrada.")
            return
        areas_ok = [c for c in ["NU_NOTA_MEDIA"] + list(AREAS.keys()) if c in df_alvo.columns]
        nomes    = {"NU_NOTA_MEDIA": "Media Geral", **AREAS}
        colunas  = st.columns(min(3, len(areas_ok)))
        for i, col in enumerate(areas_ok[:6]):
            with colunas[i % 3]:
                fig = plot_bem(df_alvo, col_bin, col,
                               f"{nomes.get(col, col)}\n({label_uf} - TV)")
                if fig:
                    st.pyplot(fig); plt.close(fig)

    # ── P19 / P20 — Veículo próprio ──────────────────────────────────────────
    elif pid in (19, 20):
        df_alvo  = df_pa if pid == 19 else df_br
        label_uf = "Para" if pid == 19 else "Brasil"
        col_bin  = "Q022_BIN"
        if col_bin not in df_alvo.columns:
            st.warning("Coluna Q022 (veiculo proprio) nao encontrada.")
            return
        areas_ok = [c for c in ["NU_NOTA_MEDIA"] + list(AREAS.keys()) if c in df_alvo.columns]
        nomes    = {"NU_NOTA_MEDIA": "Media Geral", **AREAS}
        colunas  = st.columns(min(3, len(areas_ok)))
        for i, col in enumerate(areas_ok[:6]):
            with colunas[i % 3]:
                fig = plot_bem(df_alvo, col_bin, col,
                               f"{nomes.get(col, col)}\n({label_uf} - Veiculo)")
                if fig:
                    st.pyplot(fig); plt.close(fig)

    # ── Interpretação ────────────────────────────────────────────────────────
    st.markdown(
        f'<div class="interpretacao">💡 <strong>Interpretacao:</strong> {pq["interp"]}</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# ABA 1 — DIAGNÓSTICO
# ─────────────────────────────────────────────────────────────────────────────

def render_diagnostico(df_pa: pd.DataFrame, df_br: pd.DataFrame):
    st.markdown("### Visao Geral do Dataset")

    n_br = len(df_br)
    n_pa = len(df_pa)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Candidatos — Brasil", f"{n_br:,}")
    c2.metric("Candidatos — Para",   f"{n_pa:,}")
    c3.metric("% Para / Brasil",     f"{(n_pa / n_br) * 100:.2f}%" if n_br > 0 else "—")
    c4.metric("Variaveis carregadas", str(len(df_br.columns)) if n_br > 0 else "—")

    st.divider()
    st.markdown("### Medias Gerais por Area")
    if n_br > 0 and n_pa > 0:
        labels, vals_pa, vals_br = areas_medias_df(df_pa, df_br)
        if labels:
            fig = plot_barras_delta(labels, vals_pa, vals_br,
                                    "Medias por Area - Para vs Brasil", "Nota Media")
            st.pyplot(fig); plt.close(fig)
        else:
            st.info("Nenhuma coluna de nota encontrada para exibir o grafico.")
    else:
        st.warning("DataFrames vazios — verifique os arquivos carregados.")

    st.divider()
    st.markdown("### Dados Ausentes por Area de Conhecimento")

    def tab_miss(df):
        rows, tot = [], len(df)
        for col, nome in AREAS.items():
            if col not in df.columns:
                continue
            aus = df[col].isna().sum()
            rows.append({
                "Area": nome, "N Total": tot, "N Ausentes": aus,
                "% Ausentes": f"{aus/tot*100:.2f}%" if tot > 0 else "—",
            })
        return pd.DataFrame(rows).set_index("Area")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### <span class='badge-pa'>PA</span> Para", unsafe_allow_html=True)
        st.dataframe(tab_miss(df_pa), use_container_width=True)
    with col2:
        st.markdown("#### <span class='badge-br'>BR</span> Brasil", unsafe_allow_html=True)
        st.dataframe(tab_miss(df_br), use_container_width=True)

    st.divider()
    st.markdown("### Diagnostico MAR — Teoria de Donald Rubin (1976)")
    st.markdown("""
    <div class="teoria-box">
    <h4>Os tres mecanismos de dados ausentes</h4>
    <ul>
        <li><strong>MCAR</strong> (Missing Completely At Random) — ausencia totalmente aleatoria,
        nao relacionada a nenhuma variavel. Ex.: falha de digitalizacao. Exclusao listwise e valida.</li>
        <li><strong>MAR</strong> (Missing At Random) — ausencia condicionada a variaveis observadas,
        nao ao valor ausente em si. Ex.: candidato faltou a prova, nota ausente registrada em
        <code>TP_PRESENCA</code>. Imputacao multipla ou analise apenas dos presentes sao aceitaveis.</li>
        <li><strong>MNAR</strong> (Missing Not At Random) — ausencia relacionada ao proprio
        valor nao observado. Requer modelos de selecao ou analise de sensibilidade.</li>
    </ul>
    <hr style="border:none;border-top:1px solid #FCD34D;margin:0.8rem 0">
    <h4>Classificacao ENEM 2024: <strong>MAR</strong></h4>
    <p>As notas ausentes estao condicionadas a variavel <code>TP_PRESENCA</code>
    — uma variavel <strong>observada</strong>. Fatores socioeconomicos (renda, escola, UF)
    correlacionam-se com a probabilidade de ausencia, reforcando o diagnostico MAR.</p>
    <p><strong>Implicacao pratica:</strong> As medias desta analise foram calculadas apenas
    sobre candidatos presentes com nota valida (N &ge; 10 por grupo). Os resultados podem
    subestimar o real desempenho medio da coorte completa de inscritos.</p>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# ABA 2 — 20 PERGUNTAS
# ─────────────────────────────────────────────────────────────────────────────

def render_perguntas(df_pa: pd.DataFrame, df_br: pd.DataFrame):
    st.markdown("### Explorador — 20 Perguntas de Pesquisa")
    opcoes = {p["titulo"]: p["id"] for p in PERGUNTAS}
    sel    = st.selectbox("Selecione a pergunta:", list(opcoes.keys()),
                          key="selectbox_20perguntas")
    st.divider()
    render_pergunta(opcoes[sel], df_pa, df_br)


# ─────────────────────────────────────────────────────────────────────────────
# ABA 3 — TABELA DESCRITIVA
# ─────────────────────────────────────────────────────────────────────────────

def render_tabela_descritiva(df_pa: pd.DataFrame, df_br: pd.DataFrame):
    st.markdown("### Estatisticas Descritivas Completas")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### <span class='badge-pa'>PA</span> Para", unsafe_allow_html=True)
        st.dataframe(tabela_descritiva(df_pa), use_container_width=True)
    with col2:
        st.markdown("#### <span class='badge-br'>BR</span> Brasil", unsafe_allow_html=True)
        st.dataframe(tabela_descritiva(df_br), use_container_width=True)

    st.markdown("""<div class="interpretacao">
    <strong>Legenda:</strong> <strong>Assim. P2</strong> = 3*(media-mediana)/dp:
    positivo = cauda direita, negativo = cauda esquerda.
    <strong>Tipo Curt.:</strong> Leptocurtica (&gt;0.5) | Mesocurtica | Platicurtica (&lt;-0.5).
    Medias omitidas quando N valido &lt; 10.
    </div>""", unsafe_allow_html=True)

    st.divider()
    st.markdown("### Boxplots — Matematica, Redacao e CN (PA x BR)")
    trio    = [("NU_NOTA_MT","Matematica"),("NU_NOTA_REDACAO","Redacao"),
               ("NU_NOTA_CN","Ciencias da Natureza")]
    cols_bp = st.columns(3)
    for i, (col, nome) in enumerate(trio):
        with cols_bp[i]:
            if col in df_br.columns:
                fig = plot_boxplot(df_pa, df_br, col, nome)
                st.pyplot(fig); plt.close(fig)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown("## ENEM 2024")
        st.markdown("**Para x Brasil — 20 Perguntas**")
        st.divider()

        aba = st.radio(
            "Navegar para:",
            options=[
                "Diagnostico de Dados",
                "20 Perguntas de Pesquisa",
                "Tabela Descritiva",
            ],
            index=0,
            key="nav_radio",
        )

        st.divider()
        st.markdown("### Arquivos Parquet")
        path_part = st.text_input(
            "Participantes", value="PARTICIPANTES_2024.parquet",
            help="Arquivo socioeconomico em formato Parquet"
        )
        path_res = st.text_input(
            "Resultados", value="RESULTADOS_2024.parquet",
            help="Arquivo de notas em formato Parquet"
        )

        st.divider()
        st.markdown("### Performance")
        amostra = st.slider(
            "Amostra (%)", 5, 100, 100, 5,
            help="Reduza para carregamento mais rapido durante o desenvolvimento"
        )

        st.divider()
        st.caption("Fonte: INEP/MEC — Microdados ENEM 2024")
        st.caption(f"SM referencia: R$ {SM:,} (2024)")

    return aba, path_part, path_res, amostra


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    aba, path_part, path_res, amostra = render_sidebar()

    st.markdown("""
    <div class="hero-header">
        <h1>Analise Comparativa ENEM 2024</h1>
        <p>Estado do Para (PA) x Media Nacional (Brasil) — Microdados INEP/MEC — 20 Perguntas de Pesquisa</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Verificação de arquivos ───────────────────────────────────────────────
    faltando = [p for p in [path_part, path_res] if not os.path.exists(p)]
    if faltando:
        st.warning(
            "Arquivos nao encontrados:\n\n" +
            "\n".join(f"- `{p}`" for p in faltando) +
            "\n\nAjuste os caminhos na barra lateral ou coloque os arquivos na mesma pasta do app.py."
        )
        with st.expander("Colunas esperadas nos Parquets"):
            st.markdown("""
**PARTICIPANTES_2024.parquet:**
`NU_INSCRICAO`, `SG_UF_PROVA`, `TP_SEXO`, `TP_COR_RACA`, `TP_ESCOLA`,
`TP_FAIXA_ETARIA`, `Q001`, `Q002`, `Q006`, `Q011`, `Q014` (ou `Q019`), `Q022`

**RESULTADOS_2024.parquet:**
`NU_INSCRICAO`, `NU_NOTA_CN`, `NU_NOTA_CH`, `NU_NOTA_LC`,
`NU_NOTA_MT`, `NU_NOTA_REDACAO`, `TP_LINGUA`

Download: https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem
            """)
        st.stop()

    # ── Carga ────────────────────────────────────────────────────────────────
    # cache keyed por path — muda o path, invalida o cache automaticamente
    with st.spinner("Carregando microdados — aguarde..."):
        df = carregar_dados(path_part, path_res)

    # ── Amostra ──────────────────────────────────────────────────────────────
    if amostra < 100:
        df = df.sample(frac=amostra / 100, random_state=42).reset_index(drop=True)
        st.info(f"Modo amostra: {amostra}% → {len(df):,} registros")

    df_pa, df_br = preparar_subsets(df)

    if len(df_pa) == 0:
        st.error("Nenhum candidato do Pará encontrado. Verifique a coluna SG_UF_PROVA.")
        st.stop()

    st.success(
        f"Dados prontos — "
        f"**Brasil:** {len(df_br):,} candidatos | **Para:** {len(df_pa):,} candidatos"
    )

    # ── Debug de colunas — remover após identificar nomes corretos ───────────
    with st.expander("🔍 Debug: colunas disponíveis no DataFrame merged"):
        cols_nota = [c for c in df.columns if "NOTA" in c or "LINGUA" in c or "REDACAO" in c]
        cols_uf   = [c for c in df.columns if "UF" in c or "PROVA" in c]
        st.markdown(f"**Colunas com NOTA/LINGUA/REDACAO:** `{'`, `'.join(cols_nota) or 'nenhuma'}`")
        st.markdown(f"**Colunas com UF/PROVA:** `{'`, `'.join(cols_uf) or 'nenhuma'}`")
        st.markdown(f"**Total de colunas:** {len(df.columns)}")
        st.code(", ".join(df.columns.tolist()))

    # ── Roteamento ───────────────────────────────────────────────────────────
    if aba == "Diagnostico de Dados":
        render_diagnostico(df_pa, df_br)
    elif aba == "20 Perguntas de Pesquisa":
        render_perguntas(df_pa, df_br)
    elif aba == "Tabela Descritiva":
        render_tabela_descritiva(df_pa, df_br)


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()