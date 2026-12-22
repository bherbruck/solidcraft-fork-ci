"""Walks the owner's page on this runner: plain start with the test drawing, first sheet, close, quit."""
import json, os, pathlib, secrets, socket, subprocess, time, sys
d = pathlib.Path(sys.argv[1]).resolve(); shots = pathlib.Path("shots").resolve(); shots.mkdir(exist_ok=True)
print("segment heap in the exe:", b"SegmentHeap" in (d / "solidcraft.exe").read_bytes())
token = secrets.token_hex(32); env = dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=token, SOLIDCRAFT_CRASH_DIR=str(shots / "crashes"))
p = subprocess.Popen([str(d / "solidcraft.exe"), "--control", "47911"], stderr=open(shots / "log.txt", "wb"), env=env); end = time.time() + 180
while True:
    try: s = socket.create_connection(("127.0.0.1", 47911), 5); break
    except OSError:
        if time.time() > end: raise
        time.sleep(.3)
s.settimeout(120); f = s.makefile("rw", encoding="utf-8", newline="\n"); n = 0
def call(method, **params):
    global n; n += 1; f.write(json.dumps(dict(id=n, method=method, params=params, token=token)) + "\n"); f.flush(); r = json.loads(f.readline())
    print(method, "ok" if r.get("ok") else json.dumps(r)[:400], flush=True); return r.get("result")
call("ui.inspect"); time.sleep(15); shot = call("ui.screenshot", path=str(shots / "1-start.png")); print(shot)
call("ui.click", x=shot["width"] / 2, y=shot["height"] - 185); time.sleep(8)
call("ui.screenshot", path=str(shots / "2-sheet.png")); call("engine.execute", command="file.new", params={}); time.sleep(4)
call("ui.screenshot", path=str(shots / "3-closed.png")); call("app.quit", force=True)
print("exit", p.wait(60)); print((shots / "log.txt").read_text(errors="replace")[-2500:]); print("settings beside the exe:", (d / "test-settings").is_dir())
crashes = list((shots / "crashes").rglob("report.json")); print("crash reports", len(crashes)); sys.exit(1 if p.returncode or crashes else 0)
