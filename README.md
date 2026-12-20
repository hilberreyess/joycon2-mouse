# Mouse para Joy-Con 2 (R) / Joy-Con 2 (R) Mouse

[Español](#español) · [English](#english)

## Español

Usa el sensor óptico del Joy-Con 2 derecho de Nintendo Switch 2 como mouse en Windows mediante Bluetooth LE. El proyecto es independiente y no está afiliado a Nintendo. No incluye firmware, controladores de Nintendo ni instaladores de terceros.

### Origen del proyecto y limitación

Empecé este proyecto para jugar **League of Legends** con el Joy-Con 2 como mouse. En mis pruebas, **Riot Vanguard no permitió usarlo dentro del juego**, así que dejé de trabajar en la compatibilidad con LoL. Comparto lo que sí quedó: una herramienta que reconoce el **Joy-Con 2 derecho** por Bluetooth LE y permite usarlo como mouse en Windows.

### Ejecutar en Windows

- **Versión portátil:** descarga `JoyCon2Mouse-Windows-x64.zip` desde [Releases](https://github.com/hilberreyess/joycon2-mouse/releases), extrae el ZIP completo y abre `JoyCon2Mouse.exe`. No necesitas instalar Python. Conserva `README.md` y `licencias/` cuando lo compartas.
- **Código fuente:** en la carpeta del código, con Python 3.12 de 64 bits, ejecuta en PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe mouse_ble.py
```

Si tu instalación no incluye el lanzador `py`, usa `python` para crear el entorno tras comprobar que sea Python 3.12 de 64 bits.

Activa Bluetooth LE, cierra la ventana **Agregar dispositivo**, mantén presionado **SYNC** en el Joy-Con hasta que parpadeen las luces y apoya el sensor en una superficie mate. Cuando aparezca **RECIBIENDO DATOS** en la consola, mueve el mando sobre la superficie.

### Mapeo del Joy-Con 2 derecho

| Control | Función |
| --- | --- |
| Sensor óptico | Desliza el Joy-Con sobre una superficie mate para mover el cursor. |
| R | Clic izquierdo. Mantenlo presionado para arrastrar. |
| ZR | Clic derecho. |
| Palanca arriba / abajo | Rueda del mouse: desplaza la página hacia arriba / abajo. |

Con la consola enfocada: **I** alterna entre movimiento suavizado y directo, **D** inicia un diagnóstico de 15 segundos y **Q** cierra el programa.

Si no lo detecta, verifica que sea el **Joy-Con 2 derecho**, confirma que Bluetooth esté activo y pulsa SYNC otra vez. El registro local se guarda en `%LOCALAPPDATA%\JoyCon2Mouse\ultima_sesion.txt`. No se incluye en el paquete. El EXE no trae los archivos .py sueltos, pero no protege el código contra extracción.

### Créditos y licencias

Proyecto compartido por **[Hilber Reyes](https://github.com/hilberreyess)**. El protocolo se basa en [Joy2Win](https://github.com/Logan-Gaillard/Joy2Win) y el suavizado adapta [Gamepadly](https://github.com/gamepadly/gamepadly-desktop/commit/59cc0d74a60dc37655e63d5221adca3e97e13cab). Conserva sus avisos MIT en `licencias/`. Las dependencias mantienen sus licencias. Los avisos de terceros no otorgan una licencia general para el código propio del proyecto.

## English

Use the optical sensor on the right Nintendo Switch 2 Joy-Con 2 as a Windows mouse over Bluetooth LE. This is an independent project and is not affiliated with Nintendo. No Nintendo firmware, drivers, or third-party installers are included.

### Project background and limitation

I started this project to play **League of Legends** with a Joy-Con 2 as a mouse. In my tests, **Riot Vanguard did not allow it to work in the game**, so I stopped working on LoL compatibility. I am sharing what did work: a tool that detects the **right Joy-Con 2** over Bluetooth LE and lets you use it as a mouse in Windows.

### Run on Windows

- **Portable build:** download `JoyCon2Mouse-Windows-x64.zip` from [Releases](https://github.com/hilberreyess/joycon2-mouse/releases), extract the entire ZIP and open `JoyCon2Mouse.exe`. Python is not required. Keep `README.md` and `licencias/` if you share it.
- **Source:** in the source directory, use the PowerShell commands in the Spanish section with 64-bit Python 3.12. If `py` is unavailable, use `python` to create the environment after checking the version and architecture.

Enable Bluetooth LE, close Windows' **Add device** window, hold **SYNC** until the lights flash, and rest the controller on a matte surface. When the console displays **RECIBIENDO DATOS**, slide the controller across the surface.

### Right Joy-Con 2 mapping

| Control | Action |
| --- | --- |
| Optical sensor | Slide the Joy-Con on a matte surface to move the pointer. |
| R | Left click. Hold it down to drag. |
| ZR | Right click. |
| Stick up / down | Mouse wheel: scroll up / down. |

With the console focused: **I** toggles between smoothed and direct movement, **D** starts a 15-second diagnostic, and **Q** quits.

If the controller isn't found, check that it is the **right Joy-Con 2**, confirm Bluetooth is on, and press SYNC again. The local log is stored at `%LOCALAPPDATA%\JoyCon2Mouse\ultima_sesion.txt` and is not shipped. The EXE does not include loose .py files, but it is not protection against code extraction.

### Credits and licensing

Project shared by **[Hilber Reyes](https://github.com/hilberreyess)**. The protocol is based on [Joy2Win](https://github.com/Logan-Gaillard/Joy2Win) and smoothing is adapted from [Gamepadly](https://github.com/gamepadly/gamepadly-desktop/commit/59cc0d74a60dc37655e63d5221adca3e97e13cab). Keep their MIT notices in `licencias/`. Dependencies retain their own licenses. Third-party notices do not grant a project-wide license for the original code.
