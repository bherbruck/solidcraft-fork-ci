import sys, time, os, pathlib
from lib import *
exe = pathlib.Path("exe/solidcraft.exe").resolve()
a = App(exe, 47931); time.sleep(12); a.show("1-start")
a.run("tab.view.pop_out"); time.sleep(8); ws = a.show("2-view-out"); a.run("tab.window.list")
v = [x for x in ws if x["h"] != ws[-1]["h"]]
a.run("panel.list"); time.sleep(1)
a.call("app.quit", force=True); print("exit", a.p.wait(60))
for r, _, f in os.walk(os.environ["LOCALAPPDATA"] + "\\SolidCraft"): print(r, f[:6])
