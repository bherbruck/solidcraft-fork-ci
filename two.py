"""Preview card and point cloud: two.py EXE NAME [args]. Env NO_CARD=1: the build has no preview command."""
from lib import *
import sys, re, zlib
from PIL import ImageChops
exe, name, extra = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]
port = 48000 + zlib.crc32(name.encode()) % 900; bad = 0
def check(ok, what):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", f"{name}: {what}", flush=True)
SW, SH = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
def real(x, y): u.mouse_event(0x8001, int(x * 65536 / SW) + 1, int(y * 65536 / SH) + 1, 0, 0)
def grab(tag): i = ImageGrab.grab().convert("RGB"); i.save(shots / f"{name}-{tag}.png"); return i.crop((330, 150, 1000, 700))
def box(p, q): return ImageChops.difference(p, q).convert("L").point(lambda v: 255 if v > 8 else 0).getbbox()
def diff(p, q): return sum(1 for v in ImageChops.difference(p, q).convert("L").getdata() if v > 8)
def drag(x0, y0, n=20, dx=4, dy=2):
    real(x0, y0); time.sleep(.4); u.keybd_event(0x10, 0x2A, 0, 0); time.sleep(.1); u.mouse_event(0x20, 0, 0, 0, 0); time.sleep(.1)
    for k in range(n): real(x0 + dx * k, y0 + dy * k); time.sleep(.05)
    u.mouse_event(0x40, 0, 0, 0, 0); u.keybd_event(0x10, 0x2A, 2, 0); time.sleep(1.5); real(1015, 745); time.sleep(1.5)
def cam(): c = a.call("ui.camera", quiet=True) or {}; return c.get("yaw"), c.get("pitch")
try: a = App(exe, port, *extra)
except Exception as e: print("FAIL", name, "did not start", repr(e), flush=True); sys.exit(0)
try:
    time.sleep(12); ws = a.windows(); check(bool(ws) and not ws[0]["hung"], f"opens {[x['title'] for x in ws]}"); main = ws[0]["h"]
    u.SetWindowPos(w.HWND(main), 0, 0, 0, 1010, 720, 0x14); u.SetForegroundWindow(w.HWND(main))
    for n, x in (("A", 0), ("B", 80)): a.run("solid.box", length=10, width=10, height=10, corner=[x, 0, 0], body_name=n, operation="new_body")
    a.run("view.fit"); real(1015, 745); time.sleep(4); plain = grab("boxes")
    if not os.environ.get("NO_CARD"):
        a.run("tab.view.preview_selection", bodies=["B"]); time.sleep(4); card = grab("card"); b = box(plain, card); print("CARD", name, b, flush=True)
        check(b is not None and diff(plain, card) > 5000, "the preview card appears")
        b = b or (300, 0, 660, 300); mid = (330 + (b[0] + b[2]) // 2, 150 + (b[1] + b[3]) // 2); inner = card.crop(b); check(len(inner.getcolors(1 << 24)) > 60, "the card has a picture"); c0 = cam()
        drag(*mid); turned = grab("card-turned"); b2 = box(card, turned); check(b2 is not None and diff(card, turned) > 300, f"the mouse turns the card's model {b2}"); check(cam() == c0, "the main view did not turn")
        drag(420, 600); check(cam() != c0, "the main view still turns with the card open"); t2 = grab("main-turned")
        u.SetWindowPos(w.HWND(main), 0, 0, 0, 900, 640, 0x14); time.sleep(3); grab("small"); u.SetWindowPos(w.HWND(main), 0, 0, 0, 1010, 720, 0x14); time.sleep(3); check(diff(t2, grab("back")) < 3000, "same picture after a resize")
        a.run("tab.view.preview_selection", close=True); time.sleep(2); check(diff(t2, grab("closed")) > 5000, "the card closes")
        for _ in range(8): a.run("tab.view.preview_selection", bodies=["A"]); a.run("tab.view.preview_selection", close=True)
        check(a.p.poll() is None, "opens and closes 8 times")
    # A cloud with beads (segments with a width), thin lines, triangles and points.
    import math; N = 60; pts = [(40 + 25 * math.cos(k / 5), 25 * math.sin(k / 5), 15 + k / 2) for k in range(N)]
    ply = "ply\nformat ascii 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\nelement edge %d\nproperty int vertex1\nproperty int vertex2\nproperty double width\nproperty double height\nelement face 1\nproperty list uchar int vertex_indices\nend_header\n" % (N, N - 1)
    ply += "".join("%f %f %f\n" % p for p in pts) + "".join(f"{k} {k+1} {3 if k < 40 else 0} {3 if k < 40 else 0}\n" for k in range(N - 1)) + "3 0 10 20\n"
    f = pathlib.Path(f"{name}.ply").resolve(); f.write_text(ply)
    for turn in range(2):
        r = a.run("doc.open", path=str(f)); time.sleep(5); a.run("view.fit"); real(1015, 745); time.sleep(4); c = grab(f"cloud-{turn}")
        check(diff(plain, c) > 3000 and len(c.getcolors(1 << 24)) > 60, f"the cloud is drawn, time {turn + 1} ({diff(plain, c)} pixels)"); drag(500, 400); check(diff(c, grab(f"cloud-turned-{turn}")) > 1000, "the cloud turns")
    ws = a.windows(); check(a.p.poll() is None and bool(ws) and not ws[0]["hung"], "still running"); a.call("app.quit", force=True, quiet=True)
    try: check(a.p.wait(40) == 0, "quits with exit 0")
    except subprocess.TimeoutExpired: check(False, "quits")
except Exception as e: check(False, f"broke off: {e!r}, exit {a.p.poll()}")
if a.p.poll() is None: a.p.kill()
print("\n".join("   | " + l[:220] for l in (shots / f"log-{port}.txt").read_text(errors="replace").splitlines() if re.search("graphics|panick|crash|error|warn|lost|validation", l, re.I)), flush=True)
print(f"DONE {name}: {bad} failed", flush=True)
