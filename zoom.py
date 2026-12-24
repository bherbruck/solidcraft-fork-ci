"""Zoom a drawing with the real wheel: zoom.py EXE NAME [args]."""
from lib import *
import sys, re, zlib
from PIL import ImageChops
exe, name, extra = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]; bad = 0; port = 48000 + zlib.crc32(name.encode()) % 900
def check(ok, what):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", f"{name}: {what}", flush=True)
SW, SH = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
def real(x, y): u.mouse_event(0x8001, int(x * 65536 / SW) + 1, int(y * 65536 / SH) + 1, 0, 0)
def wheel(n): u.mouse_event(0x800, 0, 0, ctypes.c_ulong(120 * n & 0xFFFFFFFF), 0)
def grab(tag): i = ImageGrab.grab().convert("RGB"); i.save(shots / f"{name}-{tag}.png"); return i.crop((330, 230, 900, 600))
def diff(p, q): return sum(1 for v in ImageChops.difference(p, q).convert("L").getdata() if v > 8)
def dark(p): return len(p.getcolors(1 << 24))
def alive(): ws = a.windows(); return a.p.poll() is None and bool(ws) and not ws[0]["hung"]
try:
    a = App(exe, port, str(pathlib.Path("sheet-test.sc").resolve()), *extra); time.sleep(14); ws = a.windows(); check(alive(), "opens"); h = ws[0]["h"]; u.SetWindowPos(w.HWND(h), 0, 0, 0, 1010, 720, 0x14); u.SetForegroundWindow(w.HWND(h))
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); real(610, 410); time.sleep(.3); real(615, 415); time.sleep(3); still = grab("still"); check(dark(still) > 20, f"the sheet is drawn ({dark(still)} colours)")
    def rest(tag):
        t, last, same = time.time(), grab(tag), 0
        while time.time() - t < 60:
            time.sleep(.5); now = grab(tag); same = same + 1 if diff(last, now) == 0 else 0; last = now
            if same >= 4: return now, time.time() - t - 2
        return last, None
    prev = still; times = []
    for turn in range(3):
        blank = 0
        for sign, n in ((1, 12), (-1, 8)):
            for k in range(n):
                wheel(sign); time.sleep(.12)
                if k % 3 == 2: blank += dark(grab(f"zoom-{turn}-{sign}-{k}")) <= 8
            p, t = rest(f"rest-{turn}-{sign}"); times.append(t and round(t, 1)); check(t is not None and alive(), f"comes to rest after zoom {turn} {'in' if sign > 0 else 'out'}"); check(diff(p, prev) > 1000 and dark(p) > 20, f"another picture than before ({diff(p, prev)} pixels, {dark(p)} colours)"); prev = p
        check(blank == 0, "no blank picture while zooming")
    print("REST", name, "seconds until still:", times, flush=True)
    for k in range(60): wheel(1 if k % 20 < 10 else -1); time.sleep(.01)
    u.SetWindowPos(w.HWND(h), 0, 0, 0, 900, 640, 0x14); time.sleep(.3); wheel(1); u.SetWindowPos(w.HWND(h), 0, 0, 0, 1010, 720, 0x14); time.sleep(3); grab("fast-end"); check(alive(), "fast wheel and a resize while zooming")
    a.call("app.quit", force=True, quiet=True)
    try: check(a.p.wait(40) == 0, "quits with exit 0")
    except subprocess.TimeoutExpired: check(False, "quits")
except Exception as e: check(False, f"broke off: {e!r}, exit {a.p.poll() if 'a' in globals() else None}")
if 'a' in globals() and a.p.poll() is None: a.p.kill()
print("\n".join("   | " + l[:220] for l in (shots / f"log-{port}.txt").read_text(errors="replace").splitlines() if re.search("graphics|panick|crash|error|warn|lost|validation", l, re.I)), flush=True); print(f"DONE {name}: {bad} failed", flush=True)
