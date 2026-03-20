"""
Entry Point - Sistema de Transmissão Segura
Permite execução via: python -m transmissao_segura
"""

import sys
import argparse

def main():
    parser = argparse.ArgumentParser(
        description="Sistema de Transmissão Segura v4.0"
    )
    parser.add_argument(
        "modo",
        choices=["servidor", "cliente", "verificar"],
        help="Modo de operação"
    )
    
    args = parser.parse_args()
    
    if args.modo == "servidor":
        print("🖥️  Iniciando servidor...")
        from transmissao_segura.gui import servidor_gui
        return servidor_gui.main()
    
    elif args.modo == "cliente":
        print("📤 Iniciando cliente...")
        from transmissao_segura.gui import cliente_gui
        return cliente_gui.main()
    
    elif args.modo == "verificar":
        print("🔍 Verificando instalação...")
        from transmissao_segura.core import __version__
        print(f"✅ Versão instalada: {__version__}")
        
        try:
            import paramiko
            print(f"✅ Paramiko: {paramiko.__version__}")
        except ImportError:
            print("❌ Paramiko não instalado")
        
        try:
            import tkinterdnd2
            print("✅ TkinterDnD2: instalado")
        except ImportError:
            print("⚠️  TkinterDnD2 não instalado (opcional)")
        
        return 0

if __name__ == "__main__":
    sys.exit(main())
