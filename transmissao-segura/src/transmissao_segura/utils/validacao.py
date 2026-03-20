"""
Módulo de Validação
Sistema de Transmissão Segura v4.0
"""

import re
from typing import Optional


def validar_ip(ip: str) -> bool:
    """
    Valida endereço IP (IPv4).
    
    Args:
        ip: String com endereço IP
        
    Returns:
        True se IP válido
        
    Example:
        >>> validar_ip("192.168.1.1")
        True
        >>> validar_ip("256.1.1.1")
        False
    """
    padrao = r'^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$'
    match = re.match(padrao, ip)
    
    if not match:
        return False
    
    # Verificar cada octeto
    for octeto in match.groups():
        if int(octeto) > 255:
            return False
    
    return True


def validar_porta(porta: int) -> bool:
    """
    Valida número de porta TCP.
    
    Args:
        porta: Número da porta
        
    Returns:
        True se porta válida
    """
    return 1 <= porta <= 65535


def validar_hostname(hostname: str) -> bool:
    """
    Valida hostname.
    
    Args:
        hostname: Nome do host
        
    Returns:
        True se hostname válido
    """
    if not hostname or len(hostname) > 253:
        return False
    
    # Remover ponto final se existir
    if hostname.endswith('.'):
        hostname = hostname[:-1]
    
    # Padrão de hostname válido
    padrao = r'^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$'
    
    return bool(re.match(padrao, hostname))


def validar_endereco(endereco: str) -> tuple:
    """
    Valida endereço (IP ou hostname) e porta.
    
    Args:
        endereco: String no formato "host:porta"
        
    Returns:
        Tupla (valido: bool, host: str, porta: int)
        
    Example:
        >>> validar_endereco("192.168.1.1:5555")
        (True, '192.168.1.1', 5555)
        >>> validar_endereco("invalid:999999")
        (False, None, None)
    """
    try:
        if ':' not in endereco:
            return (False, None, None)
        
        partes = endereco.split(':')
        if len(partes) != 2:
            return (False, None, None)
        
        host, porta_str = partes
        porta = int(porta_str)
        
        # Validar porta
        if not validar_porta(porta):
            return (False, None, None)
        
        # Validar host (IP ou hostname)
        if not (validar_ip(host) or validar_hostname(host)):
            return (False, None, None)
        
        return (True, host, porta)
        
    except ValueError:
        return (False, None, None)


def validar_hash_sha256(hash_str: str) -> bool:
    """
    Valida string de hash SHA-256.
    
    Args:
        hash_str: String com hash
        
    Returns:
        True se válido (64 caracteres hexadecimais)
    """
    if not hash_str or len(hash_str) != 64:
        return False
    
    return bool(re.match(r'^[a-fA-F0-9]{64}$', hash_str))


def sanitizar_caminho(caminho: str) -> Optional[str]:
    """
    Sanitiza caminho de ficheiro removendo tentativas de path traversal.
    
    Args:
        caminho: Caminho a sanitizar
        
    Returns:
        Caminho sanitizado ou None se suspeito
    """
    # Não permitir path traversal
    if '..' in caminho or caminho.startswith('/'):
        return None
    
    # Remover múltiplas barras
    while '//' in caminho:
        caminho = caminho.replace('//', '/')
    
    return caminho
