# Guia de Instalação

## Requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

## Instalação

### Método 1: Instalação em Modo Desenvolvimento

Recomendado para desenvolvimento:

```bash
cd transmissao-segura
pip install -e .
```

### Método 2: Instalação com GUI

Para usar interface gráfica:

```bash
pip install -e ".[gui]"
```

### Método 3: Instalação Completa

Para desenvolvimento com todas as ferramentas:

```bash
pip install -e ".[gui,dev]"
```

## Verificação

Execute o script de verificação:

```bash
python scripts/verificar_dependencias.py
```

## Problemas Comuns

### Erro: paramiko não instalado

```bash
pip install paramiko
```

### Erro: tkinterdnd2 não instalado

```bash
pip install tkinterdnd2
```

## Próximos Passos

Veja [uso.md](uso.md) para instruções de uso.
