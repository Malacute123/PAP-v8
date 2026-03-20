"""
Módulo de Logging
Sistema de Transmissão Segura v4.0
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Optional


class LoggerTransmissao:
    """
    Sistema de logging para transmissão.
    
    Fornece logging estruturado com níveis e formatação
    adequada para o sistema de transmissão.
    """
    
    def __init__(self, nome: str, nivel: int = logging.INFO,
                 ficheiro_log: Optional[str] = None):
        """
        Inicializa o logger.
        
        Args:
            nome: Nome do logger (ex: "Cliente", "Servidor")
            nivel: Nível de logging
            ficheiro_log: Caminho opcional para ficheiro de log
        """
        self.logger = logging.getLogger(nome)
        self.logger.setLevel(nivel)
        
        # Limpar handlers existentes
        self.logger.handlers.clear()
        
        # Formato
        formatter = logging.Formatter(
            '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler para console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(nivel)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Handler para ficheiro (opcional)
        if ficheiro_log:
            # Criar diretório se não existe
            Path(ficheiro_log).parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(
                ficheiro_log,
                encoding='utf-8'
            )
            file_handler.setLevel(nivel)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def debug(self, msg: str):
        """Log de debug"""
        self.logger.debug(msg)
    
    def info(self, msg: str):
        """Log informativo"""
        self.logger.info(msg)
    
    def warning(self, msg: str):
        """Log de aviso"""
        self.logger.warning(msg)
    
    def error(self, msg: str):
        """Log de erro"""
        self.logger.error(msg)
    
    def critical(self, msg: str):
        """Log crítico"""
        self.logger.critical(msg)
    
    def success(self, msg: str):
        """Log de sucesso (info com marcador)"""
        self.logger.info(f"✓ {msg}")
    
    def set_nivel(self, nivel: int):
        """
        Define nível de logging.
        
        Args:
            nivel: Nível (logging.DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.logger.setLevel(nivel)
        for handler in self.logger.handlers:
            handler.setLevel(nivel)


def criar_logger_ficheiro(nome: str, dir_logs: str = "data/logs") -> LoggerTransmissao:
    """
    Cria logger com ficheiro automático.
    
    Args:
        nome: Nome do logger
        dir_logs: Diretório para logs
        
    Returns:
        Logger configurado
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ficheiro_log = Path(dir_logs) / f"{nome.lower()}_{timestamp}.log"
    
    return LoggerTransmissao(
        nome=nome,
        nivel=logging.INFO,
        ficheiro_log=str(ficheiro_log)
    )
