"""
Servidor de Transmissão Segura de Ficheiros - Versão 4.0
Adaptado para a estrutura src/transmissao_segura/
"""

import socket
import struct
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable, Dict

from transmissao_segura.core.config import ConfiguracaoTransmissao
from transmissao_segura.core.protocolo import (
    MetadadosFicheiro, ProtocoloTransmissao, TipoMensagem
)
from transmissao_segura.core.pacotes import GestorPacotes
from transmissao_segura.core.criptografia import CriptografiaUtils
from transmissao_segura.core.logger import LoggerTransmissao
from transmissao_segura.utils.formatacao import formatar_bytes
from transmissao_segura.rede.utils import obter_ip_local


class ServidorTransmissaoV4:
    """Servidor de recepção com gestão avançada"""

    def __init__(self, host: str = '0.0.0.0', porta: int = 5555):
        self.host = host
        self.porta = porta

        # Componentes
        self.config = ConfiguracaoTransmissao()
        self.gestor_pacotes = GestorPacotes(self.config.tamanho_pacote)
        self.logger = LoggerTransmissao("Servidor")

        # Diretórios
        self.dir_recebidos = Path("data/recebidos")
        self.dir_logs = Path("data/logs")
        self.dir_recebidos.mkdir(parents=True, exist_ok=True)
        self.dir_logs.mkdir(parents=True, exist_ok=True)

        # Socket e controle
        self.socket_servidor: Optional[socket.socket] = None
        self.thread_servidor: Optional[threading.Thread] = None
        self.threads_clientes: list = []
        self.executando = False

        # Estatísticas
        self.total_ficheiros_recebidos = 0
        self.total_bytes_recebidos = 0
        self.conexoes_ativas = 0
        self.lock_stats = threading.Lock()

        # Callbacks
        self.callback_log: Optional[Callable[[str, str], None]] = None
        self.callback_ficheiro_recebido: Optional[Callable[[str], None]] = None
        self.callback_conexao: Optional[Callable[[str, bool], None]] = None

    def set_callback_log(self, callback: Callable[[str, str], None]):
        self.callback_log = callback

    def set_callback_ficheiro_recebido(self, callback: Callable[[str], None]):
        self.callback_ficheiro_recebido = callback

    def set_callback_conexao(self, callback: Callable[[str, bool], None]):
        self.callback_conexao = callback

    def _log(self, mensagem: str, tipo: str = 'info'):
        if self.callback_log:
            self.callback_log(mensagem, tipo)
        else:
            getattr(self.logger, tipo if tipo in ('info', 'warning', 'error') else 'info')(mensagem)

    def iniciar(self) -> bool:
        if self.executando:
            self._log("Servidor já está em execução", 'warning')
            return False

        try:
            self.socket_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket_servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket_servidor.bind((self.host, self.porta))
            self.socket_servidor.listen(10)

            self.executando = True

            self.thread_servidor = threading.Thread(
                target=self._aceitar_conexoes, daemon=True
            )
            self.thread_servidor.start()

            ip_local = obter_ip_local()
            self._log(f"Servidor iniciado em {self.host}:{self.porta}", 'success')
            self._log(f"IP Local: {ip_local}", 'info')
            self._log(f"Diretório de recepção: {self.dir_recebidos.absolute()}", 'info')
            self._log("Aguardando conexões...", 'info')
            return True

        except OSError as e:
            self._log(f"Porta {self.porta} já está em uso ou erro de bind: {e}", 'error')
            return False
        except Exception as e:
            self._log(f"Erro ao iniciar servidor: {e}", 'error')
            return False

    def parar(self):
        if not self.executando:
            return
        self._log("Parando servidor...", 'info')
        self.executando = False
        if self.socket_servidor:
            try:
                self.socket_servidor.close()
            except Exception:
                pass
        for thread in self.threads_clientes:
            if thread.is_alive():
                thread.join(timeout=2)
        self._log("Servidor parado", 'success')

    def _aceitar_conexoes(self):
        while self.executando:
            try:
                self.socket_servidor.settimeout(1.0)
                try:
                    cliente_socket, endereco = self.socket_servidor.accept()
                except socket.timeout:
                    continue

                self._log(f"Nova conexão de {endereco[0]}:{endereco[1]}", 'info')
                with self.lock_stats:
                    self.conexoes_ativas += 1
                if self.callback_conexao:
                    self.callback_conexao(endereco[0], True)

                thread = threading.Thread(
                    target=self._processar_cliente,
                    args=(cliente_socket, endereco),
                    daemon=True
                )
                thread.start()
                self.threads_clientes.append(thread)

            except Exception as e:
                if self.executando:
                    self._log(f"Erro ao aceitar conexão: {e}", 'warning')

    def _processar_cliente(self, cliente_socket: socket.socket, endereco: tuple):
        try:
            cliente_socket.settimeout(self.config.timeout_socket)

            resultado = ProtocoloTransmissao.receber_json(cliente_socket)
            if not resultado:
                self._log(f"Erro ao receber metadados de {endereco[0]}", 'error')
                return

            tipo, dados_meta = resultado
            if tipo != TipoMensagem.METADADOS:
                self._log(f"Tipo de mensagem inválido de {endereco[0]}", 'error')
                return

            metadados = MetadadosFicheiro.from_dict(dados_meta)
            self._log(f"Ficheiro: {metadados.nome} ({formatar_bytes(metadados.tamanho)})", 'info')
            self._log(f"Total pacotes: {metadados.total_pacotes}", 'info')

            pacotes_recebidos: Dict[int, bytes] = {}
            pacotes_corrompidos = []

            for i in range(metadados.total_pacotes):
                if not self.executando:
                    break

                dados_pacote = self._receber_pacote_completo(cliente_socket)
                if not dados_pacote:
                    pacotes_corrompidos.append(i)
                    continue

                pacote = self.gestor_pacotes.ler_pacote(dados_pacote)
                if pacote and pacote['valido']:
                    pacotes_recebidos[pacote['id']] = pacote['dados']
                    if (i + 1) % 10 == 0 or i == metadados.total_pacotes - 1:
                        pct = int(((i + 1) / metadados.total_pacotes) * 100)
                        self._log(f"Recebendo... {i+1}/{metadados.total_pacotes} ({pct}%)", 'info')
                else:
                    pacotes_corrompidos.append(i)

            sucesso = self._processar_resultado(
                metadados, pacotes_recebidos, pacotes_corrompidos, endereco
            )
            self._enviar_confirmacao(cliente_socket, sucesso)

            if sucesso:
                with self.lock_stats:
                    self.total_ficheiros_recebidos += 1
                    self.total_bytes_recebidos += metadados.tamanho
                if self.callback_ficheiro_recebido:
                    self.callback_ficheiro_recebido(metadados.nome)

        except socket.timeout:
            self._log(f"Timeout na conexão com {endereco[0]}", 'warning')
        except Exception as e:
            self._log(f"Erro ao processar cliente {endereco[0]}: {e}", 'error')
        finally:
            try:
                cliente_socket.close()
            except Exception:
                pass
            with self.lock_stats:
                self.conexoes_ativas = max(0, self.conexoes_ativas - 1)
            if self.callback_conexao:
                self.callback_conexao(endereco[0], False)

    def _receber_pacote_completo(self, socket_cliente: socket.socket) -> Optional[bytes]:
        try:
            cabecalho = b''
            while len(cabecalho) < 12:
                chunk = socket_cliente.recv(12 - len(cabecalho))
                if not chunk:
                    return None
                cabecalho += chunk

            _id, tamanho_dados, _checksum = struct.unpack('>III', cabecalho)

            dados = b''
            while len(dados) < tamanho_dados:
                chunk = socket_cliente.recv(
                    min(self.config.buffer_recepcao, tamanho_dados - len(dados))
                )
                if not chunk:
                    break
                dados += chunk

            if len(dados) != tamanho_dados:
                return None
            return cabecalho + dados

        except Exception:
            return None

    def _processar_resultado(self, metadados, pacotes, corrompidos, endereco) -> bool:
        if corrompidos:
            self._log(f"{len(corrompidos)} pacotes corrompidos", 'error')
            return False

        self._log("Reconstruindo ficheiro...", 'info')
        try:
            ficheiro_reconstruido = self.gestor_pacotes.reconstruir(
                pacotes, metadados.total_pacotes
            )
        except ValueError as e:
            self._log(f"Erro na reconstrução: {e}", 'error')
            return False

        self._log("Validando integridade SHA-256...", 'info')
        if not CriptografiaUtils.verificar_integridade(
            ficheiro_reconstruido, metadados.hash_sha256
        ):
            self._log("Hash não corresponde ao original", 'error')
            return False

        from transmissao_segura.utils.ficheiros import obter_caminho_unico
        caminho = obter_caminho_unico(self.dir_recebidos / metadados.nome)

        try:
            with open(caminho, 'wb') as f:
                f.write(ficheiro_reconstruido)
            self._log(f"Ficheiro guardado: {caminho.name}", 'success')
            self._log("Integridade verificada com sucesso", 'success')
            self._gerar_relatorio(metadados, corrompidos, endereco, True)
            return True
        except Exception as e:
            self._log(f"Erro ao guardar ficheiro: {e}", 'error')
            return False

    def _enviar_confirmacao(self, socket_cliente: socket.socket, sucesso: bool):
        try:
            ProtocoloTransmissao.enviar_json(
                socket_cliente,
                TipoMensagem.CONFIRMACAO,
                {'sucesso': sucesso}
            )
        except Exception:
            pass

    def _gerar_relatorio(self, metadados, corrompidos, endereco, sucesso):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        caminho = self.dir_logs / f"relatorio_{timestamp}.txt"
        try:
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("RELATÓRIO DE TRANSMISSÃO\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Data/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Cliente: {endereco[0]}:{endereco[1]}\n\n")
                f.write(f"Ficheiro: {metadados.nome}\n")
                f.write(f"Tamanho: {formatar_bytes(metadados.tamanho)}\n")
                f.write(f"Pacotes: {metadados.total_pacotes}\n")
                f.write(f"Hash SHA-256: {metadados.hash_sha256}\n")
                f.write(f"Pacotes corrompidos: {len(corrompidos)}\n")
                f.write(f"Status: {'SUCESSO' if sucesso else 'FALHA'}\n")
        except Exception:
            pass

    def obter_estatisticas(self) -> dict:
        with self.lock_stats:
            return {
                'ficheiros_recebidos': self.total_ficheiros_recebidos,
                'bytes_recebidos': self.total_bytes_recebidos,
                'conexoes_ativas': self.conexoes_ativas,
                'executando': self.executando
            }
