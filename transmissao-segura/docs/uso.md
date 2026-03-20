# Guia de Uso

## Início Rápido

### Executar Servidor

```bash
python scripts/iniciar_servidor.py
```

### Executar Cliente

```bash
python scripts/iniciar_cliente.py
```

## Uso Programático

### Configuração Básica

```python
from transmissao_segura.core import ConfiguracaoTransmissao

config = ConfiguracaoTransmissao(
    tamanho_pacote=8192,
    timeout_socket=30
)
```

### Cliente (quando adaptado)

```python
from transmissao_segura.rede import ClienteTransmissao

cliente = ClienteTransmissao('localhost', 5555)
cliente.enviar_ficheiro('meu_documento.pdf')
```

### Servidor (quando adaptado)

```python
from transmissao_segura.rede import ServidorTransmissao

servidor = ServidorTransmissao(porta=5555)
servidor.iniciar()
```

## SSH

### Configurar Túnel SSH

```python
from transmissao_segura.ssh import ConfiguracaoSSH

config_ssh = ConfiguracaoSSH(
    host='servidor.exemplo.com',
    porta=22,
    usuario='utilizador',
    senha='senha'
)
```

## Exemplos

Veja a pasta `docs/exemplos/` para mais exemplos.
