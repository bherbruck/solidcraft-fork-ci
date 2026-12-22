import sys, time
from lib import *
@ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def each(h, _):
    n = ctypes.create_unicode_buffer(99); u.GetClassNameW(w.HWND(h), n, 99)
    if n.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") and u.IsWindowVisible(w.HWND(h)): u.ShowWindow(w.HWND(h), 0)
    return True
u.EnumWindows(each, 0)

from PIL import ImageChops
sc = str(pathlib.Path("sheet-test.sc").resolve())
for port, v in ((47951, "main"), (47952, "fix"), (47953, "main"), (47954, "fix")):
    exe = next(pathlib.Path("exe-" + v).rglob("solidcraft.exe")).resolve(); print("=====", v, exe.name)
    a = App(exe, port, sc); time.sleep(15); main = a.windows()[0]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6); a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(6); ws = a.windows(); print("  windows", len(ws))
    u.SetCursorPos(1015, 740); time.sleep(3); grabs = []; t = time.time()
    while time.time() - t < 4: grabs.append(ImageGrab.grab())
    ch = [max(d) if (d := [hi for lo, hi in ImageChops.difference(p.convert("RGB"), q.convert("RGB")).getextrema()]) else 0 for p, q in zip(grabs, grabs[1:])]
    print(f"  {v}: {len(grabs)} pictures in 4 s, {sum(1 for x in ch if x > 12)} changed from the one before", flush=True)
    for i in range(6): grabs[len(grabs) * i // 6].save(shots / f"{port}-{v}-{i}.png")
    def state():
        a.n += 1; a.f.write(json.dumps(dict(id=a.n, method="ui.inspect", params={}, token=a.token)) + "\n"); a.f.flush(); r = json.loads(a.f.readline())["result"]
        return dict(tool=r["tool"], dialog=(r["dialog"] or {}).get("command", (r["dialog"] or {}).get("title")) if isinstance(r["dialog"], dict) else r["dialog"])
    view = next((x for x in ws if x["h"] != main["h"]), None)
    if view:
        l, t0, r, b = view["rect"]; u.SetForegroundWindow(w.HWND(view["h"])); time.sleep(1)
        for vk, name in ((0x45, "E"),): u.keybd_event(vk, 0, 0, 0); u.keybd_event(vk, 0, 2, 0); time.sleep(3); print(f"  {v}: key {name} in the second window ->", json.dumps(state())[:300], flush=True); ImageGrab.grab().save(shots / f"{port}-{v}-key-{name}.png")
        for _ in range(2): u.keybd_event(0x1B, 0, 0, 0); u.keybd_event(0x1B, 0, 2, 0); time.sleep(1)
        click(l + 808, t0 + 95); time.sleep(3); print(f"  {v}: click on Plane, where the list shows ->", json.dumps(state())[:300], flush=True); ImageGrab.grab().save(shots / f"{port}-{v}-click.png")
    a.call("app.quit", force=True); a.p.wait(60)
