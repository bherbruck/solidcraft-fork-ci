"""S opens the search only in the window that has the keyboard; typing and Esc stay there too."""
import sys
from lib import *
from PIL import ImageChops
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def each(h, _):
    n = ctypes.create_unicode_buffer(99); u.GetClassNameW(w.HWND(h), n, 99)
    if n.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") and u.IsWindowVisible(w.HWND(h)): u.ShowWindow(w.HWND(h), 0)
    return True
u.EnumWindows(each, 0)
bad = []; port = 47990
def check(ok, what): print("PASS" if ok else "FAIL", what, flush=True); ok or bad.append(what)
def key(vk): u.keybd_event(vk, 0, 0, 0); time.sleep(.05); u.keybd_event(vk, 0, 2, 0)
for tag, args in (("normal", ()), ("safe", ("--safe-mode",))):
    port += 1; a = App(pathlib.Path("exe/solidcraft.exe").resolve(), port, str(pathlib.Path("sheet-test.sc").resolve()), *args); time.sleep(15); main = a.windows()[0]["h"]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8); second = next(x["h"] for x in a.windows() if x["h"] != main)
    for h, y, H in ((main, 0, 340), (second, 345, 375)): u.SetWindowPos(w.HWND(h), 0, 0, y, 1000, H, 0x14)
    u.SetCursorPos(1015, 740); time.sleep(5)
    # The search area of each window, below its title bar.
    area = {"main": (460, 40, 985, 325), "second": (460, 385, 985, 700)}
    def grab(name): ImageGrab.grab(); time.sleep(.5); g = ImageGrab.grab().convert("RGB"); g.save(shots / f"{tag}-{name}.png"); return g
    def changed(p, q): return {k: sum(1 for v in ImageChops.difference(p.crop(b), q.crop(b)).convert("L").getdata() if v > 12) for k, b in area.items()}
    for here, there, h in (("second", "main", second), ("main", "second", main)):
        u.SetForegroundWindow(w.HWND(h)); time.sleep(3); before = grab(f"{here}-0-before"); key(0x53); time.sleep(6); c = changed(before, grab(f"{here}-1-S"))
        check(c[here] > 5000, f"{tag}: S opens the search in the {here} window ({c})"); check(c[there] < 300, f"{tag}: and not in the {there} window ({c})")
        for vk in b"HOLE": key(vk); time.sleep(.2)
        time.sleep(4); c = changed(before, grab(f"{here}-2-typed")); check(c[there] < 300, f"{tag}: typing stays in the {here} window ({c})")
        key(0x1B); time.sleep(6); c = changed(before, grab(f"{here}-3-esc")); check(max(c.values()) < 300, f"{tag}: Esc closes it ({c})")
    for here, there, h, y in (("second", "main", second, 345), ("main", "second", main, 0)):
        u.SetForegroundWindow(w.HWND(h)); u.SetCursorPos(890, y + 57); time.sleep(4); before = grab(f"{here}-4-before"); click(890, y + 57); time.sleep(5); c = changed(before, grab(f"{here}-5-click"))
        check(c[here] > 5000, f"{tag}: a click opens the search in the {here} window ({c})"); check(c[there] < 300, f"{tag}: and not in the {there} window ({c})")
        key(0x1B); time.sleep(5); c = changed(before, grab(f"{here}-6-esc")); check(max(c.values()) < 300, f"{tag}: Esc closes it ({c})"); u.SetCursorPos(1015, 740); time.sleep(3)
    # One search box for all windows: S in the other window moves it there, Esc or a click there closes it.
    for here, there, h, o, y in (("second", "main", second, main, 0), ("main", "second", main, second, 345)):
        u.SetCursorPos(1015, 740); u.SetForegroundWindow(w.HWND(h)); time.sleep(3); before = grab(f"{here}-7-before"); key(0x53); time.sleep(5); c = changed(before, grab(f"{here}-7-S")); check(c[here] > 5000, f"{tag}: S opens it in the {here} window ({c})")
        u.SetForegroundWindow(w.HWND(o)); time.sleep(3); key(0x53); time.sleep(6); c = changed(before, grab(f"{here}-8-moved")); check(c[there] > 5000 and c[here] < 300, f"{tag}: S moves it from the {here} to the {there} window ({c})")
        key(0x1B); time.sleep(6); c = changed(before, grab(f"{here}-8-esc")); check(max(c.values()) < 300, f"{tag}: Esc closes it after the move ({c})")
        u.SetForegroundWindow(w.HWND(h)); time.sleep(3); key(0x53); time.sleep(5); u.SetForegroundWindow(w.HWND(o)); time.sleep(3); key(0x1B); time.sleep(6); c = changed(before, grab(f"{here}-9-esc-other")); check(max(c.values()) < 300, f"{tag}: Esc in the {there} window closes the one in the {here} window ({c})")
        u.SetForegroundWindow(w.HWND(h)); time.sleep(3); key(0x53); time.sleep(5); click(430, y + 300); u.SetCursorPos(1015, 740); time.sleep(6); c = changed(before, grab(f"{here}-9-click-other")); check(c[here] < 300, f"{tag}: a click in the {there} window closes the one in the {here} window ({c})"); key(0x1B); time.sleep(2)
    a.call("app.quit", force=True); check(a.p.wait(60) == 0, f"{tag}: quits")
sys.exit(1 if bad else 0)
