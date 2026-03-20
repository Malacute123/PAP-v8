"""
Módulo de Configuração
Sistema de Transmissão Segura v4.0
"""

from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class ConfiguracaoTransmissao:
    """
    Configurações gerais do sistema de transmissão.
    
    Attributes:
        tamanho_pacote: Tamanho de cada pacote em bytes (padrão: 8KB)
        timeout_socket: Timeout para operações de socket em segundos
        max_tentativas: Número máximo de tentativas de reconexão
        buffer_recepcao: Tamanho do buffer de recepção em bytes
    """
    tamanho_pacote: int = 8192  # 8 KB
    timeout_socket: int = 30
    max_tentativas: int = 3
    buffer_recepcao: int = 4096
    
    def __post_init__(self):
        """Validação após inicialização"""
        if self.tamanho_pacote < 1024:
            raise ValueError("Tamanho do pacote deve ser >= 1024 bytes")
        if self.timeout_socket < 1:
            raise ValueError("Timeout deve ser >= 1 segundo")
        if self.max_tentativas < 1:
            raise ValueError("Máximo de tentativas deve ser >= 1")


@dataclass
class ConfiguracaoServidor:
    """
    Configurações específicas do servidor.
    
    Attributes:
        host: Endereço IP para bind (0.0.0.0 para todas as interfaces)
        porta: Porta TCP para escutar
        max_conexoes: Número máximo de conexões simultâneas
        dir_recebidos: Diretório para salvar ficheiros recebidos
        dir_logs: Diretório para logs
    """
    host: str = '0.0.0.0'
    porta: int = 5555
    max_conexoes: int = 10
    dir_recebidos: Path = Path("data/recebidos")
    dir_logs: Path = Path("data/logs")
    
    def __post_init__(self):
        """Validação e criação de diretórios"""
        if not 1 <= self.porta <= 65535:
            raise ValueError("Porta deve estar entre 1 e 65535")
        if self.max_conexoes < 1:
            raise ValueError("Máximo de conexões deve ser >= 1")
        
        # Criar diretórios se não existirem
        self.dir_recebidos.mkdir(parents=True, exist_ok=True)
        self.dir_logs.mkdir(parents=True, exist_ok=True)


@dataclass
class ConfiguracaoCliente:
    """
    Configurações específicas do cliente.
    
    Attributes:
        host_servidor: Endereço do servidor
        porta_servidor: Porta do servidor
        usar_ssh: Se deve usar túnel SSH
    """
    host_servidor: str = 'localhost'
    porta_servidor: int = 5555
    usar_ssh: bool = False
    
    def __post_init__(self):
        """Validação"""
        if not 1 <= self.porta_servidor <= 65535:
            raise ValueError("Porta deve estar entre 1 e 65535")
        if not self.host_servidor:
            raise ValueError("Host do servidor não pode estar vazio")
