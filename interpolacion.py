"""Adaptación de OpticalMouseInterpolator de Gamepadly (59cc0d7).
Copyright (c) 2026 Gamepadly Contributors. MIT, licencias/Gamepadly-MIT.txt.
"""
from threading import Event, Lock, Thread
from time import perf_counter, sleep

PERIODO = 0.005


def repartir(x, y, intervalo):
    """Diferencias entre posiciones acumuladas, conservando ambos signos."""
    n = max(1, min(5, round(intervalo / PERIODO), max(abs(x), abs(y))))
    a = b = 0
    pasos = []
    for i in range(1, n + 1):
        u, v = int(x * i / n), int(y * i / n)
        pasos.append((u - a, v - b))
        a, b = u, v
    return pasos


class Interpolador:
    def __init__(self, mover):
        self.mover = mover
        self.lock = Lock()
        self.aviso = Event()
        self.pasos = []
        self.fin = False
        self.plazo = 0
        self.hilo = Thread(target=self._ejecutar, name="Puntero200Hz", daemon=True)
        self.hilo.start()

    def cancelar(self):
        with self.lock:
            self.pasos.clear()
            self.aviso.clear()
            self.plazo = 0

    def cerrar(self):
        with self.lock:
            self.fin = True
            self.pasos.clear()
            self.aviso.set()
        self.hilo.join()

    def agregar(self, x, y, intervalo):
        if not (x or y):
            self.cancelar()
            return
        with self.lock:
            if self.fin:
                return
            # Si el siguiente informe se adelanta, conservar hasta 4 por eje
            # para repartir y entregar el exceso sin acumular retraso.
            if self.pasos:
                rx, ry = map(sum, zip(*self.pasos))
                cx, cy = (max(-4, min(4, d)) for d in (rx, ry))
                if (cx, cy) != (rx, ry):
                    self.mover(rx - cx, ry - cy)
                x, y = x + cx, y + cy
            self.pasos = repartir(x, y, intervalo)
            ahora = perf_counter()
            if self.plazo <= ahora or len(self.pasos) == 1:
                self._paso(ahora)
            if self.pasos:
                self.aviso.set()

    def _paso(self, ahora):
        x, y = self.pasos.pop(0)
        if x or y:
            self.mover(x, y)
        if ahora - self.plazo > PERIODO / 2 or ahora < self.plazo:
            self.plazo = ahora
        self.plazo += PERIODO
        if not self.pasos:
            self.aviso.clear()

    def _ejecutar(self):
        while True:
            self.aviso.wait()
            with self.lock:
                if self.fin:
                    return
                if not self.pasos:
                    continue
                ahora = perf_counter()
                espera = self.plazo - ahora
                if espera <= 0:
                    self._paso(ahora)
                    continue
            # Python 3.12 usa un temporizador de alta resolución en Windows.
            sleep(espera)
