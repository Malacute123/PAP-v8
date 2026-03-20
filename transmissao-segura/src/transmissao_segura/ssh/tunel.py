"""
Sistema de Transmissão Segura - Módulo SSH Avançado
Gestão de Túneis SSH com Autenticação e Reconexão Automática
"""

import paramiko
import socket
import threading
import time
import logging
from typing import Optional, Callable, Tuple
from dataclasses import dataclass
from enum import Enum


class EstadoTunel(Enum):
    """Estados possíveis do túnel SSH"""
    DESCONECTADO = 0
    CONECTANDO = 1
    CONECTADO = 2
    ERRO = 3
    RECONECTANDO = 4


@dataclass
class ConfiguracaoSSH:
    """Configuração para conexão SSH"""
    host: str
    porta: int = 22
    usuario: str = ""
    senha: str = ""
    chave_privada: Optional[str] = None
    timeout: int = 10
    keepalive_interval: int = 30
    auto_reconectar: bool = True
    max_tentativas_reconexao: int = 3


class TunelSSHAvancado:
    """Gerenciador avançado de túnel SSH com recursos de produção"""
    
    def __init__(self, config_ssh: ConfiguracaoSSH, host_remoto: str, 
                 porta_remota: int, porta_local: int = 0):
        """
        Inicializa túnel SSH avançado
        
        Args:
            config_ssh: Configuração SSH
            host_remoto: Host remoto para túnel
            porta_remota: Porta remota para túnel
            porta_local: Porta local (0 = automático)
        """
        self.config = config_ssh
        self.host_remoto = host_remoto
        self.porta_remota = porta_remota
        self.porta_local = porta_local
        
        # Componentes SSH
        self.cliente_ssh: Optional[paramiko.SSHClient] = None
        self.transport: Optional[paramiko.Transport] = None
        self.socket_local: Optional[socket.socket] = None
        
        # Controle
        self.estado = EstadoTunel.DESCONECTADO
        self.thread_servidor: Optional[threading.Thread] = None
        self.threads_forwarding: list = []
        self.executando = False
        self.lock = threading.Lock()
        
        # Callbacks
        self.callback_log: Optional[Callable[[str], None]] = None
        self.callback_estado: Optional[Callable[[EstadoTunel], None]] = None
        
        # Estatísticas
        self.conexoes_ativas = 0
        self.total_bytes_transferidos = 0
        self.tentativas_reconexao = 0
        
        # Logger
        self.logger = logging.getLogger(f"TunelSSH-{config_ssh.host}")
    
    def set_callback_log(self, callback: Callable[[str], None]):
        """Define callback para logs"""
        self.callback_log = callback
    
    def set_callback_estado(self, callback: Callable[[EstadoTunel], None]):
        """Define callback para mudanças de estado"""
        self.callback_estado = callback
    
    def _log(self, mensagem: str, nivel: str = 'info'):
        """Envia log"""
        if self.callback_log:
            self.callback_log(mensagem)
        
        if nivel == 'info':
            self.logger.info(mensagem)
        elif nivel == 'error':
            self.logger.error(mensagem)
        elif nivel == 'warning':
            self.logger.warning(mensagem)
    
    def _mudar_estado(self, novo_estado: EstadoTunel):
        """Muda estado do túnel"""
        with self.lock:
            self.estado = novo_estado
        
        if self.callback_estado:
            self.callback_estado(novo_estado)
    
    def conectar(self) -> bool:
        """Estabelece conexão SSH"""
        self._mudar_estado(EstadoTunel.CONECTANDO)
        self._log(f"🔐 Conectando ao SSH {self.config.usuario}@{self.config.host}:{self.config.porta}")
        
        try:
            # Criar cliente SSH
            self.cliente_ssh = paramiko.SSHClient()
            self.cliente_ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # Preparar argumentos de conexão
            kwargs = {
                'hostname': self.config.host,
                'port': self.config.porta,
                'username': self.config.usuario,
                'timeout': self.config.timeout,
                'allow_agent': False,
                'look_for_keys': False
            }
            
            # Autenticação
            if self.config.chave_privada:
                try:
                    chave = paramiko.RSAKey.from_private_key_file(self.config.chave_privada)
                    kwargs['pkey'] = chave
                    self._log("🔑 Usando chave privada para autenticação")
                except Exception as e:
                    self._log(f"⚠️ Erro ao carregar chave privada: {e}", 'warning')
                    if self.config.senha:
                        kwargs['password'] = self.config.senha
            else:
                kwargs['password'] = self.config.senha
            
            # Conectar
            self.cliente_ssh.connect(**kwargs)
            self.transport = self.cliente_ssh.get_transport()
            
            # Configurar keepalive
            if self.transport:
                self.transport.set_keepalive(self.config.keepalive_interval)
            
            self._mudar_estado(EstadoTunel.CONECTADO)
            self._log(f"✅ Conectado ao SSH com sucesso")
            return True
            
        except paramiko.AuthenticationException:
            self._log("❌ Erro de autenticação SSH - Verifique credenciais", 'error')
            self._mudar_estado(EstadoTunel.ERRO)
            return False
        except paramiko.SSHException as e:
            self._log(f"❌ Erro SSH: {str(e)}", 'error')
            self._mudar_estado(EstadoTunel.ERRO)
            return False
        except socket.timeout:
            self._log("❌ Timeout na conexão SSH", 'error')
            self._mudar_estado(EstadoTunel.ERRO)
            return False
        except Exception as e:
            self._log(f"❌ Erro ao conectar SSH: {str(e)}", 'error')
            self._mudar_estado(EstadoTunel.ERRO)
            return False
    
    def criar_tunel(self) -> Optional[int]:
        """Cria túnel SSH com port forwarding"""
        if self.estado != EstadoTunel.CONECTADO or not self.transport:
            self._log("❌ SSH não conectado", 'error')
            return None
        
        try:
            # Criar socket local
            self.socket_local = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket_local.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind em porta disponível
            self.socket_local.bind(('127.0.0.1', self.porta_local))
            self.socket_local.listen(10)
            
            # Obter porta atribuída
            self.porta_local = self.socket_local.getsockname()[1]
            
            self._log(f"🔧 Túnel criado: localhost:{self.porta_local} → "
                     f"{self.host_remoto}:{self.porta_remota}")
            
            # Iniciar servidor de forwarding
            self.executando = True
            self.thread_servidor = threading.Thread(
                target=self._servidor_forwarding,
                daemon=True
            )
            self.thread_servidor.start()
            
            return self.porta_local
            
        except Exception as e:
            self._log(f"❌ Erro ao criar túnel: {str(e)}", 'error')
            return None
    
    def _servidor_forwarding(self):
        """Thread principal que aceita conexões locais"""
        self._log("🚀 Servidor de forwarding iniciado")
        
        while self.executando:
            try:
                self.socket_local.settimeout(1.0)
                try:
                    conn_local, endereco = self.socket_local.accept()
                except socket.timeout:
                    continue
                
                self._log(f"📥 Nova conexão de {endereco}")
                self.conexoes_ativas += 1
                
                # Criar canal SSH
                try:
                    canal = self.transport.open_channel(
                        'direct-tcpip',
                        (self.host_remoto, self.porta_remota),
                        endereco
                    )
                    
                    # Thread para forwarding bidirecional
                    thread = threading.Thread(
                        target=self._forward_bidirecional,
                        args=(conn_local, canal, endereco),
                        daemon=True
                    )
                    thread.start()
                    self.threads_forwarding.append(thread)
                    
                except Exception as e:
                    self._log(f"❌ Erro ao criar canal SSH: {str(e)}", 'error')
                    conn_local.close()
                    self.conexoes_ativas -= 1
                    
            except Exception as e:
                if self.executando:
                    self._log(f"⚠️ Erro no servidor: {str(e)}", 'warning')
                    
                    # Tentar reconectar se configurado
                    if self.config.auto_reconectar:
                        self._tentar_reconexao()
                break
    
    def _forward_bidirecional(self, conn_local: socket.socket, 
                             canal: paramiko.Channel, endereco: tuple):
        """Gerencia forwarding bidirecional de dados"""
        
        def forward_local_remoto():
            """Local → Remoto"""
            try:
                while True:
                    dados = conn_local.recv(8192)
                    if len(dados) == 0:
                        break
                    canal.send(dados)
                    self.total_bytes_transferidos += len(dados)
            except:
                pass
        
        def forward_remoto_local():
            """Remoto → Local"""
            try:
                while True:
                    dados = canal.recv(8192)
                    if len(dados) == 0:
                        break
                    conn_local.send(dados)
                    self.total_bytes_transferidos += len(dados)
            except:
                pass
        
        try:
            # Criar threads para cada direção
            t1 = threading.Thread(target=forward_local_remoto, daemon=True)
            t2 = threading.Thread(target=forward_remoto_local, daemon=True)
            
            t1.start()
            t2.start()
            
            t1.join()
            t2.join()
            
        finally:
            try:
                canal.close()
                conn_local.close()
            except:
                pass
            self.conexoes_ativas -= 1
            self._log(f"📤 Conexão {endereco} encerrada")
    
    def _tentar_reconexao(self):
        """Tenta reconectar ao SSH"""
        if self.tentativas_reconexao >= self.config.max_tentativas_reconexao:
            self._log("❌ Máximo de tentativas de reconexão atingido", 'error')
            self._mudar_estado(EstadoTunel.ERRO)
            return
        
        self._mudar_estado(EstadoTunel.RECONECTANDO)
        self.tentativas_reconexao += 1
        
        self._log(f"🔄 Tentando reconectar ({self.tentativas_reconexao}/"
                 f"{self.config.max_tentativas_reconexao})...")
        
        time.sleep(2)
        
        if self.conectar():
            if self.criar_tunel():
                self.tentativas_reconexao = 0
                self._log("✅ Reconexão bem-sucedida")
            else:
                self._mudar_estado(EstadoTunel.ERRO)
        else:
            self._mudar_estado(EstadoTunel.ERRO)
    
    def desconectar(self):
        """Fecha túnel e conexão SSH"""
        self._log("🔌 Encerrando túnel SSH...")
        self.executando = False
        
        # Fechar socket local
        if self.socket_local:
            try:
                self.socket_local.close()
            except:
                pass
        
        # Fechar cliente SSH
        if self.cliente_ssh:
            try:
                self.cliente_ssh.close()
            except:
                pass
        
        self._mudar_estado(EstadoTunel.DESCONECTADO)
        self._log("✅ Túnel SSH encerrado")
    
    def is_conectado(self) -> bool:
        """Verifica se está conectado"""
        return self.estado == EstadoTunel.CONECTADO and self.executando
    
    def obter_estatisticas(self) -> dict:
        """Obtém estatísticas do túnel"""
        return {
            'estado': self.estado.name,
            'conexoes_ativas': self.conexoes_ativas,
            'bytes_transferidos': self.total_bytes_transferidos,
            'tentativas_reconexao': self.tentativas_reconexao,
            'porta_local': self.porta_local
        }


class GerenciadorTunelSSH:
    """Gerenciador simplificado para criação de túneis SSH"""
    
    @staticmethod
    def criar_conexao(
        servidor_host: str,
        servidor_porta: int,
        usar_ssh: bool = False,
        config_ssh: Optional[ConfiguracaoSSH] = None,
        callback_log: Optional[Callable] = None
    ) -> Tuple[Optional[str], Optional[int], Optional[TunelSSHAvancado]]:
        """
        Cria conexão com ou sem SSH
        
        Returns:
            (host_final, porta_final, tunel_ssh ou None)
        """
        if not usar_ssh:
            if callback_log:
                callback_log("📡 Conexão direta (sem SSH)")
            return (servidor_host, servidor_porta, None)
        
        if not config_ssh:
            if callback_log:
                callback_log("❌ Configuração SSH não fornecida")
            return (None, None, None)
        
        # Criar túnel
        if callback_log:
            callback_log("🔐 Criando túnel SSH...")
        
        tunel = TunelSSHAvancado(
            config_ssh=config_ssh,
            host_remoto=servidor_host,
            porta_remota=servidor_porta
        )
        
        if callback_log:
            tunel.set_callback_log(callback_log)
        
        # Conectar
        if not tunel.conectar():
            return (None, None, None)
        
        # Criar túnel
        porta_local = tunel.criar_tunel()
        if not porta_local:
            tunel.desconectar()
            return (None, None, None)
        
        # Aguardar túnel estabilizar
        time.sleep(0.5)
        
        return ('127.0.0.1', porta_local, tunel)
    
    @staticmethod
    def fechar_conexao(tunel: Optional[TunelSSHAvancado]):
        """Fecha túnel SSH"""
        if tunel:
            tunel.desconectar()


# Funções auxiliares para compatibilidade
def criar_tunel_simples(ssh_host: str, ssh_porta: int, ssh_usuario: str,
                       ssh_senha: str, servidor_host: str, servidor_porta: int,
                       callback_log: Optional[Callable] = None) -> Tuple:
    """Cria túnel SSH de forma simplificada (compatibilidade)"""
    config = ConfiguracaoSSH(
        host=ssh_host,
        porta=ssh_porta,
        usuario=ssh_usuario,
        senha=ssh_senha
    )
    
    return GerenciadorTunelSSH.criar_conexao(
        servidor_host=servidor_host,
        servidor_porta=servidor_porta,
        usar_ssh=True,
        config_ssh=config,
        callback_log=callback_log
    )