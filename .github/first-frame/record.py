"""Record the desktop while the app starts, and how often its picture changes: record.py APP DESIGN OUT dark|light"""
import json, os, pathlib, subprocess, sys, tempfile, time
from PIL import ImageGrab, ImageChops
app, design, out, theme = sys.argv[1:]
root = pathlib.Path(tempfile.mkdtemp(prefix="rec-")); out = pathlib.Path(out); out.mkdir(parents=True)
for d in ("settings", "crashes", "local"): (root / d).mkdir()
if theme == "light":
    (root / "settings" / "app.ron").write_text('{"solidcraft.prefs": %s}' % json.dumps(json.dumps({"dark": False})))
env = dict(os.environ, SOLIDCRAFT_SETTINGS_DIR=str(root / "settings"), SOLIDCRAFT_CRASH_DIR=str(root / "crashes"), LOCALAPPDATA=str(root / "local"), SOLIDCRAFT_PROFILE_STARTUP="1")
log = open(out / "app.log", "w"); t0 = time.monotonic()
p = subprocess.Popen([app, design], env=env, stdout=log, stderr=subprocess.STDOUT)
last, times, i = None, [], 0
while time.monotonic() - t0 < 25:
    im = ImageGrab.grab(); t = time.monotonic() - t0
    if last is None or ImageChops.difference(im, last).getbbox():
        im.convert("RGB").save(out / f"{i:04d}.jpg", quality=92); times.append((i, round(t, 3))); i += 1
    last = im; time.sleep(0.02)
p.kill(); p.wait(); log.close()
(out / "times.json").write_text(json.dumps(times))
print(theme, "changed frames", len(times)); print((out / "app.log").read_text(errors="replace")[-2500:])
gaps = sorted(((b[1] - a[1], a[1]) for a, b in zip(times, times[1:])), reverse=True)[:8]
print("longest gaps between changed frames (s, at):", gaps)
