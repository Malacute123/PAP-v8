"""
Módulo de Utilitários para Ficheiros
Sistema de Transmissão Segura v4.0
"""

from pathlib import Path
from typing import Optional


def obter_caminho_unico(caminho: Path) -> Path:
    """
    Obtém caminho único para ficheiro (evita sobreescrever).
    
    Se o ficheiro já existe, adiciona contador ao nome.
    
    Args:
        caminho: Caminho desejado
        
    Returns:
        Caminho único
        
    Example:
        >>> obter_caminho_unico(Path("teste.txt"))
        Path("teste.txt")
        >>> # Se teste.txt existe:
        >>> obter_caminho_unico(Path("teste.txt"))
        Path("teste_1.txt")
    """
    if not caminho.exists():
        return caminho
    
    nome_base = caminho.stem
    extensao = caminho.suffix
    diretorio = caminho.parent
    contador = 1
    
    while True:
        novo_caminho = diretorio / f"{nome_base}_{contador}{extensao}"
        if not novo_caminho.exists():
            return novo_caminho
        contador += 1


def validar_caminho_ficheiro(caminho: str) -> bool:
    """
    Valida se caminho de ficheiro é válido.
    
    Args:
        caminho: Caminho a validar
        
    Returns:
        True se válido
    """
    try:
        path = Path(caminho)
        
        # Não pode ser diretório
        if path.is_dir():
            return False
        
        # Ficheiro deve existir
        if not path.exists():
            return False
        
        # Deve ser legível
        if not path.is_file():
            return False
        
        return True
        
    except Exception:
        return False


def obter_tamanho_ficheiro(caminho: str) -> Optional[int]:
    """
    Obtém tamanho de ficheiro em bytes.
    
    Args:
        caminho: Caminho do ficheiro
        
    Returns:
        Tamanho em bytes ou None se erro
    """
    try:
        return Path(caminho).stat().st_size
    except Exception:
        return None


def criar_diretorio_seguro(caminho: Path) -> bool:
    """
    Cria diretório de forma segura.
    
    Args:
        caminho: Caminho do diretório
        
    Returns:
        True se criado ou já existe
    """
    try:
        caminho.mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False


def limpar_nome_ficheiro(nome: str) -> str:
    """
    Remove caracteres perigosos de nome de ficheiro.
    
    Args:
        nome: Nome original
        
    Returns:
        Nome limpo e seguro
    """
    # Caracteres proibidos
    proibidos = '<>:"/\\|?*'
    
    nome_limpo = nome
    for char in proibidos:
        nome_limpo = nome_limpo.replace(char, '_')
    
    # Remover espaços múltiplos
    while '  ' in nome_limpo:
        nome_limpo = nome_limpo.replace('  ', ' ')
    
    # Remover espaços nas pontas
    nome_limpo = nome_limpo.strip()
    
    # Não pode ser vazio
    if not nome_limpo:
        nome_limpo = "ficheiro_sem_nome"
    
    return nome_limpo
