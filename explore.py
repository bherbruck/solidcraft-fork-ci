import sys, time, os, pathlib
from lib import *
exe = pathlib.Path("exe/solidcraft.exe").resolve()
a = App(exe, 47931); time.sleep(12); main = a.show("1-start")[0]
u.SetForegroundWindow(w.HWND(main["h"])); time.sleep(1)
click(main["rect"][0] + 512, main["rect"][1] + 527); time.sleep(8); a.show("2-sheet"); a.run("tab.view.list")
a.call("ui.key", key="S"); time.sleep(2); a.call("ui.text", text="Open View in New Window"); time.sleep(2); a.show("3-search"); a.call("ui.key", key="Enter"); time.sleep(8)
ws = a.show("4-view-out"); a.run("tab.window.list")
new = [x for x in ws if x["h"] != main["h"]]
if new:
    x0, y0, x1, y1 = new[0]["rect"]; u.SetForegroundWindow(w.HWND(new[0]["h"])); time.sleep(2); a.show("5-front")
    for i, (x, y) in enumerate([(221, 181), (205, 181)]):
        click(x0 + x, y0 + y); time.sleep(3); a.show(f"6-menu-{i}"); a.call("ui.key", key="Escape"); time.sleep(1)
a.call("app.quit", force=True); print("exit", a.p.wait(60))
