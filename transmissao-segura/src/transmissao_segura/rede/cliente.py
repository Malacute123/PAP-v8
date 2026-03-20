"""
Cliente de Transmissão Segura de Ficheiros - Versão 4.0
Adaptado para a estrutura src/transmissao_segura/
"""

import os
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable

from transmissao_segura.core.config import ConfiguracaoTransmissao
from transmissao_segura.core.protocolo import (
    MetadadosFicheiro, ProtocoloTransmissao, TipoMensagem
)
from transmissao_segura.core.pacotes import GestorPacotes
from transmissao_segura.core.criptografia import CriptografiaUtils
from transmissao_segura.core.conexao import GestorConexao
from transmissao_segura.core.logger import LoggerTransmissao
from transmissao_segura.utils.formatacao import formatar_bytes
from transmissao_segura.ssh.config import ConfiguracaoSSH
from transmissao_segura.ssh.tunel import GerenciadorTunelSSH, TunelSSHAvancado


class ClienteTransmissaoV4:
    """Cliente de transmissão com suporte SSH"""

    def __init__(self, host: str = 'localhost', porta: int = 5555):
        self.host_servidor = host
        self.porta_servidor = porta

        self.config = ConfiguracaoTransmissao()
        self.gestor_pacotes = GestorPacotes(self.config.tamanho_pacote)
        self.gestor_conexao = GestorConexao(self.config)
        self.logger = LoggerTransmissao("Cliente")

        self.tunel_ssh: Optional[TunelSSHAvancado] = None
        self.usar_ssh = False
        self.config_ssh: Optional[ConfiguracaoSSH] = None

        self.callback_progresso: Optional[Callable[[int, str], None]] = None
        self.callback_log: Optional[Callable[[str, str], None]] = None

        self.enviando = False

    def configurar_ssh(self, host: str, porta: int, usuario: str,
                       senha: str, chave_privada: Optional[str] = None):
        self.config_ssh = ConfiguracaoSSH(
            host=host, porta=porta, usuario=usuario,
            senha=senha, chave_privada=chave_privada
        )
        self.usar_ssh = True

    def set_callback_progresso(self, callback: Callable[[int, str], None]):
        self.callback_progresso = callback

    def set_callback_log(self, callback: Callable[[str, str], None]):
        self.callback_log = callback

    def _log(self, mensagem: str, tipo: str = 'info'):
        if self.callback_log:
            self.callback_log(mensagem, tipo)
        else:
            getattr(self.logger, tipo if tipo in ('info', 'warning', 'error') else 'info')(mensagem)

    def _atualizar_progresso(self, percentagem: int, mensagem: str):
        if self.callback_progresso:
            self.callback_progresso(percentagem, mensagem)

    def conectar(self) -> bool:
        try:
            if self.usar_ssh and self.config_ssh:
                self._log("Estabelecendo túnel SSH...", 'info')
                host_final, porta_final, self.tunel_ssh = GerenciadorTunelSSH.criar_conexao(
                    servidor_host=self.host_servidor,
                    servidor_porta=self.porta_servidor,
                    usar_ssh=True,
                    config_ssh=self.config_ssh,
                    callback_log=lambda msg: self._log(msg, 'info')
                )
                if not host_final or not porta_final:
                    self._log("Falha ao criar túnel SSH", 'error')
                    return False
                self.host_servidor = host_final
                self.porta_servidor = porta_final
                self._log(f"Túnel SSH: {host_final}:{porta_final}", 'success')

            self._log(f"Conectando a {self.host_servidor}:{self.porta_servidor}...", 'info')
            if not self.gestor_conexao.conectar(self.host_servidor, self.porta_servidor):
                self._log("Falha na conexão com servidor", 'error')
                return False
            self._log("Conectado com sucesso", 'success')
            return True

        except Exception as e:
            self._log(f"Erro ao conectar: {e}", 'error')
            return False

    def desconectar(self):
        self.gestor_conexao.desconectar()
        if self.tunel_ssh:
            GerenciadorTunelSSH.fechar_conexao(self.tunel_ssh)
            self.tunel_ssh = None

    def enviar_ficheiro(self, caminho_ficheiro: str) -> bool:
        if not os.path.exists(caminho_ficheiro):
            self._log(f"Ficheiro não encontrado: {caminho_ficheiro}", 'error')
            return False

        try:
            self.enviando = True
            inicio = time.time()

            if not self.gestor_conexao.conectado:
                if not self.conectar():
                    return False

            self._log("Lendo ficheiro...", 'info')
            with open(caminho_ficheiro, 'rb') as f:
                dados_ficheiro = f.read()

            nome_ficheiro = os.path.basename(caminho_ficheiro)
            tamanho_ficheiro = len(dados_ficheiro)

            self._log(f"Ficheiro: {nome_ficheiro} ({formatar_bytes(tamanho_ficheiro)})", 'info')

            self._log("Calculando hash SHA-256...", 'info')
            hash_sha256 = CriptografiaUtils.calcular_sha256(dados_ficheiro)

            self._log("Fragmentando ficheiro...", 'info')
            pacotes = self.gestor_pacotes.fragmentar(dados_ficheiro)
            total_pacotes = len(pacotes)
            self._log(f"Total de pacotes: {total_pacotes}", 'info')

            metadados = MetadadosFicheiro(
                nome=nome_ficheiro,
                tamanho=tamanho_ficheiro,
                total_pacotes=total_pacotes,
                hash_sha256=hash_sha256,
                timestamp=datetime.now().isoformat()
            )

            self._log("Enviando metadados...", 'info')
            ProtocoloTransmissao.enviar_json(
                self.gestor_conexao.socket,
                TipoMensagem.METADADOS,
                metadados.to_dict()
            )

            self._log("Enviando pacotes...", 'info')
            self._atualizar_progresso(0, "Enviando...")

            bytes_enviados = 0
            for i, pacote_dados in enumerate(pacotes):
                if not self.enviando:
                    self._log("Envio cancelado pelo utilizador", 'warning')
                    return False

                pacote = self.gestor_pacotes.criar_pacote(i, pacote_dados)
                if not self.gestor_conexao.enviar_dados(pacote):
                    self._log(f"Erro ao enviar pacote {i+1}", 'error')
                    return False

                bytes_enviados += len(pacote_dados)
                percentagem = int((bytes_enviados / tamanho_ficheiro) * 100)

                if percentagem % 10 == 0 or i == total_pacotes - 1:
                    self._atualizar_progresso(
                        percentagem,
                        f"Pacote {i+1}/{total_pacotes} ({percentagem}%)"
                    )

            self._log("Aguardando confirmação do servidor...", 'info')
            try:
                resultado = ProtocoloTransmissao.receber_json(self.gestor_conexao.socket)
                confirmacao = False
                if resultado:
                    tipo, dados = resultado
                    if tipo == TipoMensagem.CONFIRMACAO:
                        confirmacao = dados.get('sucesso', False)
            except Exception:
                confirmacao = False

            tempo = time.time() - inicio
            velocidade = tamanho_ficheiro / tempo if tempo > 0 else 0

            if confirmacao:
                self._log(f"Ficheiro enviado com sucesso! ({tempo:.1f}s, {formatar_bytes(int(velocidade))}/s)", 'success')
                self._atualizar_progresso(100, "Concluído!")
                return True
            else:
                self._log("Servidor reportou erro na recepção", 'error')
                return False

        except Exception as e:
            self._log(f"Erro durante envio: {e}", 'error')
            return False
        finally:
            self.enviando = False

    def cancelar_envio(self):
        self.enviando = False
