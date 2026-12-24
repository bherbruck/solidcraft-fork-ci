"""A popped-out view on Windows: open, move, resize, type, search, minimise, close, again."""
import sys
from lib import *
from PIL import ImageChops
src = open("tl.py").read(); exec(src[src.index("@ctypes.WINFUNCTYPE"):src.index("def watch")])
u.GetWindow.restype = ctypes.c_void_p; bad = []
def check(ok, what): print("PASS" if ok else "FAIL", what, flush=True); ok or bad.append(what)
def wait_for(p, b, want, s=20):
    t = time.time()
    while True:
        g = grab(); c = diff(p, g, b)
        if want(c) or time.time() - t > s: return g, c, f"{time.time() - t:.1f} s"
        time.sleep(.2)
def rect(a, h): return next((x["rect"] for x in a.windows() if x["h"] == h), None)
def drag(x, y, dx, dy):
    u.SetCursorPos(x, y); time.sleep(.6); u.mouse_event(2, 0, 0, 0, 0); time.sleep(.2)
    for k in range(1, 21): u.SetCursorPos(x + dx * k // 20, y + dy * k // 20); time.sleep(.05)
    u.mouse_event(4, 0, 0, 0, 0); time.sleep(3)
def still(name):
    u.SetCursorPos(1015, 740); time.sleep(4); g = []; t = time.time()
    while time.time() - t < 4: g.append(grab())
    n = sum(1 for p, q in zip(g, g[1:]) if max(hi for lo, hi in ImageChops.difference(p, q).getextrema()) > 12); check(n <= 2, f"{name}: nothing flickers, {n} of {len(g)} pictures changed")
for port, args in ((47921, ()), (47922, ("--safe-mode",))):
    m = "safe" if args else "normal"; a = App(pathlib.Path("pr/solidcraft.exe").resolve(), port, str(pathlib.Path("sheet-test.sc").resolve()), *args); time.sleep(15); main = a.windows()[0]["h"]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6)
    for turn in (1, 2, 3):
        T = f"{m} {turn}"; a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8); s = next((x["h"] for x in a.windows() if x["h"] != main), None); check(s, f"{T}: the view opens in its own window")
        if not s: break
        check(u.GetWindow(w.HWND(s), 4) == main, f"{T}: it belongs to the main window"); u.SetWindowPos(w.HWND(main), 0, 0, 0, 1000, 340, 0x14); u.SetWindowPos(w.HWND(s), 0, 60, 345, 800, 340, 0x14); time.sleep(4)
        ws = a.show(f"{m}-{turn}-0"); check(all(x["colours"] > 50 and not x["hung"] for x in ws), f"{T}: neither is blank or hung")
        if turn == 1:
            still(T); u.SetForegroundWindow(w.HWND(s)); r = rect(a, s); drag(r[0] + 480, r[1] + 16, 80, -25); q = rect(a, s); check((q[0] - r[0], q[1] - r[1]) == (80, -25) and q[2] - q[0] == r[2] - r[0], f"{T}: a title bar drag moves it {r} {q}")
            r = q; drag(r[2] - 4 - 6, r[3] - 60, -150, 0); q = rect(a, s); how = "right edge"
            if q == r: drag(r[2] - 3, r[3] - 60, -150, 0); q = rect(a, s)
            check(r[2] - q[2] > 100 and q[0] == r[0], f"{T}: its {how} resizes it {r} {q}"); ws = a.show(f"{m}-{turn}-1-resized"); check(all(x["colours"] > 50 for x in ws), f"{T}: drawn after the resize")
            u.SetWindowPos(w.HWND(s), 0, 0, 345, 1000, 375, 0x14); time.sleep(3)
            for name, h, y in (("second", s, 345), ("main", main, 0)):
                u.SetForegroundWindow(w.HWND(h)); u.SetCursorPos(880, y + 57); time.sleep(.1); u.SetCursorPos(890, y + 57); time.sleep(5); p = grab(); key(0x53); g, c, t = wait_for(p, area[name], lambda c: c > 5000); check(c > 5000, f"{T}: S opens the search, {name} window ({c}, {t})"); time.sleep(2); o = grab()
                for k in b"HOLE": key(k); time.sleep(.2)
                g, c, t = wait_for(o, area[name], lambda c: c > 1000); time.sleep(1); grab().save(shots / f"{m}-{turn}-2-{name}-typed.png"); check(c > 1000, f"{T}: typing shows, {name} window ({c})"); key(0x1B); g, c, t = wait_for(p, area[name], lambda c: c < 300); g.save(shots / f"{m}-{turn}-2b-{name}-esc.png"); check(c < 300, f"{T}: Esc closes it, {name} window ({c}, {t})")
                click(890, y + 57); g, c, t = wait_for(p, area[name], lambda c: c > 5000); g.save(shots / f"{m}-{turn}-3-{name}-click.png"); check(c > 5000, f"{T}: a click opens the search, {name} window ({c})"); key(0x1B); time.sleep(3)
            still(T + " after the search"); u.SetForegroundWindow(w.HWND(main)); time.sleep(1); click(30, 325); time.sleep(3); z = [x["h"] for x in a.windows()]; check(z[-1] == main, f"{T}: it stays above the main window")
            u.ShowWindow(w.HWND(main), 6); time.sleep(4); check(not [x for x in a.windows() if x["rect"][0] > -20000], f"{T}: it goes with the minimised main window"); u.ShowWindow(w.HWND(main), 9); time.sleep(5); check(len([x for x in a.show(f"{m}-{turn}-4-back") if x["rect"][0] > -20000]) == 2, f"{T}: both come back")
        r = rect(a, s)
        if turn == 2: u.SetForegroundWindow(w.HWND(s)); time.sleep(1); click(r[2] - 24 - 6, r[1] + 16)
        else: u.PostMessageW(w.HWND(s), 0x10, 0, 0)
        t = time.time()
        while len(a.windows()) > 1 and time.time() - t < 20: time.sleep(.2)
        print(f"closed after {time.time() - t:.1f} s"); time.sleep(1); ws = a.show(f"{m}-{turn}-5-closed"); check([x["h"] for x in ws] == [main] and a.p.poll() is None, f"{T}: closing it leaves the main window")
    t = time.time(); a.call("app.quit", force=True); check(a.p.wait(60) == 0, f"{m}: quits in {time.time() - t:.1f} s")
found = list(pathlib.Path(os.environ["LOCALAPPDATA"], "SolidCraft").rglob("report.json")); check(not found, f"no crash reports {found}")
sys.exit(1 if bad else 0)
