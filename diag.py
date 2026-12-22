import sys, time
from lib import *
exe = pathlib.Path("exe/solidcraft.exe").resolve(); T0 = time.time()
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def each(h, _):
    n = ctypes.create_unicode_buffer(99); u.GetClassNameW(w.HWND(h), n, 99)
    if n.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") and u.IsWindowVisible(w.HWND(h)): u.ShowWindow(w.HWND(h), 0)
    return True
u.EnumWindows(each, 0)
for port, how in ((47941, "command"), (47942, "command-pointer-away"), (47943, "click"), (47944, "tab-menu")):
    print("=====", how); a = App(exe, port); time.sleep(12); main = a.windows()[0]; H = w.HWND(main["h"]); y1 = main["rect"][3]
    u.SetForegroundWindow(H); time.sleep(1); click(512, y1 - 193); time.sleep(6)
    if how == "command-pointer-away": u.SetCursorPos(1000, 700); time.sleep(1)
    u.SetForegroundWindow(H); time.sleep(1); t = time.time()
    if how.startswith("command"): a.run("tab.view.move_to_window", view=1, window="new")
    elif how == "click": click(512, y1 - 190)
    else:
        click(335, 17); time.sleep(1); u.mouse_event(8, 0, 0, 0, 0); u.mouse_event(16, 0, 0, 0, 0); time.sleep(2); a.show(how + "-menu")
    for i in range(16):
        ws = a.windows(); fg = u.GetForegroundWindow(); ImageGrab.grab().save(shots / f"{how}-{i:02d}.png")
        print(f"  {time.time() - t:5.2f}", [(x["title"][:10], x["h"] == fg) for x in ws]); time.sleep(.35)
    time.sleep(6); ImageGrab.grab().save(shots / f"{how}-late.png")
    a.call("app.quit", force=True); a.p.wait(60)
