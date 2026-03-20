"""
Módulo Core - Sistema de Transmissão Segura
Contém as funcionalidades centrais do sistema
"""

from .protocolo import (
    TipoMensagem,
    MetadadosFicheiro,
    ProtocoloTransmissao
)

from .config import (
    ConfiguracaoTransmissao,
    ConfiguracaoServidor,
    ConfiguracaoCliente
)

from .pacotes import GestorPacotes
from .criptografia import CriptografiaUtils
from .conexao import GestorConexao
from .logger import LoggerTransmissao, criar_logger_ficheiro

__all__ = [
    # Protocolo
    'TipoMensagem',
    'MetadadosFicheiro',
    'ProtocoloTransmissao',
    
    # Configuração
    'ConfiguracaoTransmissao',
    'ConfiguracaoServidor',
    'ConfiguracaoCliente',
    
    # Gestores
    'GestorPacotes',
    'CriptografiaUtils',
    'GestorConexao',
    
    # Logging
    'LoggerTransmissao',
    'criar_logger_ficheiro',
]

__version__ = '4.0.0'
