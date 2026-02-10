"""
Painel de Acidentes de Trabalho em Minas Gerais
Fonte: SINAN/DATASUS - Ministerio da Saude
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="SINAN-MG: Acidentes de Trabalho",
    page_icon="🏭",
    layout="wide"
)

# =============================================================================
# Dicionarios de decodificacao (campos com categorias fixas)
# =============================================================================
DECODE_CAT = {"1": "Sim", "2": "Nao", "3": "Nao se aplica", "9": "Ignorado"}
DECODE_EVOLUCAO = {
    "1": "Cura", "2": "Incap. temporaria", "3": "Incap. parcial permanente",
    "4": "Incap. total permanente", "5": "Obito por acidente",
    "6": "Obito outras causas", "7": "Outro", "9": "Ignorado"
}
DECODE_TIPO_ACID = {"1": "Tipico", "2": "Trajeto", "9": "Ignorado"}
DECODE_TERCEIRIZA = {"1": "Sim", "2": "Nao", "3": "Nao se aplica", "9": "Ignorado"}
DECODE_LOCAL_ACID = {
    "1": "Instalacoes contratante", "2": "Via publica",
    "3": "Instalacoes terceiros", "4": "Domicilio proprio", "9": "Ignorado"
}
DECODE_SIT_TRAB = {
    "1": "Registrado c/ carteira", "2": "Nao registrado", "3": "Autonomo",
    "4": "Servidor estatutario", "5": "Servidor celetista", "6": "Aposentado",
    "7": "Desempregado", "8": "Trabalho temporario", "9": "Cooperativado",
    "10": "Trabalhador avulso", "11": "Empregador", "12": "Outros", "99": "Ignorado"
}
DECODE_CS_SEXO = {"M": "Masculino", "F": "Feminino", "I": "Ignorado"}
DECODE_CS_RACA = {
    "1": "Branca", "2": "Preta", "3": "Amarela",
    "4": "Parda", "5": "Indigena", "9": "Ignorado"
}
DECODE_CS_ESCOL_N = {
    "0": "Analfabeto", "1": "1a a 4a serie", "2": "5a a 8a serie",
    "3": "Ensino medio", "4": "Ensino superior", "5": "Nao se aplica",
    "6": "Ensino fundamental I", "7": "Ensino fundamental II",
    "8": "Ensino medio completo", "9": "Ignorado", "10": "Ensino fundamental"
}

# Campos que podem ter sufixo .0 quando lidos como string
CAMPOS_LIMPAR = [
    "CAT", "EVOLUCAO", "TIPO_ACID", "TERCEIRIZA", "LOCAL_ACID",
    "SIT_TRAB", "CS_RACA", "CS_ESCOL_N", "CS_GESTANT"
]


def limpar_float_str(series):
    """Remove sufixo .0 de valores string (ex: '1.0' -> '1')."""
    return series.str.replace(r"\.0$", "", regex=True)


# =============================================================================
# Carregamento e decodificacao dos dados
# =============================================================================
@st.cache_data
def carregar_dados():
    """Carrega CSV filtrado e aplica decodificacoes."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")

    caminho = os.path.join(data_dir, "sinan_acidente_trabalho_mg_2025_filtrado.csv")
    df = pd.read_csv(caminho, low_memory=False, dtype=str, encoding="utf-8-sig")

    # Carregar tabelas auxiliares
    cid10_cat = pd.read_csv(os.path.join(data_dir, "cid10_categorias.csv"), dtype=str, encoding="utf-8-sig")
    cid10_sub = pd.read_csv(os.path.join(data_dir, "cid10_subcategorias.csv"), dtype=str, encoding="utf-8-sig")
    cnae_div = pd.read_csv(os.path.join(data_dir, "cnae_divisoes.csv"), dtype=str, encoding="utf-8-sig")
    cbo = pd.read_csv(os.path.join(data_dir, "cbo_familias.csv"), dtype=str, encoding="utf-8-sig")
    municipios = pd.read_csv(os.path.join(data_dir, "municipios_mg_ibge.csv"), dtype=str, encoding="utf-8-sig")

    # Criar mapas de lookup
    map_cid10 = dict(zip(cid10_cat["COD"], cid10_cat["DESCRICAO"]))
    map_cid10.update(dict(zip(cid10_sub["COD"], cid10_sub["DESCRICAO"])))
    map_cnae = dict(zip(cnae_div["COD_DIVISAO"], cnae_div["DESCRICAO_DIVISAO"]))
    map_cbo = dict(zip(cbo["COD_FAMILIA"], cbo["DESCRICAO_FAMILIA"]))
    # Municipios: COD_IBGE tem 7 digitos, MUN_ACID tem 6 (sem digito verificador)
    map_mun = dict(zip(municipios["COD_IBGE"].str[:6], municipios["MUNICIPIO"]))

    # Limpar sufixo .0 dos campos codificados
    for col in CAMPOS_LIMPAR:
        if col in df.columns:
            df[col] = limpar_float_str(df[col])

    # Decodificar campos com categorias fixas
    df["CAT_DESC"] = df["CAT"].map(DECODE_CAT)
    df["EVOLUCAO_DESC"] = df["EVOLUCAO"].map(DECODE_EVOLUCAO)
    df["TIPO_ACID_DESC"] = df["TIPO_ACID"].map(DECODE_TIPO_ACID)
    df["TERCEIRIZA_DESC"] = df["TERCEIRIZA"].map(DECODE_TERCEIRIZA)
    df["LOCAL_ACID_DESC"] = df["LOCAL_ACID"].map(DECODE_LOCAL_ACID)
    df["SIT_TRAB_DESC"] = df["SIT_TRAB"].map(DECODE_SIT_TRAB)
    df["CS_SEXO_DESC"] = df["CS_SEXO"].map(DECODE_CS_SEXO)
    df["CS_RACA_DESC"] = df["CS_RACA"].map(DECODE_CS_RACA)
    df["CS_ESCOL_DESC"] = df["CS_ESCOL_N"].map(DECODE_CS_ESCOL_N)

    # Decodificar CID-10 (3 primeiros caracteres = categoria)
    df["CID_ACID_DESC"] = df["CID_ACID"].str.strip().str[:3].map(map_cid10)
    df["CID_LESAO_DESC"] = df["CID_LESAO"].str.strip().str[:3].map(map_cid10)

    # Decodificar CNAE (2 primeiros digitos = divisao)
    df["CNAE_DESC"] = df["CNAE"].str.strip().str[:2].map(map_cnae)

    # Decodificar CBO (4 primeiros digitos = familia)
    df["CBO_DESC"] = df["ID_OCUPA_N"].str.strip().str[:4].map(map_cbo)

    # Decodificar municipio do acidente
    df["MUN_ACID_DESC"] = df["MUN_ACID"].str.strip().map(map_mun)

    return df


# =============================================================================
# App principal
# =============================================================================
st.title("🏭 SINAN - Acidentes de Trabalho em Minas Gerais")
st.markdown("Painel analitico de acidentes de trabalho notificados no SINAN - MG 2025")

df = carregar_dados()

# =============================================================================
# Sidebar - Filtros combinados (RF03)
# =============================================================================
st.sidebar.header("🔍 Filtros")

FILTROS = {
    "CAT Emitida": ("CAT", "CAT_DESC"),
}

df_filtrado = df.copy()
filtros_ativos = {}

for nome, (col_cod, col_desc) in FILTROS.items():
    opcoes = df[col_desc].dropna().unique().tolist()
    if opcoes:
        selecionados = st.sidebar.multiselect(nome, sorted(opcoes))
        if selecionados:
            df_filtrado = df_filtrado[df_filtrado[col_desc].isin(selecionados)]
            filtros_ativos[nome] = selecionados

# Filtros especiais para CNAE e CBO (muitos valores)
cnae_opcoes = df["CNAE_DESC"].dropna().unique().tolist()
if cnae_opcoes:
    cnae_sel = st.sidebar.multiselect("Setor CNAE (Divisao)", sorted(cnae_opcoes))
    if cnae_sel:
        df_filtrado = df_filtrado[df_filtrado["CNAE_DESC"].isin(cnae_sel)]
        filtros_ativos["Setor CNAE"] = cnae_sel

cbo_opcoes = df["CBO_DESC"].dropna().unique().tolist()
if cbo_opcoes:
    cbo_sel = st.sidebar.multiselect("Ocupacao CBO (Familia)", sorted(cbo_opcoes))
    if cbo_sel:
        df_filtrado = df_filtrado[df_filtrado["CBO_DESC"].isin(cbo_sel)]
        filtros_ativos["Ocupacao CBO"] = cbo_sel

mun_opcoes = df["MUN_ACID_DESC"].dropna().unique().tolist()
if mun_opcoes:
    mun_sel = st.sidebar.multiselect("Municipio do Acidente", sorted(mun_opcoes))
    if mun_sel:
        df_filtrado = df_filtrado[df_filtrado["MUN_ACID_DESC"].isin(mun_sel)]
        filtros_ativos["Municipio"] = mun_sel

# Mostrar filtros ativos
if filtros_ativos:
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Filtros ativos:**")
    for k, v in filtros_ativos.items():
        st.sidebar.markdown(f"- {k}: {', '.join(v)}")

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Registros:** {len(df_filtrado):,} de {len(df):,}")

# =============================================================================
# KPIs dinamicos (RF04 parcial)
# =============================================================================
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Registros", f"{len(df_filtrado):,}")
with col2:
    obitos = len(df_filtrado[df_filtrado["EVOLUCAO"].isin(["5", "6"])])
    st.metric("Obitos", f"{obitos:,}")
with col3:
    cat_sim = len(df_filtrado[df_filtrado["CAT"] == "1"])
    taxa_cat = (cat_sim / len(df_filtrado) * 100) if len(df_filtrado) > 0 else 0
    st.metric("Taxa CAT", f"{taxa_cat:.1f}%")
with col4:
    tipico = len(df_filtrado[df_filtrado["TIPO_ACID"] == "1"])
    taxa_tipico = (tipico / len(df_filtrado) * 100) if len(df_filtrado) > 0 else 0
    st.metric("Acidente Tipico", f"{taxa_tipico:.1f}%")
with col5:
    incap_perm = len(df_filtrado[df_filtrado["EVOLUCAO"].isin(["3", "4"])])
    st.metric("Incap. Permanente", f"{incap_perm:,}")

# =============================================================================
# Tabs
# =============================================================================
CAMPOS_CRUZAMENTO = {
    "Tipo de Acidente": "TIPO_ACID_DESC",
    "Evolucao": "EVOLUCAO_DESC",
    "CAT": "CAT_DESC",
    "Situacao Trabalho": "SIT_TRAB_DESC",
    "Terceirizada": "TERCEIRIZA_DESC",
    "Local do Acidente": "LOCAL_ACID_DESC",
    "Sexo": "CS_SEXO_DESC",
    "Raca/Cor": "CS_RACA_DESC",
    "Escolaridade": "CS_ESCOL_DESC",
    "Setor CNAE": "CNAE_DESC",
    "Ocupacao CBO": "CBO_DESC",
    "CID Causa": "CID_ACID_DESC",
    "CID Lesao": "CID_LESAO_DESC",
    "Municipio": "MUN_ACID_DESC",
}

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Dados", "📊 Graficos", "🔀 Cruzamentos", "📈 Analise", "📥 Exportar", "Sobre os dados"
])

# --- Tab 1: Dados -----------------------------------------------------------
with tab1:
    st.subheader("Visualizacao dos Dados")

    colunas_desc = [c for c in df_filtrado.columns if c.endswith("_DESC")]
    colunas_principais = ["DT_NOTIFIC", "DT_ACID", "NU_IDADE_N"] + colunas_desc

    modo_colunas = st.radio("Colunas:", ["Principais (decodificadas)", "Todas"], horizontal=True)
    if modo_colunas == "Principais (decodificadas)":
        cols_existentes = [c for c in colunas_principais if c in df_filtrado.columns]
        df_exibir = df_filtrado[cols_existentes]
    else:
        df_exibir = df_filtrado

    num_linhas = st.slider("Linhas a exibir:", 10, 500, 100)
    st.dataframe(df_exibir.head(num_linhas), use_container_width=True)

# --- Tab 2: Graficos ---------------------------------------------------------
with tab2:
    st.subheader("Graficos e Visualizacoes")

    coluna_grafico = st.selectbox(
        "Selecione o campo para visualizar:",
        list(CAMPOS_CRUZAMENTO.keys()),
        key="graf_col"
    )
    col_graf = CAMPOS_CRUZAMENTO[coluna_grafico]

    contagem = df_filtrado[col_graf].value_counts().head(20).reset_index()
    contagem.columns = ["Categoria", "Quantidade"]

    fig_bar = px.bar(
        contagem, x="Quantidade", y="Categoria",
        orientation="h",
        title=f"Distribuicao: {coluna_grafico} (Top 20)",
        color="Quantidade",
        color_continuous_scale="Blues"
    )
    fig_bar.update_layout(height=500, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_bar, use_container_width=True)

    with st.expander("Ver tabela de frequencias"):
        contagem["Percentual (%)"] = (contagem["Quantidade"] / len(df_filtrado) * 100).round(2)
        st.dataframe(contagem, use_container_width=True)

# --- Tab 3: Cruzamentos -----------------------------------------------------
with tab3:
    st.subheader("Cruzamento de Variaveis")

    col_cr1, col_cr2 = st.columns(2)
    with col_cr1:
        var_linha = st.selectbox("Variavel das linhas:", list(CAMPOS_CRUZAMENTO.keys()))
    with col_cr2:
        opcoes_coluna = [k for k in CAMPOS_CRUZAMENTO.keys() if k != var_linha]
        var_coluna = st.selectbox("Variavel das colunas:", opcoes_coluna)

    col_linha = CAMPOS_CRUZAMENTO[var_linha]
    col_coluna = CAMPOS_CRUZAMENTO[var_coluna]

    # Tabela de contingencia
    tabela = pd.crosstab(
        df_filtrado[col_linha].fillna("Nao informado"),
        df_filtrado[col_coluna].fillna("Nao informado"),
        margins=True,
        margins_name="Total"
    )

    st.dataframe(tabela, use_container_width=True)

    # Salvar no session_state para exportacao
    st.session_state["tabela_cruzamento"] = tabela

    # Heatmap (sem linha/coluna Total)
    tabela_heatmap = tabela.iloc[:-1, :-1]

    if len(tabela_heatmap) > 15:
        top_linhas = tabela_heatmap.sum(axis=1).nlargest(15).index
        tabela_heatmap = tabela_heatmap.loc[top_linhas]
    if len(tabela_heatmap.columns) > 15:
        top_colunas = tabela_heatmap.sum(axis=0).nlargest(15).index
        tabela_heatmap = tabela_heatmap[top_colunas]

    fig = px.imshow(
        tabela_heatmap,
        labels=dict(x=var_coluna, y=var_linha, color="Frequencia"),
        aspect="auto",
        color_continuous_scale="YlOrRd",
        title=f"Cruzamento: {var_linha} x {var_coluna}"
    )
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)

    # Opcao de percentuais
    mostrar_pct = st.checkbox("Mostrar percentuais (%)")
    if mostrar_pct:
        tabela_pct = pd.crosstab(
            df_filtrado[col_linha].fillna("Nao informado"),
            df_filtrado[col_coluna].fillna("Nao informado"),
            normalize="index",
            margins=False
        ).round(4) * 100
        st.dataframe(tabela_pct.style.format("{:.1f}%"), use_container_width=True)

# --- Tab 4: Analise ----------------------------------------------------------
with tab4:
    st.subheader("Analise dos Dados")

    with st.expander("Ver todas as colunas"):
        col_info = pd.DataFrame({
            "Coluna": df_filtrado.columns,
            "Tipo": df_filtrado.dtypes.astype(str).values,
            "Nao-nulos": df_filtrado.count().values,
            "Nulos": df_filtrado.isnull().sum().values
        })
        st.dataframe(col_info, use_container_width=True)

    st.write("**Analise de valores faltantes:**")
    missing = pd.DataFrame({
        "Coluna": df_filtrado.columns,
        "Faltantes": df_filtrado.isnull().sum().values,
        "Percentual (%)": (df_filtrado.isnull().sum().values / len(df_filtrado) * 100).round(2)
    })
    missing = missing[missing["Faltantes"] > 0].sort_values("Faltantes", ascending=False)
    if not missing.empty:
        st.dataframe(missing, use_container_width=True)
    else:
        st.success("Nenhum valor faltante!")

# --- Tab 5: Exportar ---------------------------------------------------------
with tab5:
    st.subheader("Exportar Dados")

    st.markdown(f"**Registros disponiveis para exportacao:** {len(df_filtrado):,}")

    col_exp1, col_exp2 = st.columns(2)

    with col_exp1:
        st.markdown("### Dados Filtrados")
        csv_filtrado = df_filtrado.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            label="📥 Baixar dados filtrados (CSV)",
            data=csv_filtrado,
            file_name="sinan_mg_filtrado_export.csv",
            mime="text/csv"
        )

    with col_exp2:
        st.markdown("### Cruzamento Atual")
        if "tabela_cruzamento" in st.session_state:
            csv_cruz = st.session_state["tabela_cruzamento"].to_csv(encoding="utf-8-sig")
            st.download_button(
                label="📥 Baixar cruzamento (CSV)",
                data=csv_cruz,
                file_name="sinan_mg_cruzamento_export.csv",
                mime="text/csv"
            )
        else:
            st.info("Configure um cruzamento na tab 'Cruzamentos' e volte aqui para exportar.")

# --- Tab 6: Sobre os dados ---------------------------------------------------
with tab6:
    st.subheader("Sobre os Dados")
    st.markdown("""
    **Fonte:** SINAN/DATASUS - Ministerio da Saude

    **Agravo:** Acidente de Trabalho Grave (ACGRAVE)

    **UF:** Minas Gerais (31)

    **Ano:** 2025

    **Dicionario de dados:** O arquivo abaixo contem a descricao de todas as variaveis
    disponiveis na base de Acidentes de Trabalho do SINAN.
    """)

    pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "DIC_DADOS_DRT_Acidente_Trabalho_grave_v5.pdf")
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="📄 Baixar Dicionario de Dados (PDF)",
                data=f,
                file_name="DIC_DADOS_DRT_Acidente_Trabalho_grave_v5.pdf",
                mime="application/pdf"
            )
    else:
        st.warning("Arquivo do dicionario de dados nao encontrado em data/.")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center'>"
    "<p>Desenvolvido com Streamlit | Dados: SINAN/DATASUS - Ministerio da Saude</p>"
    "</div>",
    unsafe_allow_html=True
)
