import sys, time, os, pathlib
from lib import *
exe = pathlib.Path("exe/solidcraft.exe").resolve()
for port, args in ((47931, []), (47932, ["--safe-mode"])):
    print("=====", args); a = App(exe, port, *args); time.sleep(12); T = f"{port}-"
    if args: a.call("ui.start", command="drawing.open", quiet=True) ; a.run("doc.open", path=str(exe.parent / "sheet-test.sc")); time.sleep(4)
    main = a.show(T + "1-start")[0]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6)
    a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(8); ws = a.show(T + "2-view-out"); a.run("tab.window.list")
    new = [x for x in ws if x["h"] != main["h"]]
    if new:
        x0, y0, x1, y1 = new[0]["rect"]; u.SetForegroundWindow(w.HWND(new[0]["h"])); time.sleep(2); a.show(T + "3-front")
        r = a.run("panel.list"); print(json.dumps((r or {}).get("state"))[:3000])
        for i, (x, y) in enumerate([(221, 181), (221, 100), (221, 60)]):
            click(x0 + x, y0 + y); time.sleep(3); a.show(T + f"4-menu-{i}"); u.keybd_event(0x1B, 0, 0, 0); u.keybd_event(0x1B, 0, 2, 0); time.sleep(1)
    a.call("app.quit", force=True); print("exit", a.p.wait(60))
