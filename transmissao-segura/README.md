# Sistema de Transmissão Segura v4.0

Sistema profissional de transmissão de ficheiros com suporte a SSH e interface gráfica.

## 🚀 Características

- ✅ Transmissão segura com verificação de integridade (SHA-256)
- ✅ Suporte a túneis SSH
- ✅ Interface gráfica moderna (Tkinter)
- ✅ Fragmentação inteligente de ficheiros
- ✅ Barra de progresso em tempo real
- ✅ Logs detalhados
- ✅ Reconexão automática
- ✅ Multi-plataforma (Windows, Linux, macOS)

## 📋 Requisitos

- Python 3.8+
- paramiko
- tkinterdnd2 (opcional, para drag & drop)

## 📦 Instalação

### Método 1: Instalação como Pacote

```bash
cd transmissao-segura
pip install -e .
```

### Método 2: Instalação com GUI

```bash
pip install -e ".[gui]"
```

### Método 3: Instalação para Desenvolvimento

```bash
pip install -e ".[gui,dev]"
```

## 🎯 Uso

### Interface Gráfica

**Servidor:**
```bash
python scripts/iniciar_servidor.py
```

**Cliente:**
```bash
python scripts/iniciar_cliente.py
```

### Linha de Comandos

```python
from transmissao_segura.rede import ClienteTransmissao, ServidorTransmissao

# Servidor
servidor = ServidorTransmissao(porta=5555)
servidor.iniciar()

# Cliente
cliente = ClienteTransmissao('localhost', 5555)
cliente.enviar_ficheiro('documento.pdf')
```

### Com SSH

```python
from transmissao_segura.ssh import ConfiguracaoSSH

cliente = ClienteTransmissao('servidor.exemplo.com', 5555)
cliente.configurar_ssh(
    host='ssh.exemplo.com',
    porta=22,
    usuario='utilizador',
    senha='senha'
)
cliente.enviar_ficheiro('documento.pdf')
```

## 📚 Documentação

- [Instalação](docs/instalacao.md)
- [Guia de Uso](docs/uso.md)
- [Arquitetura](docs/arquitetura.md)
- [Exemplos](docs/exemplos/)

## 🏗️ Estrutura do Projeto

```
transmissao-segura/
├── src/transmissao_segura/  # Código-fonte
├── scripts/                 # Scripts auxiliares
├── tests/                   # Testes automatizados
├── docs/                    # Documentação
└── data/                    # Dados da aplicação
```

## 🧪 Testes

```bash
pytest tests/
pytest --cov=transmissao_segura tests/
```

## 📝 Licença

MIT License

## 👥 Autor

Sistema de Transmissão Segura v4.0
Refatorado e melhorado para produção.

## 🤝 Contribuir

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request
