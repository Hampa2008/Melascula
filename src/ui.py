"""
Interfaz grafica moderna estilo Glock Clicker.
Tema oscuro con acento purpura/cyan, sliders pulidos y switches.
"""
from __future__ import annotations

import json
import os
import sys
import threading
from pathlib import Path
from typing import Optional

import customtkinter as ctk

from clicker_engine import ClickerConfig, ClickerEngine
from hotkey_manager import HotkeyManager, MODE_HOLD, MODE_TOGGLE


# ----------------------------------------------------------------------
# Constantes de estilo
# ----------------------------------------------------------------------
APP_TITLE = "Melascula Clicker"
APP_VERSION = "1.0.0"

COLOR_BG = "#0f1115"
COLOR_PANEL = "#161a22"
COLOR_PANEL_2 = "#1d2230"
COLOR_ACCENT = "#a855f7"        # purpura
COLOR_ACCENT_HOVER = "#9333ea"
COLOR_OK = "#22c55e"
COLOR_ERR = "#ef4444"
COLOR_TEXT = "#e6e6f0"
COLOR_MUTED = "#8a8fa3"

CONFIG_PATH = Path.home() / ".melascula_clicker.json"


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def load_config() -> dict:
    try:
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def save_config(data: dict) -> None:
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


# ----------------------------------------------------------------------
# Aplicacion
# ----------------------------------------------------------------------
class MelasculaApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title(APP_TITLE)
        self.geometry("520x640")
        self.minsize(520, 640)
        self.configure(fg_color=COLOR_BG)

        # Estado
        saved = load_config()
        self.config_clicker = ClickerConfig(
            cps_min=float(saved.get("cps_min", 9.0)),
            cps_max=float(saved.get("cps_max", 13.0)),
            button=saved.get("button", "left"),
            jitter=bool(saved.get("jitter", False)),
            jitter_strength=int(saved.get("jitter_strength", 2)),
            blockhit=bool(saved.get("blockhit", False)),
            blockhit_chance=int(saved.get("blockhit_chance", 20)),
            burst_mode=bool(saved.get("burst_mode", False)),
            burst_size=int(saved.get("burst_size", 3)),
            burst_pause_ms=int(saved.get("burst_pause_ms", 80)),
        )

        self.engine = ClickerEngine(
            self.config_clicker,
            on_state_change=self._on_engine_state_change,
        )
        self.hotkeys = HotkeyManager(
            on_toggle=self._on_hotkey_toggle,
            on_press=self._on_hotkey_press,
            on_release=self._on_hotkey_release,
        )
        self.hotkeys.set_mode(saved.get("mode", MODE_TOGGLE))
        self.hotkeys.set_hotkey_from_event(saved.get("hotkey", "f6"))
        self.hotkeys.start()

        # UI
        self._build_ui()
        self._sync_ui_from_config()
        self._apply_status_idle()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # Construccion de UI
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # ---- Header ----
        header = ctk.CTkFrame(self, fg_color=COLOR_BG, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 6))
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="MELASCULA",
            text_color=COLOR_ACCENT,
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
        )
        title.grid(row=0, column=0, sticky="w")

        subtitle = ctk.CTkLabel(
            header,
            text=f"Auto Clicker  ·  v{APP_VERSION}",
            text_color=COLOR_MUTED,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        subtitle.grid(row=1, column=0, sticky="w")

        # ---- Panel de estado ----
        status_panel = ctk.CTkFrame(self, fg_color=COLOR_PANEL, corner_radius=14)
        status_panel.grid(row=1, column=0, sticky="ew", padx=20, pady=8)
        status_panel.grid_columnconfigure(1, weight=1)

        self.status_dot = ctk.CTkLabel(
            status_panel,
            text="●",
            text_color=COLOR_ERR,
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        self.status_dot.grid(row=0, column=0, padx=(16, 8), pady=14)

        self.status_label = ctk.CTkLabel(
            status_panel,
            text="INACTIVO",
            text_color=COLOR_TEXT,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
        )
        self.status_label.grid(row=0, column=1, sticky="w", pady=14)

        self.toggle_btn = ctk.CTkButton(
            status_panel,
            text="START",
            width=110,
            height=36,
            corner_radius=10,
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_ACCENT_HOVER,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self._on_toggle_click,
        )
        self.toggle_btn.grid(row=0, column=2, padx=14, pady=10)

        # ---- CPS ----
        cps_panel = self._make_panel("CPS  ·  clicks por segundo")
        cps_panel.grid(row=2, column=0, sticky="ew", padx=20, pady=8)

        self.cps_min_label = ctk.CTkLabel(cps_panel, text="Min: 9", text_color=COLOR_TEXT)
        self.cps_min_label.grid(row=1, column=0, sticky="w", padx=14)
        self.cps_min_slider = ctk.CTkSlider(
            cps_panel, from_=1, to=25, number_of_steps=240,
            progress_color=COLOR_ACCENT, button_color=COLOR_ACCENT,
            button_hover_color=COLOR_ACCENT_HOVER,
            command=self._on_cps_min_change,
        )
        self.cps_min_slider.grid(row=1, column=1, sticky="ew", padx=14, pady=(0, 4))

        self.cps_max_label = ctk.CTkLabel(cps_panel, text="Max: 13", text_color=COLOR_TEXT)
        self.cps_max_label.grid(row=2, column=0, sticky="w", padx=14)
        self.cps_max_slider = ctk.CTkSlider(
            cps_panel, from_=1, to=25, number_of_steps=240,
            progress_color=COLOR_ACCENT, button_color=COLOR_ACCENT,
            button_hover_color=COLOR_ACCENT_HOVER,
            command=self._on_cps_max_change,
        )
        self.cps_max_slider.grid(row=2, column=1, sticky="ew", padx=14, pady=(0, 12))

        cps_panel.grid_columnconfigure(1, weight=1)

        # ---- Boton del raton + Hotkey ----
        controls = self._make_panel("Control")
        controls.grid(row=3, column=0, sticky="ew", padx=20, pady=8)
        controls.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(controls, text="Boton del raton:", text_color=COLOR_TEXT).grid(
            row=1, column=0, sticky="w", padx=14, pady=(4, 4)
        )
        self.button_select = ctk.CTkSegmentedButton(
            controls,
            values=["Izquierdo", "Derecho"],
            selected_color=COLOR_ACCENT,
            selected_hover_color=COLOR_ACCENT_HOVER,
            command=self._on_button_change,
        )
        self.button_select.grid(row=1, column=1, sticky="e", padx=14, pady=(4, 4))

        ctk.CTkLabel(controls, text="Modo de hotkey:", text_color=COLOR_TEXT).grid(
            row=2, column=0, sticky="w", padx=14, pady=4
        )
        self.mode_select = ctk.CTkSegmentedButton(
            controls,
            values=["Toggle", "Hold"],
            selected_color=COLOR_ACCENT,
            selected_hover_color=COLOR_ACCENT_HOVER,
            command=self._on_mode_change,
        )
        self.mode_select.grid(row=2, column=1, sticky="e", padx=14, pady=4)

        ctk.CTkLabel(controls, text="Hotkey:", text_color=COLOR_TEXT).grid(
            row=3, column=0, sticky="w", padx=14, pady=(4, 12)
        )
        self.hotkey_btn = ctk.CTkButton(
            controls,
            text="F6",
            width=140,
            height=30,
            corner_radius=8,
            fg_color=COLOR_PANEL_2,
            hover_color="#262c3d",
            text_color=COLOR_TEXT,
            border_width=1,
            border_color="#2a3146",
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            command=self._on_capture_hotkey,
        )
        self.hotkey_btn.grid(row=3, column=1, sticky="e", padx=14, pady=(4, 12))

        # ---- Avanzado ----
        advanced = self._make_panel("Avanzado")
        advanced.grid(row=4, column=0, sticky="ew", padx=20, pady=8)
        advanced.grid_columnconfigure(1, weight=1)

        # Jitter
        ctk.CTkLabel(advanced, text="Jitter (mover raton)", text_color=COLOR_TEXT).grid(
            row=1, column=0, sticky="w", padx=14, pady=4
        )
        self.jitter_switch = ctk.CTkSwitch(
            advanced, text="", progress_color=COLOR_ACCENT,
            command=self._on_jitter_toggle,
        )
        self.jitter_switch.grid(row=1, column=1, sticky="e", padx=14, pady=4)

        # Blockhit
        ctk.CTkLabel(advanced, text="Blockhit (alterna click)", text_color=COLOR_TEXT).grid(
            row=2, column=0, sticky="w", padx=14, pady=4
        )
        self.blockhit_switch = ctk.CTkSwitch(
            advanced, text="", progress_color=COLOR_ACCENT,
            command=self._on_blockhit_toggle,
        )
        self.blockhit_switch.grid(row=2, column=1, sticky="e", padx=14, pady=4)

        # Burst
        ctk.CTkLabel(advanced, text="Modo burst", text_color=COLOR_TEXT).grid(
            row=3, column=0, sticky="w", padx=14, pady=(4, 12)
        )
        self.burst_switch = ctk.CTkSwitch(
            advanced, text="", progress_color=COLOR_ACCENT,
            command=self._on_burst_toggle,
        )
        self.burst_switch.grid(row=3, column=1, sticky="e", padx=14, pady=(4, 12))

        # ---- Footer ----
        footer = ctk.CTkLabel(
            self,
            text="Pulsa la hotkey en Minecraft para activar  ·  hecho con amor",
            text_color=COLOR_MUTED,
            font=ctk.CTkFont(family="Segoe UI", size=11),
        )
        footer.grid(row=5, column=0, pady=(8, 14))

    def _make_panel(self, title: str) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self, fg_color=COLOR_PANEL, corner_radius=14)
        title_lbl = ctk.CTkLabel(
            frame, text=title.upper(),
            text_color=COLOR_MUTED,
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
        )
        title_lbl.grid(row=0, column=0, columnspan=2, sticky="w", padx=14, pady=(12, 2))
        return frame

    # ------------------------------------------------------------------
    # Sincronizacion UI <-> config
    # ------------------------------------------------------------------
    def _sync_ui_from_config(self) -> None:
        c = self.config_clicker
        self.cps_min_slider.set(c.cps_min)
        self.cps_max_slider.set(c.cps_max)
        self.cps_min_label.configure(text=f"Min: {c.cps_min:.1f}")
        self.cps_max_label.configure(text=f"Max: {c.cps_max:.1f}")

        self.button_select.set("Izquierdo" if c.button == "left" else "Derecho")
        self.mode_select.set("Toggle" if self.hotkeys.get_mode() == MODE_TOGGLE else "Hold")
        self.hotkey_btn.configure(text=self.hotkeys.get_hotkey_label())

        if c.jitter:
            self.jitter_switch.select()
        else:
            self.jitter_switch.deselect()
        if c.blockhit:
            self.blockhit_switch.select()
        else:
            self.blockhit_switch.deselect()
        if c.burst_mode:
            self.burst_switch.select()
        else:
            self.burst_switch.deselect()

    def _persist(self) -> None:
        c = self.config_clicker
        save_config({
            "cps_min": c.cps_min,
            "cps_max": c.cps_max,
            "button": c.button,
            "jitter": c.jitter,
            "jitter_strength": c.jitter_strength,
            "blockhit": c.blockhit,
            "blockhit_chance": c.blockhit_chance,
            "burst_mode": c.burst_mode,
            "burst_size": c.burst_size,
            "burst_pause_ms": c.burst_pause_ms,
            "mode": self.hotkeys.get_mode(),
            "hotkey": self.hotkeys._key_repr,
        })

    # ------------------------------------------------------------------
    # Callbacks de UI
    # ------------------------------------------------------------------
    def _on_cps_min_change(self, value: float) -> None:
        v = round(float(value), 1)
        self.config_clicker.cps_min = v
        self.cps_min_label.configure(text=f"Min: {v:.1f}")
        if v > self.config_clicker.cps_max:
            self.config_clicker.cps_max = v
            self.cps_max_slider.set(v)
            self.cps_max_label.configure(text=f"Max: {v:.1f}")
        self._persist()

    def _on_cps_max_change(self, value: float) -> None:
        v = round(float(value), 1)
        self.config_clicker.cps_max = v
        self.cps_max_label.configure(text=f"Max: {v:.1f}")
        if v < self.config_clicker.cps_min:
            self.config_clicker.cps_min = v
            self.cps_min_slider.set(v)
            self.cps_min_label.configure(text=f"Min: {v:.1f}")
        self._persist()

    def _on_button_change(self, value: str) -> None:
        self.config_clicker.button = "left" if value == "Izquierdo" else "right"
        self._persist()

    def _on_mode_change(self, value: str) -> None:
        self.hotkeys.set_mode(MODE_TOGGLE if value == "Toggle" else MODE_HOLD)
        self._persist()

    def _on_jitter_toggle(self) -> None:
        self.config_clicker.jitter = bool(self.jitter_switch.get())
        self._persist()

    def _on_blockhit_toggle(self) -> None:
        self.config_clicker.blockhit = bool(self.blockhit_switch.get())
        self._persist()

    def _on_burst_toggle(self) -> None:
        self.config_clicker.burst_mode = bool(self.burst_switch.get())
        self._persist()

    def _on_toggle_click(self) -> None:
        self.engine.toggle()

    def _on_capture_hotkey(self) -> None:
        self.hotkey_btn.configure(text="Pulsa una tecla...", text_color=COLOR_ACCENT)
        # Detenemos los listeners principales mientras capturamos para no auto-disparar
        self.hotkeys.stop()

        def done(label: str) -> None:
            def apply():
                self.hotkeys.set_hotkey_from_event(label)
                self.hotkey_btn.configure(
                    text=self.hotkeys.get_hotkey_label(),
                    text_color=COLOR_TEXT,
                )
                self.hotkeys.start()
                self._persist()
            # Reentrar al hilo principal de Tk
            self.after(0, apply)

        self.hotkeys.capture_next(done)

    # ------------------------------------------------------------------
    # Callbacks del motor / hotkeys
    # ------------------------------------------------------------------
    def _on_engine_state_change(self, running: bool) -> None:
        self.after(0, self._apply_status_running if running else self._apply_status_idle)

    def _apply_status_running(self) -> None:
        self.status_dot.configure(text_color=COLOR_OK)
        self.status_label.configure(text="ACTIVO")
        self.toggle_btn.configure(text="STOP", fg_color=COLOR_ERR, hover_color="#dc2626")

    def _apply_status_idle(self) -> None:
        self.status_dot.configure(text_color=COLOR_ERR)
        self.status_label.configure(text="INACTIVO")
        self.toggle_btn.configure(
            text="START", fg_color=COLOR_ACCENT, hover_color=COLOR_ACCENT_HOVER
        )

    def _on_hotkey_toggle(self) -> None:
        self.engine.toggle()

    def _on_hotkey_press(self) -> None:
        self.engine.start()

    def _on_hotkey_release(self) -> None:
        self.engine.stop()

    # ------------------------------------------------------------------
    def _on_close(self) -> None:
        try:
            self.engine.shutdown()
            self.hotkeys.stop()
        finally:
            self.destroy()


def run() -> None:
    app = MelasculaApp()
    app.mainloop()


if __name__ == "__main__":
    run()
