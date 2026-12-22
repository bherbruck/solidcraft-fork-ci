"""How often does a click on the search field open it, by how long the pointer rested there first? Old release against new build."""
from lib import *
from PIL import ImageChops
src = open("tl.py").read(); exec(src[src.index("@ctypes.WINFUNCTYPE"):src.index("def watch")])
def fg(): return u.GetForegroundWindow()
port = 47930; which = {"0.69.2": next(pathlib.Path("old").rglob("solidcraft.exe")), "new": pathlib.Path("exe/solidcraft.exe")}
for ver, exe in which.items():
    for wins in (1, 2):
        port += 1; a = App(exe.resolve(), port, str(pathlib.Path("sheet-test.sc").resolve())); time.sleep(15); main = a.windows()[0]["h"]
        a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); places = [("main", main, 0, 340)]
        if wins == 2:
            a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8); second = next(x["h"] for x in a.windows() if x["h"] != main)
            if ver == "new": places.append(("second", second, 345, 375))
            else: u.SetWindowPos(w.HWND(second), 0, 0, 345, 1000, 375, 0x14)
        for _, h, y, H in places: u.SetWindowPos(w.HWND(h), 0, 0, y, 1000, H, 0x14)
        for name, h, y, _ in places:
            for rest in (.05, .3, 1, 3):
                res = []
                for i in range(6):
                    u.SetCursorPos(1015, 740); u.SetForegroundWindow(w.HWND(h)); time.sleep(3); before = grab(); u.SetCursorPos(890, y + 57); time.sleep(rest)
                    u.mouse_event(2, 0, 0, 0, 0); time.sleep(.05); u.mouse_event(4, 0, 0, 0, 0); time.sleep(3); after = grab(); c = diff(before, after, area[name]); f = fg() == h; res.append(f"{c}{'' if f else '(not in front)'}")
                    if c < 5000: after.save(shots / f"{ver}-{wins}-{name}-{rest}-{i}.png")
                    if c > 5000: key(0x1B)
                    time.sleep(1.5)
                print("QK", ver, f"{wins} windows", name, f"rested {rest} s:", res, flush=True)
        a.call("app.quit", force=True); a.p.wait(60)
