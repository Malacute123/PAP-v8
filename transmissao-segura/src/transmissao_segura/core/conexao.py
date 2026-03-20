"""
Módulo de Gestão de Conexões
Sistema de Transmissão Segura v4.0
"""

import socket
from typing import Optional
from .config import ConfiguracaoTransmissao


class GestorConexao:
    """
    Gerencia conexões TCP para transmissão.
    
    Fornece abstração sobre sockets TCP com configurações
    adequadas para transmissão de ficheiros.
    """
    
    def __init__(self, config: ConfiguracaoTransmissao):
        """
        Inicializa o gestor de conexão.
        
        Args:
            config: Configurações de transmissão
        """
        self.config = config
        self.socket: Optional[socket.socket] = None
        self.conectado = False
    
    def conectar(self, host: str, porta: int) -> bool:
        """
        Estabelece conexão TCP.
        
        Args:
            host: Endereço do host
            porta: Porta TCP
            
        Returns:
            True se conexão bem-sucedida
        """
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.config.timeout_socket)
            self.socket.connect((host, porta))
            self.conectado = True
            return True
            
        except socket.timeout:
            self.conectado = False
            return False
        except socket.error:
            self.conectado = False
            return False
        except Exception:
            self.conectado = False
            return False
    
    def desconectar(self):
        """Fecha conexão TCP."""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            finally:
                self.socket = None
                self.conectado = False
    
    def enviar_dados(self, dados: bytes) -> bool:
        """
        Envia dados brutos pelo socket.
        
        Args:
            dados: Dados a enviar
            
        Returns:
            True se enviado com sucesso
        """
        if not self.conectado or not self.socket:
            return False
        
        try:
            self.socket.sendall(dados)
            return True
            
        except socket.timeout:
            return False
        except socket.error:
            return False
        except Exception:
            return False
    
    def receber_dados(self, tamanho: int) -> Optional[bytes]:
        """
        Recebe quantidade específica de dados.
        
        Args:
            tamanho: Número de bytes a receber
            
        Returns:
            Dados recebidos ou None se erro
        """
        if not self.conectado or not self.socket:
            return None
        
        try:
            dados = b''
            
            while len(dados) < tamanho:
                chunk_size = min(
                    self.config.buffer_recepcao,
                    tamanho - len(dados)
                )
                chunk = self.socket.recv(chunk_size)
                
                if not chunk:
                    break
                    
                dados += chunk
            
            return dados if len(dados) == tamanho else None
            
        except socket.timeout:
            return None
        except socket.error:
            return None
        except Exception:
            return None
    
    def receber_ate(self, delimitador: bytes, max_tamanho: int = 8192) -> Optional[bytes]:
        """
        Recebe dados até encontrar delimitador.
        
        Args:
            delimitador: Bytes que marcam fim dos dados
            max_tamanho: Tamanho máximo a receber
            
        Returns:
            Dados recebidos (sem delimitador) ou None
        """
        if not self.conectado or not self.socket:
            return None
        
        try:
            dados = b''
            
            while len(dados) < max_tamanho:
                chunk = self.socket.recv(1)
                if not chunk:
                    break
                
                dados += chunk
                
                if dados.endswith(delimitador):
                    return dados[:-len(delimitador)]
            
            return None
            
        except Exception:
            return None
    
    def is_conectado(self) -> bool:
        """
        Verifica se está conectado.
        
        Returns:
            True se conectado
        """
        return self.conectado and self.socket is not None
    
    def obter_info_conexao(self) -> dict:
        """
        Obtém informações da conexão atual.
        
        Returns:
            Dicionário com informações da conexão
        """
        if not self.socket:
            return {
                'conectado': False,
                'local': None,
                'remoto': None
            }
        
        try:
            local = self.socket.getsockname()
            remoto = self.socket.getpeername()
            
            return {
                'conectado': self.conectado,
                'local': f"{local[0]}:{local[1]}",
                'remoto': f"{remoto[0]}:{remoto[1]}"
            }
        except:
            return {
                'conectado': self.conectado,
                'local': None,
                'remoto': None
            }
