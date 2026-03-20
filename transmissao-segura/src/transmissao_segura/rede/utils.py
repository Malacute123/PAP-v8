"""
Utilitários de Rede
Sistema de Transmissão Segura v4.0
"""

import socket


def obter_ip_local() -> str:
    """
    Obtém IP local da máquina.
    
    Returns:
        Endereço IP local como string
        
    Example:
        >>> ip = obter_ip_local()
        >>> print(ip)
        '192.168.1.100'
    """
    try:
        # Conectar a servidor externo para descobrir IP local
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def verificar_porta_disponivel(porta: int, host: str = '0.0.0.0') -> bool:
    """
    Verifica se porta está disponível.
    
    Args:
        porta: Número da porta
        host: Host para testar
        
    Returns:
        True se porta está livre
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, porta))
        s.close()
        return True
    except socket.error:
        return False


def obter_hostname() -> str:
    """
    Obtém hostname da máquina.
    
    Returns:
        Hostname como string
    """
    try:
        return socket.gethostname()
    except Exception:
        return "localhost"
