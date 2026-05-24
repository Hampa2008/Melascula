# Melascula Clicker

Auto clicker estilo **Glock Clicker** para Minecraft 1.8 (y cualquier juego/programa).
Interfaz oscura moderna, CPS aleatorio para sentirse humano, hotkey configurable y compilable a `.exe` portable.

> ⚠️ Uso responsable: en muchos servidores el uso de auto clickers infringe las normas y puede acarrear baneos. Usalo en singleplayer, servidores propios o donde este permitido.

---

## Caracteristicas

- 🎯 **CPS aleatorio** entre `min` y `max` con micro-variacion para evitar patrones perfectos.
- 🖱️ **Click izquierdo o derecho**, o **blockhit** (alterna automaticamente derecho/izquierdo, util en PvP).
- 🔥 **Modo burst** opcional (rafagas con pausa).
- 🎮 **Hotkey configurable**: cualquier tecla o boton lateral del raton (X1/X2).
- 🔁 **Modo Toggle / Hold**: pulsar para alternar, o mantener pulsado.
- 🌫️ **Jitter** opcional (mueve ligeramente el raton).
- 💾 **Guarda tu configuracion** en `~/.melascula_clicker.json`.
- 🎨 UI oscura con acento purpura, hecha con `customtkinter`.

---

## Como generar el `.exe` (Windows)

1. Instala [Python 3.11+](https://www.python.org/downloads/) marcando **"Add Python to PATH"**.
2. Descarga / clona este repo.
3. Doble click en **`build.bat`**.
4. Cuando termine encontraras el ejecutable en `dist\MelasculaClicker.exe`.

Ese `.exe` es portable: copialo a un USB y funcionara sin instalar nada.

### Compilar desde Linux/macOS

```bash
./build.sh
```

Genera un binario nativo en `dist/MelasculaClicker` (no es un `.exe` de Windows; para eso necesitas Windows o Wine + PyInstaller).

---

## Como usarlo

1. Abre `MelasculaClicker.exe`.
2. Ajusta `CPS Min` y `CPS Max` (recomendado **8–14** para parecer humano en Minecraft 1.8).
3. Elige el boton (`Izquierdo` para hits, `Derecho` para bloquear/comer/MLG).
4. Define la hotkey: pulsa el boton **F6** y luego la tecla o boton del raton que quieras.
5. Elige modo:
   - **Toggle**: pulsa una vez para empezar, otra para parar.
   - **Hold**: solo clica mientras mantienes la hotkey.
6. Entra a Minecraft y pulsa la hotkey.

### Recomendaciones para Minecraft 1.8

| Situacion             | CPS Min | CPS Max | Boton      | Blockhit |
|-----------------------|---------|---------|------------|----------|
| PvP combo             | 11      | 15      | Izquierdo  | ON       |
| Bridge / scaffold     | 4       | 6       | Derecho    | OFF      |
| Drag click ladder     | 16      | 22      | Izquierdo  | OFF      |
| Farm AFK              | 3       | 4       | Izquierdo  | OFF      |

---

## Estructura del proyecto

```
Melascula/
├── src/
│   ├── main.py             # entry point
│   ├── ui.py               # interfaz customtkinter
│   ├── clicker_engine.py   # motor de clicks (hilo + CPS aleatorio)
│   └── hotkey_manager.py   # listener global de teclado/raton
├── requirements.txt
├── build.bat               # build de Windows -> .exe
├── build.sh                # build de Linux/macOS
└── README.md
```

---

## Ejecutar en modo desarrollo

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

---

## Problemas comunes

- **"No se detecta la hotkey en Minecraft":** ejecuta el `.exe` como administrador. Minecraft a veces corre con privilegios elevados y los listeners necesitan el mismo nivel.
- **Antivirus bloquea el `.exe`:** los ejecutables creados con PyInstaller a veces dan falso positivo. Anadelo a la whitelist o ejecuta el codigo Python directamente.
- **El raton se mueve raro:** desactiva `Jitter` desde la UI.

---

## Licencia

MIT
