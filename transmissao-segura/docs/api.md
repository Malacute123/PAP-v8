# Documentação da API

## Módulos Principais

### Core

#### ConfiguracaoTransmissao
```python
from transmissao_segura.core import ConfiguracaoTransmissao

config = ConfiguracaoTransmissao(
    tamanho_pacote=8192,
    timeout_socket=30,
    max_tentativas=3,
    buffer_recepcao=4096
)
```

#### GestorPacotes
```python
from transmissao_segura.core import GestorPacotes

gestor = GestorPacotes(tamanho_pacote=8192)
pacotes = gestor.fragmentar(dados)
```

#### CriptografiaUtils
```python
from transmissao_segura.core import CriptografiaUtils

hash_sha256 = CriptografiaUtils.calcular_sha256(dados)
valido = CriptografiaUtils.verificar_integridade(dados, hash_esperado)
```

### SSH

#### ConfiguracaoSSH
```python
from transmissao_segura.ssh import ConfiguracaoSSH

config_ssh = ConfiguracaoSSH(
    host="servidor.exemplo.com",
    porta=22,
    usuario="utilizador",
    senha="senha",
    timeout=10,
    keepalive_interval=30,
    auto_reconectar=True
)
```

### Rede

#### ClienteTransmissao
```python
from transmissao_segura.rede import ClienteTransmissao

cliente = ClienteTransmissao(host='localhost', porta=5555)
cliente.enviar_ficheiro('documento.pdf')
cliente.desconectar()
```

#### ServidorTransmissao
```python
from transmissao_segura.rede import ServidorTransmissao

servidor = ServidorTransmissao(porta=5555)
servidor.iniciar()
# ... servidor em execução ...
servidor.parar()
```

### Utils

#### Formatação
```python
from transmissao_segura.utils import formatar_bytes, formatar_tempo

print(formatar_bytes(1048576))  # "1.00 MB"
print(formatar_tempo(90))       # "1m 30s"
```

#### Validação
```python
from transmissao_segura.utils import validar_ip, validar_porta

if validar_ip("192.168.1.1"):
    print("IP válido")

if validar_porta(5555):
    print("Porta válida")
```

## Callbacks

### Cliente

```python
def callback_progresso(percentagem, mensagem):
    print(f"{percentagem}%: {mensagem}")

def callback_log(mensagem, tipo):
    print(f"[{tipo}] {mensagem}")

cliente.set_callback_progresso(callback_progresso)
cliente.set_callback_log(callback_log)
```

### Servidor

```python
def callback_ficheiro_recebido(nome_ficheiro):
    print(f"Recebido: {nome_ficheiro}")

def callback_conexao(ip, conectou):
    if conectou:
        print(f"Cliente conectado: {ip}")
    else:
        print(f"Cliente desconectado: {ip}")

servidor.set_callback_ficheiro_recebido(callback_ficheiro_recebido)
servidor.set_callback_conexao(callback_conexao)
```
