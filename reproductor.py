"""
Surco · Reproductor de música - Proyecto Integrador, Etapa 2
Algoritmos y Complejidad Computacional (UVM)

Continúa la aplicación "Surco" de la Etapa 1 con un reproductor de escritorio.
Se construye sobre el trabajo de la Etapa 1 de Francisco Daniel Luna Perdomo:
    - algoritmos.py  -> su Quicksort y su función clave() ordenan la lista
    - audio_local.py -> su función duracion_wav() mide los archivos WAV
    - la cola de reproducción con deque, como en su reproductor de la Etapa 1
    - el diseño visual de Surco (paleta, panel lateral y barra inferior)

Bibliotecas que pide la actividad:
    - tkinter / tkinter.filedialog -> interfaz gráfica y selector de carpeta
    - pygame.mixer                 -> cargar y reproducir el audio
    - os                           -> leer la lista de canciones de una carpeta

Ejecutar:
    python reproductor.py
"""

# ---------------------------------------------------------------------------
# b) Importar todas las bibliotecas que se van a utilizar
# ---------------------------------------------------------------------------
import os                                   # listar archivos y armar rutas
import sys                                  # saber en qué sistema operativo corre
import math                                 # giro del disco y del brazo del tocadiscos
from collections import deque               # cola de reproducción (idea de la Etapa 1)
import tkinter as tk                        # ventana, etiquetas, lienzos
from tkinter import filedialog              # diálogo para elegir carpeta
from tkinter import ttk                     # tabla de canciones
from tkinter import messagebox              # avisos al usuario
from tkinter import font as tkfont           # medir el ancho de los textos

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # oculta el saludo de pygame
import pygame                               # instalar con: pip install pygame
from pygame import mixer                    # módulo de audio de pygame

from algoritmos import quicksort, clave     # Etapa 1 (Francisco): Quicksort y normalización
from audio_local import duracion_wav        # Etapa 1 (Francisco): duración de un WAV


# Formatos que pygame.mixer puede reproducir
EXTENSIONES = (".mp3", ".wav", ".ogg")

# Carpeta que se carga al abrir la aplicación (está junto a este archivo)
CARPETA_INICIAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canciones")

# ---------------------------------------------------------------------------
# Paleta de colores de Surco (la misma de la Etapa 1)
# ---------------------------------------------------------------------------
FONDO = "#15131e"          # fondo general
LATERAL = "#1d1928"        # panel izquierdo
TARJETA = "#2a2438"        # tarjeta de encabezado
TABLA = "#1c1925"          # fondo de la lista
TABLA_ALT = "#211d2b"      # cabecera de la lista
BORDE = "#3e364a"
TRANSPORTE = "#201a2a"     # barra inferior
TEXTO = "#f7f4fc"
TEXTO_SUAVE = "#c0b7ce"
ROSA = "#ff9fc5"           # color principal
ROSA_CLARO = "#ffc0d8"
ROSA_TEXTO = "#291426"     # texto sobre botones rosas
BOTON = "#272230"
BOTON_HOVER = "#393043"
SELECCION = "#443249"
NAV_ACTIVO = "#422c44"

FUENTE = "Helvetica"      # se ajusta al sistema operativo en elegir_fuente()


def elegir_fuente():
    """Elige una fuente que exista en el sistema (macOS, Windows o Linux).

    Los tamaños de letra se dan en píxeles (números negativos en tkinter) para
    que la interfaz se vea igual aunque cada sistema use distinta resolución.
    """
    global FUENTE
    if sys.platform == "darwin":
        preferidas = ["Helvetica Neue", "Helvetica"]
    elif sys.platform.startswith("win"):
        preferidas = ["Segoe UI", "Arial"]
    else:
        preferidas = ["Noto Sans", "DejaVu Sans", "Liberation Sans", "FreeSans"]
    disponibles = set(tkfont.families())
    for nombre in preferidas:
        if nombre in disponibles:
            FUENTE = nombre
            return


def formato_tiempo(segundos):
    """Convierte segundos (por ejemplo 83.4) al texto m:ss (1:23)."""
    segundos = int(segundos)
    return f"{segundos // 60}:{segundos % 60:02d}"


def medir_duracion(ruta):
    """Duración en segundos. Para WAV usa duracion_wav() de la Etapa 1;
    para MP3 y OGG (o un WAV comprimido) la calcula pygame."""
    if ruta.lower().endswith(".wav"):
        try:
            return duracion_wav(ruta)
        except ValueError:
            pass
    return mixer.Sound(ruta).get_length()


def mezclar_color(c1, c2, t):
    """Color intermedio entre c1 y c2 (t = 0 da c1, t = 1 da c2)."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * t):02x}" for x, y in zip(a, b))


# ---------------------------------------------------------------------------
# Íconos vectoriales: se dibujan con polígonos para que se vean nítidos
# en cualquier sistema (los emojis cambian según el sistema operativo)
# ---------------------------------------------------------------------------
def dibujar_icono(lienzo, tipo, cx, cy, t, color, etiqueta="icono"):
    """Dibuja el ícono `tipo` centrado en (cx, cy) con tamaño t."""
    m = t / 2
    def tri(x0, direccion, ancho):
        if direccion > 0:   # triángulo que apunta a la derecha
            return [x0, cy - m, x0, cy + m, x0 + ancho, cy]
        return [x0 + ancho, cy - m, x0 + ancho, cy + m, x0, cy]
    opciones = dict(fill=color, outline=color, tags=etiqueta)
    if tipo == "play":
        lienzo.create_polygon(tri(cx - m * 0.75, 1, t * 0.95), **opciones)
    elif tipo == "pausa":
        g = t * 0.28
        lienzo.create_rectangle(cx - m * 0.8, cy - m, cx - m * 0.8 + g, cy + m, **opciones)
        lienzo.create_rectangle(cx + m * 0.8 - g, cy - m, cx + m * 0.8, cy + m, **opciones)
    elif tipo == "detener":
        lienzo.create_rectangle(cx - m * 0.8, cy - m * 0.8, cx + m * 0.8, cy + m * 0.8, **opciones)
    elif tipo == "anterior":
        lienzo.create_rectangle(cx - m, cy - m, cx - m + t * 0.16, cy + m, **opciones)
        lienzo.create_polygon(tri(cx - m + t * 0.2, -1, t * 0.8), **opciones)
    elif tipo == "siguiente":
        lienzo.create_polygon(tri(cx - m, 1, t * 0.8), **opciones)
        lienzo.create_rectangle(cx + m - t * 0.16, cy - m, cx + m, cy + m, **opciones)
    elif tipo == "reiniciar":   # flecha circular
        lienzo.create_arc(cx - m, cy - m, cx + m, cy + m, start=110, extent=290,
                          style="arc", outline=color, width=2, tags=etiqueta)
        lienzo.create_polygon(cx - m * 0.55, cy - m * 1.15, cx - m * 0.05, cy - m * 0.75,
                              cx - m * 0.65, cy - m * 0.35, fill=color, outline=color, tags=etiqueta)
    elif tipo == "audifonos":
        lienzo.create_arc(cx - m, cy - m, cx + m, cy + m * 1.2, start=0, extent=180,
                          style="arc", outline=color, width=max(t * 0.09, 2), tags=etiqueta)
        for lado in (-1, 1):
            x = cx + lado * m
            lienzo.create_rectangle(x - t * 0.13, cy + t * 0.02, x + t * 0.13, cy + m * 0.95,
                                    fill=color, outline=color, tags=etiqueta)
    elif tipo == "carpeta":
        lienzo.create_polygon(cx - m, cy - m * 0.65, cx - m * 0.2, cy - m * 0.65, cx, cy - m * 0.4,
                              cx + m, cy - m * 0.4, cx + m, cy + m * 0.7, cx - m, cy + m * 0.7,
                              fill="", outline=color, width=2, tags=etiqueta)
    elif tipo == "usuario":
        lienzo.create_oval(cx - t * 0.2, cy - m, cx + t * 0.2, cy - m + t * 0.4,
                           outline=color, width=2, tags=etiqueta)
        lienzo.create_arc(cx - m * 0.85, cy + m * 0.05, cx + m * 0.85, cy + m * 1.6, start=0,
                          extent=180, style="arc", outline=color, width=2, tags=etiqueta)
    elif tipo == "regresar":
        lienzo.create_polygon(tri(cx - m, -1, m), **opciones)
        lienzo.create_polygon(tri(cx, -1, m), **opciones)
    elif tipo == "avanzar":
        lienzo.create_polygon(tri(cx - m, 1, m), **opciones)
        lienzo.create_polygon(tri(cx, 1, m), **opciones)


def dibujar_pastilla(lienzo, x0, y0, x1, y1, color, etiqueta="fondo"):
    """Rectángulo con extremos totalmente redondos (estilo pastilla)."""
    r = (y1 - y0) / 2
    lienzo.create_oval(x0, y0, x0 + 2 * r, y1, fill=color, outline=color, tags=etiqueta)
    lienzo.create_oval(x1 - 2 * r, y0, x1, y1, fill=color, outline=color, tags=etiqueta)
    lienzo.create_rectangle(x0 + r, y0, x1 - r, y1, fill=color, outline=color, tags=etiqueta)


# ---------------------------------------------------------------------------
# Botón tipo pastilla con ícono y texto, dibujado en un Canvas
# (en macOS, tk.Button no respeta los colores de fondo, por eso se dibuja)
# ---------------------------------------------------------------------------
class Boton(tk.Canvas):
    def __init__(self, padre, texto, comando, icono=None, ancho=130, alto=38,
                 color=BOTON, hover=BOTON_HOVER, color_texto=TEXTO,
                 negrita=False, fondo=FONDO):
        super().__init__(padre, width=ancho, height=alto, bg=fondo,
                         highlightthickness=0, cursor="hand2")
        self.color, self.hover = color, hover
        self.ancho, self.alto, self.color_texto = ancho, alto, color_texto
        self.letra = tkfont.Font(family=FUENTE, size=-13, weight="bold" if negrita else "normal")
        dibujar_pastilla(self, 1, 1, ancho - 1, alto - 1, color)
        self.cambiar(texto, icono)

        self.bind("<Enter>", lambda e: self.itemconfig("fondo", fill=hover, outline=hover))
        self.bind("<Leave>", lambda e: self.itemconfig("fondo", fill=color, outline=color))
        self.bind("<Button-1>", lambda e: comando())

    def cambiar(self, texto, icono=None):
        """Dibuja (o vuelve a dibujar) el ícono y el texto centrados en el botón."""
        self.delete("contenido")
        tam_icono, separacion = 12, 8
        ancho_grupo = self.letra.measure(texto) + (tam_icono + separacion if icono else 0)
        x = (self.ancho - ancho_grupo) / 2
        if icono:
            dibujar_icono(self, icono, x + tam_icono / 2, self.alto / 2, tam_icono,
                          self.color_texto, etiqueta="contenido")
            x += tam_icono + separacion
        self.create_text(x, self.alto / 2, text=texto, anchor="w", fill=self.color_texto,
                         font=self.letra, tags="contenido")


class BotonRedondo(tk.Canvas):
    """Botón circular con un ícono (controles de la barra inferior)."""

    def __init__(self, padre, icono, comando, diametro=44, color=ROSA, hover=ROSA_CLARO,
                 color_icono=ROSA_TEXTO, fondo=TRANSPORTE, tam_icono=16):
        super().__init__(padre, width=diametro, height=diametro, bg=fondo,
                         highlightthickness=0, cursor="hand2")
        self.diametro, self.color_icono, self.tam_icono = diametro, color_icono, tam_icono
        self.create_oval(1, 1, diametro - 1, diametro - 1, fill=color, outline=color, tags="fondo")
        self.cambiar_icono(icono)
        self.bind("<Enter>", lambda e: self.itemconfig("fondo", fill=hover, outline=hover))
        self.bind("<Leave>", lambda e: self.itemconfig("fondo", fill=color, outline=color))
        self.bind("<Button-1>", lambda e: comando())

    def cambiar_icono(self, icono):
        self.delete("icono")
        c = self.diametro / 2
        # El triángulo de "play" se recorre un poco a la derecha para verse centrado
        dibujar_icono(self, icono, c + (1.5 if icono == "play" else 0), c,
                      self.tam_icono, self.color_icono)


class Deslizador(tk.Canvas):
    """g) Control deslizante de volumen: pista delgada, parte llena rosa y perilla redonda."""

    def __init__(self, padre, comando, ancho=150, minimo=0, maximo=100, fondo=TRANSPORTE):
        super().__init__(padre, width=ancho, height=24, bg=fondo,
                         highlightthickness=0, cursor="hand2")
        self.comando, self.ancho = comando, ancho
        self.minimo, self.maximo, self.valor = minimo, maximo, minimo
        self.bind("<Button-1>", self._mover)
        self.bind("<B1-Motion>", self._mover)

    def _mover(self, evento):
        margen = 8
        fraccion = (evento.x - margen) / (self.ancho - 2 * margen)
        fraccion = max(0, min(fraccion, 1))
        self.set(self.minimo + fraccion * (self.maximo - self.minimo))

    def get(self):
        return self.valor

    def set(self, valor):
        self.valor = round(max(self.minimo, min(valor, self.maximo)))
        self.dibujar()
        self.comando(self.valor)

    def dibujar(self):
        self.delete("all")
        margen, y = 8, 12
        x = margen + (self.valor - self.minimo) / (self.maximo - self.minimo) * (self.ancho - 2 * margen)
        self.create_line(margen, y, self.ancho - margen, y, fill="#3a3346", width=4, capstyle="round")
        self.create_line(margen, y, x, y, fill=ROSA, width=4, capstyle="round")
        self.create_oval(x - 7, y - 7, x + 7, y + 7, fill="#fff3f8", outline=ROSA, width=2)


class BarraProgreso(tk.Canvas):
    """Barra delgada con degradado morado-durazno, como en la Etapa 1."""

    def __init__(self, padre, ancho, fondo):
        super().__init__(padre, width=ancho, height=6, bg=fondo, highlightthickness=0)
        self.ancho = ancho
        self.porcentaje = 0
        self.bind("<Configure>", self._redimensionar)
        self.dibujar()

    def _redimensionar(self, evento):
        self.ancho = evento.width
        self.dibujar()

    def fijar(self, porcentaje):
        self.porcentaje = max(0, min(porcentaje, 100))
        self.dibujar()

    def dibujar(self):
        self.delete("all")
        self.create_rectangle(0, 1, self.ancho, 5, fill="#2f2a3a", width=0)
        lleno = int(self.ancho * self.porcentaje / 100)
        pasos = 30
        for i in range(pasos):
            x0, x1 = lleno * i / pasos, lleno * (i + 1) / pasos
            color = mezclar_color("#c79bff", "#ffc48f", i / pasos)
            self.create_rectangle(x0, 1, x1, 5, fill=color, width=0)


class Reproductor:
    """Toda la aplicación: la interfaz y la lógica del reproductor."""

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Surco · Reproductor de música")
        self.ventana.geometry("1000x640")
        self.ventana.minsize(900, 600)
        self.ventana.configure(bg=FONDO)

        # Inicializar el mezclador de audio de pygame
        try:
            mixer.init()
        except pygame.error as error:
            messagebox.showerror("Audio no disponible",
                                 f"No se encontró un dispositivo de audio:\n{error}")
            raise SystemExit(1)

        # Estado del reproductor
        self.carpeta = ""          # carpeta de donde vienen las canciones
        self.canciones = []        # lista (arreglo) con los nombres de archivo
        self.indice = -1           # posición de la canción actual en la lista
        self.duracion = 0          # duración total de la canción actual (s)
        self.reproduciendo = False # ¿hay una canción sonando o en pausa?
        self.pausado = False       # ¿la canción está en pausa?
        self.inicio = 0            # segundo desde el que se inició la reproducción
        self.cola = deque()        # canciones elegidas para sonar después (primero en entrar, primero en salir)

        self.configurar_estilos()
        self.crear_interfaz()
        self.configurar_atajos(self.ventana)
        # En la lista, interceptar las flechas antes de que Treeview cambie de fila.
        self.configurar_atajos(self.tabla)

        # e) Cargar automáticamente la carpeta "canciones" si existe
        if os.path.isdir(CARPETA_INICIAL):
            self.cargar_canciones(CARPETA_INICIAL)

        # h) Revisar cada medio segundo el tiempo de reproducción
        self.actualizar_tiempo()

        # Animación de las ondas de la tarjeta (se mueven mientras suena una canción)
        self.animar_ondas()

        # Liberar el audio al cerrar la ventana
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)

    # -----------------------------------------------------------------------
    # Estilos de ttk (tabla, barra de desplazamiento y deslizador)
    # -----------------------------------------------------------------------
    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")   # "clam" permite cambiar colores en todos los sistemas
        estilo.configure("Treeview", background=TABLA, fieldbackground=TABLA,
                         foreground=TEXTO, rowheight=34, borderwidth=0,
                         font=(FUENTE, -13))
        estilo.map("Treeview", background=[("selected", SELECCION)],
                   foreground=[("selected", "#fff6fb")])
        estilo.configure("Treeview.Heading", background=TABLA_ALT, foreground="#d9cce5",
                         font=(FUENTE, -12, "bold"), borderwidth=0, relief="flat")
        estilo.map("Treeview.Heading", background=[("active", TABLA_ALT)])
        estilo.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        # Barra de desplazamiento delgada y oscura, sin flechas
        estilo.layout("Surco.Vertical.TScrollbar", [
            ("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
                ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
        estilo.configure("Surco.Vertical.TScrollbar", troughcolor=TABLA, background="#3a3346",
                         bordercolor=TABLA, lightcolor="#3a3346", darkcolor="#3a3346",
                         relief="flat", borderwidth=0, width=8, gripcount=0)
        estilo.map("Surco.Vertical.TScrollbar", background=[("active", "#544a63")])

    # -----------------------------------------------------------------------
    # Interfaz gráfica
    # -----------------------------------------------------------------------
    def crear_interfaz(self):
        # Barra inferior de reproducción (se empaqueta primero para que quede abajo)
        self.crear_barra_inferior()

        # Panel lateral con el logotipo de Surco
        lateral = tk.Frame(self.ventana, bg=LATERAL, width=210)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        tk.Frame(self.ventana, bg="#352c40", width=1).pack(side="left", fill="y")

        logo = tk.Canvas(lateral, width=190, height=60, bg=LATERAL, highlightthickness=0)
        logo.pack(pady=(22, 26))
        for i, color in enumerate(["#ff9fc5", "#f3a0c8", "#e6a2cc"]):
            r = 16 - i * 5
            logo.create_arc(32 - r, 34 - r, 32 + r, 34 + r, start=0, extent=180,
                            style="arc", outline=color, width=3)
        logo.create_line(14, 38, 50, 38, fill=ROSA, width=3)
        logo.create_text(118, 32, text="surco", fill="#fff3ff",
                         font=(FUENTE, -30, "bold italic"))

        self.crear_item_menu(lateral, "Reproductor", "audifonos", None, activo=True)
        self.crear_item_menu(lateral, "Abrir carpeta", "carpeta", self.elegir_carpeta)

        tk.Label(lateral, text="Atajos de teclado", bg=LATERAL, fg=ROSA,
                 font=(FUENTE, -14, "bold")).pack(anchor="w", padx=22, pady=(28, 6))
        atajos = tk.Frame(lateral, bg=LATERAL)
        atajos.pack(anchor="w", padx=22)
        ayudas = [("Espacio", "Tocar o pausar"), ("←  →", "Saltar 10 s"), ("↑  ↓", "Volumen ±5")]
        for fila, (teclas, accion) in enumerate(ayudas):
            tk.Label(atajos, text=teclas, bg=LATERAL, fg=TEXTO,
                     font=(FUENTE, -13, "bold")).grid(row=fila, column=0, sticky="w", pady=3)
            tk.Label(atajos, text=accion, bg=LATERAL, fg=TEXTO_SUAVE,
                     font=(FUENTE, -13)).grid(row=fila, column=1, sticky="w", padx=(12, 0))

        perfil = tk.Frame(lateral, bg=LATERAL)
        perfil.pack(side="bottom", fill="x", padx=20, pady=14)
        tk.Frame(lateral, bg="#373041", height=1).pack(side="bottom", fill="x", padx=12)
        icono = tk.Canvas(perfil, width=24, height=24, bg=LATERAL, highlightthickness=0)
        icono.pack(side="left", padx=(0, 10))
        dibujar_icono(icono, "usuario", 12, 12, 18, TEXTO)
        tk.Label(perfil, text="Oyente local", bg=LATERAL, fg=TEXTO,
                 font=(FUENTE, -14, "bold"), anchor="w").pack(side="left")

        # Área principal
        principal = tk.Frame(self.ventana, bg=FONDO)
        principal.pack(side="left", fill="both", expand=True, padx=24, pady=(14, 10))

        ruta = tk.Frame(principal, bg=FONDO)
        ruta.pack(fill="x")
        tk.Label(ruta, text="Colección  ›  ", bg=FONDO, fg=TEXTO_SUAVE,
                 font=(FUENTE, -13)).pack(side="left")
        tk.Label(ruta, text="Reproductor", bg=FONDO, fg=TEXTO,
                 font=(FUENTE, -13, "bold")).pack(side="left")

        # Tarjeta de encabezado con círculos decorativos
        tarjeta = tk.Canvas(principal, height=110, bg=FONDO, highlightthickness=0)
        tarjeta.pack(fill="x", pady=(12, 14))

        def dibujar_tarjeta(evento):
            tarjeta.delete("decoracion", "audifono")
            w = evento.width
            self.centro_ondas = (w - 70, 55)
            for i in range(40):  # degradado horizontal de la tarjeta
                x0, x1 = w * i / 40, w * (i + 1) / 40 + 1
                tarjeta.create_rectangle(x0, 0, x1, 110, width=0, tags="decoracion",
                                         fill=mezclar_color("#2e2740", "#433a58", i / 40))
            dibujar_icono(tarjeta, "audifonos", w - 70, 55, 34, "#cbb4f0", etiqueta="audifono")
            self.dibujar_ondas()

        self.fase_ondas = 0          # desplazamiento de las ondas para la animación
        self.tocadiscos = None       # ventana del modo tocadiscos (si está abierta)
        self.centro_ondas = (0, 55)
        tarjeta.bind("<Configure>", dibujar_tarjeta)
        tarjeta.create_text(26, 40, text="Reproductor de música", anchor="w",
                            fill="#fff8ff", font=(FUENTE, -28, "bold"))
        self.texto_resumen = tarjeta.create_text(26, 78, text="Sin canciones cargadas",
                                                 anchor="w", fill="#d7cede",
                                                 font=(FUENTE, -13))
        self.tarjeta = tarjeta

        # d) Título de la canción actual
        self.etiqueta_titulo = tk.Label(principal, text="En reproducción • —",
                                        bg=FONDO, fg=TEXTO, anchor="w",
                                        font=(FUENTE, -19, "bold"))
        self.etiqueta_titulo.pack(fill="x")

        # h) Barra de progreso y tiempo transcurrido / duración total
        fila_progreso = tk.Frame(principal, bg=FONDO)
        fila_progreso.pack(fill="x", pady=(8, 12))
        self.etiqueta_tiempo = tk.Label(fila_progreso, text="0:00 / 0:00", bg=FONDO,
                                        fg=TEXTO_SUAVE, font=(FUENTE, -12))
        self.etiqueta_tiempo.pack(side="right", padx=(10, 0))
        self.progreso = BarraProgreso(fila_progreso, 600, FONDO)
        self.progreso.pack(side="left", fill="x", expand=True)

        # f) Botones de control principales
        botones = tk.Frame(principal, bg=FONDO)
        botones.pack(fill="x", pady=(0, 12))
        Boton(botones, "Reproducir", self.reproducir, icono="play", ancho=160,
              color=ROSA, hover=ROSA_CLARO, color_texto=ROSA_TEXTO,
              negrita=True).pack(side="left", padx=(0, 8))
        # Pausa funciona como interruptor: si ya está en pausa, continúa la canción
        self.boton_pausa = Boton(botones, "Pausa", self.pausar_o_continuar, icono="pausa", ancho=136)
        self.boton_pausa.pack(side="left", padx=(0, 8))
        # Reiniciar: vuelve a empezar la canción actual desde 0:00 y la reproduce
        Boton(botones, "Reiniciar", self.reiniciar, icono="reiniciar", ancho=130).pack(side="left", padx=(0, 8))
        Boton(botones, "10 s", lambda: self.saltar(-10), icono="regresar",
              ancho=96).pack(side="left", padx=(0, 8))
        Boton(botones, "10 s", lambda: self.saltar(10), icono="avanzar", ancho=96).pack(side="left")

        # e/f) Lista de reproducción con las canciones disponibles
        marco_tabla = tk.Frame(principal, bg=BORDE, padx=1, pady=1)
        marco_tabla.pack(fill="both", expand=True)
        self.tabla = ttk.Treeview(marco_tabla, columns=("num", "titulo", "formato"),
                                  show="headings", selectmode="browse")
        self.tabla.heading("num", text="#")
        self.tabla.heading("titulo", text="Lista de reproducción", anchor="w")
        self.tabla.heading("formato", text="Formato")
        self.tabla.column("num", width=50, anchor="center", stretch=False)
        self.tabla.column("titulo", width=420, anchor="w")
        self.tabla.column("formato", width=100, anchor="center", stretch=False)
        barra = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview,
                              style="Surco.Vertical.TScrollbar")
        self.tabla.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.tabla.pack(side="left", fill="both", expand=True)
        # Un clic sobre una canción la reproduce de inmediato
        self.tabla.bind("<ButtonRelease-1>", self.clic_en_cancion)
        # Clic derecho: menú para agregar la canción a la cola de reproducción
        self.menu_cancion = tk.Menu(self.ventana, tearoff=0)
        self.menu_cancion.add_command(label="Agregar a la cola", command=self.encolar)
        for boton_derecho in ("<Button-2>", "<Button-3>"):   # clic derecho en macOS, Windows y Linux
            self.tabla.bind(boton_derecho, self.abrir_menu_cancion)
        self.fila_menu = None

        self.etiqueta_estado = tk.Label(principal, text="", bg=FONDO, fg=TEXTO_SUAVE,
                                        anchor="w", font=(FUENTE, -12))
        self.etiqueta_estado.pack(fill="x", pady=(8, 0))

    def crear_item_menu(self, padre, texto, icono, comando, activo=False):
        """Opción del panel lateral: ícono dibujado + texto."""
        color = NAV_ACTIVO if activo else LATERAL
        tinta = "#ffe4f2" if activo else "#d6cade"
        item = tk.Frame(padre, bg=color, cursor="hand2")
        item.pack(fill="x", padx=12, pady=3)
        dibujo = tk.Canvas(item, width=24, height=24, bg=color, highlightthickness=0)
        dibujo.pack(side="left", padx=(12, 8), pady=10)
        dibujar_icono(dibujo, icono, 12, 12, 18, tinta)
        texto_item = tk.Label(item, text=texto, bg=color, fg=tinta, anchor="w",
                              font=(FUENTE, -14, "bold" if activo else "normal"))
        texto_item.pack(side="left", fill="x")
        if comando:
            partes = (item, dibujo, texto_item)
            def pintar(fondo):
                for parte in partes:
                    parte.config(bg=fondo)
            for parte in partes:
                parte.bind("<Button-1>", lambda e: comando())
                parte.bind("<Enter>", lambda e: pintar("#31273e"))
                parte.bind("<Leave>", lambda e: pintar(color))

    def crear_barra_inferior(self):
        barra = tk.Frame(self.ventana, bg=TRANSPORTE, height=84)
        barra.pack(side="bottom", fill="x")
        barra.pack_propagate(False)
        tk.Frame(self.ventana, bg="#49354c", height=1).pack(side="bottom", fill="x")

        # Portada: un disco dibujado con círculos
        portada = tk.Canvas(barra, width=58, height=58, bg=TRANSPORTE,
                            highlightthickness=0, cursor="hand2")
        portada.pack(side="left", padx=(20, 12))
        # Clic en el disco: abre el modo tocadiscos en pantalla completa
        portada.bind("<Button-1>", lambda e: self.abrir_tocadiscos())
        for i in range(29):
            portada.create_rectangle(0, i * 2, 58, i * 2 + 2, width=0,
                                     fill=mezclar_color("#b58cf0", "#ffb98f", i / 29))
        for r, color in [(22, "#1d1928"), (17, "#3a2f48"), (12, "#1d1928"), (5, ROSA)]:
            portada.create_oval(29 - r, 29 - r, 29 + r, 29 + r, fill=color, outline="#5a4d70")

        datos = tk.Frame(barra, bg=TRANSPORTE, width=230)
        datos.pack(side="left", fill="y")
        datos.pack_propagate(False)
        self.barra_titulo = tk.Label(datos, text="Sin reproducción", bg=TRANSPORTE,
                                     fg="#fff6ff", font=(FUENTE, -14, "bold"), anchor="w")
        self.barra_titulo.pack(fill="x", pady=(20, 0))
        self.barra_carpeta = tk.Label(datos, text="", bg=TRANSPORTE, fg=TEXTO_SUAVE,
                                      font=(FUENTE, -12), anchor="w")
        self.barra_carpeta.pack(fill="x")
        # Clic en el nombre de la canción (o en la carpeta): también abre el tocadiscos
        for etiqueta in (self.barra_titulo, self.barra_carpeta):
            etiqueta.config(cursor="hand2")
            etiqueta.bind("<Button-1>", lambda e: self.abrir_tocadiscos())

        # c/f) Retroceder · Reproducir/Pausa · Adelantar
        controles = tk.Frame(barra, bg=TRANSPORTE)
        controles.pack(side="left", expand=True)
        # Detener: para la música y regresa al principio (sin volver a reproducir)
        BotonRedondo(controles, "detener", self.detener, diametro=38, color=TRANSPORTE,
                     hover=BOTON_HOVER, color_icono=TEXTO, tam_icono=13).pack(side="left", padx=10)
        BotonRedondo(controles, "anterior", self.anterior, diametro=38, color=TRANSPORTE,
                     hover=BOTON_HOVER, color_icono=TEXTO, tam_icono=14).pack(side="left", padx=10)
        self.boton_central = BotonRedondo(controles, "play", self.alternar, diametro=48)
        self.boton_central.pack(side="left", padx=10)
        BotonRedondo(controles, "siguiente", self.siguiente, diametro=38, color=TRANSPORTE,
                     hover=BOTON_HOVER, color_icono=TEXTO, tam_icono=14).pack(side="left", padx=10)

        # g) Control deslizante de volumen
        derecha = tk.Frame(barra, bg=TRANSPORTE)
        derecha.pack(side="right", padx=22)
        # Bocina: al hacer clic silencia o devuelve el volumen anterior
        self.volumen_previo = 70
        self.bocina = tk.Canvas(derecha, width=26, height=24, bg=TRANSPORTE,
                                highlightthickness=0, cursor="hand2")
        self.bocina.pack(side="left", padx=(0, 4))
        self.bocina.bind("<Button-1>", lambda e: self.alternar_silencio())
        self.dibujar_bocina(silenciada=False)
        self.volumen = Deslizador(derecha, self.cambiar_volumen, ancho=150)
        self.volumen.pack(side="left")
        self.etiqueta_volumen = tk.Label(derecha, text="70", width=3, bg=TRANSPORTE,
                                         fg=TEXTO_SUAVE, font=(FUENTE, -12))
        self.etiqueta_volumen.pack(side="left", padx=(6, 0))
        self.volumen.set(70)

    # -----------------------------------------------------------------------
    # e) Cargar la lista de canciones desde una carpeta
    # -----------------------------------------------------------------------
    def elegir_carpeta(self):
        """Abre el diálogo de tkinter.filedialog para escoger una carpeta."""
        carpeta = filedialog.askdirectory(title="Selecciona la carpeta con tus canciones")
        if carpeta:  # si el usuario cancela, askdirectory devuelve ""
            self.cargar_canciones(carpeta)

    def cargar_canciones(self, carpeta):
        """Usa os para leer los archivos de audio y los muestra en la lista."""
        self.detener()
        self.carpeta = carpeta
        archivos = [archivo for archivo in os.listdir(carpeta)
                    if archivo.lower().endswith(EXTENSIONES)]
        # Quicksort de la Etapa 1: ordena por título sin importar mayúsculas ni acentos
        self.canciones = quicksort(archivos, lambda archivo: clave(os.path.splitext(archivo)[0]))
        self.cola.clear()
        self.tabla.delete(*self.tabla.get_children())
        for i, archivo in enumerate(self.canciones):
            nombre, extension = os.path.splitext(archivo)
            self.tabla.insert("", "end", iid=str(i),
                              values=(i + 1, nombre, extension[1:].upper()))

        nombre_carpeta = os.path.basename(carpeta)
        self.tarjeta.itemconfig(
            self.texto_resumen,
            text=f"{len(self.canciones)} pistas en la carpeta  •  {nombre_carpeta}")
        self.barra_carpeta.config(text=f"Carpeta: {nombre_carpeta}")

        self.indice = -1
        if self.canciones:
            self.seleccionar(0)
            self.etiqueta_estado.config(text=f"{len(self.canciones)} canciones cargadas.")
        else:
            self.etiqueta_titulo.config(text="En reproducción • —")
            messagebox.showinfo("Sin canciones",
                                "La carpeta no tiene archivos .mp3, .wav u .ogg")

    def seleccionar(self, indice):
        """Marca una canción en la lista y muestra su nombre (inciso d)."""
        self.indice = indice
        self.tabla.selection_set(str(indice))
        self.tabla.see(str(indice))
        nombre, _extension = os.path.splitext(self.canciones[indice])
        self.etiqueta_titulo.config(text=f"En reproducción • {nombre}")
        self.barra_titulo.config(text=nombre)

    def indice_seleccionado(self):
        """Devuelve la posición de la canción marcada en la tabla, o None."""
        seleccion = self.tabla.selection()
        return int(seleccion[0]) if seleccion else None

    # -----------------------------------------------------------------------
    # c) Funciones del reproductor
    # -----------------------------------------------------------------------
    def reproducir(self):
        """Reproduce la canción seleccionada o continúa desde la pausa."""
        if not self.canciones:
            messagebox.showwarning("Sin canciones", "Primero abre una carpeta de canciones.")
            return

        # Si está en pausa y no se eligió otra canción, solo se reanuda
        elegida = self.indice_seleccionado()
        if self.pausado and (elegida is None or elegida == self.indice):
            self.reanudar()
            return

        if elegida is not None:
            self.indice = elegida
        self.reproducir_indice(self.indice)

    def reanudar(self):
        """Continúa la canción desde el punto donde se pausó."""
        mixer.music.unpause()
        self.pausado = False
        self.actualizar_controles()
        self.etiqueta_estado.config(text="Reproduciendo")

    def pausar_o_continuar(self):
        """Botón Pausa: la primera vez pausa; si se vuelve a presionar, continúa."""
        if self.pausado:
            self.reanudar()
        else:
            self.pausar()

    def actualizar_controles(self):
        """Ajusta el botón central y el de Pausa según el estado del reproductor."""
        sonando = self.reproduciendo and not self.pausado
        self.boton_central.cambiar_icono("pausa" if sonando else "play")
        if self.pausado:
            self.boton_pausa.cambiar("Continuar", "play")
        else:
            self.boton_pausa.cambiar("Pausa", "pausa")

    def alternar(self):
        """Botón central de la barra inferior: reproduce o pausa."""
        if self.reproduciendo and not self.pausado:
            self.pausar()
        else:
            self.reproducir()

    def configurar_atajos(self, control):
        """Comparte las mismas teclas entre el reproductor, la lista y el tocadiscos."""
        for tecla in ("space", "Left", "Right", "Up", "Down"):
            control.bind(f"<{tecla}>", self.usar_atajo)

    def usar_atajo(self, evento):
        tecla = evento.keysym
        if tecla == "space":
            self.alternar()
        elif tecla in ("Left", "Right"):
            self.saltar(-10 if tecla == "Left" else 10)
        elif tecla in ("Up", "Down"):
            # El deslizador limita el valor a 0–100 y actualiza el sonido y la bocina.
            paso = 5 if tecla == "Up" else -5
            self.volumen.set(self.volumen.get() + paso)
            self.etiqueta_estado.config(text=f"Volumen: {self.volumen.get()}")
        return "break"  # Evita que la misma pulsación llegue también a la ventana.

    def clic_en_cancion(self, evento):
        """Al hacer clic en una canción de la lista, se reproduce de inmediato."""
        fila = self.tabla.identify_row(evento.y)
        if not fila:                       # clic en el encabezado o en un espacio vacío
            return
        elegida = int(fila)
        if elegida == self.indice and self.reproduciendo:
            if self.pausado:               # si es la misma canción en pausa, la reanuda
                self.reanudar()
            return                         # si ya está sonando, no la reinicia
        self.reproducir_indice(elegida)

    def reproducir_indice(self, indice):
        """Carga la canción de la posición indicada y la reproduce."""
        self.seleccionar(indice)
        ruta = os.path.join(self.carpeta, self.canciones[indice])
        try:
            mixer.music.load(ruta)
            mixer.music.play()
            self.inicio = 0
            # Duración total: se lee el archivo como Sound para obtener su largo
            self.duracion = medir_duracion(ruta)
        except pygame.error as error:
            messagebox.showerror("Error", f"No se pudo reproducir el archivo:\n{error}")
            return
        self.reproduciendo = True
        self.pausado = False
        self.cambiar_volumen(self.volumen.get())
        self.actualizar_controles()
        self.etiqueta_estado.config(text="Reproduciendo")

    def pausar(self):
        """Pausa la canción actual."""
        if self.reproduciendo and not self.pausado:
            mixer.music.pause()
            self.pausado = True
            self.actualizar_controles()
            self.etiqueta_estado.config(text="En pausa")

    def detener(self):
        """Detiene la reproducción y regresa al principio de la canción."""
        mixer.music.stop()
        self.reproduciendo = False
        self.pausado = False
        self.inicio = 0
        self.progreso.fijar(0)
        self.etiqueta_tiempo.config(text=f"0:00 / {formato_tiempo(self.duracion)}")
        self.actualizar_controles()
        self.etiqueta_estado.config(text="Detenido: la canción volverá a empezar desde el inicio")

    def reiniciar(self):
        """Vuelve a empezar la canción actual desde el principio y la reproduce."""
        if self.indice >= 0:
            self.reproducir_indice(self.indice)
            self.etiqueta_estado.config(text="Reiniciada desde el principio")

    def siguiente(self):
        """Adelantar: si hay canciones en la cola, toca la primera que entró;
        si no, salta a la siguiente de la lista (al final vuelve a la primera)."""
        if self.cola:
            indice = self.cola.popleft()
            self.reproducir_indice(indice)
            self.etiqueta_estado.config(text=f"De la cola · quedan {len(self.cola)}")
        elif self.canciones:
            self.reproducir_indice((self.indice + 1) % len(self.canciones))

    def abrir_menu_cancion(self, evento):
        """Muestra el menú del clic derecho sobre una canción."""
        fila = self.tabla.identify_row(evento.y)
        if not fila:
            return
        self.fila_menu = int(fila)
        try:
            self.menu_cancion.tk_popup(evento.x_root, evento.y_root)
        finally:
            self.menu_cancion.grab_release()

    def encolar(self):
        """Agrega la canción del clic derecho al final de la cola (deque.append)."""
        if self.fila_menu is None:
            return
        self.cola.append(self.fila_menu)
        nombre = os.path.splitext(self.canciones[self.fila_menu])[0]
        self.etiqueta_estado.config(
            text=f"En cola: {nombre} · {len(self.cola)} en la cola. Sonará con Siguiente o al terminar la actual.")

    def anterior(self):
        """Retroceder: regresa a la canción anterior (en la primera va a la última)."""
        if self.canciones:
            self.reproducir_indice((self.indice - 1) % len(self.canciones))

    def posicion_actual(self):
        """Segundo en el que va la canción.

        get_pos() cuenta los milisegundos desde el último play(), por eso se le
        suma el segundo desde el que se inició (self.inicio) después de un salto.
        """
        return self.inicio + max(mixer.music.get_pos(), 0) / 1000

    def saltar(self, segundos):
        """Avanzar (+) o devolver (-) la canción actual algunos segundos."""
        if self.indice < 0:
            return
        if not self.reproduciendo:    # si estaba detenida, primero la inicia desde 0:00
            self.reproducir_indice(self.indice)
            if not self.reproduciendo:  # no se pudo cargar el archivo
                return
        nueva = self.posicion_actual() + segundos
        nueva = max(0, min(nueva, self.duracion - 1))   # no salir de la canción
        try:
            mixer.music.play(start=nueva)
        except (pygame.error, NotImplementedError):
            messagebox.showinfo("Aviso", "Este formato de audio no permite saltar dentro de la canción.")
            return
        self.inicio = nueva
        if self.pausado:              # si estaba en pausa, se queda en pausa
            mixer.music.pause()
        accion = "Avanzó" if segundos > 0 else "Regresó"
        self.etiqueta_estado.config(text=f"{accion} {abs(segundos)} s")

    # -----------------------------------------------------------------------
    # g) Volumen
    # -----------------------------------------------------------------------
    def cambiar_volumen(self, valor):
        """El deslizador va de 0 a 100; pygame usa valores de 0.0 a 1.0."""
        nivel = int(float(valor))
        mixer.music.set_volume(nivel / 100)
        self.etiqueta_volumen.config(text=str(nivel))
        self.dibujar_bocina(silenciada=(nivel == 0))

    def alternar_silencio(self):
        """Clic en la bocina: silencia; otro clic regresa al volumen que tenía."""
        actual = self.volumen.get()
        if actual > 0:
            self.volumen_previo = actual      # se guarda para poder regresar a él
            self.volumen.set(0)
            self.etiqueta_estado.config(text="Silenciado")
        else:
            self.volumen.set(self.volumen_previo or 70)
            self.etiqueta_estado.config(text=f"Volumen: {self.volumen.get()}")

    def dibujar_bocina(self, silenciada):
        """Dibuja la bocina con ondas o, si está silenciada, con una X."""
        b = self.bocina
        b.delete("all")
        b.create_polygon(3, 9, 7, 9, 12, 4, 12, 20, 7, 15, 3, 15, fill=TEXTO, outline=TEXTO)
        if silenciada:
            b.create_line(16, 8, 24, 16, fill=ROSA, width=2, capstyle="round")
            b.create_line(24, 8, 16, 16, fill=ROSA, width=2, capstyle="round")
        else:
            b.create_arc(9, 7, 17, 17, start=-50, extent=100, style="arc", outline=TEXTO, width=2)
            b.create_arc(9, 3, 21, 21, start=-50, extent=100, style="arc", outline=TEXTO, width=2)

    # -----------------------------------------------------------------------
    # h) Tiempo de reproducción y duración total
    # -----------------------------------------------------------------------
    def actualizar_tiempo(self):
        if self.reproduciendo:
            transcurrido = min(self.posicion_actual(), self.duracion)
            self.etiqueta_tiempo.config(
                text=f"{formato_tiempo(transcurrido)} / {formato_tiempo(self.duracion)}")
            if self.duracion:
                self.progreso.fijar(transcurrido / self.duracion * 100)

            # Cuando la canción termina sola, pasa a la siguiente
            if not self.pausado and not mixer.music.get_busy():
                self.siguiente()

        # Volver a llamar a esta función en 500 ms
        self.ventana.after(500, self.actualizar_tiempo)

    # -----------------------------------------------------------------------
    # Animación de las ondas de sonido en la tarjeta de encabezado
    # -----------------------------------------------------------------------
    def dibujar_ondas(self):
        """Dibuja 5 círculos alrededor de los audífonos.

        Cada círculo crece desde el centro y se desvanece al alejarse, como una
        onda de sonido. `fase_ondas` indica cuánto han crecido en este momento.
        """
        self.tarjeta.delete("ondas")
        cx, cy = self.centro_ondas
        separacion, recorrido = 16, 80
        for k in range(5):
            r = 30 + (k * separacion + self.fase_ondas) % recorrido
            avance = (r - 30) / recorrido               # 0 = recién nacida, 1 = por desaparecer
            color = mezclar_color("#a58fc9", "#3a3150", avance)
            self.tarjeta.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color,
                                     width=2 - avance, tags="ondas")
        # Orden de capas: degradado al fondo, luego ondas, encima audífonos y textos
        self.tarjeta.tag_lower("ondas")
        self.tarjeta.tag_lower("decoracion")

    def animar_ondas(self):
        """Mueve las ondas unas 25 veces por segundo solo mientras la música suena."""
        if self.reproduciendo and not self.pausado:
            self.fase_ondas = (self.fase_ondas + 0.8) % 80
            self.dibujar_ondas()
        self.ventana.after(40, self.animar_ondas)

    def abrir_tocadiscos(self):
        """Abre la vista de tocadiscos en pantalla completa (o la trae al frente)."""
        if self.tocadiscos is not None:
            self.tocadiscos.lift()
            return
        self.tocadiscos = Tocadiscos(self)

    def cerrar(self):
        mixer.music.stop()
        mixer.quit()
        self.ventana.destroy()


class Tocadiscos(tk.Toplevel):
    """Vista en pantalla completa: un disco de vinil que gira mientras suena la música.

    No reproduce nada por su cuenta: lee el estado del reproductor principal
    (canción, tiempo, pausa) y usa sus mismas funciones para los botones.
    """

    def __init__(self, app):
        super().__init__(app.ventana)
        self.app = app
        self.activo = True
        self.angulo = 0          # giro actual del disco, en grados
        self.brazo = 0.0         # 0 = brazo fuera del disco, 1 = aguja sobre el disco
        self.icono_actual = None
        self.title("Surco · Tocadiscos")
        self.configure(bg=FONDO)
        try:
            self.attributes("-fullscreen", True)
        except tk.TclError:
            self.geometry("1100x760")

        self.lienzo = tk.Canvas(self, bg=FONDO, highlightthickness=0)
        self.lienzo.pack(fill="both", expand=True)

        # Controles: anterior, reproducir/pausa y siguiente
        self.marco_controles = tk.Frame(self.lienzo, bg=FONDO)
        BotonRedondo(self.marco_controles, "anterior", app.anterior, diametro=50, color=FONDO,
                     hover=BOTON_HOVER, color_icono=TEXTO, fondo=FONDO,
                     tam_icono=18).pack(side="left", padx=14)
        self.boton_central = BotonRedondo(self.marco_controles, "play", app.alternar,
                                          diametro=66, fondo=FONDO, tam_icono=22)
        self.boton_central.pack(side="left", padx=14)
        BotonRedondo(self.marco_controles, "siguiente", app.siguiente, diametro=50, color=FONDO,
                     hover=BOTON_HOVER, color_icono=TEXTO, fondo=FONDO,
                     tam_icono=18).pack(side="left", padx=14)
        self.id_controles = self.lienzo.create_window(0, 0, window=self.marco_controles)

        self.boton_salir = Boton(self.lienzo, "Salir  (Esc)", self.cerrar, ancho=130,
                                 alto=36, fondo=FONDO)
        self.id_salir = self.lienzo.create_window(0, 0, window=self.boton_salir, anchor="ne")

        self.bind("<Escape>", lambda e: self.cerrar())
        app.configurar_atajos(self)
        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.lienzo.bind("<Configure>", lambda e: self.dibujar_fijo())
        self.focus_set()
        self.animar()

    def cerrar(self):
        self.activo = False
        try:
            self.attributes("-fullscreen", False)
        except tk.TclError:
            pass
        self.app.tocadiscos = None
        self.destroy()
        self.app.ventana.focus_set()

    # --- Medidas que dependen del tamaño de la pantalla ---------------------
    def medidas(self):
        w = max(self.lienzo.winfo_width(), 400)
        h = max(self.lienzo.winfo_height(), 400)
        # Dejar espacio para ver el volumen, el tiempo y el botón de pausa en pantallas bajas.
        radio = min(w * 0.22, h * 0.29, (h - 270) / 2.16)
        cx = w / 2 - radio * 0.12
        cy = min(h * 0.40, h - 250 - radio * 1.08)
        return w, h, radio, cx, cy

    def dibujar_fijo(self):
        """Partes que no se mueven: plato, surcos del disco y etiqueta central."""
        c = self.lienzo
        c.delete("fijo")
        w, h, R, cx, cy = self.medidas()
        c.create_oval(cx - R * 1.08, cy - R * 1.08, cx + R * 1.08, cy + R * 1.08,
                      fill="#0e0c14", outline="#2a2433", width=2, tags="fijo")
        c.create_oval(cx - R, cy - R, cx + R, cy + R, fill="#131118", outline="#2b2633", tags="fijo")
        for k in range(22):                       # surcos del vinil
            r = R * (0.36 + 0.62 * k / 22)
            color = "#211d28" if k % 2 else "#1a1720"
            c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color, width=2, tags="fijo")
        for k in range(14):                       # etiqueta central con degradado
            r = R * 0.33 * (1 - k / 14)
            color = mezclar_color("#b58cf0", "#ffb98f", k / 14)
            c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline=color, tags="fijo")
        c.coords(self.id_salir, w - 30, 30)
        c.coords(self.id_controles, w / 2, cy + R * 1.08 + 205)
        c.tag_lower("fijo")
        self.dibujar_movil()

    def dibujar_movil(self):
        """Partes que cambian: texto de la etiqueta (gira), brillo, brazo y datos de la canción."""
        c, app = self.lienzo, self.app
        c.delete("movil")
        w, h, R, cx, cy = self.medidas()
        a = math.radians(self.angulo)

        # Brillo del vinil: no gira (la luz está fija), le da volumen al disco
        for inicio in (35, 215):
            c.create_arc(cx - R * 0.8, cy - R * 0.8, cx + R * 0.8, cy + R * 0.8, start=inicio,
                         extent=22, style="arc", outline="#2c2835", width=R * 0.36, tags="movil")

        # Textos y marca de la etiqueta: estos sí giran con el disco
        for distancia, texto, tam in ((R * 0.17, "surco", 0.075), (-R * 0.17, "33⅓ RPM", 0.04)):
            x = cx + distancia * math.sin(a)
            y = cy - distancia * math.cos(a)
            c.create_text(x, y, text=texto, angle=-self.angulo, fill="#2b1f35",
                          font=(FUENTE, -max(int(R * tam), 8), "bold italic"), tags="movil")
        x = cx + R * 0.27 * math.sin(a + 1.6)
        y = cy - R * 0.27 * math.cos(a + 1.6)
        c.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#fff3f8", outline="", tags="movil")
        c.create_oval(cx - R * 0.03, cy - R * 0.03, cx + R * 0.03, cy + R * 0.03,
                      fill="#d9d2e3", outline="#8f849c", tags="movil")

        # Brazo del tocadiscos: gira sobre su base hasta poner la aguja en el disco
        px, py = cx + R * 1.18, cy - R * 0.92
        punta_x, punta_y = cx + R * 0.58, cy + R * 0.45          # aguja sobre el disco
        largo = math.hypot(punta_x - px, punta_y - py)
        angulo_sobre = math.atan2(punta_y - py, punta_x - px)
        angulo_brazo = angulo_sobre - math.radians(28) * (1 - self.brazo)
        ax, ay = px + largo * math.cos(angulo_brazo), py + largo * math.sin(angulo_brazo)
        c.create_oval(px - R * 0.13, py - R * 0.13, px + R * 0.13, py + R * 0.13,
                      fill="#272230", outline="#4a3f58", width=2, tags="movil")
        c.create_line(px, py, ax, ay, fill="#cfc6da", width=max(R * 0.03, 3),
                      capstyle="round", tags="movil")
        hx, hy = px + largo * 0.86 * math.cos(angulo_brazo), py + largo * 0.86 * math.sin(angulo_brazo)
        c.create_line(hx, hy, ax, ay, fill=ROSA, width=max(R * 0.07, 6), capstyle="round", tags="movil")
        c.create_oval(px - R * 0.05, py - R * 0.05, px + R * 0.05, py + R * 0.05,
                      fill="#8f849c", outline="", tags="movil")

        # Datos de la canción, barra de progreso y tiempo
        y0 = cy + R * 1.08 + 50
        if app.indice >= 0:
            titulo = os.path.splitext(app.canciones[app.indice])[0]
        else:
            titulo = "Sin canción"
        c.create_text(w / 2, y0, text=titulo, fill="#fff6ff",
                      font=(FUENTE, -max(int(h * 0.034), 18), "bold"), tags="movil")
        detalle = f"Carpeta: {os.path.basename(app.carpeta)}   ·   Volumen: {app.volumen.get()} %"
        c.create_text(w / 2, y0 + 40, text=detalle,
                      fill=TEXTO_SUAVE, font=(FUENTE, -14), tags="movil")
        transcurrido = min(app.posicion_actual(), app.duracion) if app.reproduciendo else 0
        ancho_barra = w * 0.36
        x0, yb = w / 2 - ancho_barra / 2, y0 + 92
        c.create_line(x0, yb, x0 + ancho_barra, yb, fill="#2f2a3a", width=5,
                      capstyle="round", tags="movil")
        if app.duracion:
            fin = x0 + ancho_barra * transcurrido / app.duracion
            c.create_line(x0, yb, max(fin, x0 + 1), yb, fill=ROSA, width=5,
                          capstyle="round", tags="movil")
        c.create_text(x0 - 14, yb, text=formato_tiempo(transcurrido), anchor="e",
                      fill=TEXTO_SUAVE, font=(FUENTE, -13), tags="movil")
        c.create_text(x0 + ancho_barra + 14, yb, text=formato_tiempo(app.duracion), anchor="w",
                      fill=TEXTO_SUAVE, font=(FUENTE, -13), tags="movil")

    def animar(self):
        """Unas 30 veces por segundo: gira el disco y mueve el brazo según el estado."""
        if not self.activo:
            return
        app = self.app
        sonando = app.reproduciendo and not app.pausado
        if sonando:
            self.angulo = (self.angulo + 6) % 360           # cerca de 33⅓ vueltas por minuto
        objetivo = 1 if app.reproduciendo else 0           # en pausa la aguja se queda en el disco
        self.brazo += (objetivo - self.brazo) * 0.12       # movimiento suave del brazo
        icono = "pausa" if sonando else "play"
        if icono != self.icono_actual:
            self.boton_central.cambiar_icono(icono)
            self.icono_actual = icono
        try:
            self.dibujar_movil()
            self.after(33, self.animar)
        except tk.TclError:                                 # la ventana ya se cerró
            self.activo = False


if __name__ == "__main__":
    raiz = tk.Tk()
    elegir_fuente()
    Reproductor(raiz)
    raiz.mainloop()
