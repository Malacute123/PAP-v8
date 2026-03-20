"""
Módulo SSH - Sistema de Transmissão Segura
Túneis SSH para comunicação segura
"""

from .config import ConfiguracaoSSH

# Nota: tunel.py precisa ser copiado de ssh_manager.py
# from .tunel import TunelSSH, GerenciadorTunelSSH

__all__ = [
    'ConfiguracaoSSH',
    # 'TunelSSH',
    # 'GerenciadorTunelSSH',
]
