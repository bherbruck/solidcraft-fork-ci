import sys, time, os, pathlib, struct
from lib import *
exe = pathlib.Path("exe/solidcraft.exe").resolve(); bad = []
def check(ok, what): print("PASS" if ok else "FAIL", what, flush=True); ok or bad.append(what)
def scale(rel=None):
    p, m = w.UINT(), w.UINT(); u.GetDisplayConfigBufferSizes(2, ctypes.byref(p), ctypes.byref(m)); pa = ctypes.create_string_buffer(72 * p.value); ma = ctypes.create_string_buffer(64 * m.value)
    u.QueryDisplayConfig(2, ctypes.byref(p), pa, ctypes.byref(m), ma, None); size = 32 if rel is None else 24
    b = ctypes.create_string_buffer(struct.pack("<iI", -3 if rel is None else -4, size) + pa.raw[:12] + b"\0" * (size - 20), size)
    if rel is None: e = u.DisplayConfigGetDeviceInfo(b); return struct.unpack_from("<iii", b.raw, 20)
    struct.pack_into("<i", b, 20, rel); return u.DisplayConfigSetDeviceInfo(b)
for port, args in ((47931, []), (47932, ["--safe-mode"])):
    mode = "safe" if args else "normal"; print("=====", mode); a = App(exe, port, *args); time.sleep(12); T = mode + "-"
    main = a.windows()[0]; u.SetForegroundWindow(w.HWND(main["h"])); time.sleep(1); click(512, main["rect"][3] - 193); time.sleep(8); a.show(T + "number")
    u.SetForegroundWindow(w.HWND(main["h"])); time.sleep(1); click(221, 181); time.sleep(3); click(296, 348); time.sleep(6); ws = a.show(T + "0-panel-out"); check(len(ws) == 2, mode + ": the panel popped out by mouse"); ph = next((x["h"] for x in ws if x["h"] != main["h"]), None)
    u.SetForegroundWindow(w.HWND(main["h"])); time.sleep(1); click(512, main["rect"][3] - 190); time.sleep(6); view = next((x for x in a.windows() if x["h"] not in (main["h"], ph)), None); check(view, mode + ": TEST 2 opened the second window")
    if not view: a.show(T + "no-view"); a.call("app.quit", force=True); continue
    time.sleep(6); ws = a.show(T + "1-both"); panel = [x for x in ws if x["h"] == ph]; check(len(ws) == 3 and panel, mode + ": three windows open")
    if panel:
        check(all(x["colours"] > 50 for x in ws), mode + ": none is blank")
        lo, now, hi = scale(); print("scale steps", lo, now, hi)
        if hi > now:
            for step in (min(now + 2, hi), now):
                print("set scale", scale(step)); time.sleep(8); ws = a.show(T + f"2-scale-{step}"); check(len(ws) == 3 and not any(x["hung"] for x in ws) and all(x["colours"] > 50 for x in ws), f"{mode}: three live windows at scale step {step}, dpi {[x['dpi'] for x in ws]}")
        u.PostMessageW(w.HWND(view["h"]), 0x10, 0, 0); time.sleep(6); ws = a.show(T + "3-view-closed")
        hs = [x["h"] for x in ws]; check(view["h"] not in hs, mode + ": the view window closed"); check(ph in hs, mode + ": the panel window stayed")
        if ph in hs:
            r = next(x for x in ws if x["h"] == ph); x0, y0, x1, y1 = r["rect"]; u.SetForegroundWindow(w.HWND(ph)); time.sleep(1); before = ImageGrab.grab((x0, y0, x1, y1)); click((x0 + x1) / 2, y0 + (y1 - y0) * .35); time.sleep(3); after = ImageGrab.grab((x0, y0, x1, y1)); after.save(shots / (T + "4-panel-clicked.png"))
            check(before.tobytes() != after.tobytes() and not u.IsHungAppWindow(w.HWND(ph)), mode + ": the panel answers a click")
    t = time.time(); a.call("app.quit", force=True); code = a.p.wait(60); time.sleep(1); check(code == 0 and not a.windows(), f"{mode}: quit in {time.time() - t:.1f} s, no window left")
crash = list(pathlib.Path(os.environ["LOCALAPPDATA"], "SolidCraft", "crashes").rglob("report.json")); check(not crash, f"no crash report {crash}")
sys.exit(1 if bad else 0)
