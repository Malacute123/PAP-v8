"""
Exemplo Avançado
Sistema de Transmissão Segura v4.0
"""

import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from transmissao_segura.core import ConfiguracaoTransmissao
from transmissao_segura.rede import ClienteTransmissao
from transmissao_segura.utils import formatar_bytes, formatar_tempo

def exemplo_avancado():
    """Exemplo com callbacks e configurações personalizadas"""
    print("=" * 70)
    print("EXEMPLO: Cliente com Callbacks Personalizados")
    print("=" * 70)
    
    # Configuração personalizada
    config = ConfiguracaoTransmissao(
        tamanho_pacote=16384,  # 16 KB
        timeout_socket=60,
        max_tentativas=5
    )
    
    print(f"\n⚙️  Configuração personalizada:")
    print(f"   Tamanho do pacote: {formatar_bytes(config.tamanho_pacote)}")
    print(f"   Timeout: {config.timeout_socket}s")
    print(f"   Máx. tentativas: {config.max_tentativas}")
    
    # Criar cliente
    cliente = ClienteTransmissao('localhost', 5555)
    
    # Definir callbacks
    def on_progresso(percentagem, mensagem):
        barra = '█' * (percentagem // 5) + '░' * (20 - percentagem // 5)
        print(f"\r[{barra}] {percentagem}% - {mensagem}", end='', flush=True)
    
    def on_log(mensagem, tipo):
        icones = {
            'info': 'ℹ️',
            'success': '✅',
            'warning': '⚠️',
            'error': '❌'
        }
        if tipo != 'info' or not mensagem.startswith('📤'):
            print(f"\n{icones.get(tipo, 'ℹ️')} {mensagem}")
    
    cliente.set_callback_progresso(on_progresso)
    cliente.set_callback_log(on_log)
    
    print("\n✅ Callbacks configurados")
    print("\n💡 Agora o cliente mostrará barra de progresso personalizada")
    print("   e logs formatados durante o envio.")

if __name__ == "__main__":
    exemplo_avancado()
