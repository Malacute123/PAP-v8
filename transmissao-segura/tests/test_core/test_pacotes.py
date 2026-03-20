"""
Testes do Gestor de Pacotes
"""

import pytest
from transmissao_segura.core import GestorPacotes

def test_fragmentar():
    """Testa fragmentação de dados"""
    gestor = GestorPacotes(tamanho_pacote=1024)
    dados = b"x" * 3000
    
    pacotes = gestor.fragmentar(dados)
    assert len(pacotes) == 3
    assert len(pacotes[0]) == 1024
    assert len(pacotes[1]) == 1024
    assert len(pacotes[2]) == 952

def test_checksum():
    """Testa cálculo de checksum"""
    gestor = GestorPacotes()
    dados = b"teste"
    
    checksum1 = gestor.calcular_checksum(dados)
    checksum2 = gestor.calcular_checksum(dados)
    
    assert checksum1 == checksum2
    assert isinstance(checksum1, int)

def test_criar_pacote():
    """Testa criação de pacote"""
    gestor = GestorPacotes()
    dados = b"teste123"
    
    pacote = gestor.criar_pacote(0, dados)
    assert len(pacote) > len(dados)  # Cabeçalho + dados

def test_reconstruir():
    """Testa reconstrução de ficheiro"""
    gestor = GestorPacotes(tamanho_pacote=10)
    dados_original = b"x" * 25
    
    # Fragmentar
    pacotes_lista = gestor.fragmentar(dados_original)
    
    # Converter para dict
    pacotes_dict = {i: p for i, p in enumerate(pacotes_lista)}
    
    # Reconstruir
    dados_reconstruido = gestor.reconstruir(pacotes_dict, len(pacotes_lista))
    
    assert dados_reconstruido == dados_original
