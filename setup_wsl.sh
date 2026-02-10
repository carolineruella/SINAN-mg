#!/usr/bin/env bash
# ============================================================================
# Setup do ambiente PySUS no WSL
#
# Uso:
#   chmod +x setup_wsl.sh
#   ./setup_wsl.sh
#
# Pre-requisito: WSL com Ubuntu instalado
# ============================================================================

set -euo pipefail

echo "============================================"
echo " Setup PySUS no WSL"
echo "============================================"
echo ""

# 1. Atualizar pacotes do sistema
echo "[1/5] Atualizando pacotes do sistema..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3 python3-pip python3-venv build-essential

# 2. Criar venv
VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "[2/5] Criando ambiente virtual ($VENV_DIR)..."
    python3 -m venv "$VENV_DIR"
else
    echo "[2/5] Ambiente virtual ja existe ($VENV_DIR)"
fi

# 3. Ativar venv
echo "[3/5] Ativando ambiente virtual..."
source "$VENV_DIR/bin/activate"

# 4. Instalar dependencias Python
echo "[4/5] Instalando dependencias Python..."
pip install --upgrade pip -q
pip install pysus streamlit pandas pyarrow -q

# 5. Verificar instalacao
echo "[5/5] Verificando instalacao..."
python3 -c "from pysus.online_data.SINAN import SINAN; print('PySUS OK')"
python3 -c "import streamlit; print(f'Streamlit {streamlit.__version__} OK')"

echo ""
echo "============================================"
echo " Setup concluido com sucesso!"
echo "============================================"
echo ""
echo " Para iniciar o app de download:"
echo ""
echo "   source $VENV_DIR/bin/activate"
echo "   streamlit run baixar_dados.py"
echo ""
echo " O app vai abrir no navegador Windows automaticamente."
echo "============================================"
