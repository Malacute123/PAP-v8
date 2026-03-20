"""
Exemplo Básico - Sistema de Transmissão Segura v4.0
Demonstra uso básico do sistema
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from transmissao_segura.core import ConfiguracaoTransmissao
from transmissao_segura.utils.formatacao import formatar_bytes

def exemplo_configuracao():
    """Exemplo de configuração"""
    print("=" * 60)
    print("EXEMPLO: Configuração do Sistema")
    print("=" * 60)
    
    # Criar configuração
    config = ConfiguracaoTransmissao(
        tamanho_pacote=8192,
        timeout_socket=30,
        max_tentativas=3
    )
    
    print(f"\nTamanho do pacote: {formatar_bytes(config.tamanho_pacote)}")
    print(f"Timeout: {config.timeout_socket}s")
    print(f"Máximo de tentativas: {config.max_tentativas}")
    print()

def exemplo_formatacao():
    """Exemplo de formatação"""
    print("=" * 60)
    print("EXEMPLO: Formatação de Dados")
    print("=" * 60)
    
    tamanhos = [1024, 1048576, 1073741824]
    
    print("\nFormatação de bytes:")
    for tamanho in tamanhos:
        print(f"  {tamanho:>12} bytes = {formatar_bytes(tamanho)}")
    print()

if __name__ == "__main__":
    exemplo_configuracao()
    exemplo_formatacao()
    
    print("\n📝 Nota: Para exemplos completos de transmissão,")
    print("   adapte cliente.py e servidor.py para a nova estrutura.")
