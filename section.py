"""Main beside 36393 on Windows: start, two cubes, sections; pictures, orbit times, logs."""
import json, os, pathlib, secrets, shutil, socket, statistics as st, subprocess, sys, time
from PIL import Image, ImageChops
out = pathlib.Path("out").resolve(); out.mkdir(exist_ok=True); port = 47960; rows = {}; bad = []
def check(ok, what): print("PASS" if ok else "FAIL", what, flush=True); ok or bad.append(what)
def run(b, i, *args):
    global port; port += 1; safe = bool(args); tag = f"{b}-{i}" + ("-safe" if safe else ""); r = out / tag; (r / "settings").mkdir(parents=True); tok = secrets.token_hex(32)
    env = dict(os.environ, SOLIDCRAFT_CONTROL_TOKEN=tok, SOLIDCRAFT_SETTINGS_DIR=str(r / "settings"), SOLIDCRAFT_CRASH_DIR=str(r / "crashes")); t = time.time()
    p = subprocess.Popen([str(pathlib.Path(f"exe/exe-{b}/solidcraft.exe").resolve()), "--control", str(port), *args], stderr=open(r / "log.txt", "wb"), env=env)
    while True:
        try: s = socket.create_connection(("127.0.0.1", port), 5); break
        except OSError:
            if time.time() - t > 120: raise
            time.sleep(.1)
    s.settimeout(180); f = s.makefile("rw", encoding="utf-8", newline="\n"); n = 0
    def call(m, must=True, **k):
        nonlocal n; n += 1; f.write(json.dumps(dict(id=n, method=m, params=k, token=tok)) + "\n"); f.flush(); x = json.loads(f.readline())
        if must and not x.get("ok"): check(False, f"{tag} {m} {k}: {json.dumps(x)[:400]}")
        return x.get("result")
    def ex(c, **k): return call("engine.execute", command=c, params=k)
    def heights(name, *want):
        x = call("engine.execute", command="view.pick", params=dict(rays=[dict(origin=[x, 5, 50], dir=[0, 0, -1]) for x in (10, 40)])); got = [h["point"][2] for h in (x.get("state") or x)["hits"]] if x else None
        check(got == list(want), f"{tag} {name}: top of A and B {got}, expected {list(want)}")
    def shot(name): call("ui.screenshot", path=str(r / f"{name}.png"))
    def orbit(name):
        t = time.time(); call("ui.drag", x0=600, y0=450, x1=680, y1=480, button="middle", steps=40); call("ui.drag", x0=680, y0=480, x1=600, y1=450, button="middle", steps=40); rows.setdefault((name + (" safe" if safe else ""), b), []).append((time.time() - t) * 1000 / 80)
    call("ui.inspect"); rows.setdefault(("first answer after start" + (" safe" if safe else ""), b), []).append((time.time() - t) * 1000); time.sleep(12)
    ex("solid.box", body_name="A", length=20, width=20, height=20, corner=[0, 0, 0]); ex("solid.box", body_name="B", length=20, width=20, height=20, corner=[30, 0, 0]); time.sleep(2); ex("view.fit"); time.sleep(3); shot("0-whole"); orbit("no section, per frame")
    ex("inspect.section", plane="XY", at=10); time.sleep(3); heights("one plane", 10, 10); shot("1-all"); orbit("one plane, all bodies, per frame")
    ex("inspect.section", plane="XZ", at=10, add=True); time.sleep(3); shot("2-two-planes"); orbit("two planes, all bodies, per frame")
    if b == "pr":
        ex("inspect.section", clear=True); ex("inspect.section", plane="XY", at=10, scope={"include": ["A"]}); time.sleep(3); heights("only A", 10, 20); shot("3-only-A"); orbit("one plane, only A, per frame")
        ex("inspect.section", plane="XZ", at=10, scope={"exclude": ["A"]}, add=True); time.sleep(3); shot("4-A-and-B-own-planes"); orbit("two planes, own bodies, per frame")
    call("app.quit", force=True); code = p.wait(60); check(code == 0, f"{tag} quits cleanly ({code})"); check(not list((r / "crashes").rglob("report.json")), f"{tag} no crash report")
    log = (r / "log.txt").read_text(errors="replace"); print("\n".join("   " + l for l in log.splitlines() if "token" not in l)); check("rror" not in log and "panick" not in log, f"{tag} log has no errors")
for i in range(5):
    for b in (("main", "pr") if i % 2 == 0 else ("pr", "main")): run(b, i)
for b in ("main", "pr"): run(b, 9, "--safe-mode")
for i in (0, 9):
    sfx = "-safe" if i == 9 else ""
    for name in ("0-whole", "1-all", "2-two-planes"):
        a, c = (Image.open(out / f"{b}-{i}{sfx}" / f"{name}.png").convert("RGB") for b in ("main", "pr")); d = ImageChops.difference(a, c); px = sum(1 for v in d.convert("L").getdata() if v > 8); print(f"picture {name}{sfx}: {px} of {a.size[0] * a.size[1]} pixels differ by more than 8 levels, box {d.getbbox()}")
for k, v in sorted(rows.items()): print(f"MEDIAN {k[0]} {k[1]} {st.median(v):.1f} ({min(v):.1f}-{max(v):.1f}, n {len(v)})")
sys.exit(1 if bad else 0)
