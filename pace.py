"""How many new pictures a second does orbiting show, on this machine? pace.py NAME=EXE ..."""
from lib import *
import sys, zlib, threading
SW, SH = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
def real(x, y): u.mouse_event(0x8001, int(x * 65536 / SW) + 1, int(y * 65536 / SH) + 1, 0, 0)
BOX = (420, 200, 700, 480); port = 48950
for rnd in range(2):
    for arg in sys.argv[1:]:
        name, exe = arg.split("="); port += 1; os.environ["SOLIDCRAFT_SETTINGS_DIR"] = str(pathlib.Path(f"p{port}").resolve()); os.makedirs(f"p{port}")
        a = App(pathlib.Path(exe).resolve(), port, "--sample"); time.sleep(12); main = a.windows()[0]["h"]
        u.SetWindowPos(w.HWND(main), 0, 0, 0, 1010, 720, 0x14); u.SetForegroundWindow(w.HWND(main)); time.sleep(4); res = []
        for turn in range(5):
            real(480, 330); time.sleep(.5); u.keybd_event(0x10, 0x2A, 0, 0); time.sleep(.1); u.mouse_event(0x20, 0, 0, 0, 0); time.sleep(.2); seen, last, end, k = 0, None, time.time() + 6, 0
            while time.time() < end:
                k += 1; real(480 + (k * 2) % 260, 330 + (k % 60)); c = zlib.crc32(ImageGrab.grab(BOX).tobytes()); seen += c != last; last = c
            u.mouse_event(0x40, 0, 0, 0, 0); u.keybd_event(0x10, 0x2A, 2, 0); time.sleep(1.5); res.append(round(seen / 6, 1))
        print("PACE", name, "new pictures a second, per 6 s orbit", res, "size", (1010, 720), flush=True); a.call("app.quit", force=True, quiet=True); a.p.wait(40)
