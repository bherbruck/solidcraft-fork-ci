"""Start the app as a user does, close it with its X, and start it again: n times on the same settings."""
import subprocess, sys, time, os, pathlib, ctypes
from ctypes import wintypes as w
from PIL import ImageGrab
u = ctypes.windll.user32; exe, name, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); extra = sys.argv[4:]; image = os.path.basename(exe); os.makedirs("shots", exist_ok=True)
CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def wins():
    out = []
    def cb(h, _):
        if u.IsWindowVisible(w.HWND(h)):
            b = ctypes.create_unicode_buffer(300); u.GetWindowTextW(w.HWND(h), b, 300); c = ctypes.create_unicode_buffer(100); u.GetClassNameW(w.HWND(h), c, 100)
            if "SolidCraft" in b.value and "CASCADIA" not in c.value: out.append((h, b.value.encode("ascii", "replace").decode(), c.value))
        return True
    u.EnumWindows(CB(cb), None); return out
def procs(): return subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {image}", "/NH"], capture_output=True, text=True).stdout.lower().count(image.lower()[:20])
for i in range(1, n + 1):
    log = pathlib.Path(f"shots/{name}-{i}.log"); f = log.open("w"); p = subprocess.Popen([exe, *extra], stdout=f, stderr=subprocess.STDOUT); most = 0
    for _ in range(35): time.sleep(1); most = max(most, procs())
    ws = wins(); ImageGrab.grab().save(f"shots/{name}-{i}.png")
    kind = "NOTHING" if not ws else "MESSAGE" if all(c == "#32770" for _, _, c in ws) else "OPEN"
    print(f"START {name} {i}: {kind} exit {p.poll()} most processes {most} {[x[1:] for x in ws]}", flush=True)
    for h, _, _ in ws: u.PostMessageW(w.HWND(h), 0x10, 0, 0)
    try: print(f"   closed, exit {p.wait(25)}", flush=True)
    except subprocess.TimeoutExpired: print("   still running 25 s after closing it, ended by force", flush=True)
    subprocess.run(["taskkill", "/F", "/IM", image], capture_output=True); f.close(); time.sleep(2)
    print("\n".join("   | " + l[:200] for l in log.read_text(errors="replace").splitlines() if "graphics:" in l or "panicked" in l or "crashed" in l or "could not open" in l), flush=True)
