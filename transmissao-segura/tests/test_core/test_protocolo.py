"""
Testes do Módulo de Protocolo
"""

import pytest
from transmissao_segura.core import TipoMensagem, ProtocoloTransmissao, MetadadosFicheiro

def test_tipo_mensagem():
    """Testa enum TipoMensagem"""
    assert TipoMensagem.METADADOS.value == 1
    assert TipoMensagem.PACOTE_DADOS.value == 2
    assert TipoMensagem.CONFIRMACAO.value == 3

def test_criar_cabecalho():
    """Testa criação de cabeçalho"""
    cabecalho = ProtocoloTransmissao.criar_cabecalho(TipoMensagem.METADADOS, 100)
    assert len(cabecalho) == 13
    assert cabecalho[:4] == b'PSTS'

def test_metadados_ficheiro():
    """Testa MetadadosFicheiro"""
    meta = MetadadosFicheiro(
        nome="teste.txt",
        tamanho=1024,
        total_pacotes=2,
        hash_sha256="abc123"
    )
    assert meta.nome == "teste.txt"
    assert meta.tamanho == 1024
    
    # Test to_dict
    dict_meta = meta.to_dict()
    assert dict_meta['nome_ficheiro'] == "teste.txt"
    
    # Test from_dict
    meta2 = MetadadosFicheiro.from_dict(dict_meta)
    assert meta2.nome == meta.nome
