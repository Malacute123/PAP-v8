"""
Módulo de Utilitários
Sistema de Transmissão Segura v4.0
"""

from .formatacao import formatar_bytes, formatar_tempo, formatar_velocidade
from .ficheiros import (
    obter_caminho_unico,
    validar_caminho_ficheiro,
    obter_tamanho_ficheiro,
    criar_diretorio_seguro,
    limpar_nome_ficheiro
)
from .validacao import (
    validar_ip,
    validar_porta,
    validar_hostname,
    validar_endereco,
    validar_hash_sha256,
    sanitizar_caminho
)

__all__ = [
    # Formatação
    'formatar_bytes',
    'formatar_tempo',
    'formatar_velocidade',
    
    # Ficheiros
    'obter_caminho_unico',
    'validar_caminho_ficheiro',
    'obter_tamanho_ficheiro',
    'criar_diretorio_seguro',
    'limpar_nome_ficheiro',
    
    # Validação
    'validar_ip',
    'validar_porta',
    'validar_hostname',
    'validar_endereco',
    'validar_hash_sha256',
    'sanitizar_caminho',
]
