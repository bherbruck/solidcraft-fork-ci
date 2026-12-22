"""Both second-window fixes on Windows: no list by itself, and a search field that opens with a click in each window."""
from lib import *
from PIL import ImageChops
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def each(h, _):
    n = ctypes.create_unicode_buffer(99); u.GetClassNameW(w.HWND(h), n, 99)
    if n.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") and u.IsWindowVisible(w.HWND(h)): u.ShowWindow(w.HWND(h), 0)
    return True
u.EnumWindows(each, 0)
for port, args in ((47971, ()), (47972, ("--safe-mode",))):
    tag = "safe" if args else "normal"; a = App(pathlib.Path("exe/solidcraft.exe").resolve(), port, str(pathlib.Path("sheet-test.sc").resolve()), *args); time.sleep(15); main = a.windows()[0]["h"]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8)
    second = next(x["h"] for x in a.windows() if x["h"] != main)
    for size, places in (("tall", ((main, 0, 0, 1000, 340), (second, 0, 345, 1000, 375))), ("small", ((main, 0, 0, 760, 340), (second, 0, 345, 760, 375)))):
        for h, x, y, W, H in places: u.SetWindowPos(w.HWND(h), 0, x, y, W, H, 0x14)
        u.SetCursorPos(1015, 740); time.sleep(6); g = []; t = time.time()
        while time.time() - t < 4: g.append(ImageGrab.grab(bbox=(0, 0, 1024, 715)).convert("RGB")); time.sleep(.01)
        print(f"{tag} {size}: {len(g)} pictures in 4 s, {sum(max(hi for lo, hi in ImageChops.difference(p, q).getextrema()) > 0 for p, q in zip(g, g[1:]))} changed", flush=True); g[-1].save(shots / f"{tag}-{size}-0-closed.png")
        for i, (name, h) in enumerate((("second", second), ("main", main))):
            l, top, r, b = next(x["rect"] for x in a.windows() if x["h"] == h); u.SetForegroundWindow(w.HWND(h)); time.sleep(1)
            click(r - 110, top + 57); time.sleep(5); ImageGrab.grab().save(shots / f"{tag}-{size}-{i + 1}-{name}-clicked.png")
            u.keybd_event(0x1B, 0, 0, 0); time.sleep(.1); u.keybd_event(0x1B, 0, 2, 0); time.sleep(5); ImageGrab.grab().save(shots / f"{tag}-{size}-{i + 1}-{name}-esc.png")
    a.call("app.quit", force=True); print(tag, "exit", a.p.wait(60), flush=True)
found = list(pathlib.Path(os.environ["LOCALAPPDATA"], "SolidCraft").rglob("report.json")); print("crash reports", found)
