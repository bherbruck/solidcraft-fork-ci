"""Start, ambient occlusion on and off, and orbit with real mouse input: look.py EXE NAME [args]. Env NO_AO=1: none expected."""
from lib import *
import sys, re, zlib
from PIL import ImageChops
exe, name, extra = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]
port = 48000 + zlib.crc32(name.encode()) % 900; bad = 0
def check(ok, what):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", f"{name}: {what}", flush=True)
SW, SH = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
def real(x, y): u.mouse_event(0x8001, int(x * 65536 / SW) + 1, int(y * 65536 / SH) + 1, 0, 0)
BOX = (330, 230, 900, 600)
def grab(tag): i = ImageGrab.grab().convert("RGB"); i.save(shots / f"{name}-{tag}.png"); return i.crop(BOX)
def diff(p, q, over=3): return sum(1 for v in ImageChops.difference(p, q).convert("L").getdata() if v > over)
def colours(p): return len(p.getcolors(1 << 24))
def finish():
    if a.p.poll() is None: a.p.kill()
    print("\n".join("   | " + l[:220] for l in (shots / f"log-{port}.txt").read_text(errors="replace").splitlines() if re.search("graphics|panick|crash|error|warn|lost", l, re.I)), flush=True)
    print(f"DONE {name}: {bad} failed", flush=True); sys.exit(0)
try: a = App(exe, port, "--sample", *extra)
except Exception as e: print("FAIL", name, "did not start", repr(e), flush=True); sys.exit(0)
try:
    time.sleep(14); ws = a.windows(); check(bool(ws) and not ws[0]["hung"], f"opens {[x['title'] for x in ws]}"); main = ws[0]["h"]
    u.SetWindowPos(w.HWND(main), 0, 0, 0, 1010, 720, 0x14); u.SetForegroundWindow(w.HWND(main)); real(1015, 745); time.sleep(5)
    mods = subprocess.run(["tasklist", "/m", "dxcompiler.dll"], capture_output=True, text=True).stdout
    print("MODULES", name, "dxcompiler.dll", "LOADED" if "solidcraft" in mods.lower() else "not loaded", flush=True)
    first = grab("first"); check(colours(first) > 60, f"the view is drawn ({colours(first)} colours)")
    m = re.search(r'"ambient_occlusion": (true|false)', json.dumps(a.call("ui.prefs", quiet=True) or {})); print("AO setting", name, m and m.group(1), flush=True)
    a.run("view.ambient_occlusion", enabled=False); time.sleep(3); off = grab("ao-off"); a.run("view.ambient_occlusion", enabled=True); time.sleep(3); on = grab("ao-on"); d = diff(on, off)
    if os.environ.get("NO_AO"): check(d < 50, f"ambient occlusion stays off ({d} pixels differ)")
    else: check(d > 300, f"ambient occlusion is drawn ({d} pixels differ)")
    print("FIRST FRAME", name, f"{diff(first, on)} pixels from the AO picture, {diff(first, off)} from the one without", flush=True)
    def cam(): return a.call("ui.camera", quiet=True) or {}
    before = cam(); ms, blank, moved = [], 0, 0
    for turn in range(3):
        x0, dx = (420, 6) if turn % 2 == 0 else (760, -6)
        real(x0, 380); time.sleep(.4); u.keybd_event(0x10, 0x2A, 0, 0); time.sleep(.1); u.mouse_event(0x20, 0, 0, 0, 0); time.sleep(.1)
        for k in range(40):
            real(x0 + dx * k, 380 + 2 * k); time.sleep(.05)
            if k % 10 == 9: p = grab(f"orbit-{turn}-{k}"); blank += colours(p) <= 60; moved += diff(p, on) > 2000; ms.append((a.call("ui.inspect", quiet=True) or {}).get("frame_ms"))
        u.mouse_event(0x40, 0, 0, 0, 0); u.keybd_event(0x10, 0x2A, 2, 0); time.sleep(1.5)
    after = cam(); print("CAMERA", name, before.get("yaw"), before.get("pitch"), "->", after.get("yaw"), after.get("pitch"), "frame_ms", ms, flush=True)
    check((before.get('yaw'), before.get('pitch')) != (after.get('yaw'), after.get('pitch')) and moved >= 6, f"the mouse turns the view ({moved} of 12 pictures differ)"); check(blank == 0, f"no blank picture while turning ({blank} of 12)")
    real(1015, 745); a.call('ui.camera', quiet=True, **{k: before[k] for k in ('yaw', 'pitch', 'target', 'distance') if k in before}); time.sleep(3); rest = grab("rest"); a.run("view.ambient_occlusion", enabled=False); time.sleep(3); d = diff(rest, grab("rest-off"))
    if not os.environ.get("NO_AO"): check(d > 300, f"ambient occlusion is back at rest ({d} pixels differ)")
    ws = a.windows(); check(a.p.poll() is None and bool(ws) and not ws[0]["hung"], "still running")
    a.call("app.quit", force=True, quiet=True)
    try: check(a.p.wait(40) == 0, "quits with exit 0")
    except subprocess.TimeoutExpired: check(False, "quits")
except Exception as e: check(False, f"broke off: {e!r}, exit {a.p.poll()}")
finish()
