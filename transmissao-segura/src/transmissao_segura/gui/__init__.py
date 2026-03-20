"""
Módulo GUI - Sistema de Transmissão Segura
Interfaces gráficas para cliente e servidor
"""

from .cliente_gui import ClienteGUI, main as cliente_main
from .servidor_gui import ServidorGUI, main as servidor_main

__all__ = [
    "ClienteGUI",
    "ServidorGUI",
    "cliente_main",
    "servidor_main",
]
