"""Alt+0177 on the numpad in a text field, with Num Lock on and off, then ordinary typing and Alt+F4."""
import sys
from lib import *
exe = pathlib.Path(sys.argv[1]).resolve(); tag = sys.argv[2]
def ev(vk, sc, up=False, ext=False): u.keybd_event(vk, sc, (2 if up else 0) | (1 if ext else 0), 0); time.sleep(.04)
def tap(vk, sc, ext=False): ev(vk, sc, False, ext); ev(vk, sc, True, ext)
SC = {"0": 0x52, "1": 0x4F, "2": 0x50, "3": 0x51, "4": 0x4B, "5": 0x4C, "6": 0x4D, "7": 0x47, "8": 0x48, "9": 0x49}
NAV = {"0": 0x2D, "1": 0x23, "7": 0x24}
def alt(digits, lock):
    ev(0x12, 0x38)
    for d in digits: tap(0x60 + int(d) if lock else NAV[d], SC[d])
    ev(0x12, 0x38, True); time.sleep(1)
def numlock(on):
    if bool(u.GetKeyState(0x90) & 1) != on: tap(0x90, 0x45, True); time.sleep(.3)
    print("   Num Lock", bool(u.GetKeyState(0x90) & 1), flush=True)
a = App(exe, 48050, "--sample"); time.sleep(15); main = a.windows()[0]["h"]; u.SetWindowPos(w.HWND(main), 0, 0, 0, 1000, 700, 0x14); time.sleep(3); u.SetForegroundWindow(w.HWND(main)); time.sleep(2)
def case(name, f):
    tap(0x53, 0x1F); time.sleep(3); f(); time.sleep(8); ImageGrab.grab(); time.sleep(1); ImageGrab.grab().crop((380, 30, 1000, 330)).save(shots / f"{tag}-{name}.png"); tap(0x1B, 0x01); time.sleep(2); tap(0x1B, 0x01); time.sleep(2)
def abc():
    tap(0x41, 0x1E); ev(0x10, 0x2A); tap(0x41, 0x1E); ev(0x10, 0x2A, True); alt("0177", True); tap(0x41, 0x1E)
def off(): numlock(False); alt("0177", False); numlock(True)
numlock(True)
case("1-on", lambda: alt("0177", True)); case("2-a-A-pm-a", abc); case("3-off", off); case("4-digits", lambda: [tap(0x60 + int(d), SC[d]) for d in "0177"]); case("5-177", lambda: alt("177", True))
print(tag, "windows before Alt+F4", len(a.windows())); ev(0x12, 0x38); tap(0x73, 0x3E); ev(0x12, 0x38, True); time.sleep(5); ImageGrab.grab().save(shots / f"{tag}-6-altf4.png")
print(tag, "after Alt+F4: exit", a.p.poll(), "windows", len(a.windows()), flush=True); subprocess.run(["taskkill", "/F", "/IM", "solidcraft.exe"], capture_output=True)
