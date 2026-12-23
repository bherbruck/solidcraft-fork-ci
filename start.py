import subprocess, sys, time, os, pathlib, ctypes
exe = sys.argv[1]; name = sys.argv[2]; env = dict(os.environ)
log = pathlib.Path(name + ".log"); f = log.open("w")
p = subprocess.Popen([exe, "--sample"] + sys.argv[3:], stdout=f, stderr=subprocess.STDOUT, env=env)
u = ctypes.windll.user32; found = []
CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def titles():
    out = []
    def cb(h, _):
        if u.IsWindowVisible(ctypes.c_void_p(h)):
            b = ctypes.create_unicode_buffer(300); u.GetWindowTextW(ctypes.c_void_p(h), b, 300); c = ctypes.create_unicode_buffer(100); u.GetClassNameW(ctypes.c_void_p(h), c, 100)
            if "SolidCraft" in b.value: out.append((b.value, c.value))
        return True
    u.EnumWindows(CB(cb), None); return out
time.sleep(40)
from PIL import ImageGrab
os.makedirs("shots", exist_ok=True); ImageGrab.grab().save(f"shots/{name}.png")
print(f"== {name}: exit {p.poll()}, windows {titles()}"); subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); subprocess.run(["taskkill", "/F", "/IM", os.path.basename(exe)], capture_output=True)
f.close(); print("\n".join(log.read_text(errors="replace").splitlines()[:40]), flush=True)
