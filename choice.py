"""Clean studio and Classic: switch, orbit in each, restart on the saved one: choice.py EXE NAME [args]."""
from lib import *
import sys, re, zlib
from PIL import ImageChops
exe, name, extra = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3:]; bad = 0; FLAT = bool(os.environ.get("NO_FINISH"))
def check(ok, what):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", f"{name}: {what}", flush=True)
SW, SH = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
def real(x, y): u.mouse_event(0x8001, int(x * 65536 / SW) + 1, int(y * 65536 / SH) + 1, 0, 0)
def grab(tag): i = ImageGrab.grab().convert("RGB"); i.save(shots / f"{name}-{tag}.png"); return i.crop((330, 230, 900, 600))
def diff(p, q): return sum(1 for v in ImageChops.difference(p, q).convert("L").getdata() if v > 3)
def alive(): ws = a.windows(); return a.p.poll() is None and bool(ws) and not ws[0]["hung"]
def start(k):
    global a, port; port = 48000 + zlib.crc32(f"{name}{k}".encode()) % 900; a = App(exe, port, "--sample", *extra); time.sleep(14)
    ws = a.windows(); check(bool(ws) and not ws[0]["hung"], f"start {k} opens"); h = ws[0]["h"]; u.SetWindowPos(w.HWND(h), 0, 0, 0, 1010, 720, 0x14); u.SetForegroundWindow(w.HWND(h)); real(1015, 745); time.sleep(5)
def look(v, ao=False): a.call("ui.prefs", quiet=True, viewport_look=v, ambient_occlusion=ao); time.sleep(4)
def saved(): m = re.search(r'"viewport_look": "(\w+)"', json.dumps(a.call("ui.prefs", quiet=True) or {})); return m and m.group(1)
def orbit(tag):
    blank = 0; real(420, 380); time.sleep(.4); u.keybd_event(0x10, 0x2A, 0, 0); time.sleep(.1); u.mouse_event(0x20, 0, 0, 0, 0)
    for k in range(40):
        real(420 + 6 * k, 380 + 2 * k); time.sleep(.05)
        if k % 10 == 9: blank += len(grab(f"{tag}-{k}").getcolors(1 << 24)) <= 60
    u.mouse_event(0x40, 0, 0, 0, 0); u.keybd_event(0x10, 0x2A, 2, 0); time.sleep(1); check(blank == 0 and alive(), f"turning in {tag}")
def quit(k):
    a.call("app.quit", force=True, quiet=True)
    try: check(a.p.wait(40) == 0, f"start {k} quits with exit 0")
    except subprocess.TimeoutExpired: check(False, f"start {k} quits"); a.p.kill()
    print("\n".join("   | " + l[:220] for l in (shots / f"log-{port}.txt").read_text(errors="replace").splitlines() if re.search("graphics|panick|crash|error|warn|lost|validation", l, re.I)), flush=True)
try:
    start(1); print("SAVED", name, saved(), flush=True); look("studio"); s = grab("studio"); look("classic"); c = grab("classic"); d = diff(s, c)
    check(d < 50 if FLAT else d > 2000, f"the two looks differ as expected ({d} pixels)"); check(saved() == "classic", "the choice is kept")
    for k in range(3): look("studio"); s2 = grab("studio-again"); look("classic"); c2 = grab("classic-again")
    check(diff(s, s2) < 50 and diff(c, c2) < 50, f"same pictures after switching 3 times more ({diff(s, s2)}, {diff(c, c2)})")
    orbit("classic-turn"); look("studio", True); orbit("studio-turn")
    for k in range(60): real(400 + 6 * k, 300 + 3 * k); time.sleep(.05)   # hover over the model: highlights redraw it
    time.sleep(2); check(alive(), "hovering over the model"); real(1015, 745); time.sleep(3); r1 = grab("rest1"); time.sleep(3); check(diff(r1, grab("rest2")) < 50, "still at rest")
    look("classic"); time.sleep(3); quit(1)
    start(2); check(saved() == "classic", "the second start reads Classic"); p = grab("restart"); look("studio"); q = grab("restart-studio"); look("classic"); d = diff(p, grab("restart-classic")); check(d < 50, f"the second start draws Classic at once ({d} pixels differ)")
    check(diff(p, q) < 50 if FLAT else diff(p, q) > 2000, "and still switches"); quit(2)
except Exception as e: check(False, f"broke off: {e!r}, exit {a.p.poll() if 'a' in globals() else None}")
if 'a' in globals() and a.p.poll() is None: a.p.kill()
print(f"DONE {name}: {bad} failed", flush=True)
