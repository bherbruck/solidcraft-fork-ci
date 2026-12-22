import subprocess, time, pathlib, sys
from pywinauto import Desktop
from PIL import ImageGrab
want = ["plate.prt","plate.prt.3","plate.prt.12","plate.prt.104","TOP.ASM.12","top2.asm","part.step"]
hide = ["plate.prt.bak","plate.prt.zip","plate.3","notes.txt","a.prtx.3"]
d = pathlib.Path("files").resolve(); d.mkdir(exist_ok=True); pathlib.Path("shots").mkdir(exist_ok=True)
for n in want + hide: (d / n).write_text("x")
bad = 0
def check(ok, m):
    global bad; print("PASS" if ok else "FAIL", m, flush=True); bad += not ok
for ver in ("old", "new"):
    for f in ("creo", "all"):
        p = subprocess.Popen(["target/debug/dlg.exe", ver, f, str(d)], stdout=subprocess.PIPE, text=True)
        w = Desktop(backend="uia").window(title="dlgtest"); w.wait("visible", 60); time.sleep(4)
        ImageGrab.grab().save(f"shots/{ver}-{f}.png")
        names = {i.window_text() for i in w.descendants(control_type="ListItem")} & set(want + hide)
        print(ver, f, sorted(names), flush=True)
        exp = {n for n in want if (f == "all" or n != "part.step") and (ver == "new" or n in ("plate.prt","top2.asm","part.step"))}
        check(names == exp, f"{ver} {f}: lists exactly {sorted(exp)}")
        # A click on a listed file and Open gives that file back.
        pick = "plate.prt.12" if ver == "new" else "plate.prt"
        w.child_window(title=pick, control_type="ListItem").click_input(); time.sleep(1)
        from pywinauto.keyboard import send_keys
        send_keys("{ENTER}"); out = p.communicate(timeout=60)[0]; print(out, flush=True)
        check(p.returncode == 0 and pick + '"' in out, f"{ver} {f}: opening {pick} returns it")
sys.exit(bad > 0)
