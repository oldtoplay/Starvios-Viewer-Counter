
import json
import math
import os
import re
import sys
import tkinter as tk
from tkinter import ttk, colorchooser, font as tkfont
import threading
import queue
import urllib.request
import webbrowser

import pystray
from PIL import Image

from api import get_viewer_count
from config import load_config, save_config, get_setting
from server import ViewerServer


APP_VERSION = "1.0.8"


class RoundedButton(tk.Canvas):
    """Botão desenhado em Canvas para manter cantos arredondados no Windows."""

    def __init__(
        self, master, text="", command=None,
        bg="#374151", fg="#ffffff",
        activebackground=None, activeforeground=None,
        font=("Arial", 9, "bold"), padx=10, pady=6,
        cursor="hand2", width=None, radius=5, **kwargs
    ):
        kwargs.pop("relief", None)

        self._text = text
        self._command = command
        self._button_bg = bg
        self._button_fg = fg
        self._active_bg = activebackground or bg
        self._active_fg = activeforeground or fg
        self._button_state = "normal"
        self._hover = False
        self._pressed = False
        self._padx = padx
        self._pady = pady
        self._radius = radius
        self._font = tkfont.Font(master=master, font=font)

        try:
            canvas_bg = master.cget("bg")
        except tk.TclError:
            canvas_bg = "#17191f"

        text_width = self._font.measure(self._text)
        if width is not None:
            text_width = max(text_width, int(width) * self._font.measure("0"))

        self._requested_width = text_width + (2 * padx) + 16
        self._requested_height = self._font.metrics("linespace") + (2 * pady) + 10

        super().__init__(
            master,
            width=self._requested_width,
            height=self._requested_height,
            bg=canvas_bg,
            bd=0,
            highlightthickness=0,
            relief="flat",
            cursor=cursor,
            takefocus=True
        )

        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Return>", lambda event: self.invoke())
        self.bind("<space>", lambda event: self.invoke())
        self._redraw()

    def _colors(self):
        if self._button_state == "disabled":
            return "#4b5563", "#9ca3af"
        if self._hover or self._pressed:
            return self._active_bg, self._active_fg
        return self._button_bg, self._button_fg

    def _redraw(self, event=None):
        self.delete("all")
        width = max(self.winfo_width(), self._requested_width)
        height = max(self.winfo_height(), self._requested_height)
        left, top, right, bottom = 1, 1, width - 1, height - 1
        radius = min(self._radius, (right - left) / 2, (bottom - top) / 2)
        fill, text_color = self._colors()

        # Um único polígono cria o retângulo com cantos pequenos e contínuos.
        # Isso evita o aspecto de círculos separados em cada canto.
        points = []
        corners = (
            (right - radius, top + radius, -90),
            (right - radius, bottom - radius, 0),
            (left + radius, bottom - radius, 90),
            (left + radius, top + radius, 180),
        )
        for center_x, center_y, start_angle in corners:
            for angle_step in range(0, 91, 15):
                angle = math.radians(start_angle + angle_step)
                points.extend((
                    center_x + radius * math.cos(angle),
                    center_y + radius * math.sin(angle)
                ))

        self.create_polygon(
            *points,
            fill=fill,
            outline=fill,
            width=0
        )
        self.create_text(width / 2, height / 2, text=self._text,
                         fill=text_color, font=self._font)

    def _on_enter(self, event=None):
        self._hover = True
        self._redraw()

    def _on_leave(self, event=None):
        self._hover = False
        self._redraw()

    def _on_press(self, event=None):
        if self._button_state == "normal":
            self._pressed = True
            self._redraw()
        return "break"

    def _on_release(self, event=None):
        was_pressed = self._pressed
        self._pressed = False
        self._redraw()
        if (
            was_pressed
            and self._button_state == "normal"
            and event is not None
            and 0 <= event.x <= self.winfo_width()
            and 0 <= event.y <= self.winfo_height()
        ):
            self.invoke()
        return "break"

    def invoke(self):
        if self._button_state == "normal" and self._command:
            return self._command()
        return None

    def configure(self, cnf=None, **kwargs):
        options = {}
        if isinstance(cnf, dict):
            options.update(cnf)
        elif cnf is not None:
            return super().configure(cnf, **kwargs)
        options.update(kwargs)

        redraw = False
        canvas_options = {}
        for key, value in options.items():
            if key == "text":
                self._text = value
                redraw = True
            elif key == "command":
                self._command = value
            elif key in ("bg", "background"):
                self._button_bg = value
                redraw = True
            elif key in ("fg", "foreground"):
                self._button_fg = value
                redraw = True
            elif key == "activebackground":
                self._active_bg = value
                redraw = True
            elif key == "activeforeground":
                self._active_fg = value
                redraw = True
            elif key == "state":
                self._button_state = value
                redraw = True
            elif key == "font":
                self._font = tkfont.Font(master=self.master, font=value)
                redraw = True
            elif key == "padx":
                self._padx = value
                redraw = True
            elif key == "pady":
                self._pady = value
                redraw = True
            elif key == "relief":
                pass
            else:
                canvas_options[key] = value

        if redraw:
            self._requested_width = self._font.measure(self._text) + (2 * self._padx) + 16
            self._requested_height = self._font.metrics("linespace") + (2 * self._pady) + 10
        if canvas_options:
            super().configure(**canvas_options)
        if redraw:
            self._redraw()

    config = configure


class StarviosViewerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Starvios Viewer Counter")

        # Usa o mesmo logotipo S no ícone da janela e da barra de tarefas.
        if getattr(sys, "frozen", False):
            resource_dir = sys._MEIPASS
        else:
            resource_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

        window_icon_path = os.path.join(
            resource_dir, "assets", "starvios.ico"
        )
        try:
            self.root.iconbitmap(window_icon_path)
        except tk.TclError:
            pass

        # Janela com tamanho fixo para manter todos os controles visíveis.
        self.root.geometry("700x800")
        self.root.minsize(700, 800)
        self.root.maxsize(700, 800)
        self.root.resizable(False, False)
        self.root.configure(bg="#17191f")

        self.config = load_config()
        self.result_queue = queue.Queue()

        self.refresh_interval = 10
        self.refresh_job = None
        self.request_running = False
        self.connected = False

        self.viewer_server = None
        self.widget_url = ""
        self.latest_release_url = ""

        self.font_color = "#FFFFFF"
        self.background_color = "#000000"

        self.setup_styles()
        self.create_interface()
        self.load_settings_into_interface()
        self.setup_system_tray()

        self.root.after(200, self.process_queue)
        self.root.after(500, self.check_for_updates)
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    # --------------------------------------------------
    # ESTILOS
    # --------------------------------------------------

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TEntry",
            padding=8,
            fieldbackground="#252832",
            foreground="#ffffff"
        )

        style.configure(
            "TButton",
            padding=8,
            font=("Arial", 9, "bold")
        )

        style.configure(
            "TCombobox",
            padding=6
        )

    # --------------------------------------------------
    # INTERFACE
    # --------------------------------------------------

    def create_interface(self):

        main = tk.Frame(
            self.root,
            bg="#17191f",
            padx=25,
            pady=20
        )
        main.pack(fill="both", expand=True)

        tk.Label(
            main,
            text="STARVIOS",
            font=("Arial", 23, "bold"),
            fg="#d946ef",
            bg="#17191f"
        ).pack(anchor="w")

        version_row = tk.Frame(main, bg="#17191f")
        version_row.pack(fill="x", pady=(0, 15))

        self.version_label = tk.Label(
            version_row,
            text=f"VIEWER COUNTER - VER {APP_VERSION}",
            font=("Arial", 10, "bold"),
            fg="#ffffff",
            bg="#17191f"
        )
        self.version_label.pack(side="left", anchor="w")

        self.update_notice = tk.Label(
            version_row,
            text="",
            font=("Arial", 8, "bold"),
            fg="#fbbf24",
            bg="#17191f"
        )

        self.update_button = RoundedButton(
            version_row,
            text="VISUALIZAR",
            command=self.open_latest_release,
            bg="#374151",
            fg="#ffffff",
            activebackground="#4b5563",
            activeforeground="#ffffff",
            font=("Arial", 8, "bold"),
            padx=8,
            pady=2,
            radius=4
        )

        # ID da transmissão
        tk.Label(
            main,
            text="ID da transmissão (_stream)",
            font=("Arial", 9, "bold"),
            fg="#d1d5db",
            bg="#17191f"
        ).pack(anchor="w")

        self.stream_id = ttk.Entry(main)
        self.stream_id.pack(fill="x", pady=(6, 10))

        # Botões principais lado a lado
        top_buttons = tk.Frame(main, bg="#17191f")
        top_buttons.pack(fill="x", pady=(0, 8))
        top_buttons.columnconfigure(0, weight=1)
        top_buttons.columnconfigure(1, weight=1)

        self.test_button = RoundedButton(
            top_buttons,
            text="TESTAR CONEXÃO",
            command=self.test_connection,
            bg="#e5e7eb",
            fg="#111827",
            activebackground="#d1d5db",
            activeforeground="#111827",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=5,
            pady=9,
            cursor="hand2"
        )
        self.test_button.grid(
            row=0, column=0, sticky="ew", padx=(0, 4)
        )

        self.exit_button = RoundedButton(
            top_buttons,
            text="ENCERRAR APLICATIVO",
            command=self.quit_app,
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=5,
            pady=9,
            cursor="hand2"
        )
        self.exit_button.grid(
            row=0, column=1, sticky="ew", padx=(4, 0)
        )

        self.status_label = tk.Label(
            main,
            text="Aguardando configuração",
            font=("Arial", 10),
            fg="#fbbf24",
            bg="#17191f"
        )
        self.status_label.pack(anchor="w", pady=(0, 12))

        # Personalização
        settings = tk.LabelFrame(
            main,
            text=" Personalização do contador ",
            bg="#17191f",
            fg="#ffffff",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=10
        )
        settings.pack(fill="x", pady=(0, 12))

        tk.Label(
            settings,
            text="Fonte",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.font_family = ttk.Combobox(
            settings,
            values=[
                "Arial",
                "Calibri",
                "Verdana",
                "Tahoma",
                "Georgia",
                "Segoe UI"
            ],
            state="readonly",
            width=18
        )
        self.font_family.grid(
            row=0, column=1, sticky="ew", padx=8
        )

        tk.Label(
            settings,
            text="Tamanho da fonte",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.font_size = ttk.Spinbox(
            settings,
            from_=12,
            to=150,
            width=8
        )
        self.font_size.grid(
            row=1, column=1, sticky="w", padx=8
        )

        tk.Label(
            settings,
            text="Cor da fonte",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=2, column=0, sticky="w", pady=5)

        RoundedButton(
            settings,
            text="Escolher cor",
            command=self.choose_font_color
        ).grid(row=2, column=1, sticky="w", padx=8)

        tk.Label(
            settings,
            text="Fundo",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=3, column=0, sticky="w", pady=5)

        self.background_mode = tk.StringVar(
            value="transparent"
        )

        background_options = tk.Frame(
            settings,
            bg="#17191f"
        )
        background_options.grid(
            row=3, column=1, sticky="w", padx=8
        )

        tk.Radiobutton(
            background_options,
            text="Transparente",
            variable=self.background_mode,
            value="transparent",
            bg="#17191f",
            fg="#ffffff",
            selectcolor="#252832",
            activebackground="#17191f"
        ).pack(anchor="w")

        tk.Radiobutton(
            background_options,
            text="Cor sólida",
            variable=self.background_mode,
            value="solid",
            bg="#17191f",
            fg="#ffffff",
            selectcolor="#252832",
            activebackground="#17191f"
        ).pack(anchor="w")

        tk.Label(
            settings,
            text="Cor do fundo",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=4, column=0, sticky="w", pady=5)

        RoundedButton(
            settings,
            text="Escolher cor",
            command=self.choose_background_color
        ).grid(row=4, column=1, sticky="w", padx=8)

        self.show_logo = tk.BooleanVar(value=False)

        tk.Checkbutton(
            settings,
            text="Exibir logo Starvios",
            variable=self.show_logo,
            bg="#17191f",
            fg="#ffffff",
            selectcolor="#252832",
            activebackground="#17191f"
        ).grid(
            row=5, column=0, columnspan=2,
            sticky="w", pady=8
        )

        tk.Label(
            settings,
            text="Tamanho da logo",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=6, column=0, sticky="w", pady=5)

        self.logo_size = ttk.Spinbox(
            settings,
            from_=16,
            to=200,
            width=8
        )
        self.logo_size.grid(
            row=6, column=1, sticky="w", padx=8
        )

        tk.Label(
            settings,
            text="Espaçamento logo/contador",
            bg="#17191f",
            fg="#d1d5db"
        ).grid(row=7, column=0, sticky="w", pady=5)

        gap_controls = tk.Frame(settings, bg="#17191f")
        gap_controls.grid(row=7, column=1, sticky="w", padx=8)
        self.logo_counter_gap_var = tk.IntVar(value=10)

        RoundedButton(
            gap_controls, text="−",
            command=lambda: self.adjust_logo_counter_gap(-1),
            bg="#374151", fg="#ffffff",
            activebackground="#4b5563", activeforeground="#ffffff",
            font=("Arial", 9, "bold"), relief="flat",
            width=3, padx=0, pady=3, cursor="hand2"
        ).pack(side="left", padx=(0, 5))

        ttk.Entry(
            gap_controls, textvariable=self.logo_counter_gap_var,
            state="readonly", justify="center", width=5
        ).pack(side="left")

        tk.Label(
            gap_controls, text="px", bg="#17191f", fg="#9ca3af"
        ).pack(side="left", padx=(4, 5))

        RoundedButton(
            gap_controls, text="+",
            command=lambda: self.adjust_logo_counter_gap(1),
            bg="#374151", fg="#ffffff",
            activebackground="#4b5563", activeforeground="#ffffff",
            font=("Arial", 9, "bold"), relief="flat",
            width=3, padx=0, pady=3, cursor="hand2"
        ).pack(side="left")

        # Painel lateral: contador de espectadores e acesso à janela Sobre.
        info_panel = tk.Frame(
            settings,
            bg="#252832",
            padx=14,
            pady=14
        )
        info_panel.grid(
            row=0,
            column=2,
            rowspan=8,
            sticky="nsew",
            padx=(18, 2),
            pady=2
        )

        tk.Label(
            info_panel,
            text="ESPECTADORES",
            font=("Arial", 9, "bold"),
            fg="#9ca3af",
            bg="#252832"
        ).pack(anchor="center", pady=(8, 4))

        self.viewer_label = tk.Label(
            info_panel,
            text="--",
            font=("Arial", 42, "bold"),
            fg="#d946ef",
            bg="#252832"
        )
        self.viewer_label.pack(anchor="center", pady=(0, 6))

        self.update_label = tk.Label(
            info_panel,
            text="Atualização automática: 10 segundos",
            font=("Arial", 8),
            fg="#9ca3af",
            bg="#252832",
            wraplength=190,
            justify="center"
        )
        self.update_label.pack(anchor="center", pady=(0, 14))

        tk.Label(
            info_panel,
            text="Starvios Viewer Counter - Projeto independente",
            font=("Arial", 8),
            fg="#6b7280",
            bg="#252832",
            justify="center"
        ).pack(anchor="center", pady=(0, 10))

        self.about_button = RoundedButton(
            info_panel,
            text="SOBRE",
            command=self.show_about,
            bg="#17191f",
            fg="#ffffff",
            activebackground="#374151",
            activeforeground="#ffffff",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2"
        )
        self.about_button.pack(fill="x", side="bottom")

        # Mantém os controles à esquerda e reserva a terceira coluna
        # para o contador e o botão Sobre.
        settings.columnconfigure(0, weight=0)
        settings.columnconfigure(1, weight=0)
        settings.columnconfigure(2, weight=1, minsize=210)

        self.save_button = RoundedButton(
            main,
            text="SALVAR CONFIGURAÇÕES",
            command=self.save_settings
        )
        self.save_button.pack(fill="x", pady=(0, 12))

        # Servidor OBS
        server_frame = tk.LabelFrame(
            main,
            text=" Servidor OBS ",
            bg="#17191f",
            fg="#ffffff",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=10
        )
        server_frame.pack(fill="x", pady=(0, 12))

        # Duas colunas: status/controle e URL/cópia
        server_columns = tk.Frame(
            server_frame,
            bg="#17191f"
        )
        server_columns.pack(fill="x")

        server_columns.columnconfigure(0, weight=1)
        server_columns.columnconfigure(1, weight=1)

        left_column = tk.Frame(
            server_columns,
            bg="#17191f"
        )
        left_column.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 4)
        )

        right_column = tk.Frame(
            server_columns,
            bg="#17191f"
        )
        right_column.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(4, 0)
        )

        self.server_status = tk.Label(
            left_column,
            text="Servidor parado",
            bg="#17191f",
            fg="#fbbf24",
            font=("Arial", 9),
            anchor="w"
        )
        self.server_status.pack(
            fill="x",
            pady=(0, 8)
        )

        self.url_label = tk.Label(
            right_column,
            text="http://127.0.0.1:8766/",
            bg="#17191f",
            fg="#d1d5db",
            font=("Arial", 9),
            anchor="w"
        )
        self.url_label.pack(
            fill="x",
            pady=(0, 8)
        )

        self.server_toggle_button = RoundedButton(
            left_column,
            text="INICIAR SERVIDOR",
            command=self.toggle_server,
            bg="#16a34a",
            fg="#ffffff",
            activebackground="#15803d",
            activeforeground="#ffffff",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=5,
            pady=9,
            cursor="hand2"
        )
        self.server_toggle_button.pack(fill="x")

        self.copy_url_button = RoundedButton(
            right_column,
            text="COPIAR URL PARA OBS",
            command=self.copy_widget_url,
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=5,
            pady=9,
            cursor="hand2"
        )
        self.copy_url_button.pack(fill="x")


    # --------------------------------------------------
    # SOBRE
    # --------------------------------------------------

    def show_about(self):
        """Exibe informações do desenvolvedor e links oficiais do canal."""
        about = tk.Toplevel(self.root)
        about.title("Sobre - Starvios Viewer Counter")
        about.geometry("390x380")
        about.resizable(False, False)
        about.configure(bg="#17191f")
        about.transient(self.root)
        about.grab_set()

        content = tk.Frame(about, bg="#17191f", padx=24, pady=20)
        content.pack(fill="both", expand=True)

        tk.Label(
            content,            text="STARVIOS VIEWER COUNTER",
            font=("Arial", 14, "bold"),
            fg="#d946ef",
            bg="#17191f"
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Projeto independente",
            font=("Arial", 9),
            fg="#9ca3af",
            bg="#17191f"
        ).pack(anchor="w", pady=(2, 16))

        tk.Label(
            content,
            text="Desenvolvido por:",
            font=("Arial", 9),
            fg="#d1d5db",
            bg="#17191f"
        ).pack(anchor="w")

        tk.Label(
            content,
            text="OldToPlay",
            font=("Arial", 12, "bold"),
            fg="#ffffff",
            bg="#17191f"
        ).pack(anchor="w", pady=(2, 12))

        links = [
            ("starvios.com/oldtoplay", "https://starvios.com/oldtoplay"),
            ("twitch.tv/oldtoplay", "https://twitch.tv/oldtoplay"),
            ("kick.com/oldtoplay", "https://kick.com/oldtoplay"),
            ("youtube.com/@oldtoplay", "https://youtube.com/@oldtoplay"),
            ("tiktok.com/@oldtoplay", "https://tiktok.com/@oldtoplay"),
        ]

        for label, url in links:
            link = tk.Label(
                content,
                text=label,
                font=("Arial", 9, "underline"),
                fg="#d946ef",
                bg="#17191f",
                cursor="hand2"
            )
            link.pack(anchor="w", pady=2)
            link.bind("<Button-1>", lambda event, target=url: webbrowser.open(target))

        RoundedButton(
            content,
            text="FECHAR",
            command=about.destroy,
            bg="#374151",
            fg="#ffffff",
            activebackground="#4b5563",
            activeforeground="#ffffff",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=18,
            pady=7,
            cursor="hand2"
        ).pack(anchor="e", pady=(14, 0))

    # --------------------------------------------------
    # CONFIGURAÇÕES
    # --------------------------------------------------

    def load_settings_into_interface(self):

        self.stream_id.insert(
            0,
            get_setting(self.config, "stream_id")
        )

        self.font_family.set(
            get_setting(self.config, "font_family")
        )

        self.font_size.delete(0, "end")
        self.font_size.insert(
            0,
            get_setting(self.config, "font_size")
        )

        self.font_color = get_setting(
            self.config, "font_color"
        )

        self.background_mode.set(
            get_setting(self.config, "background_mode")
        )

        self.background_color = get_setting(
            self.config, "background_color"
        )

        self.show_logo.set(
            get_setting(self.config, "show_logo").lower() == "true"
        )

        self.logo_size.delete(0, "end")
        self.logo_size.insert(
            0,
            get_setting(self.config, "logo_size")
        )

        self.logo_counter_gap_var.set(
            int(get_setting(self.config, "logo_counter_gap"))
        )

    def adjust_logo_counter_gap(self, amount):
        """Ajusta o espaço entre a logo e o contador em passos de 1 px."""
        current = int(self.logo_counter_gap_var.get())
        self.logo_counter_gap_var.set(max(0, min(100, current + amount)))

    def choose_font_color(self):

        color = colorchooser.askcolor(
            color=self.font_color,
            title="Escolher cor da fonte"
        )

        if color[1]:
            self.font_color = color[1]

    def choose_background_color(self):

        color = colorchooser.askcolor(
            color=self.background_color,
            title="Escolher cor do fundo"
        )

        if color[1]:
            self.background_color = color[1]

    def save_settings(self):

        try:
            font_size = int(self.font_size.get())
            logo_size = int(self.logo_size.get())
            logo_counter_gap = int(self.logo_counter_gap_var.get())

            if not 12 <= font_size <= 150:
                raise ValueError

            if not 16 <= logo_size <= 200:
                raise ValueError

            if not 0 <= logo_counter_gap <= 100:
                raise ValueError

        except ValueError:
            self.status_label.config(
                text="Verifique os tamanhos da fonte, da logo e do espaçamento.",
                fg="#f87171"
            )
            return False

        self.config["GENERAL"]["stream_id"] = (
            self.stream_id.get().strip()
        )

        self.config["GENERAL"]["font_family"] = (
            self.font_family.get()
        )

        self.config["GENERAL"]["font_size"] = str(font_size)

        self.config["GENERAL"]["font_color"] = (
            self.font_color
        )

        self.config["GENERAL"]["background_mode"] = (
            self.background_mode.get()
        )

        self.config["GENERAL"]["background_color"] = (
            self.background_color
        )

        self.config["GENERAL"]["show_logo"] = (
            str(self.show_logo.get()).lower()
        )

        self.config["GENERAL"]["logo_size"] = str(logo_size)
        self.config["GENERAL"]["logo_counter_gap"] = str(logo_counter_gap)

        save_config(self.config)

        self.status_label.config(
            text="Configurações salvas com sucesso!",
            fg="#4ade80"
        )

        return True

    # --------------------------------------------------
    # CONSULTA DA API
    # --------------------------------------------------

    def test_connection(self):

        stream_id = self.stream_id.get().strip()

        if not stream_id:
            self.status_label.config(
                text="Informe o ID da transmissão.",
                fg="#f87171"
            )
            return

        if self.request_running:
            return

        self.cancel_refresh()

        self.request_running = True
        self.test_button.config(state="disabled")

        self.status_label.config(
            text="Consultando Starvios...",
            fg="#fbbf24"
        )

        threading.Thread(
            target=self.fetch_viewers,
            args=(stream_id,),
            daemon=True
        ).start()

    def fetch_viewers(self, stream_id):

        try:
            viewers = get_viewer_count(stream_id)

            self.result_queue.put(
                ("success", viewers, stream_id)
            )

        except Exception as error:

            self.result_queue.put(
                ("error", str(error), stream_id)
            )

    def check_for_updates(self):
        """Consulta a última Release do GitHub sem bloquear a interface."""
        threading.Thread(
            target=self.fetch_latest_release,
            daemon=True
        ).start()

    def fetch_latest_release(self):
        api_url = (
            "https://api.github.com/repos/"
            "oldtoplay/Starvios-Viewer-Counter/releases/latest"
        )
        request = urllib.request.Request(
            api_url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "Starvios-Viewer-Counter"
            }
        )

        try:
            with urllib.request.urlopen(request, timeout=6) as response:
                release_data = json.loads(response.read().decode("utf-8"))

            tag_name = str(release_data.get("tag_name", "")).strip()
            match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", tag_name)
            if not match:
                return

            latest_tuple = tuple(int(part) for part in match.groups())
            current_tuple = tuple(int(part) for part in APP_VERSION.split("."))

            if latest_tuple > current_tuple:
                latest_version = ".".join(match.groups())
                release_url = release_data.get("html_url") or (
                    "https://github.com/oldtoplay/"
                    "Starvios-Viewer-Counter/releases/latest"
                )
                self.result_queue.put((
                    "update_available",
                    latest_version,
                    release_url
                ))

        except Exception:
            # Falhas de rede ou limite da API não impedem o uso do aplicativo.
            return

    def open_latest_release(self):
        """Abre a página da Release mais recente para visualizar os downloads."""
        if self.latest_release_url:
            webbrowser.open(self.latest_release_url)

    def process_queue(self):

        try:
            while True:

                queue_item = self.result_queue.get_nowait()

                if queue_item[0] == "update_available":
                    _, latest_version, release_url = queue_item
                    self.latest_release_url = release_url
                    self.update_notice.config(
                        text=f"(Nova versão {latest_version} disponível)"
                    )
                    self.update_notice.pack(side="left", padx=(8, 0))
                    self.update_button.pack(side="left", padx=(8, 0))
                    continue

                result_type, data, stream_id = queue_item

                self.request_running = False
                self.test_button.config(state="normal")

                if result_type == "success":

                    self.connected = True

                    self.viewer_label.config(
                        text=str(data)
                    )

                    self.status_label.config(
                        text="Conectado com sucesso!",
                        fg="#4ade80"
                    )

                    self.update_label.config(
                        text="Atualização automática a cada 10 segundos"
                    )

                    self.schedule_refresh(stream_id)

                else:

                    self.connected = False

                    self.status_label.config(
                        text=f"Falha na conexão: {data}",
                        fg="#f87171"
                    )

                    self.update_label.config(
                        text="Verifique o ID e sua conexão com a internet."
                    )

                    self.schedule_refresh(stream_id)

        except queue.Empty:
            pass

        if self.root.winfo_exists():
            self.root.after(200, self.process_queue)

    def schedule_refresh(self, stream_id):

        self.cancel_refresh()

        self.refresh_job = self.root.after(
            self.refresh_interval * 1000,
            lambda: self.refresh_viewers(stream_id)
        )

    def refresh_viewers(self, stream_id):

        if self.request_running:
            return

        self.request_running = True

        threading.Thread(
            target=self.fetch_viewers,
            args=(stream_id,),
            daemon=True
        ).start()

    def cancel_refresh(self):

        if self.refresh_job is not None:

            self.root.after_cancel(
                self.refresh_job
            )

            self.refresh_job = None

    # --------------------------------------------------
    # SERVIDOR OBS - BOTÃO START / STOP
    # --------------------------------------------------

    def toggle_server(self):

        if self.viewer_server and self.viewer_server.is_running():
            self.stop_server()
        else:
            self.start_server()

    def start_server(self):

        stream_id = self.stream_id.get().strip()

        if not stream_id:

            self.server_status.config(
                text="Informe o ID da transmissão.",
                fg="#f87171"
            )

            return

        if not self.save_settings():
            return

        try:

            port = int(
                get_setting(self.config, "server_port")
            )

            self.viewer_server = ViewerServer(
                host="127.0.0.1",
                port=port
            )

            self.viewer_server.start(stream_id)

            self.widget_url = f"http://127.0.0.1:{port}/"
            self.url_label.config(text=self.widget_url)

            self.server_status.config(
                text="Servidor ativo e pronto para o OBS.",
                fg="#4ade80"
            )

            self.server_toggle_button.config(
                text="PARAR SERVIDOR",
                bg="#dc2626",
                activebackground="#b91c1c"
            )

        except Exception as error:

            self.viewer_server = None

            self.server_status.config(
                text=f"Erro ao iniciar: {error}",
                fg="#f87171"
            )
    def stop_server(self):

        if self.viewer_server:

            self.viewer_server.stop()
            self.viewer_server = None

        self.server_status.config(
            text="Servidor parado.",
            fg="#fbbf24"
        )

        self.server_toggle_button.config(
            text="INICIAR SERVIDOR",
            bg="#16a34a",
            activebackground="#15803d"
        )

    def copy_widget_url(self):

        if not self.widget_url:

            self.server_status.config(
                text="Inicie o servidor antes de copiar a URL.",
                fg="#f87171"
            )

            return

        self.root.clipboard_clear()

        self.root.clipboard_append(
            self.widget_url
        )

        self.server_status.config(
            text="URL copiada para a área de transferência.",
            fg="#4ade80"
        )

    # --------------------------------------------------
    # ENCERRAMENTO
    # --------------------------------------------------

    def setup_system_tray(self):
        """Cria o ícone e o menu da área de notificação do Windows."""
        # Localiza o ícone tanto durante o desenvolvimento quanto no executável.
        if getattr(sys, "frozen", False):
            resource_dir = sys._MEIPASS
        else:
            resource_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

        icon_path = os.path.join(
            resource_dir,
            "assets",
            "starvios.png"
        )

        tray_image = Image.open(icon_path).convert("RGBA")

        menu = pystray.Menu(
            pystray.MenuItem(
                "Maximizar",
                self.tray_restore,
                default=True
            ),
            pystray.MenuItem(
                "Ativar/Desativar servidor OBS",
                self.tray_toggle_server
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Sair",
                self.tray_exit
            )
        )

        self.tray_icon = pystray.Icon(
            "StarviosViewerCounter",
            tray_image,
            "Starvios Viewer Counter",
            menu
        )
        self.tray_icon.run_detached()

    def is_server_running(self):
        return bool(
            self.viewer_server
            and self.viewer_server.is_running()
        )

    def close_app(self):
        """O X apenas oculta a janela; o aplicativo continua no tray."""
        self.root.withdraw()

    def tray_restore(self, icon=None, item=None):
        self.root.after(0, self.restore_window)

    def restore_window(self):
        self.root.deiconify()
        self.root.state("normal")
        self.root.lift()
        self.root.focus_force()

    def tray_toggle_server(self, icon=None, item=None):
        self.root.after(0, self.toggle_server)

    def tray_exit(self, icon=None, item=None):
        self.root.after(0, self.quit_app)

    def quit_app(self):
        """Encerra definitivamente o servidor, o ícone e a aplicação."""
        self.cancel_refresh()

        if self.viewer_server:
            self.viewer_server.stop()
            self.viewer_server = None

        if hasattr(self, "tray_icon"):
            self.tray_icon.stop()

        self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()

    app = StarviosViewerApp(root)

    root.mainloop()