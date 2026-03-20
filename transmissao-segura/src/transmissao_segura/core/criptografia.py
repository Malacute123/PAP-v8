"""
Módulo de Criptografia e Hash
Sistema de Transmissão Segura v4.0
"""

import hashlib


class CriptografiaUtils:
    """
    Utilitários de criptografia e hash.
    
    Fornece métodos para calcular hashes e verificar integridade
    de dados transmitidos.
    """
    
    @staticmethod
    def calcular_sha256(dados: bytes) -> str:
        """
        Calcula hash SHA-256 dos dados.
        
        Args:
            dados: Dados para calcular hash
            
        Returns:
            Hash SHA-256 em formato hexadecimal
            
        Example:
            >>> dados = b"Hello World"
            >>> hash_result = CriptografiaUtils.calcular_sha256(dados)
            >>> len(hash_result)
            64
        """
        return hashlib.sha256(dados).hexdigest()
    
    @staticmethod
    def calcular_md5(dados: bytes) -> str:
        """
        Calcula hash MD5 dos dados.
        
        Args:
            dados: Dados para calcular hash
            
        Returns:
            Hash MD5 em formato hexadecimal
            
        Note:
            MD5 não é recomendado para segurança, apenas para checksums rápidos
        """
        return hashlib.md5(dados).hexdigest()
    
    @staticmethod
    def calcular_sha512(dados: bytes) -> str:
        """
        Calcula hash SHA-512 dos dados.
        
        Args:
            dados: Dados para calcular hash
            
        Returns:
            Hash SHA-512 em formato hexadecimal
        """
        return hashlib.sha512(dados).hexdigest()
    
    @staticmethod
    def verificar_integridade(dados: bytes, hash_esperado: str, 
                            algoritmo: str = 'sha256') -> bool:
        """
        Verifica integridade dos dados comparando hashes.
        
        Args:
            dados: Dados a verificar
            hash_esperado: Hash esperado em hexadecimal
            algoritmo: Algoritmo de hash ('sha256', 'md5', 'sha512')
            
        Returns:
            True se hashes correspondem, False caso contrário
            
        Example:
            >>> dados = b"Test data"
            >>> hash_original = CriptografiaUtils.calcular_sha256(dados)
            >>> CriptografiaUtils.verificar_integridade(dados, hash_original)
            True
        """
        if algoritmo == 'sha256':
            hash_calculado = CriptografiaUtils.calcular_sha256(dados)
        elif algoritmo == 'md5':
            hash_calculado = CriptografiaUtils.calcular_md5(dados)
        elif algoritmo == 'sha512':
            hash_calculado = CriptografiaUtils.calcular_sha512(dados)
        else:
            raise ValueError(f"Algoritmo '{algoritmo}' não suportado")
        
        return hash_calculado.lower() == hash_esperado.lower()
    
    @staticmethod
    def calcular_hash_ficheiro(caminho_ficheiro: str, 
                               algoritmo: str = 'sha256') -> str:
        """
        Calcula hash de um ficheiro.
        
        Lê o ficheiro em chunks para economizar memória.
        
        Args:
            caminho_ficheiro: Caminho do ficheiro
            algoritmo: Algoritmo de hash
            
        Returns:
            Hash em formato hexadecimal
            
        Raises:
            FileNotFoundError: Se ficheiro não existe
        """
        if algoritmo == 'sha256':
            hash_obj = hashlib.sha256()
        elif algoritmo == 'md5':
            hash_obj = hashlib.md5()
        elif algoritmo == 'sha512':
            hash_obj = hashlib.sha512()
        else:
            raise ValueError(f"Algoritmo '{algoritmo}' não suportado")
        
        with open(caminho_ficheiro, 'rb') as f:
            # Ler em chunks de 64KB
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                hash_obj.update(chunk)
        
        return hash_obj.hexdigest()
