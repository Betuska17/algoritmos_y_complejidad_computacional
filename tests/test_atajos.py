"""Pruebas de interfaz. Ejecutar desde la raíz con python -m unittest discover -s tests -v."""
import os
import tkinter as tk
import unittest
from unittest.mock import patch

# Se necesita una pantalla para Tk, pero no una salida física de audio.
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import reproductor


class AtajosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ventana = tk.Tk()
        cls.app = reproductor.Reproductor(cls.ventana)
        cls.ventana.update()

    @classmethod
    def tearDownClass(cls):
        cls.app.cerrar()

    def setUp(self):
        self.app.cargar_canciones(reproductor.CARPETA_INICIAL)
        self.app.volumen.set(70)
        self.ventana.focus_force()
        self.ventana.update()

    def pulsar(self, tecla):
        control = self.ventana.focus_get()
        control.event_generate(f"<KeyPress-{tecla}>")
        self.ventana.update()

    def test_espacio_inicia_pausa_y_reanuda(self):
        self.pulsar("space")
        self.assertTrue(self.app.reproduciendo)
        self.pulsar("space")
        self.assertTrue(self.app.pausado)
        self.pulsar("space")
        self.assertFalse(self.app.pausado)
        self.assertTrue(reproductor.mixer.music.get_busy())

    def test_flechas_en_la_lista_no_cambian_de_fila_ni_se_duplican(self):
        self.app.tabla.focus("0")
        self.app.tabla.focus_set()
        self.ventana.update()
        self.pulsar("Down")
        self.assertEqual(self.app.tabla.selection(), ("0",))
        self.assertEqual(self.app.volumen.get(), 65)
        self.pulsar("Up")
        self.assertEqual(self.app.volumen.get(), 70)
        self.pulsar("space")
        self.assertTrue(self.app.reproduciendo and not self.app.pausado)

    def test_saltos_conservan_pausa_y_respetan_limites(self):
        self.pulsar("space")
        self.pulsar("space")
        self.pulsar("Left")
        self.assertEqual(self.app.inicio, 0)
        self.pulsar("Right")
        self.assertAlmostEqual(self.app.inicio, 10, delta=0.5)
        self.pulsar("Left")
        self.assertAlmostEqual(self.app.inicio, 0, delta=0.5)
        for _ in range(4):
            self.pulsar("Right")
        self.assertEqual(self.app.inicio, self.app.duracion - 1)
        self.assertTrue(self.app.pausado)

    def test_volumen_sincroniza_audio_indicador_y_limites(self):
        for nivel, tecla, esperado in [(98, "Up", 100), (2, "Down", 0), (0, "Up", 5)]:
            with self.subTest(nivel=nivel, tecla=tecla):
                self.app.volumen.set(nivel)
                self.pulsar(tecla)
                self.assertEqual(self.app.volumen.get(), esperado)
                self.assertEqual(int(self.app.etiqueta_volumen.cget("text")), esperado)
                self.assertAlmostEqual(reproductor.mixer.music.get_volume(), esperado / 100, delta=0.01)

    def test_tocadiscos_y_regreso_con_escape(self):
        self.app.abrir_tocadiscos()
        self.ventana.update()
        self.app.tocadiscos.focus_force()
        self.ventana.update()
        self.pulsar("space")
        self.pulsar("Right")
        self.assertAlmostEqual(self.app.inicio, 10, delta=0.5)
        self.pulsar("Left")
        self.assertAlmostEqual(self.app.inicio, 0, delta=0.5)
        self.pulsar("Up")
        self.assertEqual(self.app.volumen.get(), 75)
        self.pulsar("Down")
        self.assertEqual(self.app.volumen.get(), 70)
        self.pulsar("Escape")
        self.assertIsNone(self.app.tocadiscos)
        self.pulsar("space")
        self.assertTrue(self.app.pausado)

    def test_sin_canciones(self):
        self.app.canciones.clear()
        self.app.indice = -1
        with patch.object(reproductor.messagebox, "showwarning") as aviso:
            self.pulsar("space")
            aviso.assert_called_once()
        self.pulsar("Right")
        self.pulsar("Left")
        self.assertFalse(self.app.reproduciendo)
