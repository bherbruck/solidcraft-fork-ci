import sys, time, os, pathlib
from lib import *
exe = pathlib.Path("exe/solidcraft.exe").resolve()
a = App(exe, 47931); time.sleep(12); main = a.windows()[0]; u.SetForegroundWindow(w.HWND(main["h"]))
a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6)
click(221, 181); time.sleep(3); a.show("1-panel-menu")
a.call("ui.key", key="Escape"); time.sleep(1)
r = a.run("panel.list"); print(json.dumps(r["state"].get("layout"))[:2500])
click(100, 181); time.sleep(1); u.mouse_event(8, 0, 0, 0, 0); u.mouse_event(16, 0, 0, 0, 0); time.sleep(2); a.show("2-title-right-click")
a.call("app.quit", force=True); a.p.wait(60)
