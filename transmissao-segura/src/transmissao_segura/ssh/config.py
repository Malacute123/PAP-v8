"""
Módulo de Configuração SSH
Sistema de Transmissão Segura v4.0
"""

from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class ConfiguracaoSSH:
    """
    Configuração para conexão SSH.
    
    Attributes:
        host: Endereço do servidor SSH
        porta: Porta SSH (padrão: 22)
        usuario: Nome de utilizador SSH
        senha: Senha para autenticação (opcional se usar chave)
        chave_privada: Caminho para chave privada SSH (opcional)
        timeout: Timeout de conexão em segundos
        keepalive_interval: Intervalo de keepalive em segundos
        auto_reconectar: Se deve reconectar automaticamente
        max_tentativas_reconexao: Máximo de tentativas de reconexão
    """
    host: str
    porta: int = 22
    usuario: str = ""
    senha: str = ""
    chave_privada: Optional[str] = None
    timeout: int = 10
    keepalive_interval: int = 30
    auto_reconectar: bool = True
    max_tentativas_reconexao: int = 3
    
    def __post_init__(self):
        """Validação após inicialização"""
        if not self.host:
            raise ValueError("Host SSH não pode estar vazio")
        
        if not 1 <= self.porta <= 65535:
            raise ValueError("Porta SSH deve estar entre 1 e 65535")
        
        if not self.usuario:
            raise ValueError("Utilizador SSH não pode estar vazio")
        
        if not self.senha and not self.chave_privada:
            raise ValueError("Deve fornecer senha ou chave privada")
        
        if self.chave_privada:
            chave_path = Path(self.chave_privada)
            if not chave_path.exists():
                raise FileNotFoundError(
                    f"Chave privada não encontrada: {self.chave_privada}"
                )
        
        if self.timeout < 1:
            raise ValueError("Timeout deve ser >= 1 segundo")
        
        if self.keepalive_interval < 1:
            raise ValueError("Intervalo de keepalive deve ser >= 1")
        
        if self.max_tentativas_reconexao < 1:
            raise ValueError("Máximo de tentativas deve ser >= 1")
    
    def to_dict(self) -> dict:
        """Converte para dicionário"""
        return {
            'host': self.host,
            'porta': self.porta,
            'usuario': self.usuario,
            'tem_senha': bool(self.senha),
            'tem_chave': bool(self.chave_privada),
            'timeout': self.timeout,
            'keepalive_interval': self.keepalive_interval,
            'auto_reconectar': self.auto_reconectar,
            'max_tentativas_reconexao': self.max_tentativas_reconexao
        }
    
    def __repr__(self) -> str:
        """Representação segura (sem credenciais)"""
        return (
            f"ConfiguracaoSSH("
            f"host='{self.host}', "
            f"porta={self.porta}, "
            f"usuario='{self.usuario}', "
            f"autenticacao={'chave' if self.chave_privada else 'senha'}"
            f")"
        )
