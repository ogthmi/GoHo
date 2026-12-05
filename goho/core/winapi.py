# Small Win32 helpers: foreground window, global hotkey, dark title bar. They do nothing on other systems.

import os

IS_WINDOWS = os.name == "nt"
WM_HOTKEY = 0x0312
VK_ESCAPE = 0x1B
MOD_NOREPEAT = 0x4000

if IS_WINDOWS:
    import ctypes
    from ctypes import wintypes

    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _user32.GetForegroundWindow.restype = wintypes.HWND
    _user32.GetAncestor.restype = wintypes.HWND
    _user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    _user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    _user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]


def foreground_root():
    # HWND of the focused top-level window (0 if unknown).
    if not IS_WINDOWS:
        return 0
    hwnd = _user32.GetForegroundWindow()
    if not hwnd:
        return 0
    # GA_ROOT = 2
    return _user32.GetAncestor(hwnd, 2) or hwnd


def register_hotkey(hwnd, hotkey_id, vk, mods=MOD_NOREPEAT):
    if not IS_WINDOWS:
        return False
    return bool(_user32.RegisterHotKey(hwnd, hotkey_id, mods, vk))


def unregister_hotkey(hwnd, hotkey_id):
    if IS_WINDOWS:
        _user32.UnregisterHotKey(hwnd, hotkey_id)


def parse_hotkey_message(message):
    # message: MSG pointer from QWidget.nativeEvent. Returns the hotkey id for WM_HOTKEY, otherwise None.
    if not IS_WINDOWS:
        return None
    msg = wintypes.MSG.from_address(int(message))
    if msg.message == WM_HOTKEY:
        return int(msg.wParam)
    return None


def set_dark_title_bar(hwnd, dark):
    # Switches the window title bar (drawn by Windows) to dark / light to match the app theme.
    # Windows 10 1809+ and Windows 11; ignored on older versions.
    if not IS_WINDOWS or not hwnd:
        return False
    try:
        dwm = ctypes.WinDLL("dwmapi")
        value = ctypes.c_int(1 if dark else 0)
        ok = False
        # DWMWA_USE_IMMERSIVE_DARK_MODE (19 on older Windows 10)
        for attr in (20, 19):
            if dwm.DwmSetWindowAttribute(wintypes.HWND(hwnd), attr, ctypes.byref(value), ctypes.sizeof(value)) == 0:
                ok = True
                break
        # Make Windows redraw the frame now (otherwise it waits until the window is re-activated)
        # NOSIZE|NOMOVE|NOZORDER|NOACTIVATE|FRAMECHANGED
        flags = 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020
        _user32.SetWindowPos(wintypes.HWND(hwnd), None, 0, 0, 0, 0, flags)
        return ok
    except Exception:
        return False
