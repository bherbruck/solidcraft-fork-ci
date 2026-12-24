"""GPU path tracing in Render: trace.py EXE NAME refuse|works [args]."""
from lib import *
import sys, re, zlib
exe, name, want, extra = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], sys.argv[4:]; bad = 0; port = 48000 + zlib.crc32(name.encode()) % 900
def check(ok, what):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", f"{name}: {what}", flush=True)
def grab(tag): ImageGrab.grab().save(shots / f"{name}-{tag}.png")
def alive(): ws = a.windows(); return a.p.poll() is None and bool(ws) and not ws[0]["hung"]
def modules():
    for d in ("dxcompiler.dll", "vulkan-1.dll"): print("MODULES", name, d, "LOADED" if "solidcraft" in subprocess.run(["tasklist", "/m", d], capture_output=True, text=True).stdout.lower() else "not loaded", flush=True)
def log(): return (shots / f"log-{port}.txt").read_text(errors="replace")
try:
    a = App(exe, port, "--sample", *extra); time.sleep(14); ws = a.windows(); check(alive(), "opens"); u.SetWindowPos(w.HWND(ws[0]["h"]), 0, 0, 0, 1010, 720, 0x14); modules()
    a.run("render.settings.set", name="Studio", set={"width": 160, "height": 120, "job": {"method": "gpu_path", "options": {"samples": 8, "seed": 42}}}); a.call("ui.workspace", workspace="render"); time.sleep(4); grab("selected")
    t0 = time.time(); last = ""; done = False
    while time.time() - t0 < float(os.environ.get("WAIT", 60)):
        r = (a.call("ui.inspect", quiet=True) or {}).get("render") or {}; s = json.dumps({k: r.get(k) for k in ("active", "setup", "method", "job", "live")})[:600]
        if s != last: print(f"STATE {name} {time.time() - t0:.0f}s", s, flush=True); last = s
        if want == "works" and "gpu-path viewport" in log() or time.time() - t0 > 20: break
        time.sleep(3)
    r = a.run("render.start", setup="Studio") if want == "refuse" else None; t0 = time.time(); job = None
    while want == "works" and time.time() - t0 < 900 and a.p.poll() is None:
        if job is None:
            r = a.run("render.start", setup="Studio"); job = (r or {}).get("job"); print("JOB", name, f"{time.time() - t0:.0f}s", job, flush=True)
            if job is None: time.sleep(30); continue
        s = a.call("engine.execute", quiet=True, command="render.status", params={"job": job}) or {}; ph = str((s.get("progress") or s).get("phase", s))[:200]
        if ph != last: print("PHASE", name, f"{time.time() - t0:.0f}s", json.dumps(s)[:900], flush=True); last = ph
        if any(k in ph.lower() for k in ("complete", "done", "fail", "cancel")): done = "complete" in ph.lower() or "done" in ph.lower(); break
        time.sleep(3)
    if want == "refuse": check("error" in json.dumps(r or {}) or r is None, "the GPU method is refused, no crash")
    grab("end"); modules(); check(alive(), "still running")
    if want == "works": check(done, "a picture is finished")
    a.call("ui.workspace", workspace="design"); time.sleep(3); check(alive(), "back in Design"); a.call("app.quit", force=True, quiet=True)
    try: check(a.p.wait(60) == 0, "quits with exit 0")
    except subprocess.TimeoutExpired: check(False, "quits")
except Exception as e: check(False, f"broke off: {e!r}, exit {a.p.poll() if 'a' in globals() else None}")
if 'a' in globals() and a.p.poll() is None: a.p.kill()
print("\n".join("   | " + l[:260] for l in log().splitlines() if re.search("graphics|gpu-path|vulkan|panick|crash|error|warn|lost|validation", l, re.I)), flush=True); print(f"DONE {name}: {bad} failed", flush=True)
