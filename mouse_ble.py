"""Joy-Con 2 R. Protocolo basado en Joy2Win, licencia en licencias/Joy2Win-MIT.txt."""
import asyncio
import ctypes
from ctypes.wintypes import POINT
import msvcrt
import os
from pathlib import Path
import struct
import sys
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from interpolacion import Interpolador
from bleak import BleakClient, BleakScanner

DATA = "ab7de9be-89fe-49ad-828f-118f09df7fd2"
CMD = "649d4ac9-8eb7-4e6c-af44-1ea54fe5f005"
ACK = "c765a961-d9d8-4d36-a20a-5315b111836a"
START = ["0a9101020004000003000000", "09910007000800000100000000000000",
         "0c91010200040000ff000000", "0c91010400040000ff000000"]
RIGHT = bytes.fromhex("0100037e056620")
log = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "JoyCon2Mouse" / "ultima_sesion.txt"

def status(message):
    print(message)
    with log.open("a", encoding="utf-8") as f:
        print(time.strftime("%H:%M:%S"), message, file=f)

def match(device, adv):
    info = adv.manufacturer_data.get(0x0553, b"")
    if len(info) >= 7:
        return info.startswith(RIGHT)
    return (adv.local_name or device.name or "").strip().lower() == "joy-con 2 (r)"

def send(flag, x=0, y=0, wheel=0):
    ctypes.windll.user32.mouse_event(flag, x, y, wheel, 0)

class Mouse:
    def __init__(self, emit=send):
        self.emit = emit
        self.buttons = 0
        self.pos = None
        self.last = self.scroll = 0
        self.active = True
        self.speed = 1.0
        self.stats = [0, 0, 0, 0, 0]
        self.diagnosing = False
        self.fx = self.fy = 0
        self.previous_frame = None
        self.smoother = None

    def move(self, dx, dy):
        if self.active:
            if self.diagnosing:
                self.stats[2] += 1
            self.emit(1, dx, dy)

    def smooth(self, enabled):
        if self.smoother:
            self.smoother.cerrar()
        self.smoother = Interpolador(self.move) if enabled else None
        self.previous_frame = None

    def press(self, state):
        for bit, down, up in [(64, 2, 4), (128, 8, 16)]:
            if (self.buttons ^ state) & bit:
                self.emit(down if state & bit else up)
        self.buttons = state

    def reset(self):
        if self.smoother:
            self.smoother.cancelar()
        self.previous_frame = None
        self.press(0)
        self.pos = None
        self.fx = self.fy = 0

    def report(self, _, data):
        if len(data) < 24:
            return
        self.last = time.monotonic()
        if self.diagnosing:
            self.stats[0] += 1
            self.stats[1] += int(data[23] <= 1)
        if not self.active or data[23] > 1:
            self.reset()
            return
        t = time.perf_counter()
        interval = t - self.previous_frame if self.previous_frame is not None else .015
        self.previous_frame = t
        x, y = struct.unpack_from("<HH", data, 16)
        if self.pos is not None:
            dx, dy = [(v - old + 32768) % 65536 - 32768
                      for v, old in zip((x,y), self.pos)]
            if max(abs(dx), abs(dy)) < 1200:
                self.fx += dx * self.speed
                self.fy += dy * self.speed
                mx, my = int(self.fx), int(self.fy)
                self.fx -= mx
                self.fy -= my
                if self.smoother:
                    self.smoother.agregar(mx, my, interval)
                elif mx or my:
                    self.move(mx, my)
            elif self.smoother:
                self.smoother.cancelar()
        self.pos = x, y
        self.press(data[4] & 192)
        stick = (data[15] << 4) | (data[14] >> 4)
        if stick and abs(stick - 2048) > 850 and self.last >= self.scroll:
            self.emit(2048, 0, 0, 120 if stick > 2048 else -120)
            self.scroll = self.last + 0.13

class LinkMonitor:
    def __init__(self, device, report=status):
        self.device = device
        self.report = report
        self.request = self.previous = None
        self.check_at = self.retry_at = 0
        self.delay = 2

    def close(self):
        request, self.request = self.request, None
        if request is not None:
            try:
                request.close()
            except Exception:
                pass

    def check(self, now):
        if now < self.check_at:
            return
        self.check_at = now + .45
        try:
            ms = self.device.get_connection_parameters().connection_interval * 1.25
            if ms != self.previous:
                self.report(f"Intervalo Bluetooth del Joy-Con: {ms:g} ms.")
                self.previous = ms
            if 0 < ms <= 15:
                self.delay = 2
                self.retry_at = 0
                return
            if now < self.retry_at:
                return
            from winrt.windows.devices.bluetooth import BluetoothLEPreferredConnectionParameters as Params
            self.close()
            self.request = self.device.request_preferred_connection_parameters(Params.throughput_optimized)
            self.report(f"Solicitud de 15 ms: {self.request.status.name}")
            self.retry_at = now + self.delay
            self.delay = min(self.delay * 2, 30)
        except Exception as exc:
            self.report(f"No se pudo ajustar Bluetooth: {exc}")
            self.check_at = now + 15

def show_stats(mouse):
    total, surface, moves, samples, changes = mouse.stats
    status(f"BLE: {total} informes | sobre superficie: {surface} | movimientos enviados: {moves} | cambios del cursor: {changes}/{samples} muestras")

async def session(device, mouse, diagnostic):
    status("Joy-Con 2 (R) detectado. Abriendo conexión BLE...")
    async with BleakClient(device, pair=False, timeout=10) as client:
        ack = asyncio.Event()
        char = client.services.get_characteristic(CMD)
        if not char:
            raise RuntimeError("Falta el servicio de comandos del Joy-Con.")
        async with asyncio.timeout(8):
            await client.start_notify(ACK, lambda *_: ack.set())
            for packet in START:
                ack.clear()
                await client.write_gatt_char(char, bytes.fromhex(packet),
                                             response="write" in char.properties)
                try:
                    await asyncio.wait_for(ack.wait(), 0.45)
                except TimeoutError:
                    pass
            mouse.smooth(smoothing)
            await client.start_notify(DATA, mouse.report)
        monitor = LinkMonitor(getattr(client._backend, "_requester", None))
        begin = time.monotonic()
        confirmed = False
        point = POINT()
        next_stats = 0
        end_stats = 0
        prev = None
        try:
            while client.is_connected:
                if smoothing != (mouse.smoother is not None):
                    mouse.smooth(smoothing)
                monitor.check(time.monotonic())
                await asyncio.sleep(.025 if mouse.diagnosing else .1)
                if mouse.last and not confirmed:
                    status("RECIBIENDO DATOS. Apoya el sensor en una superficie mate.")
                    confirmed = True
                    if not diagnostic:
                        start_stats.set()
                now = time.monotonic()
                if confirmed and start_stats.is_set():
                    start_stats.clear()
                    status("Mueve el Joy-Con durante 15 segundos sin tocar el panel táctil. D repite la prueba.")
                    mouse.stats = [0]*5
                    mouse.diagnosing = True
                    prev = None
                    next_stats, end_stats = now + 3, now + 15
                if mouse.diagnosing:
                    if ctypes.windll.user32.GetCursorPos(ctypes.byref(point)):
                        pos = point.x, point.y
                        mouse.stats[3] += 1
                        mouse.stats[4] += int(prev is not None and prev != pos)
                        prev = pos
                    if now >= next_stats or now >= end_stats:
                        show_stats(mouse)
                        mouse.stats = [0]*5
                        next_stats += 3
                    if now >= end_stats:
                        mouse.diagnosing = False
                if diagnostic and time.monotonic() - begin > 5 and confirmed:
                    return
                if time.monotonic() - (mouse.last or begin) > 3:
                    raise RuntimeError("Sin datos del sensor. Vuelve a pulsar SYNC.")
            raise RuntimeError("El mando se desconectó.")
        finally:
            mouse.active = False
            mouse.reset()
            monitor.close()

async def run(diagnostic):
    while True:
        mouse = Mouse((lambda *args: None) if diagnostic else send)
        status("Buscando Joy-Con 2 (R). Mantén SYNC hasta que parpadeen las luces.")
        try:
            device = await BleakScanner.find_device_by_filter(match, timeout=18)
            if device:
                await session(device, mouse, diagnostic)
            else:
                status("Sin señal del mando. Cierra Agregar dispositivo y repite SYNC.")
        except Exception as exc:
            status(f"{type(exc).__name__}: {exc}")
        finally:
            mouse.active = False
            mouse.smooth(False)
            mouse.reset()
        if diagnostic:
            return
        await asyncio.sleep(1)

start_stats = asyncio.Event()
smoothing = True

async def main():
    global smoothing
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("", encoding="utf-8")
    print("JOY-CON 2 R  |  R = clic izquierdo   ZR = clic derecho   Stick = rueda")
    print("Cierra la ventana de Bluetooth de Windows. Pulsa Q aquí para salir.")
    status("Interpolación a 200 Hz activada. I alterna entre suave y directo.")
    task = asyncio.create_task(run("--prueba" in sys.argv))
    try:
        while not task.done():
            await asyncio.sleep(.1)
            if sys.stdin.isatty() and msvcrt.kbhit():
                key = msvcrt.getwch().lower()
                if key == "q":
                    break
                if key == "d":
                    start_stats.set()
                if key == "i":
                    smoothing = not smoothing
                    status("Interpolación a 200 Hz activada." if smoothing else "Movimiento directo activado.")
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

if __name__ == "__main__":
    if "--version" in sys.argv:
        print("JoyCon2Mouse 0.1.0 (Windows x64)")
        raise SystemExit(0)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
