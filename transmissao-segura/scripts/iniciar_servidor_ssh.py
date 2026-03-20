#!/usr/bin/env python3
"""
Servidor SSH Local para Testes - PAP Transmissao Segura
Nao requer permissoes de administrador.

Uso: python scripts/iniciar_servidor_ssh.py

No cliente:
    Host SSH:   localhost
    Porta SSH:  2222
    Utilizador: utilizador
    Senha:      senha123
"""

import socket
import threading
import select
import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

try:
    import paramiko
except ImportError:
    print("Paramiko nao instalado. Corre: pip install paramiko")
    sys.exit(1)

# ─── Configuracao ─────────────────────────────────────────────────────────────

HOST          = "0.0.0.0"
PORTA_SSH     = 2222
UTILIZADOR    = "utilizador"
SENHA         = "senha123"
SERVIDOR_HOST = "127.0.0.1"
SERVIDOR_PORT = 5555

logging.basicConfig(level=logging.INFO, format="%(asctime)s [SSH] %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("ServidorSSH")

FICHEIRO_CHAVE = Path(__file__).parent.parent / "data" / "config" / "ssh_host_key"

def obter_chave():
    FICHEIRO_CHAVE.parent.mkdir(parents=True, exist_ok=True)
    if FICHEIRO_CHAVE.exists():
        log.info(f"Carregando chave: {FICHEIRO_CHAVE}")
        return paramiko.RSAKey(filename=str(FICHEIRO_CHAVE))
    log.info("Gerando nova chave RSA 2048...")
    chave = paramiko.RSAKey.generate(2048)
    chave.write_private_key_file(str(FICHEIRO_CHAVE))
    log.info(f"Chave guardada em: {FICHEIRO_CHAVE}")
    return chave

# ─── Interface SSH ────────────────────────────────────────────────────────────

class InterfaceSSH(paramiko.ServerInterface):
    def __init__(self):
        self.autenticado = threading.Event()
        # Guarda o destino do pedido direct-tcpip para usar no relay
        self.destino_tunel = None

    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED

    def check_auth_password(self, username, password):
        if username == UTILIZADOR and password == SENHA:
            log.info(f"Login OK: {username}")
            self.autenticado.set()
            return paramiko.AUTH_SUCCESSFUL
        log.warning(f"Login falhado: {username}")
        return paramiko.AUTH_FAILED

    def check_auth_publickey(self, username, key):
        return paramiko.AUTH_FAILED

    def get_allowed_auths(self, username):
        return "password"

    def check_channel_direct_tcpip_request(self, chanid, origin, destination):
        # destination = (host_destino, porta_destino) pedido pelo cliente
        log.info(f"Pedido de tunel: {origin} -> {destination[0]}:{destination[1]}")
        self.destino_tunel = destination  # guardamos para usar no relay
        return paramiko.OPEN_SUCCEEDED

    def check_channel_shell_request(self, channel):
        return True

    def check_channel_exec_request(self, channel, command):
        return True

# ─── Relay bidirecional ───────────────────────────────────────────────────────

def relay(canal_ssh, sock_destino, tag):
    """Copia dados nos dois sentidos entre canal SSH e servidor de transmissao."""
    log.info(f"Relay iniciado [{tag}]")
    canal_ssh.setblocking(False)
    sock_destino.setblocking(False)

    try:
        while True:
            leitura = []
            try:
                leitura, _, _ = select.select([canal_ssh, sock_destino], [], [], 5.0)
            except Exception:
                break

            if not leitura:
                # Verificar se sessao ainda esta ativa
                try:
                    if canal_ssh.closed or not canal_ssh.get_transport().is_active():
                        break
                except Exception:
                    break
                continue

            for origem in leitura:
                try:
                    if origem is canal_ssh:
                        dados = canal_ssh.recv(4096)
                        if not dados:
                            return
                        sock_destino.sendall(dados)
                    else:
                        dados = sock_destino.recv(4096)
                        if not dados:
                            return
                        canal_ssh.sendall(dados)
                except Exception:
                    return
    finally:
        try: canal_ssh.close()
        except Exception: pass
        try: sock_destino.close()
        except Exception: pass
        log.info(f"Relay encerrado [{tag}]")

# ─── Tratar cliente SSH ───────────────────────────────────────────────────────

def tratar_cliente(sock_cliente, endereco, chave):
    log.info(f"Nova ligacao de {endereco[0]}:{endereco[1]}")
    transport = None
    try:
        transport = paramiko.Transport(sock_cliente)
        transport.add_server_key(chave)
        transport.set_keepalive(15)

        interface = InterfaceSSH()

        try:
            transport.start_server(server=interface)
        except paramiko.SSHException as e:
            log.error(f"Handshake SSH falhou: {e}")
            return

        # Aguardar autenticacao (max 20s)
        if not interface.autenticado.wait(20):
            log.warning("Timeout na autenticacao")
            return

        log.info("Cliente autenticado, aguardando canais...")

        # Processar todos os canais da sessao
        while transport.is_active():
            canal = transport.accept(timeout=2)
            if canal is None:
                continue

            log.info(f"Canal recebido (id={canal.get_id()})")

            # Ligar ao servidor de transmissao real
            try:
                sock_dest = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock_dest.settimeout(10)
                sock_dest.connect((SERVIDOR_HOST, SERVIDOR_PORT))
                log.info(f"Ligado ao servidor de transmissao: {SERVIDOR_HOST}:{SERVIDOR_PORT}")
            except Exception as e:
                log.error(f"ERRO: Nao consegui ligar ao servidor de transmissao na porta {SERVIDOR_PORT}!")
                log.error(f"  Detalhe: {e}")
                log.error(f"  --> Confirma que o iniciar_servidor.py esta a correr!")
                canal.close()
                continue

            # Iniciar relay em thread separada
            tag = f"{endereco[0]}:{endereco[1]}"
            t = threading.Thread(target=relay, args=(canal, sock_dest, tag), daemon=True)
            t.start()

    except Exception as e:
        log.error(f"Erro na sessao {endereco}: {e}")
    finally:
        if transport and transport.is_active():
            transport.close()
        log.info(f"Sessao encerrada: {endereco[0]}:{endereco[1]}")

# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    chave = obter_chave()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        sock.bind((HOST, PORTA_SSH))
    except OSError as e:
        log.error(f"Nao consegui abrir a porta {PORTA_SSH}: {e}")
        sys.exit(1)

    sock.listen(10)

    print()
    print("=" * 55)
    print("  SSH Server - PAP Transmissao Segura")
    print("=" * 55)
    print(f"  A escutar em     : localhost:{PORTA_SSH}")
    print(f"  Utilizador       : {UTILIZADOR}")
    print(f"  Senha            : {SENHA}")
    print(f"  Reencaminha para : localhost:{SERVIDOR_PORT}")
    print()
    print("  No cliente, preenche o Tunel SSH com:")
    print(f"    Host SSH   -> localhost")
    print(f"    Porta SSH  -> {PORTA_SSH}")
    print(f"    Utilizador -> {UTILIZADOR}")
    print(f"    Senha      -> {SENHA}")
    print()
    print("  AVISO: O iniciar_servidor.py tem de estar a correr!")
    print("=" * 55)
    print("  Ctrl+C para parar\n")

    try:
        while True:
            try:
                sock_cliente, endereco = sock.accept()
                t = threading.Thread(target=tratar_cliente, args=(sock_cliente, endereco, chave), daemon=True)
                t.start()
            except KeyboardInterrupt:
                raise
            except Exception as e:
                log.error(f"Erro ao aceitar ligacao: {e}")
    except KeyboardInterrupt:
        print("\nServidor SSH parado.")
    finally:
        sock.close()

if __name__ == "__main__":
    main()