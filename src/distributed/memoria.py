"""Monitor de memoria pico (RSS del proceso + sus hijos). Aproximado, muestreo cada 50 ms."""
import threading
import time

try:
    import psutil
except ImportError:  # psutil es opcional
    psutil = None


class MonitorMemoria:
    def __init__(self, intervalo=0.05):
        self.intervalo, self.pico, self._stop = intervalo, 0.0, threading.Event()

    def _rss(self):
        p = psutil.Process()
        total = p.memory_info().rss
        for h in p.children(recursive=True):
            try:
                total += h.memory_info().rss
            except Exception:
                pass
        return total / 1e6

    def _bucle(self):
        while not self._stop.is_set():
            self.pico = max(self.pico, self._rss())
            time.sleep(self.intervalo)

    def __enter__(self):
        if psutil:
            self.pico = self._rss()
            self._h = threading.Thread(target=self._bucle, daemon=True)
            self._h.start()
        return self

    def __exit__(self, *a):
        if psutil:
            self._stop.set()
            self._h.join()
            self.pico = max(self.pico, self._rss())
