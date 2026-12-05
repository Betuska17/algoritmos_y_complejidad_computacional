"""Reproducción de WAV PCM con el dispositivo de sonido del sistema."""
from pathlib import Path
import platform
import shutil
import subprocess
import time
import wave


def duracion_wav(ruta):
    try:
        with wave.open(str(ruta),'rb') as w:
            if w.getcomptype()!='NONE' or w.getnframes()==0:
                raise ValueError('Seleccione un WAV PCM con audio.')
            return w.getnframes()/w.getframerate()
    except (wave.Error,EOFError) as exc:
        raise ValueError('El archivo debe ser WAV PCM sin compresión.') from exc


class Sonido:
    def __init__(self):
        self.proceso=None
        self.inicio=None
        self.duracion=0

    def abrir(self,ruta):
        ruta=Path(ruta).resolve()
        duracion=duracion_wav(ruta)
        self.detener()
        sistema=platform.system()
        if sistema=='Windows':
            import winsound
            winsound.PlaySound(str(ruta),winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        else:
            if sistema=='Darwin' and shutil.which('afplay'):
                comando=['afplay',str(ruta)]
            elif shutil.which('ffplay'):
                comando=['ffplay','-nodisp','-autoexit','-loglevel','error',str(ruta)]
            elif shutil.which('aplay'):
                comando=['aplay','-q',str(ruta)]
            else:
                raise ValueError('Se necesita ffplay o aplay para reproducir WAV en este sistema.')
            self.proceso=subprocess.Popen(comando,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            try:
                self.proceso.wait(timeout=min(.20,duracion))
            except subprocess.TimeoutExpired:
                pass
            if self.proceso.poll() not in (None,0):
                self.detener()
                raise ValueError('El reproductor no pudo abrir el dispositivo de sonido.')
        self.inicio=time.monotonic()
        self.duracion=duracion

    def transcurrido(self):
        return min(time.monotonic()-self.inicio,self.duracion) if self.inicio is not None else 0

    def terminado(self):
        if self.inicio is None:
            return False
        if self.proceso is not None:
            return self.proceso.poll() is not None
        return self.transcurrido()>=self.duracion

    def detener(self):
        if self.proceso is not None:
            if self.proceso.poll() is None:
                self.proceso.terminate()
                try:
                    self.proceso.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    self.proceso.kill()
                    self.proceso.wait()
            if self.proceso.stderr:
                self.proceso.stderr.close()
            self.proceso=None
        elif self.inicio is not None and platform.system()=='Windows':
            import winsound
            winsound.PlaySound(None,0)
        self.inicio=None
