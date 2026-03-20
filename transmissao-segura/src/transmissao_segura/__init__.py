"""
Sistema de Transmissão Segura v4.0
Sistema profissional de transmissão de ficheiros com SSH
"""

from .core import (
    ConfiguracaoTransmissao,
    ConfiguracaoServidor,
    ConfiguracaoCliente,
)

# from .rede import ClienteTransmissao, ServidorTransmissao
from .ssh import ConfiguracaoSSH

__version__ = '4.0.0'
__author__ = 'Sistema de Transmissão Segura'

__all__ = [
    'ConfiguracaoTransmissao',
    'ConfiguracaoServidor',
    'ConfiguracaoCliente',
    'ConfiguracaoSSH',
    # 'ClienteTransmissao',
    # 'ServidorTransmissao',
]
