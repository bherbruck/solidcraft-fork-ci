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
    second = next((x for x in ws if x["h"] != main["h"]), None)
    def count(label):
        """Changed pictures per second in each window's own search corner, with nothing touched."""
        u.SetCursorPos(1015, 740); time.sleep(3); now = {x["h"]: x["rect"] for x in a.windows()}; grabs = []; t = time.time()
        while time.time() - t < 5: grabs.append(ImageGrab.grab(bbox=(640, 0, 1024, 720)).convert("RGB")); time.sleep(.015)
        for who, x in (("main window", main), ("second window", second)):
            if not x or x["h"] not in now: print(f"  {v} {label}: no {who}"); continue
            l, top, r, bot = now[x["h"]]; box = (max(0, r - 260 - 640), max(0, top + 85), min(384, r - 640), min(720, top + 330))
            cut = [g.crop(box) for g in grabs]; ch = [max(hi for lo, hi in ImageChops.difference(p, q).getextrema()) for p, q in zip(cut, cut[1:])]
            print(f"  {v} {label}, {who} {now[x['h']]}: {len(grabs) / 5:.0f} pictures/s, {sum(c > 12 for c in ch) / 5:.1f} changes/s, largest {max(ch)}", flush=True)
        for i in range(8): grabs[min(len(grabs) - 1, len(grabs) // 2 + i)].save(shots / f"{port}-{v}-{label}-{i}.png")
    count("as opened")
    if second:
        for x, y, hgt in ((main, 0, 340), (second, 345, 375)): u.SetWindowPos(w.HWND(x["h"]), 0, 0, y, 1000, hgt, 0x14)
        time.sleep(3); ImageGrab.grab().save(shots / f"{port}-{v}-apart.png"); count("side by side")
        for x, X, y in ((main, 0, 0), (second, 40, 30)): u.SetWindowPos(w.HWND(x["h"]), 0, X, y, 760 if x is main else 720, 570 if x is main else 540, 0x14)
        time.sleep(3); u.SetCursorPos(1015, 740); time.sleep(3); g = []; t = time.time()
        while time.time() - t < 3: g.append(ImageGrab.grab(bbox=(0, 0, 800, 600)).convert("RGB")); time.sleep(.005)
        c = [max(hi for lo, hi in ImageChops.difference(p, q).getextrema()) for p, q in zip(g, g[1:])]; at = [x["rect"] for x in a.windows()]; print(f"  {v} two small windows {at}: {len(g)} pictures in 3 s, {sum(k > 12 for k in c)} changed, {sum(k > 0 for k in c)} changed at all", flush=True)
        for i, k in enumerate([i for i, k in enumerate(c) if k > 12][:6] or [0]): g[k + 1].save(shots / f"{port}-{v}-small-{i}.png")
        for x, y, hgt in ((main, 0, 340), (second, 345, 375)): u.SetWindowPos(w.HWND(x["h"]), 0, 0, y, 1000, hgt, 0x14)
        time.sleep(3); ws = a.windows()
    def state():
        a.n += 1; a.f.write(json.dumps(dict(id=a.n, method="ui.inspect", params={}, token=a.token)) + "\n"); a.f.flush(); r = json.loads(a.f.readline())["result"]
        return dict(tool=r["tool"], dialog=(r["dialog"] or {}).get("command", (r["dialog"] or {}).get("title")) if isinstance(r["dialog"], dict) else r["dialog"])
    view = next((x for x in ws if x["h"] != main["h"]), None)
    if view:
        l, t0, r, b = view["rect"]; u.SetForegroundWindow(w.HWND(view["h"])); time.sleep(1)
        for vk, name in ((0x45, "E"),): u.keybd_event(vk, 0, 0, 0); u.keybd_event(vk, 0, 2, 0); time.sleep(3); print(f"  {v}: key {name} in the second window ->", json.dumps(state())[:300], flush=True); ImageGrab.grab().save(shots / f"{port}-{v}-key-{name}.png")
        for _ in range(2): u.keybd_event(0x1B, 0, 0, 0); u.keybd_event(0x1B, 0, 2, 0); time.sleep(1)
        click(l + 857, t0 + 95); time.sleep(3); print(f"  {v}: click on Plane, where the list shows ->", json.dumps(state())[:300], flush=True); ImageGrab.grab().save(shots / f"{port}-{v}-click.png")
        for _ in range(2): u.keybd_event(0x1B, 0, 0, 0); u.keybd_event(0x1B, 0, 2, 0); time.sleep(1)
        u.keybd_event(0x53, 0, 0, 0); u.keybd_event(0x53, 0, 2, 0); time.sleep(2); count("search opened with S")
        u.keybd_event(0x1B, 0, 0, 0); u.keybd_event(0x1B, 0, 2, 0); count("search closed again")
    a.call("app.quit", force=True); a.p.wait(60)
