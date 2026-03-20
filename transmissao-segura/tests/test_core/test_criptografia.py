"""
Testes de Criptografia
"""

import pytest
from transmissao_segura.core import CriptografiaUtils

def test_sha256():
    """Testa cálculo SHA-256"""
    dados = b"Hello World"
    hash_result = CriptografiaUtils.calcular_sha256(dados)
    
    assert len(hash_result) == 64
    assert isinstance(hash_result, str)
    
    # Hash deve ser consistente
    hash_result2 = CriptografiaUtils.calcular_sha256(dados)
    assert hash_result == hash_result2

def test_verificar_integridade():
    """Testa verificação de integridade"""
    dados = b"Test data"
    hash_correto = CriptografiaUtils.calcular_sha256(dados)
    
    # Hash correto
    assert CriptografiaUtils.verificar_integridade(dados, hash_correto) is True
    
    # Hash incorreto
    assert CriptografiaUtils.verificar_integridade(dados, "hash_errado") is False
