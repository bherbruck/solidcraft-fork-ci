"""Start each app build on each design and time it: start to first frame, and to the design shown."""
import json, os, pathlib, shutil, socket, statistics, subprocess, sys, tempfile, time

def run(app, args, want_welds, keep):
    root = pathlib.Path(tempfile.mkdtemp(prefix="ff-"))
    env = dict(os.environ); tok = "5ca1ab1e" * 4
    for d in ("settings", "crashes", "local"): (root / d).mkdir()
    env.update(SOLIDCRAFT_SETTINGS_DIR=str(root / "settings"), SOLIDCRAFT_CRASH_DIR=str(root / "crashes"),
               SOLIDCRAFT_CONTROL_TOKEN=tok, LOCALAPPDATA=str(root / "local"))
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    log = open(root / "log", "w"); t0 = time.monotonic()
    p = subprocess.Popen([app, "--control", str(port), *args], env=env, stdout=log, stderr=subprocess.STDOUT)
    out = {}
    try:
        while True:
            try: c = socket.create_connection(("127.0.0.1", port), 2); break
            except OSError:
                if p.poll() is not None or time.monotonic() - t0 > 180: raise RuntimeError("no control channel")
                time.sleep(0.1)
        c.settimeout(180); f = c.makefile("rw", encoding="utf-8"); n = [0]
        def call(m, **a):
            n[0] += 1; r = {"id": n[0], "method": m, "params": a}
            if n[0] == 1: r["token"] = tok
            f.write(json.dumps(r) + "\n"); f.flush(); return json.loads(f.readline())
        shot = root / "shot.png"
        r = call("ui.screenshot", path=str(shot))
        if not r.get("ok"): raise RuntimeError(f"no frame: {r}")
        out["first"] = time.monotonic() - t0
        if want_welds:
            while True:
                r = call("engine.execute", command="doc.info", params={})
                if want_welds in json.dumps(r): break
                if time.monotonic() - t0 > 180: raise RuntimeError(f"not opened: {r}")
                time.sleep(0.1)
        r = call("ui.screenshot", path=str(shot))
        if not r.get("ok"): raise RuntimeError(f"no second frame: {r}")
        out["shown"] = time.monotonic() - t0
        # The next frame, once everything on screen has been drawn before.
        t = time.monotonic(); call("ui.screenshot", path=str(shot)); out["next"] = time.monotonic() - t
        if keep: time.sleep(2); call("ui.screenshot", path=str(shot)); shutil.copy(shot, keep)
        call("app.quit", force=True); p.wait(60)
        if p.returncode: raise RuntimeError(f"exit code {p.returncode}")
        if any((root / "crashes").rglob("report.json")): raise RuntimeError("crash report")
    except Exception as e:
        out["error"] = str(e)[:300]
    finally:
        if p.poll() is None: p.kill(); p.wait()
        log.close()
    text = (root / "log").read_text(errors="replace")
    out["gpu"] = next((l for l in text.splitlines() if "graphics:" in l), "")[:160]
    if "error" in out: print(text[-1500:])
    shutil.rmtree(root, ignore_errors=True)
    return out

apps = dict(a.split("=", 1) for a in sys.argv[3:])
rounds, here = int(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
shots = pathlib.Path("shots"); shots.mkdir(exist_ok=True)
cases = {"sample": (["--sample"], ""), "empty": ([str(here / "empty.sc")], "empty.sc"), "welds": ([str(here / "weld.sc")], "weld.sc")}
got = {}
for i in range(rounds):
    order = list(apps) if i % 2 == 0 else list(apps)[::-1]
    names = list(cases); names = names[i % 3:] + names[:i % 3]
    for case in names:
        args, w = cases[case]
        for a in order:
            r = run(apps[a], args, w, str(shots / f"{a}-{case}.png") if i == 0 else None)
            print(i, case, a, json.dumps(r), flush=True)
            got.setdefault((case, a), []).append(r)
bad = 0
for (case, a), rs in got.items():
    ok = [r for r in rs if "error" not in r]; bad += len(rs) - len(ok)
    line = f"RESULT {case:7} {a:8} ok {len(ok)}/{len(rs)}"
    for k in ("first", "shown", "next"):
        v = sorted(r[k] for r in ok)
        if v: line += f" | {k} median {statistics.median(v):.2f} ({v[0]:.2f}-{v[-1]:.2f})"
    print(line)
sys.exit(1 if bad else 0)
