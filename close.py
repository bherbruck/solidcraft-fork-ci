"""Closing on Windows, before (base) and with 36101 (pr), while the control channel keeps asking for logic passes."""
import sys, threading
from lib import *
bad = []; port = 47980; doc = str(pathlib.Path("sheet-test.sc").resolve())
def check(ok, what): print("PASS" if ok else "FAIL", what, flush=True); ok or bad.append(what)
def gone(a, s):
    try: return a.p.wait(s) is not None
    except subprocess.TimeoutExpired: return False
def busy(a, stop):
    """Logic passes without a frame, as many as the channel takes, on a second connection."""
    s = socket.create_connection(("127.0.0.1", a.port), 5); s.settimeout(20); f = s.makefile("rw", encoding="utf-8", newline="\n"); n = 0
    try:
        while not stop.is_set(): n += 1; f.write(json.dumps(dict(id=n, method="ui.inspect", params={}, token=a.token)) + "\n"); f.flush(); f.readline() or stop.set()
    except (OSError, ValueError): pass
    a.asked = n
for exe in ("pr",):
    for name, unsaved, pop, small in (("saved", 0, 0, 0), ("unsaved", 1, 0, 0), ("unsaved minimized", 1, 0, 1), ("saved, view popped out", 0, 1, 0), ("unsaved, view popped out", 1, 1, 0)):
        port += 1; tag = f"{exe}: {name}"; key = f"{exe}-{name.replace(', ', '-').replace(' ', '-')}"
        a = App(next(pathlib.Path(exe).rglob("solidcraft.exe")).resolve(), port, doc); a.port = port; time.sleep(14); main = a.windows()[0]["h"]
        if unsaved: a.run("solid.box", length=10, width=10, height=10, corner=[60, 0, 0]); time.sleep(2)
        if pop:
            a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(5); a.run("tab.view.move_to_window", view=1, window="new"); time.sleep(6); check(len(a.windows()) == 2, f"{tag}: two windows")
        if small: u.ShowWindow(w.HWND(main), 6); time.sleep(3)
        stop = threading.Event(); t = threading.Thread(target=busy, args=(a, stop)); t.start(); time.sleep(1)
        u.PostMessageW(w.HWND(main), 0x10, 0, 0); left = gone(a, 12); stop.set(); t.join(30); ImageGrab.grab().save(shots / f"{key}.png")
        if unsaved:
            check(not left, f"{tag}: closing asks first and keeps running ({a.asked} requests meanwhile)")
            if left: continue
            check(len(a.windows()) == 1 + pop, f"{tag}: {len(a.windows())} windows still there")
            u.keybd_event(0x1B, 0, 0, 0); u.keybd_event(0x1B, 0, 2, 0); time.sleep(3); check(a.p.poll() is None, f"{tag}: still running after Esc"); ImageGrab.grab().save(shots / f"{key}-esc.png")
            if pop:
                second = next(x["h"] for x in a.windows() if x["h"] != main); u.PostMessageW(w.HWND(second), 0x10, 0, 0); t0 = time.time()
                while len(a.windows()) > 1 and time.time() - t0 < 20: time.sleep(.2)
                print(f"second window gone after {time.time() - t0:.1f} s"); time.sleep(1); check(a.p.poll() is None and len(a.windows()) == 1, f"{tag}: closing the second window leaves the main one")
            a.call("app.quit", force=True); check(gone(a, 30) and a.p.returncode == 0, f"{tag}: forced quit ends it ({a.p.returncode})")
        else:
            check(left and a.p.returncode == 0, f"{tag}: closes ({a.p.returncode})")
            if not left: a.call("app.quit", force=True); gone(a, 30) or a.p.kill()
found = list(pathlib.Path(os.environ["LOCALAPPDATA"], "SolidCraft").rglob("report.json")); check(not found, f"no crash reports {found}")
sys.exit(1 if bad else 0)
