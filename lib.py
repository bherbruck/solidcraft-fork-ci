import ctypes, json, os, pathlib, secrets, socket, subprocess, time
from ctypes import wintypes as w
from PIL import ImageGrab
u = ctypes.windll.user32; u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
shots = pathlib.Path("shots").resolve(); shots.mkdir(exist_ok=True)
for f in (u.GetWindowRect, u.IsHungAppWindow, u.GetDpiForWindow, u.IsWindowVisible, u.PostMessageW, u.GetWindowThreadProcessId, u.SetForegroundWindow): f.argtypes = None
class App:
    def __init__(self, exe, port, *args):
        self.token = secrets.token_hex(32); env = dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=self.token); self.n = 0; local = pathlib.Path(f"local-{port}").resolve(); local.mkdir(exist_ok=True); env["LOCALAPPDATA"] = str(local)
        self.p = subprocess.Popen([str(exe), "--control", str(port), *args], stderr=open(shots / f"log-{port}.txt", "wb"), env=env); end = time.time() + 120
        while True:
            try: self.s = socket.create_connection(("127.0.0.1", port), 5); break
            except OSError:
                if time.time() > end: raise
                time.sleep(.3)
        self.s.settimeout(120); self.f = self.s.makefile("rw", encoding="utf-8", newline="\n"); self.call("ui.inspect", quiet=True)
    def call(self, method, quiet=False, **k):
        self.n += 1; self.f.write(json.dumps(dict(id=self.n, method=method, params=k, token=self.token)) + "\n"); self.f.flush(); r = json.loads(self.f.readline())
        if not quiet or not r.get("ok"): print("  ", method, k.get("command", ""), json.dumps(r)[:900], flush=True)
        return r.get("result")
    def run(self, command, **k): return self.call("engine.execute", command=command, params=k)
    def windows(self):
        """Visible top-level windows of the app and its child process, by process name."""
        out = []
        @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        def each(h, _):
            if u.IsWindowVisible(h):
                pid = w.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid)); r = w.RECT(); u.GetWindowRect(h, ctypes.byref(r)); t = ctypes.create_unicode_buffer(200); u.GetWindowTextW(h, t, 200)
                k = ctypes.windll.kernel32; k.OpenProcess.restype = w.HANDLE; ph = k.OpenProcess(0x1000, False, pid.value); name = ctypes.create_unicode_buffer(400); n = w.DWORD(400); k.QueryFullProcessImageNameW(w.HANDLE(ph), 0, name, ctypes.byref(n)); k.CloseHandle(w.HANDLE(ph))
                if name.value.lower().endswith("solidcraft.exe") and r.right - r.left > 50: out.append(dict(h=h, title=t.value, rect=(r.left, r.top, r.right, r.bottom), hung=bool(u.IsHungAppWindow(h)), dpi=u.GetDpiForWindow(h)))
            return True
        u.EnumWindows(each, 0); return out
    def show(self, name):
        img = ImageGrab.grab(all_screens=True); img.save(shots / f"{name}.png"); ws = self.windows(); print(f"[{name}] screen {img.size}")
        for x in ws:
            c = img.crop(x["rect"]); cols = c.convert("RGB").getcolors(1 << 24); x["colours"] = len(cols); top = max(cols); x["most"] = (round(top[0] / (c.size[0] * c.size[1]), 2), top[1]); print("   window", x, flush=True)
        return ws
def click(x, y, double=False):
    [(u.SetCursorPos(int(x) - 40 + 4 * k, int(y)), time.sleep(.015)) for k in range(11)]; time.sleep(.3)
    for _ in range(2 if double else 1): u.mouse_event(2, 0, 0, 0, 0); time.sleep(.05); u.mouse_event(4, 0, 0, 0, 0); time.sleep(.1)
