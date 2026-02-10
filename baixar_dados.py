"""
Aplicativo Streamlit para download de dados do SINAN via PySUS.

Projetado para rodar no WSL (Windows Subsystem for Linux), onde o PySUS
e suas dependencias (pyreaddbc) instalam nativamente sem necessidade
do Microsoft C++ Build Tools.

Uso:
    # No terminal WSL:
    cd /mnt/d/Users/carol/Documents/VSCode/SINAN/SINAN-mg
    streamlit run baixar_dados.py

Fonte dos dados: Ministerio da Saude - DATASUS
Biblioteca: PySUS (https://github.com/AlertaDengue/PySUS)
"""

import streamlit as st
import pandas as pd
import os
import subprocess
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuracao da pagina
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SINAN - Download de Dados",
    page_icon="📥",
    layout="wide",
)

st.title("📥 SINAN - Download de Dados via PySUS")
st.caption("Execute este app no WSL para baixar dados do DATASUS sem complicacoes de compilacao.")

# ---------------------------------------------------------------------------
# Diretorio de saida (funciona tanto em WSL quanto em Windows)
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Verificacao de dependencias
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def verificar_pysus():
    """Verifica se o PySUS esta instalado e retorna status."""
    try:
        import pysus  # noqa: F401
        from pysus.online_data.SINAN import SINAN  # noqa: F401
        return True, pysus.__version__ if hasattr(pysus, "__version__") else "instalado"
    except ImportError:
        return False, None


pysus_ok, pysus_versao = verificar_pysus()

# ---------------------------------------------------------------------------
# Sidebar - Status e configuracoes
# ---------------------------------------------------------------------------
st.sidebar.header("Status do Ambiente")

if pysus_ok:
    st.sidebar.success(f"PySUS: {pysus_versao}")
else:
    st.sidebar.error("PySUS nao encontrado")
    st.sidebar.markdown("""
    ```bash
    pip install pysus
    ```
    """)

is_wsl = os.path.exists("/proc/version")
if is_wsl:
    st.sidebar.success("Ambiente: WSL")
else:
    st.sidebar.warning("Ambiente: nao-WSL")
    st.sidebar.caption("Recomendado executar no WSL para evitar problemas de compilacao.")

st.sidebar.markdown("---")
st.sidebar.header("Configuracoes de Download")

# Selecao do agravo
AGRAVOS = {
    "ACGR - Acidente de Trabalho Grave": "ACGR",
    "ANIM - Animais Peconhentos": "ANIM",
    "BOTU - Botulismo": "BOTU",
    "CANC - Cancer relacionado ao Trabalho": "CANC",
    "COLE - Colera": "COLE",
    "DENG - Dengue": "DENG",
    "DERM - Dermatoses Ocupacionais": "DERM",
    "DIFT - Difteria": "DIFT",
    "ESQU - Esquistossomose": "ESQU",
    "EXOG - Intox. Exogenas": "EXOG",
    "HANS - Hanseniase": "HANS",
    "HANT - Hantavirose": "HANT",
    "IEXO - Intox. Exogenas": "IEXO",
    "LEIV - Leishmaniose Visceral": "LEIV",
    "LEPT - Leptospirose": "LEPT",
    "LERD - LER/DORT": "LERD",
    "MALA - Malaria": "MALA",
    "MENI - Meningite": "MENI",
    "PAIR - Perda Auditiva (PAIR)": "PAIR",
    "PEST - Peste": "PEST",
    "PFAN - Pneumoconioses": "PFAN",
    "RAIV - Raiva": "RAIV",
    "SIFA - Sifilis Adquirida": "SIFA",
    "SIFC - Sifilis Congenita": "SIFC",
    "SIFG - Sifilis em Gestante": "SIFG",
    "TETA - Tetano Acidental": "TETA",
    "TETN - Tetano Neonatal": "TETN",
    "TUBE - Tuberculose": "TUBE",
    "VIOL - Violencia": "VIOL",
}

agravo_label = st.sidebar.selectbox(
    "Agravo (doenca/notificacao):",
    list(AGRAVOS.keys()),
    index=0,
)
agravo_codigo = AGRAVOS[agravo_label]

# Selecao de anos
ano_atual = datetime.now().year
anos_disponiveis = list(range(2007, ano_atual + 1))

anos_selecionados = st.sidebar.multiselect(
    "Ano(s):",
    anos_disponiveis,
    default=[anos_disponiveis[-1]],
)

# UFs para filtro
UFS = {
    "Todos os estados": None,
    "AC - Acre": 12, "AL - Alagoas": 27, "AM - Amazonas": 13,
    "AP - Amapa": 16, "BA - Bahia": 29, "CE - Ceara": 23,
    "DF - Distrito Federal": 53, "ES - Espirito Santo": 32,
    "GO - Goias": 52, "MA - Maranhao": 21, "MG - Minas Gerais": 31,
    "MS - Mato Grosso do Sul": 50, "MT - Mato Grosso": 51,
    "PA - Para": 15, "PB - Paraiba": 25, "PE - Pernambuco": 26,
    "PI - Piaui": 22, "PR - Parana": 41, "RJ - Rio de Janeiro": 33,
    "RN - Rio Grande do Norte": 24, "RO - Rondonia": 11,
    "RR - Roraima": 14, "RS - Rio Grande do Sul": 43,
    "SC - Santa Catarina": 42, "SE - Sergipe": 28,
    "SP - Sao Paulo": 35, "TO - Tocantins": 17,
}

uf_label = st.sidebar.selectbox(
    "Filtrar por UF:",
    list(UFS.keys()),
    index=list(UFS.keys()).index("MG - Minas Gerais"),
)
uf_codigo = UFS[uf_label]

# Filtro CNAE
filtrar_cnae = st.sidebar.checkbox("Remover registros sem CNAE", value=True)

# Formato de saida
formato_saida = st.sidebar.radio("Formato de saida:", ["CSV", "Parquet"], index=0)

# ---------------------------------------------------------------------------
# Area principal - Download
# ---------------------------------------------------------------------------

if not pysus_ok:
    st.error("O PySUS nao esta instalado. Instale com `pip install pysus` e reinicie o app.")
    st.stop()

if not anos_selecionados:
    st.warning("Selecione ao menos um ano na barra lateral.")
    st.stop()

st.markdown("---")

col_info1, col_info2, col_info3 = st.columns(3)
col_info1.info(f"**Agravo:** {agravo_label}")
col_info2.info(f"**Ano(s):** {', '.join(map(str, anos_selecionados))}")
col_info3.info(f"**UF:** {uf_label}")

st.markdown("")

# ---------------------------------------------------------------------------
# Funcao de download
# ---------------------------------------------------------------------------

def baixar_dados(agravo: str, anos: list[int], uf_cod: int | None, filtrar_sem_cnae: bool):
    """Baixa dados do SINAN via PySUS, filtra e retorna DataFrame + metadados."""
    from pysus.online_data.SINAN import SINAN

    sinan = SINAN()
    sinan.load()

    dfs = []
    log = []

    for ano in anos:
        log.append(f"Buscando arquivos para {agravo} / {ano}...")
        yield None, log

        files = sinan.get_files(agravo, ano)
        if not files:
            log.append(f"  Nenhum arquivo encontrado para {ano}.")
            yield None, log
            continue

        log.append(f"  {len(files)} arquivo(s) encontrado(s). Baixando...")
        yield None, log

        parquets = sinan.download(files)
        df = parquets.to_dataframe()

        log.append(f"  Registros baixados: {len(df):,}")
        yield None, log

        # Filtrar por UF
        if uf_cod is not None:
            colunas_uf = ["SG_UF_NOT", "SG_UF", "UF", "UF_NOT"]
            filtrado = False
            for col in colunas_uf:
                if col not in df.columns:
                    continue
                if df[col].dtype == "object":
                    mask = df[col].astype(str).str.startswith(str(uf_cod))
                else:
                    mask = df[col] == uf_cod
                df_uf = df[mask]
                if len(df_uf) > 0:
                    log.append(f"  Filtrado UF={uf_cod} (coluna {col}): {len(df_uf):,} registros")
                    df = df_uf
                    filtrado = True
                    break
            if not filtrado:
                log.append(f"  Aviso: nao foi possivel filtrar por UF={uf_cod}")
            yield None, log

        # Filtrar CNAE
        if filtrar_sem_cnae and "CNAE" in df.columns:
            antes = len(df)
            df = df[df["CNAE"].notna()]
            removidos = antes - len(df)
            log.append(f"  Removidos {removidos:,} registros sem CNAE. Restam {len(df):,}")
            yield None, log

        df["_ANO_DOWNLOAD"] = ano
        dfs.append(df)

    if dfs:
        df_final = pd.concat(dfs, ignore_index=True)
        log.append(f"Total final: {len(df_final):,} registros")
        yield df_final, log
    else:
        log.append("Nenhum dado retornado.")
        yield pd.DataFrame(), log


# ---------------------------------------------------------------------------
# Botao de download
# ---------------------------------------------------------------------------

if st.button("Baixar Dados do DATASUS", type="primary", use_container_width=True):
    progress_area = st.empty()
    log_area = st.empty()
    result_area = st.container()

    df_resultado = None

    with st.spinner("Conectando ao DATASUS..."):
        for df_parcial, mensagens in baixar_dados(
            agravo_codigo, anos_selecionados, uf_codigo, filtrar_cnae
        ):
            log_area.code("\n".join(mensagens), language="text")
            if df_parcial is not None:
                df_resultado = df_parcial

    if df_resultado is not None and not df_resultado.empty:
        st.success(f"Download concluido! {len(df_resultado):,} registros obtidos.")

        # Gerar nome do arquivo
        uf_sufixo = f"_{uf_label.split(' - ')[0].lower()}" if uf_codigo else "_br"
        anos_sufixo = (
            f"_{anos_selecionados[0]}"
            if len(anos_selecionados) == 1
            else f"_{anos_selecionados[0]}_{anos_selecionados[-1]}"
        )
        nome_base = f"sinan_{agravo_codigo.lower()}{uf_sufixo}{anos_sufixo}"

        # Salvar arquivo
        if formato_saida == "CSV":
            arquivo = DATA_DIR / f"{nome_base}.csv"
            df_resultado.to_csv(arquivo, index=False, encoding="utf-8-sig")
        else:
            arquivo = DATA_DIR / f"{nome_base}.parquet"
            df_resultado.to_parquet(arquivo, index=False)

        st.info(f"Arquivo salvo em: `{arquivo}`")

        # Armazenar no session state
        st.session_state["df_download"] = df_resultado
        st.session_state["arquivo_salvo"] = str(arquivo)
    else:
        st.error("Nenhum dado foi retornado. Verifique o ano e o agravo selecionados.")


# ---------------------------------------------------------------------------
# Preview dos dados baixados
# ---------------------------------------------------------------------------

if "df_download" in st.session_state and st.session_state["df_download"] is not None:
    df = st.session_state["df_download"]
    st.markdown("---")
    st.header("Preview dos Dados")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Registros", f"{len(df):,}")
    col2.metric("Colunas", len(df.columns))
    col3.metric("Arquivo", Path(st.session_state.get("arquivo_salvo", "")).name)
    col4.metric("Tamanho", f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB")

    # Abas
    tab_amostra, tab_colunas, tab_nulos = st.tabs(
        ["Amostra", "Colunas e Tipos", "Valores Nulos"]
    )

    with tab_amostra:
        st.dataframe(df.head(100), use_container_width=True)

    with tab_colunas:
        info = pd.DataFrame({
            "Coluna": df.columns,
            "Tipo": [str(t) for t in df.dtypes],
            "Nao-nulos": df.count().values,
            "Nulos": df.isnull().sum().values,
            "Unicos": [df[c].nunique() for c in df.columns],
        })
        st.dataframe(info, use_container_width=True)

    with tab_nulos:
        nulos = pd.DataFrame({
            "Coluna": df.columns,
            "Nulos": df.isnull().sum().values,
            "% Nulo": (df.isnull().sum().values / len(df) * 100).round(2),
        })
        nulos = nulos[nulos["Nulos"] > 0].sort_values("Nulos", ascending=False)
        if nulos.empty:
            st.success("Nenhum valor nulo encontrado!")
        else:
            st.dataframe(nulos, use_container_width=True)

    # Download pelo navegador
    st.markdown("---")
    csv_download = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        "Baixar CSV pelo navegador",
        data=csv_download,
        file_name=Path(st.session_state.get("arquivo_salvo", "dados.csv")).stem + ".csv",
        mime="text/csv",
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.markdown("### Links")
st.sidebar.markdown("""
- [PySUS - GitHub](https://github.com/AlertaDengue/PySUS)
- [DATASUS](https://datasus.saude.gov.br/)
- [SINAN](http://portalsinan.saude.gov.br/)
""")
