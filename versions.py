import sys, time
from lib import *
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def each(h, _):
    n = ctypes.create_unicode_buffer(99); u.GetClassNameW(w.HWND(h), n, 99)
    if n.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") and u.IsWindowVisible(w.HWND(h)): u.ShowWindow(w.HWND(h), 0)
    return True
u.EnumWindows(each, 0)

from PIL import ImageChops
sc = str(pathlib.Path("sheet-test.sc").resolve())
for port, v in ((47951, "0.69.0"), (47952, "0.69.2"), (47953, "test")):
    exe = next(pathlib.Path("exe-" + v).rglob("solidcraft.exe")).resolve(); print("=====", v, exe.name)
    a = App(exe, port, sc); time.sleep(15); main = a.windows()[0]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(6); ws = a.windows(); print("  windows", len(ws))
    u.SetCursorPos(1015, 740); time.sleep(3); grabs = []; t = time.time()
    while time.time() - t < 4: grabs.append(ImageGrab.grab())
    ch = [max(d) if (d := [hi for lo, hi in ImageChops.difference(p.convert("RGB"), q.convert("RGB")).getextrema()]) else 0 for p, q in zip(grabs, grabs[1:])]
    print(f"  {v}: {len(grabs)} pictures in 4 s, {sum(1 for x in ch if x > 12)} changed from the one before; process seconds", flush=True)
    for i in range(6): grabs[len(grabs) * i // 6].save(shots / f"{v}-{i}.png")
    a.call("app.quit", force=True); a.p.wait(60)
