"""
Motor del autoclicker.
Realiza los clicks en un hilo separado con CPS aleatorio (humanizado),
soporta jitter, modo toggle/hold y bloqueo cuando hay menus abiertos
(opcional, usando la posicion del raton).
"""
from __future__ import annotations

import random
import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional

from pynput.mouse import Button, Controller as MouseController


@dataclass
class ClickerConfig:
    cps_min: float = 8.0
    cps_max: float = 14.0
    button: str = "left"          # "left" o "right"
    jitter: bool = False
    jitter_strength: int = 2      # pixeles de movimiento aleatorio
    blockhit: bool = False        # alterna click izq/der (util en MC PvP)
    blockhit_chance: int = 20     # porcentaje de probabilidad (0-100)
    burst_mode: bool = False
    burst_size: int = 3
    burst_pause_ms: int = 80


class ClickerEngine:
    """Maneja el bucle de clicks en un hilo dedicado."""

    def __init__(
        self,
        config: ClickerConfig,
        on_state_change: Optional[Callable[[bool], None]] = None,
    ) -> None:
        self.config = config
        self._mouse = MouseController()
        self._running = threading.Event()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._on_state_change = on_state_change

    # ------------------------------------------------------------------
    # API publica
    # ------------------------------------------------------------------
    @property
    def is_running(self) -> bool:
        return self._running.is_set()

    def start(self) -> None:
        if self.is_running:
            return
        self._stop.clear()
        self._running.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        if self._on_state_change:
            self._on_state_change(True)

    def stop(self) -> None:
        if not self.is_running:
            return
        self._running.clear()
        self._stop.set()
        if self._on_state_change:
            self._on_state_change(False)

    def toggle(self) -> None:
        if self.is_running:
            self.stop()
        else:
            self.start()

    def shutdown(self) -> None:
        self.stop()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=0.5)

    # ------------------------------------------------------------------
    # Logica interna
    # ------------------------------------------------------------------
    def _pick_button(self) -> Button:
        cfg = self.config
        primary = Button.left if cfg.button == "left" else Button.right
        if cfg.blockhit and random.randint(0, 99) < cfg.blockhit_chance:
            return Button.right if primary == Button.left else Button.left
        return primary

    def _do_jitter(self) -> None:
        if not self.config.jitter:
            return
        s = max(1, int(self.config.jitter_strength))
        dx = random.randint(-s, s)
        dy = random.randint(-s, s)
        try:
            self._mouse.move(dx, dy)
        except Exception:
            # Si el SO falla al mover el raton, ignoramos para no romper el loop.
            pass

    def _next_delay(self) -> float:
        """Calcula el delay (segundos) hasta el proximo click usando CPS aleatorio."""
        cfg = self.config
        lo = max(0.1, min(cfg.cps_min, cfg.cps_max))
        hi = max(lo, max(cfg.cps_min, cfg.cps_max))
        cps = random.uniform(lo, hi)
        # Pequena variacion adicional para que se sienta "humano"
        delay = 1.0 / cps
        delay *= random.uniform(0.92, 1.08)
        return max(0.005, delay)

    def _loop(self) -> None:
        cfg = self.config
        burst_counter = 0
        try:
            while self._running.is_set() and not self._stop.is_set():
                button = self._pick_button()
                self._do_jitter()
                try:
                    self._mouse.click(button, 1)
                except Exception:
                    pass

                if cfg.burst_mode:
                    burst_counter += 1
                    if burst_counter >= max(1, cfg.burst_size):
                        burst_counter = 0
                        pause = max(0.001, cfg.burst_pause_ms / 1000.0)
                        # Esperamos respetando la senal de stop
                        if self._stop.wait(pause):
                            break

                delay = self._next_delay()
                # wait() devuelve True si se senalo el stop -> salimos limpio
                if self._stop.wait(delay):
                    break
        finally:
            self._running.clear()
            if self._on_state_change:
                self._on_state_change(False)
