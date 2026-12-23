"""When does the search show after a click or S, in which window, and does it stop part-way?"""
from lib import *
from PIL import ImageChops
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def each(h, _):
    n = ctypes.create_unicode_buffer(99); u.GetClassNameW(w.HWND(h), n, 99)
    if n.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") and u.IsWindowVisible(w.HWND(h)): u.ShowWindow(w.HWND(h), 0)
    return True
u.EnumWindows(each, 0)
area = {"main": (460, 40, 985, 335), "second": (460, 385, 985, 715)}
def grab(): return ImageGrab.grab().convert("RGB")
def diff(p, q, b): return sum(1 for v in ImageChops.difference(p.crop(b), q.crop(b)).convert("L").getdata() if v > 12)
def key(vk): u.keybd_event(vk, 0, 0, 0); time.sleep(.05); u.keybd_event(vk, 0, 2, 0)
def watch(tag, act):
    p = first = grab(); act(); t0 = time.time(); line = []; nudged = False
    while time.time() - t0 < 24:
        if not nudged and time.time() - t0 > 20: nudged = True; u.mouse_event(1, 2, 0, 0, 0); line.append("NUDGE")
        q = grab(); c = {k: diff(p, q, b) for k, b in area.items()}
        if any(c.values()): line.append(f"{time.time() - t0:.2f}s {'+'.join(k + ':' + str(diff(first, q, b)) for (k, b) in area.items() if c[k])}")
        p = q; time.sleep(.05)
    p.save(shots / f"{tag}.png"); print("TL", tag, " | ".join(line) or "nothing changed", flush=True)
def fg(): h = u.GetForegroundWindow(); return h
port = 47960
for mode, args in (("normal", ()), ("safe", ("--safe-mode",))):
    for wins in (1, 2):
        port += 1; a = App(pathlib.Path("exe/solidcraft.exe").resolve(), port, str(pathlib.Path("sheet-test.sc").resolve()), *args); time.sleep(15); main = a.windows()[0]["h"]
        a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); places = [("main", main, 0, 340)]
        if wins == 2:
            a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8); second = next(x["h"] for x in a.windows() if x["h"] != main); places.append(("second", second, 345, 375))
        for _, h, y, H in places: u.SetWindowPos(w.HWND(h), 0, 0, y, 1000, H, 0x14)
        for name, h, y, _ in reversed(places):
            for how in ("click", "S"):
                tag = f"{mode}-{wins}win-{name}-{how}"
                u.SetForegroundWindow(w.HWND(h)); time.sleep(.3); u.SetCursorPos(890, y + 57); time.sleep(6); print(tag, "in front:", fg() == h)
                watch(tag + "-open", (lambda: click(890, y + 57)) if how == "click" else (lambda: key(0x53))); watch(tag + "-esc", lambda: key(0x1B))
        a.call("app.quit", force=True); a.p.wait(60)
