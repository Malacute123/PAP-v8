#!/usr/bin/env python3
"""
Verificador de Dependências
Sistema de Transmissão Segura v4.0
"""

import sys
import importlib
import subprocess
from pathlib import Path

def verificar_python():
    """Verifica versão do Python"""
    print("🐍 Verificando Python...")
    versao = sys.version_info
    print(f"   Versão: {versao.major}.{versao.minor}.{versao.micro}")
    
    if versao.major < 3 or (versao.major == 3 and versao.minor < 8):
        print("   ❌ Python 3.8+ é necessário!")
        return False
    
    print("   ✅ Versão compatível")
    return True

def verificar_modulo(nome_pacote, nome_importacao=None):
    """Verifica se módulo está instalado"""
    if nome_importacao is None:
        nome_importacao = nome_pacote
    
    try:
        importlib.import_module(nome_importacao)
        print(f"   ✅ {nome_pacote}")
        return True
    except ImportError:
        print(f"   ❌ {nome_pacote} NÃO instalado")
        return False

def verificar_dependencias():
    """Verifica todas as dependências"""
    print("\n📦 Verificando dependências...")
    
    dependencias = {
        'paramiko': 'paramiko',
        'tkinterdnd2': 'tkinterdnd2',
    }
    
    faltando = []
    for pacote, modulo in dependencias.items():
        if not verificar_modulo(pacote, modulo):
            faltando.append(pacote)
    
    return faltando

def instalar_dependencias(pacotes):
    """Instala dependências faltantes"""
    if not pacotes:
        return True
    
    print(f"\n📥 Instalando {len(pacotes)} dependência(s)...")
    
    for pacote in pacotes:
        print(f"\n   Instalando {pacote}...")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", pacote
            ])
            print(f"   ✅ {pacote} instalado")
        except subprocess.CalledProcessError:
            print(f"   ❌ Erro ao instalar {pacote}")
            return False
    
    return True

def main():
    """Função principal"""
    print("=" * 70)
    print("VERIFICAÇÃO DE DEPENDÊNCIAS")
    print("Sistema de Transmissão Segura v4.0")
    print("=" * 70)
    
    # Verificar Python
    if not verificar_python():
        return 1
    
    # Verificar dependências
    faltando = verificar_dependencias()
    
    if not faltando:
        print("\n✅ Todas as dependências estão instaladas!")
        return 0
    
    # Perguntar se quer instalar
    print(f"\n⚠️  {len(faltando)} dependência(s) faltando:")
    for pacote in faltando:
        print(f"   - {pacote}")
    
    resposta = input("\n▶️  Instalar agora? (s/n): ")
    
    if resposta.lower() == 's':
        if instalar_dependencias(faltando):
            print("\n✅ Dependências instaladas com sucesso!")
            return 0
        else:
            print("\n❌ Erro na instalação de dependências")
            return 1
    else:
        print("\n⚠️  Instale as dependências manualmente:")
        print("   pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())
