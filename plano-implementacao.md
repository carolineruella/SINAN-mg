# Painel de Acidentes de Trabalho MG - Plano de Implementacao

## Overview

Reestruturar o app.py existente para transformar o dashboard basico em um painel analitico completo, com decodificacao de campos, filtros combinados, cruzamento de variaveis, visualizacoes avancadas (Plotly) e exportacao. Remover dependencia do PySUS, focando na analise dos CSVs ja baixados.

## Estado Atual

- **app.py** (383 linhas): Dashboard Streamlit basico com download via PySUS, 4 tabs (Visualizacao, Analise, Filtros, Graficos), filtro por coluna unica, bar charts simples
- **filtrar_dados.py** (18 linhas): Script de filtragem que remove registros sem CNAE
- **data/sinan_acidente_trabalho_mg_2025_filtrado.csv**: 20.663 registros com 54 colunas
- **data/municipios_mg_ibge.csv**: 853 municipios de MG (COD_IBGE, MUNICIPIO, MICRORREGIAO, MESORREGIAO)
- **Tabelas auxiliares ausentes**: CID-10, CNAE 2.0, CBO 2002

## Estado Final Desejado

Dashboard Streamlit com:
1. Carregamento automatico do CSV filtrado (sem PySUS)
2. Todos os campos codificados decodificados com descricoes legiveis
3. Sidebar com filtros combinados para todos os campos-chave
4. Tab de cruzamento de variaveis com tabelas de contingencia e heatmaps
5. KPIs dinamicos no topo (total registros, obitos, taxa CAT, etc.)
6. Graficos Plotly interativos (barras, heatmap, treemap)
7. Exportacao de dados filtrados e cruzamentos em CSV

**Verificacao**: O app roda com `streamlit run app.py`, mostra dados decodificados, permite filtros combinados, gera cruzamentos e exporta resultados.

### Decisoes Tecnicas:
- Tabelas auxiliares como CSVs estaticos no repositorio (sem download automatico)
- Plotly para visualizacoes avancadas (heatmaps, graficos interativos)
- Remover PySUS - app carrega CSV diretamente
- Implementar todos os 5 RFs em uma unica entrega

## O que NAO estamos fazendo

- Nao vamos manter funcionalidade de download via PySUS
- Nao vamos criar banco de dados (SQLite, PostgreSQL etc.)
- Nao vamos adicionar autenticacao ou controle de acesso
- Nao vamos implementar analises estatisticas avancadas (regressao, testes de hipotese)
- Nao vamos criar mapas geograficos (apenas tabelas e graficos)
- Nao vamos suportar multiplos anos simultaneamente
- Nao vamos criar API REST separada

## Abordagem de Implementacao

Reorganizar o app.py em um unico arquivo mais robusto, com funcoes auxiliares bem definidas. Estrutura:

```
SINAN-mg/
├── app.py                    # App principal Streamlit (reescrito)
├── data/
│   ├── sinan_acidente_trabalho_mg_2025_filtrado.csv
│   ├── municipios_mg_ibge.csv
│   ├── cid10_categorias.csv      # NOVO
│   ├── cid10_subcategorias.csv   # NOVO
│   ├── cnae_secoes.csv           # NOVO
│   ├── cnae_divisoes.csv         # NOVO
│   ├── cbo_familias.csv          # NOVO
│   └── DIC_DADOS_DRT_Acidente_Trabalho_grave_v5.pdf
├── requirements.txt              # Atualizado
├── filtrar_dados.py
├── PRD.md
└── plano-implementacao.md
```

---

## Fase 1: Preparacao - Tabelas Auxiliares e Dependencias

### Overview
Criar as tabelas de lookup (CID-10, CNAE, CBO) como CSVs estaticos e atualizar dependencias.

### Mudancas Necessarias:

#### 1. Criar tabelas auxiliares CSV

**Arquivo**: `data/cid10_categorias.csv`
```csv
COD,DESCRICAO
A00,Colera
...
```
Formato: codigo CID-10 de 3 caracteres + descricao. Fonte: DATASUS CID-10 CSV.

**Arquivo**: `data/cid10_subcategorias.csv`
```csv
COD,DESCRICAO
A000,Colera devida a Vibrio cholerae 01 biotipo cholerae
...
```
Formato: codigo CID-10 de 4 caracteres + descricao.

**Arquivo**: `data/cnae_secoes.csv`
```csv
COD_SECAO,DESCRICAO_SECAO
A,Agricultura pecuaria producao florestal pesca e aquicultura
B,Industrias extrativas
...
```

**Arquivo**: `data/cnae_divisoes.csv`
```csv
COD_DIVISAO,DESCRICAO_DIVISAO,COD_SECAO
01,Agricultura pecuaria e servicos relacionados,A
02,Producao florestal,A
...
```
Formato: 2 primeiros digitos da CNAE -> descricao da divisao + secao.

**Arquivo**: `data/cbo_familias.csv`
```csv
COD_FAMILIA,DESCRICAO_FAMILIA
6210,Trabalhadores na exploracao agropecuaria
7156,Trabalhadores de estruturas de alvenaria
...
```
Formato: 4 primeiros digitos do CBO (familia ocupacional) -> descricao.

#### 2. Atualizar requirements.txt

**Arquivo**: `requirements.txt`
```
streamlit>=1.28.0
pandas>=2.0.0
plotly>=5.18.0
```

Remover `pysus>=0.9.0`, adicionar `plotly>=5.18.0`.

### Criterios de Sucesso:

#### Verificacao Automatizada:
- [x] Todos os CSVs auxiliares existem em `data/`
- [x] CSVs carregam sem erro: `python -c "import pandas as pd; pd.read_csv('data/cid10_categorias.csv')"`
- [x] `pip install -r requirements.txt` executa sem erro
- [x] `plotly` importa corretamente: `python -c "import plotly"`

#### Verificacao Manual:
- [x] CSVs contem dados coerentes (amostra visual)
- [x] CID-10 cobre os codigos presentes no CSV de acidentes (Cap XIX e XX)

---

## Fase 2: Refatorar app.py - Carregamento e Decodificacao (RF01)

### Overview
Reescrever o app.py removendo PySUS, carregando o CSV filtrado diretamente, e decodificando todos os campos codificados.

### Mudancas Necessarias:

#### 1. Reescrever app.py - Secao de imports e configuracao

**Arquivo**: `app.py` (linhas 1-19)
```python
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
```

#### 2. Funcoes de decodificacao

**Arquivo**: `app.py` (nova secao apos imports)

Criar dicionarios inline para campos com poucas categorias:
```python
# Dicionarios de decodificacao (campos com categorias fixas)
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
    "01": "Registrado c/ carteira", "02": "Nao registrado", "03": "Autonomo",
    "04": "Servidor estatutario", "05": "Servidor celetista", "06": "Aposentado",
    "07": "Desempregado", "08": "Trabalho temporario", "09": "Cooperativado",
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
    "9": "Ignorado", "10": "Ensino fundamental"
}
```

Funcao para carregar e decodificar tabelas externas:
```python
@st.cache_data
def carregar_dados():
    """Carrega CSV filtrado e aplica decodificacoes."""
    caminho = "data/sinan_acidente_trabalho_mg_2025_filtrado.csv"
    df = pd.read_csv(caminho, low_memory=False, dtype=str)

    # Carregar tabelas auxiliares
    cid10_cat = pd.read_csv("data/cid10_categorias.csv", dtype=str)
    cid10_sub = pd.read_csv("data/cid10_subcategorias.csv", dtype=str)
    cnae_div = pd.read_csv("data/cnae_divisoes.csv", dtype=str)
    cbo = pd.read_csv("data/cbo_familias.csv", dtype=str)
    municipios = pd.read_csv("data/municipios_mg_ibge.csv", dtype=str)

    # Criar mapas de lookup
    map_cid10 = dict(zip(cid10_cat["COD"], cid10_cat["DESCRICAO"]))
    map_cid10.update(dict(zip(cid10_sub["COD"], cid10_sub["DESCRICAO"])))
    map_cnae = dict(zip(cnae_div["COD_DIVISAO"], cnae_div["DESCRICAO_DIVISAO"]))
    map_cbo = dict(zip(cbo["COD_FAMILIA"], cbo["DESCRICAO_FAMILIA"]))
    map_mun = dict(zip(municipios["COD_IBGE"], municipios["MUNICIPIO"]))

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

    # Decodificar CID-10 (pegar codigo de 3 chars, buscar descricao)
    df["CID_ACID_DESC"] = df["CID_ACID"].str[:3].map(map_cid10)
    df["CID_LESAO_DESC"] = df["CID_LESAO"].str[:3].map(map_cid10)

    # Decodificar CNAE (2 primeiros digitos = divisao)
    df["CNAE_DESC"] = df["CNAE"].str[:2].map(map_cnae)

    # Decodificar CBO (4 primeiros digitos = familia)
    df["CBO_DESC"] = df["ID_OCUPA_N"].str[:4].map(map_cbo)

    # Decodificar municipio do acidente
    df["MUN_ACID_DESC"] = df["MUN_ACID"].map(map_mun)

    return df
```

#### 3. Remover toda secao de download PySUS

Remover linhas 44-148 do app.py atual (botao de download, PySUS import, tratamento de erros de compilacao).

### Criterios de Sucesso:

#### Verificacao Automatizada:
- [x] App inicia sem erro: `streamlit run app.py --server.headless true`
- [x] Colunas `*_DESC` existem no DataFrame carregado
- [x] Nenhuma referencia a `pysus` no codigo

#### Verificacao Manual:
- [ ] Campos decodificados mostram descricoes corretas (ex: EVOLUCAO "1" -> "Cura")
- [ ] CID-10, CNAE, CBO mostram descricoes legiveis
- [ ] Dados carregam rapidamente (cache funciona)

---

## Fase 3: Filtros Combinados (RF03) + KPIs (RF04 parcial)

### Overview
Implementar sidebar com filtros combinados para todos os campos-chave e KPIs dinamicos no topo.

### Mudancas Necessarias:

#### 1. Sidebar com filtros combinados

**Arquivo**: `app.py`

Substituir sidebar atual por filtros combinados:
```python
st.sidebar.header("🔍 Filtros")

# Definir campos filtraveis com suas colunas decodificadas
FILTROS = {
    "Tipo de Acidente": ("TIPO_ACID", "TIPO_ACID_DESC"),
    "Evolucao": ("EVOLUCAO", "EVOLUCAO_DESC"),
    "CAT Emitida": ("CAT", "CAT_DESC"),
    "Situacao Trabalho": ("SIT_TRAB", "SIT_TRAB_DESC"),
    "Terceirizada": ("TERCEIRIZA", "TERCEIRIZA_DESC"),
    "Local do Acidente": ("LOCAL_ACID", "LOCAL_ACID_DESC"),
    "Sexo": ("CS_SEXO", "CS_SEXO_DESC"),
    "Raca/Cor": ("CS_RACA", "CS_RACA_DESC"),
    "Escolaridade": ("CS_ESCOL_N", "CS_ESCOL_DESC"),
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

# Filtros especiais para CNAE e CBO (muitos valores - usar selectbox com busca)
cnae_opcoes = df["CNAE_DESC"].dropna().unique().tolist()
if cnae_opcoes:
    cnae_sel = st.sidebar.multiselect("Setor CNAE (Divisao)", sorted(cnae_opcoes))
    if cnae_sel:
        df_filtrado = df_filtrado[df_filtrado["CNAE_DESC"].isin(cnae_sel)]

cbo_opcoes = df["CBO_DESC"].dropna().unique().tolist()
if cbo_opcoes:
    cbo_sel = st.sidebar.multiselect("Ocupacao CBO (Familia)", sorted(cbo_opcoes))
    if cbo_sel:
        df_filtrado = df_filtrado[df_filtrado["CBO_DESC"].isin(cbo_sel)]

# Mostrar filtros ativos
if filtros_ativos:
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Filtros ativos:**")
    for k, v in filtros_ativos.items():
        st.sidebar.markdown(f"- {k}: {', '.join(v)}")

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Registros:** {len(df_filtrado):,} de {len(df):,}")
```

#### 2. KPIs dinamicos no topo

**Arquivo**: `app.py`

```python
# KPIs - reagem aos filtros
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
```

### Criterios de Sucesso:

#### Verificacao Automatizada:
- [x] App inicia sem erro com filtros: `streamlit run app.py --server.headless true`

#### Verificacao Manual:
- [ ] Filtros combinados funcionam (selecionar valores em 2+ filtros simultaneos)
- [ ] KPIs atualizam dinamicamente ao aplicar filtros
- [ ] Contagem de registros na sidebar reflete filtros aplicados
- [ ] Performance aceitavel (filtros responsivos com 20k registros)

---

## Fase 4: Cruzamento de Variaveis (RF02) + Visualizacoes (RF04)

### Overview
Implementar tab de cruzamento com tabelas de contingencia, heatmaps Plotly e graficos de barras interativos.

### Mudancas Necessarias:

#### 1. Nova tab "Cruzamentos"

**Arquivo**: `app.py`

Reorganizar tabs:
```python
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Dados", "📊 Graficos", "🔀 Cruzamentos", "📈 Analise", "📥 Exportar"
])
```

#### 2. Tab Cruzamentos - Tabela de contingencia + Heatmap

```python
with tab3:  # Cruzamentos
    st.subheader("Cruzamento de Variaveis")

    # Campos disponiveis para cruzamento (usar colunas decodificadas)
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
    }

    col1, col2 = st.columns(2)
    with col1:
        var_linha = st.selectbox("Variavel das linhas:", list(CAMPOS_CRUZAMENTO.keys()))
    with col2:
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

    # Heatmap (sem linha/coluna Total)
    tabela_heatmap = tabela.iloc[:-1, :-1]

    # Limitar a top 15 linhas e colunas para legibilidade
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
```

#### 3. Tab Graficos - Plotly interativo

```python
with tab2:  # Graficos
    st.subheader("Graficos e Visualizacoes")

    coluna_grafico = st.selectbox(
        "Selecione o campo para visualizar:",
        list(CAMPOS_CRUZAMENTO.keys()),
        key="graf_col"
    )
    col_graf = CAMPOS_CRUZAMENTO[coluna_grafico]

    contagem = df_filtrado[col_graf].value_counts().head(20).reset_index()
    contagem.columns = ["Categoria", "Quantidade"]

    # Grafico de barras Plotly
    fig_bar = px.bar(
        contagem, x="Quantidade", y="Categoria",
        orientation="h",
        title=f"Distribuicao: {coluna_grafico} (Top 20)",
        color="Quantidade",
        color_continuous_scale="Blues"
    )
    fig_bar.update_layout(height=500, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_bar, use_container_width=True)

    # Tabela de frequencias
    with st.expander("Ver tabela de frequencias"):
        contagem["Percentual (%)"] = (contagem["Quantidade"] / len(df_filtrado) * 100).round(2)
        st.dataframe(contagem, use_container_width=True)
```

#### 4. Tab Dados - Visualizacao com colunas decodificadas

```python
with tab1:  # Dados
    st.subheader("Visualizacao dos Dados")

    # Selecao de colunas (priorizar decodificadas)
    colunas_desc = [c for c in df_filtrado.columns if c.endswith("_DESC")]
    colunas_principais = ["DT_NOTIFIC", "DT_ACID", "NU_IDADE_N"] + colunas_desc

    modo_colunas = st.radio("Colunas:", ["Principais (decodificadas)", "Todas"], horizontal=True)
    if modo_colunas == "Principais (decodificadas)":
        df_exibir = df_filtrado[colunas_principais]
    else:
        df_exibir = df_filtrado

    num_linhas = st.slider("Linhas a exibir:", 10, 500, 100)
    st.dataframe(df_exibir.head(num_linhas), use_container_width=True)
```

### Criterios de Sucesso:

#### Verificacao Automatizada:
- [x] App inicia sem erro: `streamlit run app.py --server.headless true`
- [x] Plotly renderiza sem erros

#### Verificacao Manual:
- [ ] Cruzamento gera tabela de contingencia correta (conferir totais)
- [ ] Heatmap renderiza com cores proporcionais a frequencia
- [ ] Heatmap limita a top 15 para nao ficar ilegivel
- [ ] Graficos de barras Plotly sao interativos (hover, zoom)
- [ ] Percentuais na tabela cruzada somam ~100% por linha
- [ ] Cruzamentos do PRD secao 4.2 funcionam (ex: TIPO_ACID x LOCAL_ACID)

---

## Fase 5: Exportacao (RF05) + Tab Analise

### Overview
Implementar exportacao de dados filtrados e cruzamentos, e melhorar tab de analise.

### Mudancas Necessarias:

#### 1. Tab Exportar

**Arquivo**: `app.py`

```python
with tab5:  # Exportar
    st.subheader("Exportar Dados")

    st.markdown(f"**Registros disponiveis para exportacao:** {len(df_filtrado):,}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Dados Filtrados")
        csv_filtrado = df_filtrado.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            label="📥 Baixar dados filtrados (CSV)",
            data=csv_filtrado,
            file_name="sinan_mg_filtrado_export.csv",
            mime="text/csv"
        )

    with col2:
        st.markdown("### Cruzamento Atual")
        st.info("Configure um cruzamento na tab 'Cruzamentos' e volte aqui para exportar.")
        # O cruzamento sera armazenado em session_state pela tab de cruzamentos
        if "tabela_cruzamento" in st.session_state:
            csv_cruz = st.session_state["tabela_cruzamento"].to_csv(encoding="utf-8-sig")
            st.download_button(
                label="📥 Baixar cruzamento (CSV)",
                data=csv_cruz,
                file_name="sinan_mg_cruzamento_export.csv",
                mime="text/csv"
            )
```

Na tab de cruzamentos, adicionar armazenamento:
```python
# Ao gerar a tabela de contingencia, salvar no session_state
st.session_state["tabela_cruzamento"] = tabela
```

#### 2. Tab Analise melhorada

```python
with tab4:  # Analise
    st.subheader("Analise dos Dados")

    # Informacoes sobre colunas
    with st.expander("Ver todas as colunas"):
        col_info = pd.DataFrame({
            "Coluna": df_filtrado.columns,
            "Tipo": df_filtrado.dtypes.astype(str).values,
            "Nao-nulos": df_filtrado.count().values,
            "Nulos": df_filtrado.isnull().sum().values
        })
        st.dataframe(col_info, use_container_width=True)

    # Valores faltantes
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
```

### Criterios de Sucesso:

#### Verificacao Automatizada:
- [x] App inicia sem erro: `streamlit run app.py --server.headless true`

#### Verificacao Manual:
- [ ] Download CSV filtrado funciona e contem dados corretos
- [ ] Download cruzamento funciona apos configurar um na tab Cruzamentos
- [ ] CSV exportado abre corretamente no Excel (encoding utf-8-sig)
- [ ] Tab Analise mostra informacoes de colunas e dados faltantes

---

## Estrategia de Testes

### Testes Manuais:
1. Iniciar app com `streamlit run app.py`
2. Verificar KPIs no topo (totais corretos)
3. Aplicar filtro: Tipo de Acidente = "Tipico" -> verificar KPIs atualizam
4. Aplicar segundo filtro: Evolucao = "Cura" -> verificar filtros combinam
5. Tab Graficos: selecionar diferentes campos, verificar graficos Plotly renderizam
6. Tab Cruzamentos: cruzar TIPO_ACID x LOCAL_ACID -> verificar tabela e heatmap
7. Tab Cruzamentos: cruzar SIT_TRAB x EVOLUCAO -> verificar totais
8. Tab Cruzamentos: marcar checkbox percentuais -> verificar soma ~100%
9. Tab Exportar: baixar dados filtrados -> abrir no Excel
10. Tab Exportar: baixar cruzamento -> abrir no Excel

### Cruzamentos do PRD a Validar (secao 4.2):
- [ ] TIPO_ACID x LOCAL_ACID
- [ ] SIT_TRAB x EVOLUCAO
- [ ] SIT_TRAB x CAT
- [ ] TERCEIRIZA x EVOLUCAO
- [ ] ID_OCUPA_N x CID_ACID
- [ ] CNAE x TIPO_ACID
- [ ] CID_ACID x CID_LESAO
- [ ] CID_LESAO x EVOLUCAO

## Consideracoes de Performance

- `@st.cache_data` para carregamento do CSV e tabelas auxiliares (carrega 1x)
- Dtype `str` no carregamento para evitar problemas com codigos que parecem numeros
- Limitar heatmaps a top 15 linhas/colunas para legibilidade e performance
- Top 20 categorias nos graficos de barras
- DataFrame total: ~20.663 registros x 54 colunas + ~15 colunas decodificadas = ~69 colunas

## Referencias

- PRD: `SINAN-mg/PRD.md`
- App atual: `SINAN-mg/app.py`
- CSV filtrado: `data/sinan_acidente_trabalho_mg_2025_filtrado.csv` (20.663 registros)
- Municipios: `data/municipios_mg_ibge.csv` (853 municipios)
- Dicionario dados: `data/DIC_DADOS_DRT_Acidente_Trabalho_grave_v5.pdf`
