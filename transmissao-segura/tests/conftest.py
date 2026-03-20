"""
Configuração do pytest
Sistema de Transmissão Segura
"""

import pytest
from pathlib import Path

@pytest.fixture
def temp_dir(tmp_path):
    """Diretório temporário para testes"""
    return tmp_path

@pytest.fixture
def sample_file(temp_dir):
    """Ficheiro de teste"""
    file_path = temp_dir / "teste.txt"
    file_path.write_text("Conteúdo de teste")
    return file_path
