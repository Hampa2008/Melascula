"""
Gestor de hotkeys global usando pynput.
Soporta teclas de teclado (ej. F6, p, etc.) y botones del raton
(side mouse buttons como X1/X2 que mucha gente usa para autoclickers).
"""
from __future__ import annotations

import threading
from typing import Callable, Optional

from pynput import keyboard, mouse


# Modos de activacion
MODE_TOGGLE = "toggle"
MODE_HOLD = "hold"


class HotkeyManager:
    def __init__(
        self,
        on_toggle: Callable[[], None],
        on_press: Optional[Callable[[], None]] = None,
        on_release: Optional[Callable[[], None]] = None,
    ) -> None:
        self._on_toggle = on_toggle
        self._on_press = on_press
        self._on_release = on_release

        self._kb_listener: Optional[keyboard.Listener] = None
        self._mouse_listener: Optional[mouse.Listener] = None
        self._lock = threading.Lock()

        self._mode = MODE_TOGGLE
        self._key_repr: str = "f6"           # representacion legible
        self._is_mouse_button: bool = False  # True si la hotkey es boton del raton
        self._target_key = keyboard.Key.f6
        self._target_mouse_button: Optional[mouse.Button] = None
        self._holding: bool = False

    # ------------------------------------------------------------------
    # Configuracion
    # ------------------------------------------------------------------
    def set_mode(self, mode: str) -> None:
        with self._lock:
            self._mode = mode if mode in (MODE_TOGGLE, MODE_HOLD) else MODE_TOGGLE

    def get_mode(self) -> str:
        return self._mode

    def get_hotkey_label(self) -> str:
        return self._key_repr.upper()

    def set_hotkey_from_event(self, event_repr: str) -> None:
        """
        event_repr: cadena devuelta por la captura (ej: "f6", "key.f7", "mouse.x1").
        """
        with self._lock:
            self._key_repr = event_repr
            self._is_mouse_button = event_repr.startswith("mouse.")
            self._target_mouse_button = None
            self._target_key = None  # type: ignore

            if self._is_mouse_button:
                btn_name = event_repr.split(".", 1)[1]
                self._target_mouse_button = getattr(mouse.Button, btn_name, None)
            else:
                # Soporta "f6" o "key.f6" o caracteres simples
                name = event_repr.replace("key.", "")
                special = getattr(keyboard.Key, name, None)
                if special is not None:
                    self._target_key = special
                else:
                    # Tecla normal, p.ej. "p"
                    self._target_key = keyboard.KeyCode.from_char(name[0]) if name else keyboard.Key.f6

    # ------------------------------------------------------------------
    # Listeners
    # ------------------------------------------------------------------
    def start(self) -> None:
        self.stop()
        self._kb_listener = keyboard.Listener(
            on_press=self._handle_kb_press,
            on_release=self._handle_kb_release,
        )
        self._mouse_listener = mouse.Listener(on_click=self._handle_mouse_click)
        self._kb_listener.start()
        self._mouse_listener.start()

    def stop(self) -> None:
        if self._kb_listener is not None:
            try:
                self._kb_listener.stop()
            except Exception:
                pass
            self._kb_listener = None
        if self._mouse_listener is not None:
            try:
                self._mouse_listener.stop()
            except Exception:
                pass
            self._mouse_listener = None

    # ------------------------------------------------------------------
    # Captura de hotkey (modo "aprender")
    # ------------------------------------------------------------------
    def capture_next(self, callback: Callable[[str], None]) -> None:
        """Escucha el siguiente evento (tecla o boton de raton) y lo asigna como hotkey."""
        captured = threading.Event()

        def on_kb(key):
            if captured.is_set():
                return False
            label = self._key_to_label(key)
            captured.set()
            callback(label)
            return False

        def on_mc(x, y, button, pressed):
            if not pressed or captured.is_set():
                return
            # Ignoramos clicks izquierdo/derecho normales para no robarle al usuario el ratin
            if button in (mouse.Button.left, mouse.Button.right):
                return
            captured.set()
            callback(f"mouse.{button.name}")
            return False

        kbl = keyboard.Listener(on_press=on_kb)
        mcl = mouse.Listener(on_click=on_mc)
        kbl.start()
        mcl.start()

    @staticmethod
    def _key_to_label(key) -> str:
        if isinstance(key, keyboard.Key):
            return key.name
        if isinstance(key, keyboard.KeyCode) and key.char:
            return key.char
        return "f6"

    # ------------------------------------------------------------------
    # Handlers internos
    # ------------------------------------------------------------------
    def _matches_kb(self, key) -> bool:
        if self._is_mouse_button or self._target_key is None:
            return False
        if isinstance(key, keyboard.Key) and isinstance(self._target_key, keyboard.Key):
            return key == self._target_key
        if isinstance(key, keyboard.KeyCode) and isinstance(self._target_key, keyboard.KeyCode):
            return getattr(key, "char", None) == getattr(self._target_key, "char", None)
        return False

    def _matches_mouse(self, button) -> bool:
        if not self._is_mouse_button or self._target_mouse_button is None:
            return False
        return button == self._target_mouse_button

    def _handle_kb_press(self, key) -> None:
        if not self._matches_kb(key):
            return
        if self._mode == MODE_TOGGLE:
            # Solo disparamos en el primer press, no en auto-repeat
            if not self._holding:
                self._holding = True
                self._on_toggle()
        else:  # HOLD
            if not self._holding:
                self._holding = True
                if self._on_press:
                    self._on_press()

    def _handle_kb_release(self, key) -> None:
        if not self._matches_kb(key):
            return
        was_holding = self._holding
        self._holding = False
        if self._mode == MODE_HOLD and was_holding and self._on_release:
            self._on_release()

    def _handle_mouse_click(self, x, y, button, pressed) -> None:
        if not self._matches_mouse(button):
            return
        if pressed:
            if self._mode == MODE_TOGGLE:
                if not self._holding:
                    self._holding = True
                    self._on_toggle()
            else:
                if not self._holding:
                    self._holding = True
                    if self._on_press:
                        self._on_press()
        else:
            was_holding = self._holding
            self._holding = False
            if self._mode == MODE_HOLD and was_holding and self._on_release:
                self._on_release()
