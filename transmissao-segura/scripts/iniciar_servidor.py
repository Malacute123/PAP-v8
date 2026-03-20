#!/usr/bin/env python3
"""
Launcher do Servidor
Sistema de Transmissão Segura v4.0
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def main():
    """Entry point do servidor"""
    try:
        from transmissao_segura.gui import servidor_gui
        return servidor_gui.main()

    except KeyboardInterrupt:
        print("\n\n🛑 Servidor interrompido pelo utilizador")
        return 0
    except Exception as e:
        print(f"\n❌ Erro ao iniciar servidor: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
