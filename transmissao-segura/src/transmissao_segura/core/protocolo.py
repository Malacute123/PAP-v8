"""
Módulo de Protocolo de Comunicação
Sistema de Transmissão Segura v4.0
"""

import json
import struct
import socket
from enum import Enum
from typing import Optional, Tuple
from dataclasses import dataclass, asdict


class TipoMensagem(Enum):
    """Tipos de mensagens do protocolo"""
    METADADOS = 1
    PACOTE_DADOS = 2
    CONFIRMACAO = 3
    AUTENTICACAO = 4
    ERRO = 5


@dataclass
class MetadadosFicheiro:
    """Metadados de um ficheiro para transmissão"""
    nome: str
    tamanho: int
    total_pacotes: int
    hash_sha256: str
    timestamp: str = ""
    
    def to_dict(self) -> dict:
        """Converte para dicionário"""
        return {
            'nome_ficheiro': self.nome,
            'tamanho_ficheiro': self.tamanho,
            'total_pacotes': self.total_pacotes,
            'hash_sha256': self.hash_sha256,
            'timestamp': self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MetadadosFicheiro':
        """Cria instância a partir de dicionário"""
        return cls(
            nome=data['nome_ficheiro'],
            tamanho=data['tamanho_ficheiro'],
            total_pacotes=data['total_pacotes'],
            hash_sha256=data['hash_sha256'],
            timestamp=data.get('timestamp', '')
        )


class ProtocoloTransmissao:
    """
    Protocolo de comunicação entre cliente e servidor.
    
    Define o formato das mensagens e métodos para envio/recepção
    de dados estruturados através de sockets TCP.
    """
    
    VERSAO_PROTOCOLO = "4.0"
    MAGIC_NUMBER = b'PSTS'  # Protocol Secure Transmission System
    TAMANHO_CABECALHO = 13  # bytes
    
    @staticmethod
    def criar_cabecalho(tipo: TipoMensagem, tamanho_dados: int) -> bytes:
        """
        Cria cabeçalho de mensagem do protocolo.
        
        Formato do cabeçalho (13 bytes total):
        - MAGIC (4 bytes): Identificador do protocolo
        - VERSAO (4 bytes): Versão do protocolo
        - TIPO (1 byte): Tipo da mensagem
        - TAMANHO (4 bytes): Tamanho dos dados
        
        Args:
            tipo: Tipo da mensagem a enviar
            tamanho_dados: Tamanho dos dados em bytes
            
        Returns:
            Cabeçalho em bytes
        """
        versao_num = int(ProtocoloTransmissao.VERSAO_PROTOCOLO.replace('.', ''))
        versao = struct.pack('>I', versao_num)
        tipo_byte = struct.pack('B', tipo.value)
        tamanho = struct.pack('>I', tamanho_dados)
        
        return ProtocoloTransmissao.MAGIC_NUMBER + versao + tipo_byte + tamanho
    
    @staticmethod
    def _receber_exato(socket_conn: socket.socket, n: int) -> Optional[bytes]:
        """
        Recebe exatamente n bytes do socket, mesmo que cheguem fragmentados.
        Necessário para funcionar corretamente através de túneis SSH.
        
        Args:
            socket_conn: Socket TCP conectado
            n: Número exato de bytes a receber
            
        Returns:
            Bytes recebidos ou None se a conexão fechar antes
        """
        dados = b''
        while len(dados) < n:
            chunk = socket_conn.recv(n - len(dados))
            if not chunk:
                return None  # Conexão fechada
            dados += chunk
        return dados

    @staticmethod
    def ler_cabecalho(socket_conn: socket.socket) -> Optional[Tuple[TipoMensagem, int]]:
        """
        Lê e valida cabeçalho de mensagem.
        
        Args:
            socket_conn: Socket TCP conectado
            
        Returns:
            Tupla (tipo_mensagem, tamanho_dados) ou None se inválido
        """
        try:
            # Usar _receber_exato para garantir leitura completa mesmo via túnel SSH
            cabecalho = ProtocoloTransmissao._receber_exato(
                socket_conn, ProtocoloTransmissao.TAMANHO_CABECALHO
            )
            
            if not cabecalho or len(cabecalho) < ProtocoloTransmissao.TAMANHO_CABECALHO:
                return None
            
            # Validar magic number
            magic = cabecalho[0:4]
            if magic != ProtocoloTransmissao.MAGIC_NUMBER:
                return None
            
            # Extrair tipo e tamanho
            tipo_valor = struct.unpack('B', cabecalho[8:9])[0]
            tipo = TipoMensagem(tipo_valor)
            tamanho = struct.unpack('>I', cabecalho[9:13])[0]
            
            return (tipo, tamanho)
            
        except (struct.error, ValueError):
            return None
        except Exception:
            return None
    
    @staticmethod
    def enviar_json(socket_conn: socket.socket, tipo: TipoMensagem, dados: dict):
        """
        Envia dados JSON com cabeçalho do protocolo.
        
        Args:
            socket_conn: Socket TCP conectado
            tipo: Tipo da mensagem
            dados: Dicionário com dados a enviar
            
        Raises:
            socket.error: Se falha no envio
        """
        dados_json = json.dumps(dados).encode('utf-8')
        cabecalho = ProtocoloTransmissao.criar_cabecalho(tipo, len(dados_json))
        
        socket_conn.send(cabecalho)
        socket_conn.send(dados_json)
    
    @staticmethod
    def receber_json(socket_conn: socket.socket) -> Optional[Tuple[TipoMensagem, dict]]:
        """
        Recebe dados JSON com cabeçalho do protocolo.
        
        Args:
            socket_conn: Socket TCP conectado
            
        Returns:
            Tupla (tipo_mensagem, dados) ou None se erro
        """
        resultado = ProtocoloTransmissao.ler_cabecalho(socket_conn)
        if not resultado:
            return None
        
        tipo, tamanho = resultado
        
        try:
            # Usar _receber_exato para garantir leitura completa mesmo via túnel SSH
            # (os dados podem chegar fragmentados quando passam pelo túnel)
            dados_json = ProtocoloTransmissao._receber_exato(socket_conn, tamanho)
            if not dados_json:
                return None
                
            dados = json.loads(dados_json.decode('utf-8'))
            return (tipo, dados)
            
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None
        except Exception:
            return None