"""
Utilitários de Formatação
Sistema de Transmissão Segura v4.0
"""

def formatar_bytes(tamanho: int) -> str:
    """
    Formata bytes para formato legível por humanos.
    
    Args:
        tamanho: Tamanho em bytes
        
    Returns:
        String formatada (ex: "1.5 MB")
        
    Examples:
        >>> formatar_bytes(1024)
        '1.00 KB'
        >>> formatar_bytes(1536000)
        '1.46 MB'
    """
    for unidade in ['B', 'KB', 'MB', 'GB', 'TB']:
        if tamanho < 1024.0:
            return f"{tamanho:.2f} {unidade}"
        tamanho /= 1024.0
    return f"{tamanho:.2f} PB"


def formatar_tempo(segundos: float) -> str:
    """
    Formata tempo em formato legível.
    
    Args:
        segundos: Tempo em segundos
        
    Returns:
        String formatada (ex: "1m 30s")
    """
    if segundos < 60:
        return f"{segundos:.1f}s"
    elif segundos < 3600:
        minutos = int(segundos // 60)
        segs = int(segundos % 60)
        return f"{minutos}m {segs}s"
    else:
        horas = int(segundos // 3600)
        minutos = int((segundos % 3600) // 60)
        return f"{horas}h {minutos}m"


def formatar_velocidade(bytes_por_segundo: float) -> str:
    """
    Formata velocidade de transferência.
    
    Args:
        bytes_por_segundo: Bytes por segundo
        
    Returns:
        String formatada (ex: "1.5 MB/s")
    """
    return f"{formatar_bytes(int(bytes_por_segundo))}/s"
