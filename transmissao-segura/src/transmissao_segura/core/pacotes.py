"""
Módulo de Gestão de Pacotes
Sistema de Transmissão Segura v4.0
"""

import struct
import zlib
from typing import List, Dict, Optional


class GestorPacotes:
    """
    Gerencia fragmentação e reconstrução de ficheiros.
    
    Responsável por dividir ficheiros grandes em pacotes menores
    para transmissão e reconstruí-los no destino.
    """
    
    def __init__(self, tamanho_pacote: int = 8192):
        """
        Inicializa o gestor de pacotes.
        
        Args:
            tamanho_pacote: Tamanho de cada pacote em bytes (padrão: 8KB)
        """
        self.tamanho_pacote = tamanho_pacote
    
    def fragmentar(self, dados: bytes) -> List[bytes]:
        """
        Fragmenta dados em pacotes.
        
        Args:
            dados: Dados completos a fragmentar
            
        Returns:
            Lista de pacotes (bytes)
            
        Example:
            >>> gestor = GestorPacotes(tamanho_pacote=1024)
            >>> dados = b"x" * 3000
            >>> pacotes = gestor.fragmentar(dados)
            >>> len(pacotes)
            3
        """
        pacotes = []
        offset = 0
        
        while offset < len(dados):
            fim = min(offset + self.tamanho_pacote, len(dados))
            pacote = dados[offset:fim]
            pacotes.append(pacote)
            offset = fim
        
        return pacotes
    
    def calcular_checksum(self, dados: bytes) -> int:
        """
        Calcula checksum CRC32 dos dados.
        
        Args:
            dados: Dados para calcular checksum
            
        Returns:
            Checksum CRC32 como inteiro
        """
        return zlib.crc32(dados) & 0xffffffff
    
    def criar_pacote(self, id_pacote: int, dados: bytes) -> bytes:
        """
        Cria pacote com cabeçalho.
        
        Formato do pacote:
        - ID (4 bytes): Número sequencial do pacote
        - TAMANHO (4 bytes): Tamanho dos dados
        - CHECKSUM (4 bytes): CRC32 dos dados
        - DADOS (variável): Dados do pacote
        
        Args:
            id_pacote: ID sequencial do pacote
            dados: Dados a incluir no pacote
            
        Returns:
            Pacote completo com cabeçalho + dados
        """
        checksum = self.calcular_checksum(dados)
        tamanho = len(dados)
        
        # Criar cabeçalho: ID + TAMANHO + CHECKSUM
        cabecalho = struct.pack('>III', id_pacote, tamanho, checksum)
        
        return cabecalho + dados
    
    def ler_pacote(self, dados: bytes) -> Optional[Dict]:
        """
        Lê e valida dados de um pacote.
        
        Args:
            dados: Pacote completo (cabeçalho + dados)
            
        Returns:
            Dicionário com informações do pacote ou None se inválido
            {
                'id': int,
                'dados': bytes,
                'checksum': int,
                'valido': bool
            }
        """
        if len(dados) < 12:
            return None
        
        try:
            # Ler cabeçalho
            id_pacote, tamanho, checksum = struct.unpack('>III', dados[0:12])
            dados_pacote = dados[12:12+tamanho]
            
            if len(dados_pacote) != tamanho:
                return None
            
            # Validar checksum
            checksum_calculado = self.calcular_checksum(dados_pacote)
            valido = (checksum_calculado == checksum)
            
            return {
                'id': id_pacote,
                'dados': dados_pacote,
                'checksum': checksum,
                'valido': valido
            }
            
        except struct.error:
            return None
    
    def reconstruir(self, pacotes: Dict[int, bytes], total_pacotes: int) -> bytes:
        """
        Reconstrói ficheiro a partir dos pacotes.
        
        Args:
            pacotes: Dicionário {id_pacote: dados}
            total_pacotes: Número total esperado de pacotes
            
        Returns:
            Dados completos reconstruídos
            
        Raises:
            ValueError: Se pacotes estiverem faltando
        """
        ficheiro = b''
        
        for i in range(total_pacotes):
            if i not in pacotes:
                raise ValueError(f"Pacote {i} não encontrado")
            ficheiro += pacotes[i]
        
        return ficheiro
    
    def validar_integridade(self, pacotes: Dict[int, bytes], 
                           total_pacotes: int) -> tuple:
        """
        Valida integridade dos pacotes recebidos.
        
        Args:
            pacotes: Dicionário de pacotes recebidos
            total_pacotes: Total esperado
            
        Returns:
            Tupla (completo: bool, faltando: List[int])
        """
        faltando = []
        
        for i in range(total_pacotes):
            if i not in pacotes:
                faltando.append(i)
        
        return (len(faltando) == 0, faltando)
