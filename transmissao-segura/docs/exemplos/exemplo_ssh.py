"""
Exemplo com SSH
Sistema de Transmissão Segura v4.0
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from transmissao_segura.rede import ClienteTransmissao
from transmissao_segura.ssh import ConfiguracaoSSH

def exemplo_ssh():
    """Exemplo de transmissão via SSH"""
    print("=" * 70)
    print("EXEMPLO: Transmissão via SSH")
    print("=" * 70)
    
    # Configurar SSH
    config_ssh = ConfiguracaoSSH(
        host="servidor.exemplo.com",
        porta=22,
        usuario="utilizador",
        senha="senha_exemplo",  # Use chave privada em produção!
        timeout=10,
        keepalive_interval=30
    )
    
    print(f"\n🔐 Configuração SSH:")
    print(f"   Host: {config_ssh.host}")
    print(f"   Porta: {config_ssh.porta}")
    print(f"   Utilizador: {config_ssh.usuario}")
    
    # Criar cliente
    cliente = ClienteTransmissao('servidor-interno.local', 5555)
    
    # Configurar SSH
    cliente.configurar_ssh(
        host=config_ssh.host,
        porta=config_ssh.porta,
        usuario=config_ssh.usuario,
        senha=config_ssh.senha
    )
    
    print("\n📤 Cliente configurado com SSH")
    print("\n⚠️  Este é um exemplo. Configure credenciais reais para usar.")

if __name__ == "__main__":
    exemplo_ssh()
