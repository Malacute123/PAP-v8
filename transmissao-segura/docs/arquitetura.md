# Arquitetura do Sistema

## Visão Geral

O Sistema de Transmissão Segura v4.0 é organizado em camadas modulares:

```
┌─────────────────────────────────┐
│         GUI (Tkinter)           │
│  cliente_gui.py | servidor_gui  │
└─────────────────────────────────┘
              ▼
┌─────────────────────────────────┐
│     Camada de Aplicação         │
│  Cliente | Servidor             │
└─────────────────────────────────┘
              ▼
┌─────────────────────────────────┐
│     Camada de Transporte        │
│  SSH Tunnel (opcional)          │
└─────────────────────────────────┘
              ▼
┌─────────────────────────────────┐
│     Camada de Rede              │
│  TCP/IP Sockets                 │
└─────────────────────────────────┘
```

## Módulos

### Core
Contém a lógica central do sistema:
- **protocolo.py**: Define formato de mensagens
- **pacotes.py**: Fragmentação e reconstrução
- **criptografia.py**: Hash e verificação de integridade
- **conexao.py**: Gestão de conexões TCP
- **config.py**: Configurações do sistema
- **logger.py**: Sistema de logging

### Rede
Implementa cliente e servidor:
- **cliente.py**: Envia ficheiros
- **servidor.py**: Recebe ficheiros
- **utils.py**: Utilitários de rede

### SSH
Gestão de túneis SSH:
- **config.py**: Configuração SSH
- **tunel.py**: Implementação de túneis

### GUI
Interfaces gráficas:
- **cliente_gui.py**: Interface do cliente
- **servidor_gui.py**: Interface do servidor
- **widgets/**: Componentes reutilizáveis

### Utils
Funções auxiliares:
- **formatacao.py**: Formatação de dados
- **ficheiros.py**: Operações com ficheiros
- **validacao.py**: Validações

## Fluxo de Dados

### Envio de Ficheiro

1. Cliente lê ficheiro do disco
2. Calcula hash SHA-256
3. Fragmenta em pacotes
4. Envia metadados ao servidor
5. Envia pacotes sequencialmente
6. Aguarda confirmação

### Recepção de Ficheiro

1. Servidor recebe metadados
2. Recebe pacotes
3. Valida checksums
4. Reconstrói ficheiro
5. Verifica hash SHA-256
6. Salva ficheiro e envia confirmação

## Segurança

- **Integridade**: SHA-256 para verificação
- **Checksums**: CRC32 por pacote
- **SSH**: Túneis opcionais
- **Validação**: Sanitização de entradas
