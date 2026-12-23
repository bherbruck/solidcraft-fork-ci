import sys, glob, shutil
os_env = __import__("os").environ
import pathlib, tempfile, json, time
root = pathlib.Path(tempfile.mkdtemp()); cr = root / "crashes"; cr.mkdir()
os_env.update(LOCALAPPDATA=str(root / "local"), SOLIDCRAFT_CRASH_DIR=str(cr), SOLIDCRAFT_WATCHDOG="1", SOLIDCRAFT_CRASH_TEST="1")
from lib import *
bad = 0
def check(ok, what):
    global bad; bad += not ok; print("PASS" if ok else "FAIL", what, flush=True)
exe = pathlib.Path("app/solidcraft.exe").resolve()
a = App(exe, 48011, "--sample"); time.sleep(10); a.show("start"); check(len(a.windows()) == 1, "the app starts")
seen = {}
try: a.run("diagnostics.crash_test", mode="abort")
except Exception as e: print("gone:", e)
end = time.time() + 60
while time.time() < end:
    for f in cr.rglob("*"):
        if f.is_file() and f.suffix == ".json":
            try: seen[f.name] = f.read_text(errors="replace")
            except OSError: pass
    time.sleep(.02)
for n, t in seen.items(): print("--", n, t[:300])
ex = [json.loads(t) for n, t in seen.items() if n.endswith("exit.json")]; rep = [json.loads(t) for n, t in seen.items() if not n.endswith("exit.json") and '"memory"' in t]
print("exit records", ex)
mems = [r.get("system", {}).get("memory") for r in rep if isinstance(r, dict)]; print("report memory", mems)
check(any((m or {}).get("exit_commit_limit_bytes", 0) > 0 for m in mems) or any(e.get("memory", {}).get("commit_limit_bytes", 0) > 0 for e in ex), "the watchdog has figures from after the app exited")
check(any((m or {}).get("process_private_bytes", 0) > 0 for m in mems), "the report has the app's own memory from before the crash")
a.show("restarted"); check(len(a.windows()) == 1, "it opens again")
subprocess.run(["taskkill", "/F", "/IM", "solidcraft.exe"], capture_output=True); sys.exit(bad > 0)
