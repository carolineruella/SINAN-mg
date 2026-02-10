# PRD - Painel de Acidentes de Trabalho em Minas Gerais

## 1. Visao Geral

### 1.1 Produto
Dashboard interativo para analise epidemiologica de acidentes de trabalho graves no estado de Minas Gerais, com base nos dados do SINAN (Sistema de Informacao de Agravos de Notificacao).

### 1.2 Objetivo
Permitir a visualizacao, filtragem e cruzamento de dados de acidentes de trabalho notificados em MG, facilitando a analise por profissionais de saude, pesquisadores e gestores publicos.

### 1.3 Fonte de Dados
- **Sistema:** SINAN NET - Versao 5.0
- **Agravo:** DRT - Acidente de Trabalho Grave (codigo ACGR)
- **UF:** Minas Gerais (codigo IBGE: 31)
- **Periodo atual:** 2025
- **Volume:** ~20.663 registros (com CNAE preenchido)
- **Origem:** DATASUS / Ministerio da Saude, via biblioteca PySUS

---

## 2. Dicionario de Dados - Campos Principais

Os campos abaixo sao os campos-alvo para cruzamento e analise. As definicoes vem dos dicionarios oficiais:
- `DIC_DADOS_NET---Notificao-Individual_rev.pdf` (Notificacao Individual)
- `DIC_DADOS_DRT_Acidente_Trabalho_grave_v5.pdf` (Acidente de Trabalho Grave)

### 2.1 CAT (Campo 68)
**Nome:** Foi emitida a Comunicacao de Acidente no Trabalho - CAT

| Atributo | Valor |
|---|---|
| Campo DBF | `CAT` |
| Campo interno | `tp_comunicacao` |
| Tipo | varchar2(1) |
| Caracteristica | **Campo Obrigatorio** |

**Categorias:**

| Codigo | Descricao |
|---|---|
| 1 | Sim |
| 2 | Nao |
| 3 | Nao se aplica |
| 9 | Ignorado |

**Regra de negocio:** A CAT e o documento oficial que notifica o INSS sobre o acidente de trabalho. E habilitada quando EVOLUCAO <> 5 e <> 6.

---

### 2.2 EVOLUCAO (Campo 66)
**Nome:** Evolucao do caso

| Atributo | Valor |
|---|---|
| Campo DBF | `EVOLUCAO` |
| Campo interno | `tp_evolucao_caso` |
| Tipo | varchar2(1) |
| Caracteristica | **Campo Essencial** |

**Categorias:**

| Codigo | Descricao |
|---|---|
| 1 | Cura |
| 2 | Incapacidade temporaria |
| 3 | Incapacidade parcial permanente |
| 4 | Incapacidade total permanente |
| 5 | Obito por acidente de trabalho grave |
| 6 | Obito por outras causas |
| 7 | Outro |
| 9 | Ignorado |

**Regras de negocio:**
- Se EVOLUCAO = 5 ou 6 --> habilita campo DT_OBITO (campo 67)
- Se EVOLUCAO <> 5 e <> 6 --> pula para campo CAT (campo 68)

---

### 2.3 TIPO_ACID (Campo 55)
**Nome:** Tipo de Acidente

| Atributo | Valor |
|---|---|
| Campo DBF | `TIPO_ACID` |
| Campo interno | `tp_acidente` |
| Tipo | varchar2(1) |
| Caracteristica | **Campo Essencial** |

**Categorias:**

| Codigo | Descricao |
|---|---|
| 1 | Tipico - atividade especifica realizada no trabalho |
| 2 | Trajeto - acidente ocorrido no trajeto do trabalho |
| 9 | Ignorado |

---

### 2.4 TERCEIRIZA (Campo 46)
**Nome:** O empregador e empresa Terceirizada

| Atributo | Valor |
|---|---|
| Campo DBF | `TERCEIRIZA` |
| Campo interno | `tp_empresa_terceirizada` |
| Tipo | varchar2(1) |

**Categorias:**

| Codigo | Descricao |
|---|---|
| 1 | Sim |
| 2 | Nao |
| 3 | Nao se aplica |
| 9 | Ignorado |

**Regras de negocio:**
- Se TERCEIRIZA = 1 (Sim) --> habilita campos 47-49:
  - `CNAE_PRIN` (CNAE da empresa principal)
  - CNPJ da empresa principal
  - Razao Social da empresa principal
- Se TERCEIRIZA = 2, 3 ou 9 --> pula para campo 50 (Hora do Acidente)

---

### 2.5 LOCAL_ACID (Campo 34)
**Nome:** Local onde ocorreu o acidente

| Atributo | Valor |
|---|---|
| Campo DBF | `LOCAL_ACID` |
| Campo interno | `tp_local_acidente` |
| Tipo | varchar(1) |
| Caracteristica | **Campo Obrigatorio** |

**Categorias:**

| Codigo | Descricao |
|---|---|
| 1 | Instalacoes do Contratante |
| 2 | Via Publica |
| 3 | Instalacoes de terceiros |
| 4 | Domicilio proprio |
| 9 | Ignorado |

---

### 2.6 SIT_TRAB (Campo 32)
**Nome:** Situacao no mercado de trabalho

| Atributo | Valor |
|---|---|
| Campo DBF | `SIT_TRAB` |
| Campo interno | `tp_mercado_trabalho` |
| Tipo | varchar2(2) |
| Caracteristica | **Campo Essencial** |

**Categorias:**

| Codigo | Descricao |
|---|---|
| 01 | Empregado registrado com carteira assinada |
| 02 | Empregado nao registrado |
| 03 | Autonomo / conta propria |
| 04 | Servidor publico estatutario |
| 05 | Servidor publico celetista |
| 06 | Aposentado |
| 07 | Desempregado |
| 08 | Trabalho temporario |
| 09 | Cooperativado |
| 10 | Trabalhador avulso |
| 11 | Empregador |
| 12 | Outros |
| 99 | Ignorado |

---

### 2.7 ID_OCUPA_N (Campo 31)
**Nome:** Ocupacao

| Atributo | Valor |
|---|---|
| Campo DBF | `ID_OCUPA_N` |
| Campo interno | `co_cbo_ocupacao` |
| Tipo | varchar2(6) |
| Caracteristica | **Campo Obrigatorio** |

**Categorias:** Codigo CBO (Classificacao Brasileira de Ocupacoes) com 6 digitos, conforme tabela do Ministerio do Trabalho.

**Exemplos encontrados no CSV:**

| Codigo CBO | Familia ocupacional |
|---|---|
| 621005 | Trabalhadores na exploracao agropecuaria |
| 715615 | Trabalhadores de estruturas de alvenaria |
| 239415 | Professores de educacao especial |
| 763015 | Trabalhadores de confeccao de roupas |
| 622020 | Trabalhadores agricolas |
| 724440 | Caldeireiros |
| 523110 | Motoristas de veiculos de carga |
| 862150 | Trabalhadores de mineracao |

---

## 3. Campos Complementares - Fontes Externas

### 3.1 CID-10 (Classificacao Internacional de Doencas)

Presente no CSV em dois campos:

| Campo DBF | Nro | Descricao | Capitulo CID-10 | Tipo |
|---|---|---|---|---|
| `CID_ACID` | 54 | Codigo da Causa do Acidente | Cap. XX (V01-Y98) - Causas externas | Campo Obrigatorio |
| `CID_LESAO` | 64 | Diagnostico da lesao | Cap. XIX (S00-T98) - Lesoes | Campo Obrigatorio |

**CID_ACID - Principais grupos (Cap. XX):**

| Faixa | Descricao |
|---|---|
| V01-V99 | Acidentes de transporte |
| W00-W19 | Quedas |
| W20-W49 | Exposicao a forcas mecanicas inanimadas |
| W50-W64 | Exposicao a forcas mecanicas animadas |
| W65-W74 | Afogamento e submersao acidentais |
| X00-X09 | Exposicao a fumaca, fogo e chamas |
| X10-X19 | Contato com fonte de calor e substancias quentes |
| X40-X49 | Envenenamento acidental |
| X58-X59 | Exposicao acidental a outros fatores |
| Y10-Y34 | Eventos de intencao indeterminada |
| Y85-Y98 | Sequelas e fatores suplementares |

**CID_LESAO - Principais grupos (Cap. XIX):**

| Faixa | Descricao |
|---|---|
| S00-S09 | Traumatismos da cabeca |
| S10-S19 | Traumatismos do pescoco |
| S20-S29 | Traumatismos do torax |
| S30-S39 | Traumatismos do abdome |
| S40-S49 | Traumatismos do ombro e braco |
| S50-S59 | Traumatismos do cotovelo e antebraco |
| S60-S69 | Traumatismos do punho e mao |
| S70-S79 | Traumatismos do quadril e coxa |
| S80-S89 | Traumatismos do joelho e perna |
| S90-S99 | Traumatismos do tornozelo e pe |
| T00-T07 | Traumatismos multiplas regioes |
| T15-T19 | Efeitos de corpo estranho |
| T20-T32 | Queimaduras e corrosoes |

**Fonte para download:**
- DATASUS: `http://www2.datasus.gov.br/cid10/V2008/download.htm`
- Arquivo: `CID10CSV.ZIP` (~297 KB) contendo:
  - `CID-10-CAPITULOS.CSV`
  - `CID-10-GRUPOS.CSV`
  - `CID-10-CATEGORIAS.CSV` (codigos de 3 caracteres)
  - `CID-10-SUBCATEGORIAS.CSV` (codigos de 4 caracteres)
- Formato: separador `;`, encoding ISO-8859-1
- Alternativa (GitHub): `https://github.com/cleytonferrari/CidDataSus`

---

### 3.2 CNAE (Classificacao Nacional de Atividades Economicas)

Presente no CSV em dois campos:

| Campo DBF | Nro | Descricao | Caracteristica |
|---|---|---|---|
| `CNAE` | 37 | CNAE da empresa Contratante | Campo Essencial |
| `CNAE_PRIN` | 47 | CNAE da empresa Principal (terceirizada) | Habilitado se TERCEIRIZA = 1 |

**Estrutura da CNAE 2.0:**

| Nivel | Digitos | Quantidade |
|---|---|---|
| Secoes | Letras A-U | 21 |
| Divisoes | 2 digitos | 87 |
| Grupos | 3 digitos | 285 |
| Classes | 4 digitos + DV | 673 |
| Subclasses | 7 digitos | 1.301 |

**Exemplos encontrados no CSV:**

| Codigo | Divisao CNAE (2 primeiros digitos) |
|---|---|
| 5126 | Comercio atacadista de generos alimenticios |
| 40142 | Producao e distribuicao de gas |
| 85996 | Educacao |
| 18120 | Impressao |
| 1619 | Desdobramento de madeira |
| 80993 | Atividades de vigilancia e seguranca |
| 28320 | Fabricacao de equipamentos |

**Fonte para download:**
- IBGE/CONCLA: `https://concla.ibge.gov.br/classificacoes/download-concla.html`
- Formato: Excel (.xls / .xlsx)
- Busca online: `https://concla.ibge.gov.br/busca-online-cnae.html`

---

## 4. Relacoes e Cruzamentos entre Campos

### 4.1 Diagrama de Dependencias

```
SIT_TRAB (vinculo)
    |
    v
ID_OCUPA_N (CBO) -----> CNAE (atividade economica da empresa)
    |                        |
    |                        v
    |                   TERCEIRIZA
    |                   |        |
    |              = 1 (Sim)   = 2,3,9
    |                   |        |
    |              CNAE_PRIN    (pula)
    |
    v
LOCAL_ACID (onde) -----> TIPO_ACID (tipico/trajeto)
    |                        |
    v                        v
CID_ACID (causa V01-Y98)   CID_LESAO (lesao S00-T98)
                                |
                                v
                           EVOLUCAO (desfecho)
                           |            |
                      = 5 ou 6      <> 5 e <> 6
                           |            |
                      DT_OBITO        CAT
```

### 4.2 Cruzamentos Analiticos Relevantes

| Cruzamento | Pergunta que responde |
|---|---|
| TIPO_ACID x LOCAL_ACID | Acidentes tipicos ocorrem mais nas instalacoes? Trajeto ocorre mais em via publica? |
| TIPO_ACID x CID_ACID | Quais causas externas predominam em acidentes tipicos vs trajeto? |
| SIT_TRAB x EVOLUCAO | Trabalhadores informais tem pior evolucao clinica? |
| SIT_TRAB x CAT | Trabalhadores com carteira assinada emitem mais CAT? |
| TERCEIRIZA x EVOLUCAO | Terceirizados tem mais acidentes graves? |
| TERCEIRIZA x LOCAL_ACID | Terceirizados se acidentam mais em instalacoes de terceiros? |
| ID_OCUPA_N x CID_ACID | Quais ocupacoes tem mais acidentes com maquinaria? Quais tem mais quedas? |
| ID_OCUPA_N x EVOLUCAO | Quais ocupacoes tem maior taxa de incapacidade permanente ou obito? |
| CNAE x TIPO_ACID | Quais setores economicos tem mais acidentes de trajeto? |
| CNAE x EVOLUCAO | Quais setores economicos tem piores desfechos? |
| CID_ACID x CID_LESAO | Quais causas externas geram quais tipos de lesao? |
| CID_LESAO x EVOLUCAO | Quais lesoes levam mais a incapacidade permanente? |
| LOCAL_ACID x EVOLUCAO | Acidentes em via publica sao mais graves? |
| CAT x SIT_TRAB | Qual a taxa de emissao de CAT por tipo de vinculo? |

---

## 5. Estrutura do CSV

### 5.1 Colunas Disponiveis (56 colunas)

**Dados Gerais da Notificacao:**
`TP_NOT`, `ID_AGRAVO`, `DT_NOTIFIC`, `SEM_NOT`, `NU_ANO`, `SG_UF_NOT`, `ID_MUNICIP`, `ID_REGIONA`, `ID_UNIDADE`

**Dados do Acidente:**
`DT_ACID`, `SEM_ACID`, `HORA_ACID`, `MIN_ACID`, `HORA_JOR`, `MIN_JOR`

**Dados do Trabalhador:**
`ANO_NASC`, `NU_IDADE_N`, `CS_SEXO`, `CS_GESTANT`, `CS_RACA`, `CS_ESCOL_N`, `SG_UF`, `ID_MN_RESI`, `ID_RG_RESI`, `ID_PAIS`

**Dados do Trabalho:**
`ID_OCUPA_N`, `SIT_TRAB`, `NUTEMPO`, `TPTEMPO`, `CNAE`, `UF_EMP`, `MUN_EMP`, `TERCEIRIZA`, `CNAE_PRIN`

**Dados do Acidente (detalhes):**
`LOCAL_ACID`, `UF_ACID`, `MUN_ACID`, `CID_ACID`, `TIPO_ACID`, `MAIS_TRAB`, `NU_TRAB`

**Atendimento:**
`ATENDE_MED`, `DT_ATENDE`, `UF_ATENDE`, `MUN_ATENDE`, `UNI_ATENDE`

**Lesao e Desfecho:**
`PART_CORP1`, `PART_CORP2`, `PART_CORP3`, `CID_LESAO`, `REGIME`, `EVOLUCAO`, `DT_OBITO`, `CAT`

**Campos adicionados (enriquecimento geografico):**
`NM_MUN_ACID`, `MICRO_MUN_ACID`, `MESO_MUN_ACID`

---

## 6. Arquitetura Atual

### 6.1 Componentes Existentes

| Arquivo | Funcao |
|---|---|
| `app.py` | App Streamlit - download via PySUS, visualizacao, filtros e graficos |
| `filtrar_dados.py` | Script de filtragem - remove registros sem CNAE |
| `data/sinan_acidente_trabalho_mg_2025.csv` | CSV bruto baixado do DATASUS |
| `data/sinan_acidente_trabalho_mg_2025_filtrado.csv` | CSV filtrado (20.663 registros com CNAE) |
| `data/municipios_mg_ibge.csv` | Tabela auxiliar de municipios de MG |
| `data/DIC_DADOS_DRT_Acidente_Trabalho_grave_v5.pdf` | Dicionario de dados do agravo |

### 6.2 Fluxo Atual

```
DATASUS (PySUS) --> app.py (download + filtro UF=31) --> CSV bruto
                                                            |
                                                            v
                                                   filtrar_dados.py
                                                   (remove sem CNAE)
                                                            |
                                                            v
                                                    CSV filtrado
                                                            |
                                                            v
                                                   app.py (Streamlit)
                                                   - Visualizacao
                                                   - Filtros
                                                   - Graficos basicos
```

---

## 7. Tabelas Auxiliares Necessarias

Para decodificar os campos codificados no CSV, as seguintes tabelas externas sao necessarias:

| Tabela | Campo(s) que decodifica | Fonte | Formato |
|---|---|---|---|
| CID-10 Categorias | `CID_ACID`, `CID_LESAO` | DATASUS | CSV (ZIP) |
| CID-10 Subcategorias | `CID_ACID`, `CID_LESAO` | DATASUS | CSV (ZIP) |
| CNAE 2.0 | `CNAE`, `CNAE_PRIN` | IBGE/CONCLA | Excel |
| CBO 2002 | `ID_OCUPA_N` | Ministerio do Trabalho | - |
| Municipios IBGE | `ID_MUNICIP`, `MUN_ACID`, `MUN_EMP` | IBGE | CSV (ja presente) |

**URLs de download:**

| Tabela | URL |
|---|---|
| CID-10 | http://www2.datasus.gov.br/cid10/V2008/download.htm |
| CNAE | https://concla.ibge.gov.br/classificacoes/download-concla.html |
| CBO | http://www.mtecbo.gov.br |
| Municipios | https://www.ibge.gov.br/explica/codigos-dos-municipios.php |

---

## 8. Requisitos Funcionais

### RF01 - Decodificacao de campos
O sistema deve traduzir codigos numericos em descricoes legiveis usando as tabelas auxiliares (CID-10, CNAE, CBO, Municipios).

### RF02 - Cruzamento de variaveis
O sistema deve permitir cruzamento entre quaisquer dois campos categoricos, gerando tabelas de contingencia e visualizacoes.

### RF03 - Filtros combinados
O sistema deve permitir filtragem simultanea por multiplos campos (ex: SIT_TRAB = 01 AND TIPO_ACID = 1 AND EVOLUCAO = 1).

### RF04 - Visualizacoes
O sistema deve gerar:
- Graficos de barras para distribuicao de frequencias
- Tabelas cruzadas (pivot) para cruzamento de variaveis
- Mapa de calor para correlacoes entre campos categoricos
- Indicadores resumo (KPIs) por campo

### RF05 - Exportacao
O sistema deve permitir exportar os resultados filtrados e cruzamentos em CSV.

---

## 9. Glossario

| Sigla | Significado |
|---|---|
| SINAN | Sistema de Informacao de Agravos de Notificacao |
| CAT | Comunicacao de Acidente de Trabalho |
| CID-10 | Classificacao Internacional de Doencas, 10a revisao |
| CNAE | Classificacao Nacional de Atividades Economicas |
| CBO | Classificacao Brasileira de Ocupacoes |
| DRT | Diretoria Regional do Trabalho |
| DATASUS | Departamento de Informatica do SUS |
| IBGE | Instituto Brasileiro de Geografia e Estatistica |
| INSS | Instituto Nacional do Seguro Social |
| MG | Minas Gerais |
| UF | Unidade da Federacao |
| DBF | Formato de banco de dados (dBASE) |
