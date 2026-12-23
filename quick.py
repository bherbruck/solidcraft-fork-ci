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
            for how in ("jump", "jump, then 1 px", "moved in steps"):
                res = []
                for i in range(8):
                    u.SetCursorPos(1015, 740); u.SetForegroundWindow(w.HWND(h)); time.sleep(2.5); before = grab(); X, Y = 890, y + 57
                    if how == "moved in steps":
                        for k in range(1, 16): u.SetCursorPos(1015 + (X - 1015) * k // 15, 740 + (Y - 740) * k // 15); time.sleep(.015)
                    else: u.SetCursorPos(X, Y)
                    if how == "jump, then 1 px": time.sleep(.03); u.SetCursorPos(X + 1, Y)
                    time.sleep(.15); u.mouse_event(2, 0, 0, 0, 0); time.sleep(.07); u.mouse_event(4, 0, 0, 0, 0); time.sleep(3); after = grab(); c = diff(before, after, area[name]); res.append(c)
                    if c < 5000: after.save(shots / f"{ver}-{wins}-{name}-{how[:4]}{len(how)}-{i}.png")
                    key(0x1B); time.sleep(2)
                print("QK", ver, f"{wins} windows", name, how, f"opened {sum(c > 5000 for c in res)} of 8", res, flush=True)
        t = time.time(); a.call("app.quit", force=True)
        try: print("QUIT", ver, wins, "windows", a.p.wait(60), f"{time.time() - t:.1f} s", flush=True)
        except subprocess.TimeoutExpired: print("QUIT", ver, wins, "windows: still running after 60 s", flush=True); a.p.kill()
