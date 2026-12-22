import json, os, pathlib, re, secrets, socket, statistics, subprocess, sys, time
rounds = int(sys.argv[1]); exes = dict(a.split("=", 1) for a in sys.argv[2:])
here = pathlib.Path(__file__).parent; out = pathlib.Path("out"); out.mkdir(exist_ok=True)
port = 47900; rows = []
class App:
    def __init__(self, exe, design, tag):
        global port; port += 1
        root = out / tag; settings = root / "settings"; settings.mkdir(parents=True)
        self.log = root / "log.txt"; self.token = secrets.token_hex(32); self.id = 0
        env = dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=self.token, SOLIDCRAFT_SETTINGS_DIR=str(settings.resolve()), SOLIDCRAFT_CRASH_DIR=str((root / "crashes").resolve()))
        self.crashes = root / "crashes"
        self.p = subprocess.Popen([exe, "--control", str(port), str(design.resolve())], stderr=open(self.log, "wb"), stdout=subprocess.DEVNULL, env=env)
        end = time.time() + 180
        while True:
            try: self.s = socket.create_connection(("127.0.0.1", port), 5); break
            except OSError:
                if time.time() > end or self.p.poll() is not None: raise RuntimeError("no control channel")
                time.sleep(.2)
        self.s.settimeout(300); self.f = self.s.makefile("rw", encoding="utf-8", newline="\n")
    def call(self, method, **params):
        self.id += 1
        self.f.write(json.dumps({"id": self.id, "method": method, "params": params, "token": self.token}) + "\n"); self.f.flush()
        r = json.loads(self.f.readline())
        if not r.get("ok"): raise RuntimeError(f"{method}: {json.dumps(r)[:400]}")
        return r.get("result")
def parse(log):
    frames, begin, sheet = [], None, None
    for line in log.read_text(errors="replace").splitlines():
        m = line.split()
        if line.startswith("PROBE sheet"): sheet = (int(m[3]), int(m[4]), " ".join(m[5:]))
        elif line.startswith("PROBE update"): begin = int(m[2]) / 1000 - float(m[3]); update = float(m[3])
        elif line.startswith("PROBE frame") and begin is not None:
            frames.append(dict(end=int(m[2]) / 1000, work=int(m[2]) / 1000 - begin, update=update, sheet=sheet)); begin = sheet = None
    return frames
def pct(v, q): v = sorted(v); return v[min(len(v) - 1, int(len(v) * q))]
def run(label, design, i):
    tag = f"{design}-{i}-{label}"; a = App(exes[label], here / f"{design}.sc", tag); row = dict(build=label, design=design, round=i)
    try:
        a.call("ui.screenshot", path=str((out / tag / "start.png").resolve())); time.sleep(12)
        t0 = time.time() * 1000
        a.call("engine.execute", command="drawing.open", params={"drawing": "Sheet drawing", "reply": "short"})
        time.sleep(20); t1 = time.time() * 1000
        a.call("ui.screenshot", path=str((out / tag / "sheet.png").resolve())); time.sleep(3)
        info = a.call("ui.inspect"); r = info.get("viewport") or {}
        cx, cy = 520, 420
        a.call("ui.move", x=cx, y=cy); time.sleep(1)
        m0 = time.time() * 1000
        for k in range(12): a.call("ui.move", x=cx + (k % 2) * 3, y=cy)
        m1 = time.time() * 1000; time.sleep(1)
        p0 = time.time() * 1000
        a.call("ui.drag", x0=cx, y0=cy, x1=cx + 120, y1=cy + 60, button="middle", steps=12)
        time.sleep(12 if design == "small" else 40); p1 = time.time() * 1000
        a.call("ui.screenshot", path=str((out / tag / "panned.png").resolve()))
        q0 = time.time() * 1000; time.sleep(10); q1 = time.time() * 1000
        a.call("app.quit", force=True); a.p.wait(60)
        if a.p.returncode or list(a.crashes.rglob("report.json")): raise RuntimeError(f"exit {a.p.returncode} or a crash report")
    finally:
        if a.p.poll() is None: a.p.kill()
    fr = parse(a.log); opened = [f for f in fr if t0 <= f["end"] <= t1]; shown = [f for f in opened if f["sheet"]]
    last = shown[-1]["sheet"][:2]
    row.update(first_ms=shown[0]["end"] - t0, complete_ms=next(f["end"] for f in shown if f["sheet"][:2] == last) - t0, longest_ms=max(f["work"] for f in opened),
               longest_update_ms=max(f["update"] for f in opened), groups=last[1])
    still = [f["work"] for f in fr if m0 <= f["end"] <= m1 and f["sheet"]]
    pan = [f for f in fr if p0 <= f["end"] <= p1 and f["sheet"]]
    moved = [b["work"] for a_, b in zip(pan, pan[1:]) if a_["sheet"][2] != b["sheet"][2]]
    row.update(still_n=len(still), still_ms=statistics.median(still), still_p90=pct(still, .9), pan_n=len(moved), pan_ms=statistics.median(moved) if moved else -1,
               pan_p90=pct(moved, .9) if moved else -1, pan_max=max(f["work"] for f in pan), idle_frames_10s=len([f for f in fr if q0 <= f["end"] <= q1]))
    print(json.dumps({k: round(v, 1) if isinstance(v, float) else v for k, v in row.items()}), flush=True); rows.append(row)
    for l in a.log.read_text(errors="replace").splitlines():
        if i == 1 and l.startswith("SolidCraft"): print("   ", l)
bad = 0
for design in ("small", "large"):
    for i in range(1, rounds + 1):
        for label in (list(exes) if i % 2 else list(exes)[::-1]):
            try: run(label, design, i)
            except Exception as e:
                bad += 1; print("FAILED", design, i, label, repr(e)[:600], flush=True)
keys = ["first_ms", "complete_ms", "longest_ms", "longest_update_ms", "still_ms", "still_p90", "pan_ms", "pan_p90", "pan_max", "idle_frames_10s", "groups", "pan_n"]
for design in ("small", "large"):
    for k in keys:
        s = []
        for label in exes:
            v = [r[k] for r in rows if r["build"] == label and r["design"] == design]
            if v: s.append(f"{label} {statistics.median(v):.1f} ({min(v):.1f}-{max(v):.1f}, n {len(v)})")
        print("MEDIAN", design, k, " | ".join(s))
sys.exit(1 if bad else 0)
