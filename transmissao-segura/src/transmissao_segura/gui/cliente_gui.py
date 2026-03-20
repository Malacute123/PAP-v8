"""
Interface Gráfica do Cliente - Sistema de Transmissão Segura v4.0
Redesenhada com imports corretos para src/transmissao_segura/
Suporta drag & drop e seleção múltipla de ficheiros.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, List

from transmissao_segura.rede.cliente import ClienteTransmissaoV4
from transmissao_segura.utils.formatacao import formatar_bytes

# ─── Paleta ───────────────────────────────────────────────────────────────────
C = {
    'bg':         '#0F1117',
    'surface':    '#1A1D27',
    'surface2':   '#252836',
    'border':     '#2E3347',
    'accent':     '#5B7CF6',
    'green':      '#34D399',
    'red':        '#F87171',
    'orange':     '#FBBF24',
    'text':       '#E2E8F0',
    'text_dim':   '#94A3B8',
    'text_muted': '#4A5568',
    'log_bg':     '#0D1014',
    'log_ts':     '#4A5568',
    'log_info':   '#60A5FA',
    'log_ok':     '#34D399',
    'log_warn':   '#FBBF24',
    'log_err':    '#F87171',
    'drop_idle':  '#1A2035',
    'drop_hover': '#1C2A1C',
}


def _darken(hex_color, f=0.82):
    h = hex_color.lstrip('#')
    r, g, b = int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16)
    return '#{:02x}{:02x}{:02x}'.format(int(r*f), int(g*f), int(b*f))


def _btn(parent, text, command, bg, fg='white', size=10, padx=18, pady=9, **kw):
    b = tk.Button(parent, text=text, command=command,
                  bg=bg, fg=fg, activebackground=_darken(bg),
                  activeforeground=fg, font=('Segoe UI', size, 'bold'),
                  relief='flat', bd=0, cursor='hand2',
                  padx=padx, pady=pady, **kw)
    b.bind('<Enter>', lambda e: b.config(bg=_darken(bg)))
    b.bind('<Leave>', lambda e: b.config(bg=bg))
    return b


def _label(parent, text, size=10, bold=False, color=None, bg=None, **kw):
    return tk.Label(parent, text=text,
                    font=('Segoe UI', size, 'bold' if bold else 'normal'),
                    bg=bg or C['surface'], fg=color or C['text'], **kw)


def _entry(parent, width=20, show=None, **kw):
    return tk.Entry(parent, width=width, show=show,
                    font=('Segoe UI', 10), bg=C['surface2'], fg=C['text'],
                    insertbackground=C['text'], relief='flat', bd=0,
                    highlightthickness=1, highlightbackground=C['border'],
                    highlightcolor=C['accent'], **kw)


def _sep(parent):
    return tk.Frame(parent, bg=C['border'], height=1)


def _section(parent, text, bg=None):
    bg = bg or C['surface']
    f = tk.Frame(parent, bg=bg)
    f.pack(fill='x', padx=16, pady=(10, 6))
    tk.Label(f, text=text, font=('Segoe UI', 7, 'bold'),
             bg=bg, fg=C['text_muted']).pack(side='left')
    tk.Frame(f, bg=C['border'], height=1).pack(
        side='left', fill='x', expand=True, padx=(8, 0))


# ─── Item da fila ──────────────────────────────────────────────────────────────

class FileQueueItem(tk.Frame):
    STATUS_COLORS = {
        'aguarda':  C['text_dim'],
        'enviando': C['accent'],
        'ok':       C['green'],
        'erro':     C['red'],
        'cancelado': C['orange'],
    }

    def __init__(self, parent, index: int, path: str, on_remove, **kw):
        super().__init__(parent, bg=C['surface2'], **kw)
        self.path = path
        self._index = index
        self._status = 'aguarda'
        self.config(padx=10, pady=8)

        name = os.path.basename(path)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        ext = Path(path).suffix.lower().lstrip('.')
        icon = {'pdf': '📄', 'zip': '🗜', 'rar': '🗜', 'mp4': '🎬', 'avi': '🎬',
                'jpg': '🖼', 'jpeg': '🖼', 'png': '🖼', 'mp3': '🎵', 'wav': '🎵'}.get(ext, '📄')

        info = tk.Frame(self, bg=C['surface2'])
        info.pack(side='left', fill='x', expand=True)
        tk.Label(info, text=icon, font=('Segoe UI', 14),
                 bg=C['surface2'], fg=C['text']).pack(side='left', padx=(0, 8))

        txt = tk.Frame(info, bg=C['surface2'])
        txt.pack(side='left', fill='x', expand=True)
        tk.Label(txt, text=name, font=('Segoe UI', 9, 'bold'),
                 bg=C['surface2'], fg=C['text'], anchor='w').pack(anchor='w')
        tk.Label(txt, text=formatar_bytes(size), font=('Segoe UI', 8),
                 bg=C['surface2'], fg=C['text_dim'], anchor='w').pack(anchor='w')

        right = tk.Frame(self, bg=C['surface2'])
        right.pack(side='right', padx=(8, 0))

        self._lbl_status = tk.Label(right, text="aguarda",
                                     font=('Segoe UI', 8), bg=C['surface2'],
                                     fg=C['text_dim'])
        self._lbl_status.pack(anchor='e')

        style = ttk.Style()
        try:
            style.configure('TProgressbar', troughcolor=C['surface2'],
                            background=C['accent'])
        except Exception:
            pass
        self._pbar = ttk.Progressbar(right, length=120, mode='determinate')
        self._pbar.pack(pady=(3, 0))

        tk.Button(right, text="✕", command=lambda: on_remove(index),
                  bg=C['surface2'], fg=C['text_muted'], relief='flat', bd=0,
                  font=('Segoe UI', 10), cursor='hand2', padx=4).pack(side='right', padx=(8, 0))

        _sep(self).pack(fill='x', pady=(8, 0))

    def set_status(self, status: str, progress: int = 0, msg: str = ''):
        self._status = status
        color = self.STATUS_COLORS.get(status, C['text_dim'])
        self._lbl_status.config(text=msg or status, fg=color)
        self._pbar['value'] = progress

    def get_status(self):
        return self._status


# ─── Zona de Drop ─────────────────────────────────────────────────────────────

class DropZone(tk.Frame):
    def __init__(self, parent, on_files, **kw):
        super().__init__(parent, bg=C['drop_idle'], height=110, **kw)
        self.pack_propagate(False)
        self._on_files = on_files
        self._dnd_available = False

        inner = tk.Frame(self, bg=C['drop_idle'])
        inner.place(relx=0.5, rely=0.5, anchor='center')

        self._icon = tk.Label(inner, text="⬆", font=('Segoe UI', 26),
                               bg=C['drop_idle'], fg=C['text_dim'])
        self._icon.pack()
        self._lbl = tk.Label(inner,
                              text="Arraste ficheiros aqui  ·  Múltiplos ficheiros suportados",
                              font=('Segoe UI', 10), bg=C['drop_idle'], fg=C['text_dim'])
        self._lbl.pack(pady=(4, 0))
        self._sub = tk.Label(inner, text="ou usa o botão  ➕ Adicionar Ficheiros  abaixo",
                              font=('Segoe UI', 8), bg=C['drop_idle'], fg=C['text_muted'])
        self._sub.pack()

        self._try_dnd(inner)

    def _try_dnd(self, inner):
        try:
            from tkinterdnd2 import DND_FILES
            self.drop_target_register(DND_FILES)
            self.dnd_bind('<<Drop>>', self._on_drop)
            self.dnd_bind('<<DragEnter>>', lambda e: self._set_state('hover'))
            self.dnd_bind('<<DragLeave>>', lambda e: self._set_state('idle'))
            self._dnd_available = True
            self._sub.config(text="✓ Drag & Drop ativo")
        except Exception:
            self._sub.config(text="Instala tkinterdnd2 para drag & drop nativo")

    def _on_drop(self, event):
        raw = event.data.strip()
        files = []
        i, n = 0, len(raw)
        while i < n:
            if raw[i] == '{':
                j = raw.index('}', i)
                files.append(raw[i+1:j])
                i = j + 2
            else:
                j = raw.find(' ', i)
                if j == -1:
                    files.append(raw[i:])
                    break
                files.append(raw[i:j])
                i = j + 1
        files = [f for f in files if os.path.isfile(f)]
        if files:
            self._on_files(files)
        self._set_state('idle')

    def _set_state(self, state):
        colors = {'idle': (C['drop_idle'], C['text_dim']),
                  'hover': (C['drop_hover'], C['green'])}
        bg, fg = colors.get(state, colors['idle'])
        self.config(bg=bg)
        for w in self.winfo_children():
            try:
                w.config(bg=bg)
                for ww in w.winfo_children():
                    try: ww.config(bg=bg)
                    except Exception: pass
            except Exception:
                pass
        self._icon.config(fg=fg)
        self._lbl.config(bg=bg, fg=fg)


# ─── GUI Principal ────────────────────────────────────────────────────────────

class ClienteGUI:
    """Interface gráfica do Cliente – v4.0"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Cliente · Transmissão Segura v4.0")
        self.root.geometry("1180x840")
        self.root.minsize(980, 720)
        self.root.configure(bg=C['bg'])

        self._ficheiros: List[str] = []
        self._items: List[Optional[FileQueueItem]] = []
        self._enviando = False
        self._cancelar_flag = False

        self._build_ui()
        self._log("Cliente pronto para envio", 'info')
        self._log("Adiciona ficheiros à fila e configura o servidor de destino", 'info')
        self._tick_hora()
        self.root.protocol("WM_DELETE_WINDOW", self._fechar)

    def _build_ui(self):
        sidebar = tk.Frame(self.root, bg=C['surface'], width=300)
        sidebar.pack(side='right', fill='y')
        sidebar.pack_propagate(False)
        self._build_sidebar(sidebar)

        main = tk.Frame(self.root, bg=C['bg'])
        main.pack(side='left', fill='both', expand=True)
        self._build_header(main)
        self._build_queue_area(main)
        self._build_log_area(main)
        self._build_statusbar(main)

    def _build_header(self, parent):
        hdr = tk.Frame(parent, bg=C['bg'], pady=18)
        hdr.pack(fill='x', padx=24)
        _label(hdr, "📤  Envio de Ficheiros", size=20, bold=True,
               bg=C['bg'], color=C['text']).pack(side='left')
        self._lbl_hora = _label(hdr, "", size=10, bg=C['bg'], color=C['text_dim'])
        self._lbl_hora.pack(side='right')

    def _build_queue_area(self, parent):
        drop_frame = tk.Frame(parent, bg=C['bg'])
        drop_frame.pack(fill='x', padx=24, pady=(0, 10))
        self._drop_zone = DropZone(drop_frame, self._adicionar_ficheiros)
        self._drop_zone.pack(fill='x')

        actions = tk.Frame(parent, bg=C['bg'])
        actions.pack(fill='x', padx=24, pady=(0, 12))
        _btn(actions, "➕  Adicionar Ficheiros", self._escolher_ficheiros,
             C['accent'], padx=16, pady=8).pack(side='left', padx=(0, 8))
        _btn(actions, "🗂  Adicionar Pasta", self._escolher_pasta,
             C['surface2'], fg=C['text_dim'], padx=16, pady=8).pack(side='left', padx=(0, 8))
        _btn(actions, "🗑  Limpar Fila", self._limpar_fila,
             C['surface2'], fg=C['text_dim'], padx=16, pady=8).pack(side='left')
        self._lbl_count = _label(actions, "0 ficheiro(s)", size=9,
                                  bg=C['bg'], color=C['text_dim'])
        self._lbl_count.pack(side='right')

        # Fila scrollável
        queue_outer = tk.Frame(parent, bg=C['surface2'])
        queue_outer.pack(fill='both', expand=True, padx=24, pady=(0, 8))

        self._canvas_queue = tk.Canvas(queue_outer, bg=C['surface2'], highlightthickness=0)
        vscroll = tk.Scrollbar(queue_outer, orient='vertical',
                                command=self._canvas_queue.yview,
                                bg=C['surface2'], troughcolor=C['surface2'])
        self._canvas_queue.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side='right', fill='y')
        self._canvas_queue.pack(side='left', fill='both', expand=True)

        self._queue_frame = tk.Frame(self._canvas_queue, bg=C['surface2'])
        self._queue_window = self._canvas_queue.create_window(
            (0, 0), window=self._queue_frame, anchor='nw')

        self._queue_frame.bind('<Configure>',
            lambda e: self._canvas_queue.configure(
                scrollregion=self._canvas_queue.bbox('all')))
        self._canvas_queue.bind('<Configure>',
            lambda e: self._canvas_queue.itemconfig(self._queue_window, width=e.width))
        self._canvas_queue.bind_all('<MouseWheel>',
            lambda e: self._canvas_queue.yview_scroll(int(-1*(e.delta/120)), 'units'))

        # Placeholder
        self._placeholder = tk.Frame(self._queue_frame, bg=C['surface2'])
        self._placeholder.pack(expand=True, fill='both')
        tk.Label(self._placeholder, text="A fila está vazia\n\nAdiciona ficheiros acima",
                 font=('Segoe UI', 11), bg=C['surface2'],
                 fg=C['text_muted']).pack(expand=True, pady=40)

        # Botões de envio
        send_frame = tk.Frame(parent, bg=C['bg'])
        send_frame.pack(fill='x', padx=24, pady=(0, 0))

        prog_wrap = tk.Frame(send_frame, bg=C['bg'])
        prog_wrap.pack(fill='x', pady=(0, 8))
        self._lbl_prog = _label(prog_wrap, "Aguardando…", size=9,
                                 bg=C['bg'], color=C['text_dim'])
        self._lbl_prog.pack(anchor='w')
        self._pbar_global = ttk.Progressbar(prog_wrap, length=400, mode='determinate')
        self._pbar_global.pack(fill='x', pady=(3, 0))

        btns = tk.Frame(send_frame, bg=C['bg'])
        btns.pack(fill='x')
        self._btn_send = _btn(btns, "🚀  Enviar Todos", self._enviar_tudo,
                               C['green'], padx=22, pady=11)
        self._btn_send.pack(side='left', padx=(0, 10))
        self._btn_cancel = _btn(btns, "✕  Cancelar", self._cancelar,
                                 C['red'], padx=18, pady=11, state='disabled')
        self._btn_cancel.config(bg=C['text_muted'])
        self._btn_cancel.pack(side='left')
        self._lbl_result = _label(btns, "", size=10, bold=True,
                                   bg=C['bg'], color=C['green'])
        self._lbl_result.pack(side='right')

    def _build_log_area(self, parent):
        hdr = tk.Frame(parent, bg=C['bg'])
        hdr.pack(fill='x', padx=24, pady=(8, 4))
        _label(hdr, "Log", size=11, bold=True, bg=C['bg'],
               color=C['text']).pack(side='left')
        for txt, cmd in [("🗑", self._limpar_log), ("💾", self._salvar_log)]:
            tk.Button(hdr, text=txt, command=cmd,
                      bg=C['surface2'], fg=C['text_dim'], relief='flat', bd=0,
                      font=('Segoe UI', 10), padx=8, pady=3,
                      cursor='hand2').pack(side='right', padx=2)

        log_wrap = tk.Frame(parent, bg=C['log_bg'], height=140)
        log_wrap.pack(fill='x', padx=24)
        log_wrap.pack_propagate(False)

        self._log_txt = scrolledtext.ScrolledText(
            log_wrap, font=('Consolas', 8), bg=C['log_bg'], fg=C['text'],
            insertbackground=C['text'], relief='flat', bd=0,
            padx=10, pady=6, wrap='word', state='disabled', height=6)
        self._log_txt.pack(fill='both', expand=True)
        self._log_txt.tag_config('ts',   foreground=C['log_ts'])
        self._log_txt.tag_config('info', foreground=C['log_info'])
        self._log_txt.tag_config('ok',   foreground=C['log_ok'])
        self._log_txt.tag_config('warn', foreground=C['log_warn'])
        self._log_txt.tag_config('err',  foreground=C['log_err'])

    def _build_statusbar(self, parent):
        bar = tk.Frame(parent, bg=C['surface'], height=28)
        bar.pack(fill='x', side='bottom')
        bar.pack_propagate(False)
        self._lbl_bar = tk.Label(bar, text="Pronto", bg=C['surface'],
                                  fg=C['text_dim'], font=('Segoe UI', 8),
                                  anchor='w', padx=12)
        self._lbl_bar.pack(side='left', fill='x', expand=True)
        tk.Label(bar, text="Transmissão Segura v4.0", bg=C['surface'],
                 fg=C['text_muted'], font=('Segoe UI', 8), padx=12).pack(side='right')

    def _build_sidebar(self, parent):
        brand = tk.Frame(parent, bg=C['accent'], height=70)
        brand.pack(fill='x')
        brand.pack_propagate(False)
        tk.Label(brand, text="⚙  Configuração", font=('Segoe UI', 14, 'bold'),
                 bg=C['accent'], fg='white').pack(expand=True)

        _section(parent, "SERVIDOR DE DESTINO")

        f1 = tk.Frame(parent, bg=C['surface'])
        f1.pack(fill='x', padx=16, pady=(0, 8))
        _label(f1, "Endereço / IP do servidor", size=9, color=C['text_dim']).pack(anchor='w')
        self._e_host = _entry(f1, width=28)
        self._e_host.insert(0, "localhost")
        self._e_host.pack(fill='x', pady=(3, 0))

        f2 = tk.Frame(parent, bg=C['surface'])
        f2.pack(fill='x', padx=16, pady=(0, 12))
        _label(f2, "Porta", size=9, color=C['text_dim']).pack(anchor='w')
        self._e_porta = _entry(f2, width=12)
        self._e_porta.insert(0, "5555")
        self._e_porta.pack(anchor='w', pady=(3, 0))

        _sep(parent).pack(fill='x', padx=16, pady=8)
        _section(parent, "TÚNEL SSH  (opcional)")

        self._var_ssh = tk.BooleanVar(value=False)
        ssh_row = tk.Frame(parent, bg=C['surface'])
        ssh_row.pack(fill='x', padx=16, pady=(0, 8))
        tk.Checkbutton(ssh_row, text="Usar túnel SSH",
                        variable=self._var_ssh, command=self._toggle_ssh,
                        font=('Segoe UI', 9, 'bold'),
                        bg=C['surface'], fg=C['text'],
                        activebackground=C['surface'],
                        selectcolor=C['surface2'],
                        cursor='hand2').pack(anchor='w')

        self._ssh_fields = []
        self._ssh_frame = tk.Frame(parent, bg=C['surface'])
        self._ssh_frame.pack(fill='x', padx=16)

        for lbl, default, show in [
            ("Host SSH", 'localhost', None),
            ("Porta SSH", '22', None),
            ("Utilizador", '', None),
            ("Senha", '', '*'),
            ("Chave privada (caminho)", '', None),
        ]:
            f = tk.Frame(self._ssh_frame, bg=C['surface'])
            f.pack(fill='x', pady=(0, 6))
            _label(f, lbl, size=9, color=C['text_dim']).pack(anchor='w')
            e = _entry(f, width=28, show=show)
            e.insert(0, default)
            e.pack(fill='x', pady=(2, 0))
            e.config(state='disabled')
            self._ssh_fields.append(e)

        self._btn_key = tk.Button(self._ssh_frame, text="Escolher chave…",
                                   command=self._escolher_chave_ssh,
                                   bg=C['surface2'], fg=C['text_dim'],
                                   relief='flat', bd=0, font=('Segoe UI', 8),
                                   padx=8, pady=4, cursor='hand2', state='disabled')
        self._btn_key.pack(anchor='w', pady=(0, 8))

        _sep(parent).pack(fill='x', padx=16, pady=8)

        _btn(parent, "✓  Guardar Configuração", self._guardar_config,
             C['accent'], pady=10).pack(fill='x', padx=16)

        tk.Frame(parent, bg=C['surface'], height=20).pack()

    # ─── Fila ──────────────────────────────────────────────────────────────────

    def _adicionar_ficheiros(self, paths: List[str]):
        for path in paths:
            if path not in self._ficheiros and os.path.isfile(path):
                self._ficheiros.append(path)
                self._adicionar_item_fila(path)
        self._atualizar_placeholder()
        self._atualizar_count()

    def _adicionar_item_fila(self, path: str):
        if self._placeholder.winfo_ismapped():
            self._placeholder.pack_forget()
        idx = len(self._items)
        item = FileQueueItem(self._queue_frame, idx, path, self._remover_item)
        item.pack(fill='x', padx=6, pady=(6, 0))
        self._items.append(item)

    def _remover_item(self, idx: int):
        if idx < len(self._items) and self._items[idx]:
            path = self._items[idx].path
            self._items[idx].destroy()
            self._items[idx] = None
            if path in self._ficheiros:
                self._ficheiros.remove(path)
        self._atualizar_placeholder()
        self._atualizar_count()

    def _limpar_fila(self):
        for item in self._items:
            if item:
                item.destroy()
        self._items.clear()
        self._ficheiros.clear()
        self._atualizar_placeholder()
        self._atualizar_count()
        self._pbar_global['value'] = 0
        self._lbl_prog.config(text="Aguardando…")
        self._lbl_result.config(text="")

    def _atualizar_placeholder(self):
        tem = any(i for i in self._items if i)
        if tem:
            self._placeholder.pack_forget()
        else:
            self._placeholder.pack(expand=True, fill='both')

    def _atualizar_count(self):
        n = len([i for i in self._items if i])
        self._lbl_count.config(text=f"{n} ficheiro(s)")

    # ─── Seleção ───────────────────────────────────────────────────────────────

    def _escolher_ficheiros(self):
        paths = filedialog.askopenfilenames(
            title="Selecionar Ficheiros",
            filetypes=[
                ("Todos os ficheiros", "*.*"),
                ("Documentos", "*.pdf *.doc *.docx *.txt *.xlsx *.pptx"),
                ("Imagens", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                ("Vídeos", "*.mp4 *.avi *.mkv *.mov"),
                ("Áudio", "*.mp3 *.wav *.flac"),
                ("Arquivos", "*.zip *.rar *.7z *.tar *.gz"),
            ]
        )
        if paths:
            self._adicionar_ficheiros(list(paths))

    def _escolher_pasta(self):
        pasta = filedialog.askdirectory(title="Adicionar ficheiros de uma pasta")
        if pasta:
            files = [str(p) for p in Path(pasta).iterdir() if p.is_file()]
            if not files:
                messagebox.showinfo("Pasta vazia", "A pasta não contém ficheiros.")
                return
            self._adicionar_ficheiros(files)
            self._log(f"Adicionados {len(files)} ficheiros de '{pasta}'", 'info')

    # ─── SSH ───────────────────────────────────────────────────────────────────

    def _toggle_ssh(self):
        state = 'normal' if self._var_ssh.get() else 'disabled'
        for e in self._ssh_fields:
            e.config(state=state)
        self._btn_key.config(state=state)

    def _escolher_chave_ssh(self):
        path = filedialog.askopenfilename(
            title="Selecionar chave privada SSH",
            filetypes=[("Chaves SSH", "*.pem *.key id_rsa id_ed25519"), ("Todos", "*.*")]
        )
        if path:
            self._ssh_fields[4].delete(0, 'end')
            self._ssh_fields[4].insert(0, path)

    def _guardar_config(self):
        try:
            porta = int(self._e_porta.get())
            if not 1 <= porta <= 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Porta inválida!")
            return
        self._log("Configuração guardada", 'ok')
        self._lbl_bar.config(text=f"Configurado: {self._e_host.get()}:{self._e_porta.get()}")

    def _obter_config(self) -> dict:
        return {
            'host': self._e_host.get().strip(),
            'porta': int(self._e_porta.get()),
            'usar_ssh': self._var_ssh.get(),
            'ssh_host': self._ssh_fields[0].get().strip(),
            'ssh_porta': int(self._ssh_fields[1].get() or 22),
            'ssh_user': self._ssh_fields[2].get().strip(),
            'ssh_pass': self._ssh_fields[3].get(),
            'ssh_key': self._ssh_fields[4].get().strip() or None,
        }

    # ─── Envio ─────────────────────────────────────────────────────────────────

    def _enviar_tudo(self):
        ficheiros_ativos = [(i, it) for i, it in enumerate(self._items)
                            if it and it.get_status() != 'ok']
        if not ficheiros_ativos:
            messagebox.showwarning("Fila vazia", "Não há ficheiros para enviar.")
            return
        try:
            cfg = self._obter_config()
        except Exception as e:
            messagebox.showerror("Configuração inválida", str(e))
            return
        if cfg['usar_ssh'] and not cfg['ssh_user']:
            messagebox.showerror("SSH", "Preenche o utilizador SSH.")
            return

        self._enviando = True
        self._cancelar_flag = False
        self._btn_send.config(state='disabled', bg=C['text_muted'])
        self._btn_cancel.config(state='normal', bg=C['red'])
        self._lbl_result.config(text="")

        threading.Thread(target=self._thread_envio,
                         args=(ficheiros_ativos, cfg), daemon=True).start()

    def _thread_envio(self, ficheiros, cfg):
        total = len(ficheiros)
        ok_count = 0
        err_count = 0

        for n, (idx, item) in enumerate(ficheiros):
            if self._cancelar_flag:
                self.root.after(0, lambda i=idx: self._items[i] and
                                self._items[i].set_status('cancelado'))
                continue

            path = item.path
            nome = os.path.basename(path)
            self.root.after(0, lambda i=idx: self._items[i] and
                            self._items[i].set_status('enviando', 0, 'conectando…'))
            self._log(f"Enviando [{n+1}/{total}]: {nome}", 'info')

            try:
                cliente = ClienteTransmissaoV4(cfg['host'], cfg['porta'])

                if cfg['usar_ssh']:
                    cliente.configurar_ssh(
                        host=cfg['ssh_host'], porta=cfg['ssh_porta'],
                        usuario=cfg['ssh_user'], senha=cfg['ssh_pass'],
                        chave_privada=cfg['ssh_key']
                    )

                def _on_log(msg, tp, i=idx):
                    self.root.after(0, lambda: self._log(msg, tp))

                def _on_prog(pct, msg, i=idx, nn=n):
                    prog_global = ((nn / total) + (pct / (total * 100))) * 100
                    self.root.after(0, lambda: [
                        self._items[i] and self._items[i].set_status('enviando', pct, msg),
                        self._pbar_global.configure(value=prog_global),
                        self._lbl_prog.config(text=f"[{nn+1}/{total}] {nome} · {pct}%")
                    ])

                cliente.set_callback_log(_on_log)
                cliente.set_callback_progresso(_on_prog)

                sucesso = cliente.enviar_ficheiro(path)
                cliente.desconectar()

                if sucesso:
                    ok_count += 1
                    self.root.after(0, lambda i=idx, nm=nome: [
                        self._items[i] and self._items[i].set_status('ok', 100, '✓ enviado'),
                        self._log(f"✓ {nm} enviado", 'ok')
                    ])
                else:
                    raise Exception("Servidor recusou o ficheiro")

            except Exception as e:
                err_count += 1
                self.root.after(0, lambda i=idx, nm=nome, err=str(e): [
                    self._items[i] and self._items[i].set_status('erro', 0, f'✗ {err[:30]}'),
                    self._log(f"✗ Erro em {nm}: {err}", 'err')
                ])

        self.root.after(0, lambda: self._finalizar(total, ok_count, err_count))

    def _finalizar(self, total, ok, err):
        self._enviando = False
        self._cancelar_flag = False
        self._btn_send.config(state='normal', bg=C['green'])
        self._btn_cancel.config(state='disabled', bg=C['text_muted'])
        self._pbar_global['value'] = 100 if ok == total else (ok / total * 100 if total else 0)
        if err == 0:
            self._lbl_result.config(text=f"✓ {ok}/{total} enviados", fg=C['green'])
            self._lbl_prog.config(text=f"Concluído · {ok} de {total} enviados")
            self._log(f"Envio concluído: {ok}/{total}", 'ok')
        else:
            self._lbl_result.config(text=f"⚠ {ok} ok / {err} erro(s)", fg=C['orange'])
            self._log(f"Terminado: {ok} OK, {err} erro(s)", 'warn')

    def _cancelar(self):
        self._cancelar_flag = True
        self._log("Envio cancelado pelo utilizador", 'warn')
        self._btn_cancel.config(state='disabled', bg=C['text_muted'])

    # ─── Log ───────────────────────────────────────────────────────────────────

    def _log(self, msg, tipo='info'):
        tag_map = {'info': 'info', 'success': 'ok', 'ok': 'ok',
                   'warning': 'warn', 'warn': 'warn', 'error': 'err', 'err': 'err'}
        tag = tag_map.get(tipo, 'info')
        ts = datetime.now().strftime("%H:%M:%S")
        self._log_txt.config(state='normal')
        self._log_txt.insert('end', f"[{ts}] ", 'ts')
        self._log_txt.insert('end', f"{msg}\n", tag)
        self._log_txt.see('end')
        self._log_txt.config(state='disabled')

    def _limpar_log(self):
        self._log_txt.config(state='normal')
        self._log_txt.delete('1.0', 'end')
        self._log_txt.config(state='disabled')

    def _salvar_log(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt")],
            initialfile=f"cliente_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(self._log_txt.get('1.0', 'end'))
            messagebox.showinfo("Guardado", f"Log guardado em:\n{path}")

    # ─── Utils ─────────────────────────────────────────────────────────────────

    def _tick_hora(self):
        self._lbl_hora.config(text=datetime.now().strftime("%H:%M:%S"))
        self.root.after(1000, self._tick_hora)

    def _fechar(self):
        if self._enviando:
            if not messagebox.askyesno("Sair", "Envio em curso. Deseja sair mesmo assim?"):
                return
            self._cancelar_flag = True
        self.root.destroy()


# ─── Entry point ──────────────────────────────────────────────────────────────

def main():
    try:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
    except ImportError:
        root = tk.Tk()
    ClienteGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
