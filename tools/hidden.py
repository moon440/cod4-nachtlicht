# SPDX-License-Identifier: GPL-3.0-or-later
"""hidden.py - runs the game copy out of sight.

    python tools/hidden.py <seconds> <program in game/> [arguments ...]

The program "install" is the installed iw3sp.exe working in the game
copy: Steam accepts it only there, and it reads and writes where it works. The
Steam account that has CoD4 must be signed in. The window is moved far off the screen the moment it exists, has no taskbar
button, takes neither mouse nor sound, and gives the keyboard back if it got
it. (A Windows desktop of its own would be cleaner, but Direct3D 9 does not
start there.) The run ends when the program does, at an error box, when
<seconds> are over, or when the log has a line matching the pattern in the
environment variable UNTIL. KEYS="12:F5 20:F6" presses F5 after 12 seconds and F6
after 20, and 12:W*1.5 holds W for one and a half seconds: walking like a
player, which finds what teleporting misses. What they do stands in
tools/test_profile.cfg. SHOTS="30 40" takes a
picture after 30 and 40 seconds: lists/shot_30.png, lists/shot_40.png. Only the process started here is ever stopped, and
only one test runs at a time. While another program has the screen to itself
(somebody is playing) nothing is started, and a running test gives way: exit
code 3.
"""
import ctypes as C
import msvcrt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from ctypes import wintypes as W

from folders import COD4 as INSTALL

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
GAME = os.path.join(ROOT, 'game')
QUIET = ['+set', 'r_fullscreen', '0', '+set', 'vid_xpos', '-4000', '+set', 'vid_ypos', '0', '+set', 'in_mouse', '0', '+set', 'snd_volume', '0',
         '+set', 'logfile', '2', '+set', 'monkeytoy', '0', '+set', 'com_introplayed', '1', '+set', 'fs_basepath', GAME, '+set', 'fs_homepath', GAME]
u = C.WinDLL('user32', use_last_error=True)
g = C.WinDLL('gdi32')
ENUM = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
u.EnumWindows.argtypes = [ENUM, W.LPARAM]
u.EnumChildWindows.argtypes = [W.HWND, ENUM, W.LPARAM]
u.GetWindowThreadProcessId.argtypes = [W.HWND, C.c_void_p]
u.GetForegroundWindow.restype = W.HWND
u.SetForegroundWindow.argtypes = u.IsWindowVisible.argtypes = [W.HWND]
u.SetWindowPos.argtypes = [W.HWND, W.HWND] + [C.c_int] * 4 + [W.UINT]
u.GetWindowLongW.argtypes, u.SetWindowLongW.argtypes = [W.HWND, C.c_int], [W.HWND, C.c_int, W.LONG]
u.GetDC.restype = u.GetWindowDC.restype = g.CreateCompatibleDC.restype = g.CreateCompatibleBitmap.restype = W.HANDLE
u.GetDC.argtypes = u.GetWindowDC.argtypes = g.CreateCompatibleDC.argtypes = g.DeleteDC.argtypes = g.DeleteObject.argtypes = [W.HANDLE]
u.ReleaseDC.argtypes = g.SelectObject.argtypes = [W.HANDLE] * 2
u.PrintWindow.argtypes, g.CreateCompatibleBitmap.argtypes = [W.HWND, W.HANDLE, W.UINT], [W.HANDLE, C.c_int, C.c_int]
g.BitBlt.argtypes = [W.HANDLE] + [C.c_int] * 4 + [W.HANDLE, C.c_int, C.c_int, W.DWORD]
g.GetDIBits.argtypes = [W.HANDLE, W.HANDLE, W.UINT, W.UINT, C.c_void_p, C.c_void_p, W.UINT]
u.GetClassNameW.argtypes = [W.HWND, W.LPWSTR, C.c_int]
u.GetWindowRect.argtypes = [W.HWND, C.c_void_p]
u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
u.SendMessageTimeoutW.argtypes = [W.HWND, W.UINT, W.WPARAM, C.c_void_p, W.UINT, W.UINT, C.c_void_p]


def text(h):
    """What a window says; WM_GETTEXT also reads the edit boxes of an error box."""
    b = C.create_unicode_buffer(4000)
    u.SendMessageTimeoutW(h, 0x0D, 4000, b, 2, 200, None)
    return ' '.join(b.value.split())


def process_of(h):
    pid = W.DWORD()
    u.GetWindowThreadProcessId(h, C.byref(pid))
    return pid.value


def mine(pid):
    found = []
    u.EnumWindows(ENUM(lambda h, _: bool(found.append(h)) or True if process_of(h) == pid else True), 0)
    return found


styled = set()


def put_away(h):
    """Off the screen and off the taskbar, without waking it. A window whose
    program is busy loading does not answer: nothing here may wait for it.
    0x08000000, "takes no focus", also keeps it off the taskbar; "tool window"
    would too, but Windows refuses to take pictures of those."""
    style = u.GetWindowLongW(h, -20)
    if h not in styled and (not style & 0x08000000 or style & 0x40000):
        styled.add(h)
        threading.Thread(target=u.SetWindowLongW, args=(h, -20, style & ~0x40000 | 0x08000000), daemon=True).start()
    r = W.RECT()
    u.GetWindowRect(h, C.byref(r))
    if r.left > -3900:
        u.SetWindowPos(h, None, -6000, 0, 0, 0, 0x4015)


def press(h, key, held=0.12):
    """A key pressed and let go in the test window only; the game reads its keys
    from window messages, so nothing passes through the real keyboard."""
    vk = {'SPACE': 32, 'ENTER': 13, 'ESC': 27}.get(key) or (111 + int(key[1:]) if key[0] == 'F' and key[1:] else ord(key))
    code = u.MapVirtualKeyW(vk, 0) << 16 | 1
    u.PostMessageW(h, 0x100, vk, code)
    time.sleep(held)
    u.PostMessageW(h, 0x101, vk, C.c_int32(code | 0xC0000000).value)


def kind(h):
    name = C.create_unicode_buffer(64)
    u.GetClassNameW(h, name, 64)
    return name.value


def shoot(h, second):
    """A picture of the game's window, copied from its own device context. The
    game refuses one while it is off the screen, Windows.Graphics.Capture too,
    and PrintWindow gives a white or black page."""
    from PIL import Image
    r = W.RECT()
    u.GetWindowRect(h, C.byref(r))
    w, t = r.right - r.left, r.bottom - r.top
    dc = u.GetDC(None)
    m, b = g.CreateCompatibleDC(dc), g.CreateCompatibleBitmap(dc, w, t)
    g.SelectObject(m, b)
    u.PrintWindow(h, m, 0)                                   # wakes a window Windows no longer draws; black itself
    time.sleep(0.7)
    own = u.GetWindowDC(h)
    g.BitBlt(m, 0, 0, w, t, own, 0, 0, 0xCC0020)
    u.ReleaseDC(h, own)
    head, buf = (C.c_uint32 * 11)(40, w, C.c_uint32(-t).value, 1 | 32 << 16), C.create_string_buffer(w * t * 4)
    g.GetDIBits(m, b, 0, t, buf, head, 0)
    Image.frombuffer('RGB', (w, t), buf, 'raw', 'BGRX', 0, 1).save(os.path.join(ROOT, 'lists', f'shot_{second:02.0f}.png'))
    g.DeleteObject(b), g.DeleteDC(m), u.ReleaseDC(None, dc)


def says(h):
    parts = [text(h)]
    u.EnumChildWindows(h, ENUM(lambda c, _: bool(parts.append(text(c))) or True), 0)
    return ' | '.join(p for p in parts if p)


def taken():
    """The screen is locked, a full screen program has it, or play.cmd is waiting."""
    if os.path.exists(os.path.join(GAME, 'player_waits')):
        return True
    state = C.c_int()
    C.windll.shell32.SHQueryUserNotificationState(C.byref(state))
    return state.value in (1, 2, 3)


def run(seconds, program, args):
    lock = open(os.path.join(tempfile.gettempdir(), 'exp-cod4-test.lock'), 'w')
    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)         # a second test waits for the first
    if taken() or b'iw3sp.exe' in subprocess.run(['tasklist', '/fi', 'imagename eq iw3sp.exe', '/nh'], capture_output=True).stdout.lower():
        print('not started: the screen is locked, or somebody is playing')
        sys.exit(3)
    until, log = os.environ.get('UNTIL'), os.path.join(GAME, 'main', 'console.log')
    if '+set' in args and 'fs_game' in args:
        log = os.path.join(GAME, args[args.index('fs_game') + 1], 'console.log')
    if os.path.exists(log):
        os.remove(log)                                       # the game copy's own log of the last test
    crash = os.path.join(GAME, '__' + ('iw3sp' if program == 'install' else os.path.splitext(program)[0]))
    if os.path.exists(crash):
        os.remove(crash)                                     # left by a stopped test; the game would ask about it
    shutil.copy2(os.path.join(ROOT, 'tools', 'test_profile.cfg'), os.path.join(GAME, 'players', 'profiles', 'test', 'config.cfg'))
    with open(os.path.join(GAME, 'players', 'profiles', 'active.txt'), 'w') as f:
        f.write('test')                                      # play.cmd puts the player's own back
    before = u.GetForegroundWindow()
    si = subprocess.STARTUPINFO()
    si.dwFlags, si.wShowWindow = subprocess.STARTF_USESHOWWINDOW, 4           # shown, not activated
    path = os.path.join(INSTALL, 'iw3sp.exe') if program == 'install' else os.path.join(GAME, program)
    p = subprocess.Popen([path] + QUIET + args, cwd=GAME, startupinfo=si, creationflags=0x4000,
                         env=dict(os.environ, SteamAppId='7940', SteamGameId='7940') if program == 'install' else None)
    start, last, looked, why = time.time(), [], 0, 'it ended by itself'
    shots = sorted(float(t) for t in os.environ.get('SHOTS', '').split())
    keys = sorted((float(t), key) for t, key in (v.split(':') for v in os.environ.get('KEYS', '').split()))
    try:
        while p.poll() is None:
            hs = [h for h in mine(p.pid) if u.IsWindowVisible(h)]
            for h in hs:
                put_away(h)
            if before and hs and process_of(u.GetForegroundWindow() or 0) == p.pid:
                u.SetForegroundWindow(before)
            game = next((h for h in hs if kind(h) == 'CoD4'), None)
            if keys and game and time.time() - start >= keys[0][0]:
                key, _, held = keys.pop(0)[1].partition('*')
                threading.Thread(target=press, args=(game, key, float(held or 0.12)), daemon=True).start()
            if shots and game and time.time() - start >= shots[0]:
                shoot(game, shots.pop(0))
            if time.time() - looked > 1:
                looked = time.time()
                if taken():
                    why = 'somebody needs the screen'
                    break
                last = [s for s in map(says, hs) if s] or last
                if any('| OK' in s or '| &Yes' in s for s in last):
                    why = 'a box asks or complains'
                    break
                if until and os.path.exists(log) and re.search(until, open(log, encoding='latin-1').read()):
                    why = f'the log says "{until}"'
                    break
            if time.time() - start > seconds:
                why = 'time is up'
                break
            time.sleep(0.01 if time.time() - start < 20 or keys else 0.05)
    finally:
        for h in mine(p.pid) if p.poll() is None else []:
            u.PostMessageW(h, 0x10, 0, 0)                    # close: the game then clears its own marks
        try:
            p.wait(6)
        except subprocess.TimeoutExpired:
            pass
        if p.poll() is None:
            p.kill()
            p.wait(10)
            why += '; it had to be killed'
    print(f'{program}: {time.time() - start:.0f} s, stopped because {why}')
    for s in last:
        print('window:', s[-900:])
    if why.startswith('somebody'):
        sys.exit(3)


if __name__ == '__main__':
    run(float(sys.argv[1]), sys.argv[2], sys.argv[3:])
