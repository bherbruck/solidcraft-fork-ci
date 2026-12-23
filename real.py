"""Which clicks on the search field get lost: pointer placed by SetCursorPos or moved by real input, on a busy PC, and with a window that covered a still pointer."""
from lib import *
import sys, multiprocessing
from PIL import ImageChops
src = open("tl.py").read(); exec(src[src.index("@ctypes.WINFUNCTYPE"):src.index("def watch")])
COVER = "import tkinter as t; r=t.Tk(); r.overrideredirect(True); r.attributes('-topmost', True); r.geometry('300x120+740+10'); r.after(1500, r.destroy); r.mainloop()"
def burn():
    while True: pass
SW, SH = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
def real(x, y): u.mouse_event(0x8001, int(x * 65536 / SW) + 1, int(y * 65536 / SH) + 1, 0, 0)
def place(x, y): u.SetCursorPos(x, y)
if __name__ == "__main__":
    port = 47950; exe = pathlib.Path(sys.argv[1]).resolve()
    a = App(exe, port, str(pathlib.Path("sheet-test.sc").resolve())); time.sleep(15); main = a.windows()[0]["h"]
    a.run("drawing.open", drawing="Sheet drawing", reply="short"); time.sleep(6)
    u.SetWindowPos(w.HWND(main), 0, 0, 0, 1000, 340, 0x14); X, Y = 890, 57
    def click_and_look(tag, i):
        before = grab(); u.mouse_event(2, 0, 0, 0, 0); time.sleep(.07); u.mouse_event(4, 0, 0, 0, 0); time.sleep(4); c = diff(before, grab(), area["main"]); key(0x1B); time.sleep(2.5); return c
    def series(tag, move, n=8):
        res = []
        for i in range(n):
            move(1015, 740); u.SetForegroundWindow(w.HWND(main)); time.sleep(2.5); before = grab()
            for k in range(1, 16): move(1015 + (X - 1015) * k // 15, 740 + (Y - 740) * k // 15); time.sleep(.015)
            time.sleep(.15); u.mouse_event(2, 0, 0, 0, 0); time.sleep(.07); u.mouse_event(4, 0, 0, 0, 0); time.sleep(4)
            res.append(diff(before, grab(), area["main"])); key(0x1B); time.sleep(2.5)
        print("QK", tag, f"opened {sum(c > 5000 for c in res)} of {n}", res, flush=True)
    def covered(tag, nudge, n=5):
        res = []
        for i in range(n):
            real(1015, 740); u.SetForegroundWindow(w.HWND(main)); time.sleep(1.5); real(X, Y); time.sleep(1.5)
            p = subprocess.Popen([sys.executable, "-c", COVER]); p.wait(); time.sleep(1.5); u.SetForegroundWindow(w.HWND(main)); time.sleep(1)
            if nudge: real(X + 3, Y); time.sleep(.5)
            res.append(click_and_look(tag, i))
        print("QK", tag, f"opened {sum(c > 5000 for c in res)} of {n}", res, flush=True)
    series("idle, SetCursorPos", place); series("idle, real mouse", real)
    covered("covered, then still", False); covered("covered, then moved 3 px", True)
    ps = [multiprocessing.Process(target=burn, daemon=True) for _ in range(multiprocessing.cpu_count())]; [p.start() for p in ps]; time.sleep(3)
    series("busy, SetCursorPos", place); series("busy, real mouse", real)
    [p.kill() for p in ps]; a.call("app.quit", force=True); print("QUIT", a.p.wait(60), flush=True)
