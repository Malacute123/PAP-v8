"""
Interface Gráfica do Servidor - Sistema de Transmissão Segura v4.0
Redesenhada para a estrutura do projeto refatorado.

Importações corretas para src/transmissao_segura/
Uso: python scripts/iniciar_servidor.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os
import subprocess
import platform
from pathlib import Path
from datetime import datetime
from typing import Optional

# ─── Imports do projeto (estrutura src/transmissao_segura/) ───────────────────
try:
    from transmissao_segura.rede.servidor import ServidorTransmissaoV4
    from transmissao_segura.utils.formatacao import formatar_bytes
    from transmissao_segura.rede.utils import obter_ip_local
except ImportError:
    # Fallback para execução directa (ex: python servidor_gui.py)
    try:
        from rede.servidor import ServidorTransmissaoV4
        from utils.formatacao import formatar_bytes
        from rede.utils import obter_ip_local
    except ImportError:
        # Stubs para desenvolvimento/teste sem dependências
        class ServidorTransmissaoV4:
            def __init__(self, host='0.0.0.0', porta=5555): self.porta = porta
            def iniciar(self): return True
            def parar(self): pass
            def obter_estatisticas(self): return {'ficheiros_recebidos': 0, 'bytes_recebidos': 0, 'conexoes_ativas': 0}
            def set_callback_log(self, cb): pass
            def set_callback_ficheiro_recebido(self, cb): pass
            def set_callback_conexao(self, cb): pass
        def formatar_bytes(n): return f"{n} B"
        def obter_ip_local(): return "127.0.0.1"


# ─── Paleta de cores ──────────────────────────────────────────────────────────
C = {
    'bg':          '#0F1117',   # fundo principal escuro
    'surface':     '#1A1D27',   # cards e painéis
    'surface2':    '#252836',   # campos de input
    'border':      '#2E3347',   # bordas
    'accent':      '#5B7CF6',   # azul-índigo principal
    'accent_dim':  '#3D5AE0',   # hover do accent
    'green':       '#34D399',   # sucesso
    'red':         '#F87171',   # erro/parar
    'orange':      '#FBBF24',   # aviso
    'text':        '#E2E8F0',   # texto principal
    'text_dim':    '#94A3B8',   # texto secundário
    'text_muted':  '#4A5568',   # texto muted
    'log_bg':      '#0D1014',   # fundo do log
    'log_ts':      '#4A5568',   # timestamp no log
    'log_info':    '#60A5FA',
    'log_ok':      '#34D399',
    'log_warn':    '#FBBF24',
    'log_err':     '#F87171',
}


def _btn(parent, text, command, bg, fg='white', font_size=10, padx=20, pady=9, **kw):
    """Botão flat customizado."""
    b = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
        font=('Segoe UI', font_size, 'bold'),
        relief='flat', bd=0, cursor='hand2',
        padx=padx, pady=pady, **kw
    )
    def on_enter(e): b.config(bg=_darken(bg))
    def on_leave(e): b.config(bg=bg)
    b.bind('<Enter>', on_enter)
    b.bind('<Leave>', on_leave)
    return b


def _darken(hex_color, factor=0.85):
    """Escurece uma cor hex."""
    h = hex_color.lstrip('#')
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return '#{:02x}{:02x}{:02x}'.format(int(r*factor), int(g*factor), int(b*factor))


def _label(parent, text, size=10, bold=False, color=None, **kw):
    return tk.Label(
        parent, text=text,
        font=('Segoe UI', size, 'bold' if bold else 'normal'),
        bg=kw.pop('bg', C['surface']),
        fg=color or C['text'],
        **kw
    )


def _entry(parent, width=18, show=None):
    e = tk.Entry(
        parent, width=width, show=show,
        font=('Segoe UI', 10),
        bg=C['surface2'], fg=C['text'],
        insertbackground=C['text'],
        relief='flat', bd=0,
        highlightthickness=1,
        highlightbackground=C['border'],
        highlightcolor=C['accent']
    )
    return e


def _separator(parent, color=None, height=1):
    return tk.Frame(parent, bg=color or C['border'], height=height)


class StatCard(tk.Frame):
    """Card de estatística com valor grande."""
    def __init__(self, parent, icon, label, value='0', accent=C['accent'], **kw):
        super().__init__(parent, bg=C['surface2'], **kw)
        self.config(padx=16, pady=14)
        _label(self, icon, size=22, bg=C['surface2']).pack(anchor='w')
        _label(self, label, size=8, color=C['text_dim'], bg=C['surface2']).pack(anchor='w', pady=(2, 4))
        self.val_lbl = _label(self, value, size=20, bold=True, color=accent, bg=C['surface2'])
        self.val_lbl.pack(anchor='w')

    def set(self, value):
        self.val_lbl.config(text=str(value))


class PulsingDot(tk.Canvas):
    """Indicador de status animado."""
    def __init__(self, parent, size=14, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=C['surface'], highlightthickness=0, **kw)
        self._size = size
        self._dot = self.create_oval(2, 2, size-2, size-2, fill=C['red'], outline='')
        self._state = False
        self._anim_step = 0

    def set_active(self, active: bool):
        self._state = active
        if active:
            self._animate()
        else:
            self.itemconfig(self._dot, fill=C['red'])

    def _animate(self):
        if not self._state:
            return
        colors = [C['green'], '#5EE7B0', C['green'], '#2BBD87']
        self.itemconfig(self._dot, fill=colors[self._anim_step % len(colors)])
        self._anim_step += 1
        self.after(600, self._animate)


class ServidorGUI:
    """Interface gráfica do Servidor – v4.0 Refatorada."""

    DIR_RECEBIDOS = Path("data/recebidos")

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Servidor · Transmissão Segura v4.0")
        self.root.geometry("1150x820")
        self.root.minsize(960, 700)
        self.root.configure(bg=C['bg'])

        # Estado
        self.servidor: Optional[ServidorTransmissaoV4] = None
        self.ativo = False
        self._stats = {'ficheiros': 0, 'bytes': 0, 'conexoes': 0}
        self._conexoes_hist = []

        self._build_ui()
        self._log("Sistema inicializado", 'info')
        self._log(f"IP local detectado: {obter_ip_local()}", 'info')
        self._log("Aguardando início do servidor…", 'info')
        self._tick_hora()

        self.root.protocol("WM_DELETE_WINDOW", self._fechar)

    # ─── Construção da UI ─────────────────────────────────────────────────────

    def _build_ui(self):
        # Sidebar esquerda
        sidebar = tk.Frame(self.root, bg=C['surface'], width=310)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)

        self._build_sidebar(sidebar)

        # Área principal direita
        main = tk.Frame(self.root, bg=C['bg'])
        main.pack(side='left', fill='both', expand=True)

        self._build_header(main)
        self._build_stats(main)
        self._build_log_area(main)
        self._build_statusbar(main)

    def _build_sidebar(self, parent):
        # Logo / título
        brand = tk.Frame(parent, bg=C['accent'], height=70)
        brand.pack(fill='x')
        brand.pack_propagate(False)
        tk.Label(brand, text="🖥  Servidor", font=('Segoe UI', 15, 'bold'),
                 bg=C['accent'], fg='white').pack(expand=True)

        scroll_frame = tk.Frame(parent, bg=C['surface'])
        scroll_frame.pack(fill='both', expand=True, padx=0, pady=0)

        # ── Configuração ──
        self._section(scroll_frame, "CONFIGURAÇÃO")

        row = tk.Frame(scroll_frame, bg=C['surface'])
        row.pack(fill='x', padx=16, pady=(0, 8))
        _label(row, "Host de escuta", size=9, color=C['text_dim']).pack(anchor='w')
        self._e_host = _entry(row, width=26)
        self._e_host.insert(0, "0.0.0.0")
        self._e_host.pack(fill='x', pady=(3, 0))

        row2 = tk.Frame(scroll_frame, bg=C['surface'])
        row2.pack(fill='x', padx=16, pady=(0, 12))
        _label(row2, "Porta de escuta", size=9, color=C['text_dim']).pack(anchor='w')
        self._e_porta = _entry(row2, width=10)
        self._e_porta.insert(0, "5555")
        self._e_porta.pack(anchor='w', pady=(3, 0))

        row3 = tk.Frame(scroll_frame, bg=C['surface'])
        row3.pack(fill='x', padx=16, pady=(0, 4))
        _label(row3, "Máx. conexões simultâneas", size=9, color=C['text_dim']).pack(anchor='w')
        self._e_maxconn = _entry(row3, width=10)
        self._e_maxconn.insert(0, "10")
        self._e_maxconn.pack(anchor='w', pady=(3, 0))

        _separator(scroll_frame).pack(fill='x', padx=16, pady=12)

        # ── Diretório ──
        self._section(scroll_frame, "DESTINO DOS FICHEIROS")
        dir_row = tk.Frame(scroll_frame, bg=C['surface'])
        dir_row.pack(fill='x', padx=16, pady=(0, 4))
        _label(dir_row, "Pasta de destino", size=9, color=C['text_dim']).pack(anchor='w')
        dir_inner = tk.Frame(dir_row, bg=C['surface'])
        dir_inner.pack(fill='x', pady=(3, 0))
        self._e_dir = _entry(dir_inner, width=18)
        self._e_dir.insert(0, str(self.DIR_RECEBIDOS))
        self._e_dir.pack(side='left', fill='x', expand=True)
        tk.Button(dir_inner, text="…", command=self._escolher_dir,
                  bg=C['border'], fg=C['text'], relief='flat', bd=0,
                  font=('Segoe UI', 10), padx=6, pady=3, cursor='hand2').pack(side='left', padx=(4, 0))

        _separator(scroll_frame).pack(fill='x', padx=16, pady=12)

        # ── Status ──
        self._section(scroll_frame, "STATUS")
        status_row = tk.Frame(scroll_frame, bg=C['surface'])
        status_row.pack(fill='x', padx=16, pady=(0, 12))

        dot_frame = tk.Frame(status_row, bg=C['surface'])
        dot_frame.pack(side='left')
        self._dot = PulsingDot(dot_frame)
        self._dot.pack(side='left')

        self._lbl_status = tk.Label(status_row, text="  Desligado",
                                    font=('Segoe UI', 11, 'bold'),
                                    bg=C['surface'], fg=C['red'])
        self._lbl_status.pack(side='left', padx=(6, 0))

        # ── Botões ──
        btn_frame = tk.Frame(scroll_frame, bg=C['surface'])
        btn_frame.pack(fill='x', padx=16, pady=(4, 6))

        self._btn_start = _btn(btn_frame, "▶  Iniciar Servidor",
                                self._iniciar, C['green'], pady=11)
        self._btn_start.pack(fill='x', pady=(0, 6))

        self._btn_stop = _btn(btn_frame, "⏹  Parar Servidor",
                               self._parar, C['red'], pady=11, state='disabled')
        self._btn_stop.pack(fill='x', pady=(0, 6))

        _btn(btn_frame, "📁  Abrir Pasta de Destino",
             self._abrir_dir, C['surface2'], fg=C['text_dim'], pady=8).pack(fill='x')

        _separator(scroll_frame).pack(fill='x', padx=16, pady=12)

        # ── Conexões recentes ──
        self._section(scroll_frame, "CONEXÕES RECENTES")
        conn_frame = tk.Frame(scroll_frame, bg=C['surface2'])
        conn_frame.pack(fill='both', expand=True, padx=16, pady=(0, 16))

        self._conn_list = tk.Listbox(
            conn_frame, font=('Consolas', 8),
            bg=C['surface2'], fg=C['text_dim'],
            selectbackground=C['border'], activestyle='none',
            relief='flat', bd=0, highlightthickness=0, height=8
        )
        sb = tk.Scrollbar(conn_frame, command=self._conn_list.yview,
                          bg=C['surface2'], troughcolor=C['surface2'])
        self._conn_list.configure(yscrollcommand=sb.set)
        self._conn_list.pack(side='left', fill='both', expand=True, padx=6, pady=6)
        sb.pack(side='right', fill='y')

    def _build_header(self, parent):
        hdr = tk.Frame(parent, bg=C['bg'], pady=18)
        hdr.pack(fill='x', padx=24)
        _label(hdr, "Painel do Servidor", size=20, bold=True,
               bg=C['bg'], color=C['text']).pack(side='left')
        self._lbl_hora = _label(hdr, "", size=10, bg=C['bg'], color=C['text_dim'])
        self._lbl_hora.pack(side='right', padx=(0, 4))
        _label(hdr, "🕐", size=11, bg=C['bg'], color=C['text_dim']).pack(side='right')

    def _build_stats(self, parent):
        stats_frame = tk.Frame(parent, bg=C['bg'])
        stats_frame.pack(fill='x', padx=24, pady=(0, 18))
        stats_frame.columnconfigure((0, 1, 2), weight=1)

        self._card_files = StatCard(stats_frame, "📄", "Ficheiros Recebidos",
                                     accent=C['green'])
        self._card_files.grid(row=0, column=0, sticky='ew', padx=(0, 8))

        self._card_bytes = StatCard(stats_frame, "💾", "Total Recebido",
                                     accent=C['accent'])
        self._card_bytes.grid(row=0, column=1, sticky='ew', padx=4)

        self._card_conn = StatCard(stats_frame, "🔗", "Conexões Ativas",
                                    accent=C['orange'])
        self._card_conn.grid(row=0, column=2, sticky='ew', padx=(8, 0))

    def _build_log_area(self, parent):
        log_hdr = tk.Frame(parent, bg=C['bg'])
        log_hdr.pack(fill='x', padx=24, pady=(0, 8))
        _label(log_hdr, "Log de Atividades", size=13, bold=True,
               bg=C['bg'], color=C['text']).pack(side='left')

        # Toolbar
        tb = tk.Frame(log_hdr, bg=C['bg'])
        tb.pack(side='right')
        for txt, cmd in [("🗑 Limpar", self._limpar_log),
                          ("💾 Salvar", self._salvar_log),
                          ("📋 Copiar", self._copiar_log)]:
            tk.Button(tb, text=txt, command=cmd,
                      bg=C['surface2'], fg=C['text_dim'],
                      relief='flat', bd=0, cursor='hand2',
                      font=('Segoe UI', 9), padx=10, pady=5).pack(side='left', padx=3)

        # Área de texto
        log_wrap = tk.Frame(parent, bg=C['log_bg'])
        log_wrap.pack(fill='both', expand=True, padx=24, pady=(0, 0))

        self._log_widget = scrolledtext.ScrolledText(
            log_wrap,
            font=('Consolas', 9), bg=C['log_bg'], fg=C['text'],
            insertbackground=C['text'], relief='flat', bd=0,
            padx=14, pady=10, wrap='word',
            state='disabled'
        )
        self._log_widget.pack(fill='both', expand=True)
        self._log_widget.tag_config('ts',   foreground=C['log_ts'])
        self._log_widget.tag_config('info', foreground=C['log_info'])
        self._log_widget.tag_config('ok',   foreground=C['log_ok'])
        self._log_widget.tag_config('warn', foreground=C['log_warn'])
        self._log_widget.tag_config('err',  foreground=C['log_err'])

    def _build_statusbar(self, parent):
        bar = tk.Frame(parent, bg=C['surface'], height=28)
        bar.pack(fill='x', side='bottom')
        bar.pack_propagate(False)
        self._lbl_bar = tk.Label(bar, text="Pronto", bg=C['surface'], fg=C['text_dim'],
                                  font=('Segoe UI', 8), anchor='w', padx=12)
        self._lbl_bar.pack(side='left', fill='x', expand=True)
        tk.Label(bar, text="Transmissão Segura v4.0",
                 bg=C['surface'], fg=C['text_muted'],
                 font=('Segoe UI', 8), padx=12).pack(side='right')

    # ─── Helpers visuais ──────────────────────────────────────────────────────

    def _section(self, parent, text):
        f = tk.Frame(parent, bg=C['surface'])
        f.pack(fill='x', padx=16, pady=(10, 6))
        tk.Label(f, text=text, font=('Segoe UI', 7, 'bold'),
                 bg=C['surface'], fg=C['text_muted']).pack(side='left')
        tk.Frame(f, bg=C['border'], height=1).pack(side='left', fill='x', expand=True, padx=(8, 0))

    # ─── Lógica ───────────────────────────────────────────────────────────────

    def _iniciar(self):
        try:
            porta = int(self._e_porta.get())
            if not 1 <= porta <= 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Porta inválida! Use um número entre 1 e 65535.")
            return

        host = self._e_host.get().strip() or '0.0.0.0'
        dir_dest = self._e_dir.get().strip()
        Path(dir_dest).mkdir(parents=True, exist_ok=True)

        self.servidor = ServidorTransmissaoV4(host=host, porta=porta)

        self.servidor.set_callback_log(
            lambda m, t: self.root.after(0, lambda msg=m, tp=t: self._log(msg, tp)))
        self.servidor.set_callback_ficheiro_recebido(
            lambda n: self.root.after(0, lambda nome=n: self._on_file(nome)))
        self.servidor.set_callback_conexao(
            lambda ip, c: self.root.after(0, lambda i=ip, co=c: self._on_conn(i, co)))

        def _run():
            ok = self.servidor.iniciar()
            self.root.after(0, self._on_started if ok else self._on_start_fail)

        threading.Thread(target=_run, daemon=True).start()
        self._log(f"Iniciando servidor em {host}:{porta}…", 'info')

    def _on_started(self):
        self.ativo = True
        self._btn_start.config(state='disabled', bg=C['text_muted'])
        self._btn_stop.config(state='normal', bg=C['red'])
        self._e_porta.config(state='disabled')
        self._e_host.config(state='disabled')
        self._lbl_status.config(text="  Ativo", fg=C['green'])
        self._dot.set_active(True)
        self._lbl_bar.config(text=f"Servidor ativo · escutando na porta {self._e_porta.get()}")
        self._log(f"✓ Servidor iniciado com sucesso · porta {self._e_porta.get()}", 'ok')
        self._tick_stats()

    def _on_start_fail(self):
        messagebox.showerror("Erro", "Falha ao iniciar o servidor.\nVerifica se a porta está disponível.")
        self._log("✗ Falha ao iniciar o servidor", 'err')
        self.servidor = None

    def _parar(self):
        if not messagebox.askyesno("Confirmar", "Parar o servidor e encerrar todas as conexões?"):
            return
        def _run():
            if self.servidor:
                self.servidor.parar()
            self.root.after(0, self._on_stopped)
        threading.Thread(target=_run, daemon=True).start()

    def _on_stopped(self):
        self.ativo = False
        self.servidor = None
        self._btn_start.config(state='normal', bg=C['green'])
        self._btn_stop.config(state='disabled', bg=C['text_muted'])
        self._e_porta.config(state='normal')
        self._e_host.config(state='normal')
        self._lbl_status.config(text="  Desligado", fg=C['red'])
        self._dot.set_active(False)
        self._lbl_bar.config(text="Servidor desligado")
        self._log("Servidor desligado", 'warn')

    def _on_file(self, nome):
        self._stats['ficheiros'] += 1
        self._card_files.set(self._stats['ficheiros'])
        self._log(f"📥 Ficheiro recebido: {nome}", 'ok')

    def _on_conn(self, ip, conectou):
        ts = datetime.now().strftime("%H:%M:%S")
        if conectou:
            self._stats['conexoes'] += 1
            self._conn_list.insert(0, f"→ {ts}  {ip}")
        else:
            self._conn_list.insert(0, f"← {ts}  {ip} desconectou")
        if self._conn_list.size() > 30:
            self._conn_list.delete(30, 'end')
        self._card_conn.set(max(0, self._stats['conexoes']))

    def _tick_stats(self):
        if self.ativo and self.servidor:
            try:
                s = self.servidor.obter_estatisticas()
                self._card_files.set(s.get('ficheiros_recebidos', 0))
                self._card_bytes.set(formatar_bytes(s.get('bytes_recebidos', 0)))
                self._card_conn.set(s.get('conexoes_ativas', 0))
            except Exception:
                pass
            self.root.after(2000, self._tick_stats)

    def _tick_hora(self):
        self._lbl_hora.config(text=datetime.now().strftime("%H:%M:%S"))
        self.root.after(1000, self._tick_hora)

    # ─── Log ──────────────────────────────────────────────────────────────────

    def _log(self, msg, tipo='info'):
        tag_map = {'info': 'info', 'success': 'ok', 'ok': 'ok',
                   'warning': 'warn', 'warn': 'warn', 'error': 'err', 'err': 'err'}
        tag = tag_map.get(tipo, 'info')
        ts = datetime.now().strftime("%H:%M:%S")
        self._log_widget.config(state='normal')
        self._log_widget.insert('end', f"[{ts}]  ", 'ts')
        self._log_widget.insert('end', f"{msg}\n", tag)
        self._log_widget.see('end')
        self._log_widget.config(state='disabled')

    def _limpar_log(self):
        self._log_widget.config(state='normal')
        self._log_widget.delete('1.0', 'end')
        self._log_widget.config(state='disabled')
        self._log("Log limpo", 'info')

    def _salvar_log(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")],
            initialfile=f"servidor_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(self._log_widget.get('1.0', 'end'))
            messagebox.showinfo("Guardado", f"Log guardado em:\n{path}")

    def _copiar_log(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self._log_widget.get('1.0', 'end'))
        self._log("Log copiado para a área de transferência", 'info')

    # ─── Utilidades ───────────────────────────────────────────────────────────

    def _escolher_dir(self):
        d = filedialog.askdirectory(title="Escolher pasta de destino")
        if d:
            self._e_dir.delete(0, 'end')
            self._e_dir.insert(0, d)

    def _abrir_dir(self):
        d = Path(self._e_dir.get().strip() or str(self.DIR_RECEBIDOS))
        d.mkdir(parents=True, exist_ok=True)
        try:
            if platform.system() == 'Windows':
                os.startfile(d)
            elif platform.system() == 'Darwin':
                subprocess.Popen(['open', d])
            else:
                subprocess.Popen(['xdg-open', d])
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir a pasta:\n{e}")

    def _fechar(self):
        if self.ativo:
            if not messagebox.askyesno("Sair", "O servidor está ativo. Deseja encerrar mesmo assim?"):
                return
            if self.servidor:
                self.servidor.parar()
        self.root.destroy()


# ─── Ponto de entrada ─────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    ServidorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()