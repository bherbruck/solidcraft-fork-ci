"""After 5 s without any screen capture, is the first capture older than the next ones?"""
from lib import *
from PIL import ImageChops
src = open("tl.py").read(); exec(src[src.index("@ctypes.WINFUNCTYPE"):src.index("def watch")])
a = App(pathlib.Path("exe/solidcraft.exe").resolve(), 47950, str(pathlib.Path("sheet-test.sc").resolve())); time.sleep(15); main = a.windows()[0]["h"]
a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8); second = next(x["h"] for x in a.windows() if x["h"] != main)
for h, y, H in ((main, 0, 340), (second, 345, 375)): u.SetWindowPos(w.HWND(h), 0, 0, y, 1000, H, 0x14)
for r in range(3):
    for name, h, y in (("second", second, 345), ("main", main, 0)):
        u.SetCursorPos(1015, 740); u.SetForegroundWindow(w.HWND(h)); time.sleep(6); before = grab(); time.sleep(1); click(890, y + 57); time.sleep(5); g = []
        for _ in range(4): g.append(grab()); time.sleep(.25)
        for i, p in enumerate(g): p.save(shots / f"{r}-{name}-{i}.png")
        print("ST", r, name, "changed against before, capture 1 to 4:", [{k: diff(before, p, b) for k, b in area.items()} for p in g], flush=True); key(0x1B); time.sleep(3)
a.call("app.quit", force=True); a.p.wait(60)
