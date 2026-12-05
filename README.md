# Surco · Reproductor de música en Python

Proyecto Integrador, Etapa 2: **Algoritmos en Inteligencia Artificial**
Materia: Algoritmos y Complejidad Computacional, Maestría en Ingeniería con Orientación en Inteligencia Artificial (UVM).

Continuación de **Surco**, la aplicación de catálogo musical de la Etapa 1, con la misma paleta de colores y estilo visual. Es una aplicación de escritorio que carga las canciones de una carpeta y permite reproducirlas, pausarlas, detenerlas, cambiar de canción, ajustar el volumen y ver el tiempo de reproducción.

## Funciones

| Inciso | Función | Dónde está en el código |
|---|---|---|
| a, b | Uso e importación de `tkinter.filedialog`, `pygame.mixer` y `os` (más `algoritmos` y `audio_local` de la Etapa 1) | Inicio de `reproductor.py` |
| c | Reproducir, pausar, detener, adelantar/retroceder (siguiente/anterior canción) y avanzar/devolver 10 s | `reproducir()`, `pausar_o_continuar()`, `detener()`, `reiniciar()`, `siguiente()`, `anterior()`, `saltar()` |
| d | Título de la canción seleccionada | `seleccionar()` |
| e | Cargar canciones desde una carpeta y mostrarlas | `elegir_carpeta()`, `cargar_canciones()` |
| f | Botones de control y lista de reproducción | `crear_interfaz()`, `crear_barra_inferior()` |
| g | Control deslizante de volumen y botón de silencio | `cambiar_volumen()`, `alternar_silencio()` |
| h | Tiempo transcurrido y duración total | `actualizar_tiempo()` |

## Requisitos

La aplicación funciona en **Windows, macOS y Linux**.

- Python 3.10 a 3.13 (se recomienda 3.12)
- `tkinter`, la biblioteca gráfica de Python
- `pygame`, que se instala con `requirements.txt`

| Sistema | ¿Incluye tkinter? | Si no está incluido |
|---|---|---|
| Windows | Sí, con el instalador de [python.org](https://www.python.org/downloads/) (dejar marcada la opción *tcl/tk and IDLE*) | Volver a ejecutar el instalador y elegir *Modify* |
| macOS | Sí, con el instalador de python.org; con Homebrew se instala aparte | `brew install python-tk@3.12` (misma versión que tu Python) |
| Linux (Ubuntu/Debian) | No siempre | `sudo apt install python3-tk` |

Para comprobarlo, ejecuta `python -m tkinter`: debe abrirse una ventana pequeña de prueba.

## Instalación y ejecución

**1. Clonar el repositorio**

```bash
git clone https://github.com/Betuska17/algoritmos_y_complejidad_computacional.git
cd algoritmos_y_complejidad_computacional
```

**2. Crear y activar el entorno virtual**

Windows (PowerShell o CMD):

```bat
py -m venv .venv
.venv\Scripts\activate
```

macOS y Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Instalar dependencias y ejecutar**

```bash
pip install -r requirements.txt
python reproductor.py
```

Al abrirse, la aplicación carga automáticamente la carpeta `canciones/`. Con la opción **Abrir carpeta** del panel lateral se puede elegir cualquier otra carpeta con archivos `.mp3`, `.wav` u `.ogg`.

> En Windows, si PowerShell no permite activar el entorno, ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` o usa CMD.

## Compatibilidad entre sistemas

- Los íconos se dibujan con figuras en lugar de emojis, para que se vean igual en todos los sistemas.
- La fuente se elige según el sistema: Helvetica Neue en macOS, Segoe UI en Windows y Noto Sans o DejaVu Sans en Linux.
- Los tamaños de letra se definen en píxeles, para que los textos quepan igual en los botones en cualquier pantalla.
- Las rutas de los archivos se construyen con `os.path`, que usa el separador correcto de cada sistema.

## Instrucciones para utilizar Surco

1. Haz clic sobre una canción de la lista para reproducirla de inmediato, o selecciónala y presiona **Reproducir**.
2. **Pausa** detiene momentáneamente la canción y el botón cambia a **Continuar**; al presionarlo otra vez (o al presionar **Reproducir**), la canción sigue desde el mismo punto. El botón rosa redondo de la barra inferior también alterna entre reproducir y pausar.
3. **Reiniciar** vuelve a empezar la canción desde 0:00 y la reproduce. El botón cuadrado de la barra inferior **detiene** la reproducción y regresa la canción al inicio sin volver a reproducirla.
4. **⏮** y **⏭** (barra inferior) cambian de canción. Al terminar una canción, se reproduce la siguiente.
5. Los botones de **10 s** (con flechas hacia atrás y hacia adelante) devuelven o avanzan diez segundos dentro de la canción actual; si la canción estaba detenida, la inician y saltan desde el principio.
6. El deslizador de la barra inferior ajusta el volumen de 0 a 100. Un clic en la bocina silencia el audio y otro clic regresa al volumen anterior.
7. **Clic derecho** sobre una canción → **Agregar a la cola**. Las canciones en cola suenan en el orden en que se agregaron, con **⏭** o al terminar la actual.
8. Un clic en el disco o en el nombre de la canción de la barra inferior abre el **modo tocadiscos** en pantalla completa: el vinil gira mientras suena la música y el brazo coloca la aguja sobre el disco. Se sale con **Esc** o con el botón **Salir**; la barra espaciadora reproduce o pausa.

## Estructura del repositorio

```
├── reproductor.py     # aplicación completa
├── algoritmos.py      # Etapa 1: Quicksort, clave(), lista enlazada e índices
├── audio_local.py     # Etapa 1: duración de archivos WAV
├── canciones/         # canciones de prueba (instrumentales originales generadas para el proyecto)
├── audio_etapa1/      # composiciones WAV de la Etapa 1, para probar «Abrir carpeta»
├── requirements.txt   # dependencias
├── .gitattributes     # finales de línea iguales en Windows, macOS y Linux
└── README.md
```

## Algoritmos y estructuras utilizados

- **Arreglo (lista de Python):** guarda los nombres de las canciones; el índice de la canción actual permite acceder a ella en O(1).
- **Ordenamiento:** el Quicksort iterativo de la Etapa 1 ordena alfabéticamente las canciones al cargarlas, en O(n log n) en promedio.
- **Cola (FIFO):** `collections.deque` guarda las canciones agregadas con clic derecho; `append()` y `popleft()` son O(1).
- **Recorrido circular:** `(indice + 1) % n` y `(indice - 1) % n` permiten pasar de la última canción a la primera y viceversa.
- **Sondeo periódico:** `after(500, ...)` revisa cada medio segundo el tiempo de reproducción sin bloquear la interfaz.

## Continuidad con la Etapa 1

El reproductor reutiliza el trabajo de la Etapa 1 de **Francisco Daniel Luna Perdomo**:

| Elemento de la Etapa 1 | Uso en la Etapa 2 |
|---|---|
| `algoritmos.py`: `quicksort()` y `clave()` | Ordenan la lista de canciones por título, sin distinguir mayúsculas ni acentos |
| `audio_local.py`: `duracion_wav()` | Calcula la duración de los archivos WAV sin cargarlos completos |
| Cola de reproducción con `deque` | Clic derecho → «Agregar a la cola»; ⏭ toma primero las canciones de la cola |
| Diseño de Surco | Paleta de colores, panel lateral, tarjeta de encabezado y barra inferior |
| Composiciones WAV | Carpeta `audio_etapa1/` |

Los dos módulos se copiaron sin cambios.

## Créditos
Las siguientes melodias musicales de este proyecto fueron generada con Python utilizando el módulo estándar `wave`.

1. Caminata Nocturna
2. canciones_Amanecer en la Ciudad
3. Lluvia de Verano

Las siguientes composiciones musicales fueron descargadas del sitio:
https://pixabay.com/es/users/twisterium-20030970/

1. Twisterium-Christmas-Tune-645249
2. twisterium-funky-pop-620321
   Se incluyen los archivos de licencia.

## Equipo

- Francisco Daniel Luna Perdomo
- Tania Mendieta Cruz
- Edgar Alberto Montalva Aguilar
