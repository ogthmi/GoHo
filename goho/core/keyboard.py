# Sends keystrokes to the operating system.
#
# On Windows, keys go through SendInput with SCAN CODES and a short hold / gap between
# key down and key up. VM consoles (VMware, VirtualBox, Hyper-V...) read scan codes and
# drop keys that arrive in a burst. pyautogui sends scan code 0 without pauses, which is
# what caused lost characters in VMs.

import os
import time

import pyautogui

pyautogui.PAUSE = 0
IS_WINDOWS = os.name == "nt"
FailSafeException = pyautogui.FailSafeException

# How long (seconds) a key is held and the pause between key events.
# KeySender.set_speed() scales these to the speed, but never below the minimums.
KEY_HOLD = 0.012
KEY_GAP = 0.006
MIN_HOLD = 0.003
MIN_GAP = 0.002

VK_SHIFT = 0x10
VK_RETURN, VK_TAB = 0x0D, 0x09


class _WinInput:
    # SendInput for Windows: virtual key + scan code.

    def __init__(self):
        self.hold = KEY_HOLD
        self.gap = KEY_GAP
        import ctypes
        from ctypes import wintypes

        # 1 ms system timer, so time.sleep(0.003) is not rounded up to 15 ms
        try:
            ctypes.WinDLL("winmm").timeBeginPeriod(1)
        except Exception:
            pass

        self.ctypes = ctypes
        self.user32 = ctypes.WinDLL("user32", use_last_error=True)
        self.user32.VkKeyScanW.restype = ctypes.c_short
        self.user32.VkKeyScanW.argtypes = [wintypes.WCHAR]
        self.user32.MapVirtualKeyW.restype = wintypes.UINT
        self.user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]
        ulong_ptr = ctypes.c_size_t

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                        ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                        ("dwExtraInfo", ulong_ptr)]

        class MOUSEINPUT(ctypes.Structure):
            _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG),
                        ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                        ("time", wintypes.DWORD), ("dwExtraInfo", ulong_ptr)]

        class INPUTUNION(ctypes.Union):
            _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]

        class INPUT(ctypes.Structure):
            _fields_ = [("type", wintypes.DWORD), ("u", INPUTUNION)]

        self.KEYBDINPUT = KEYBDINPUT
        self.INPUT = INPUT

    def _send(self, vk, scan, flags):
        inp = self.INPUT()
        # INPUT_KEYBOARD
        inp.type = 1
        inp.u.ki = self.KEYBDINPUT(vk, scan, flags, 0, 0)
        self.user32.SendInput(1, self.ctypes.byref(inp), self.ctypes.sizeof(self.INPUT))

    def key_event(self, vk, up=False):
        # MAPVK_VK_TO_VSC
        scan = self.user32.MapVirtualKeyW(vk, 0)
        # KEYEVENTF_KEYUP
        flags = 0x0002 if up else 0
        self._send(vk, scan, flags)

    def tap(self, vk):
        # Press and release one key, pausing between the steps.
        self.key_event(vk)
        time.sleep(self.hold)
        self.key_event(vk, up=True)
        time.sleep(self.gap)

    def char_key(self, ch):
        # (vk, needs_shift) to type the character on the current layout, or None if it can't be typed.
        res = self.user32.VkKeyScanW(ch)
        if res == -1:
            return None
        vk, state = res & 0xFF, (res >> 8) & 0xFF
        # Needs Ctrl/Alt (AltGr): not supported
        if state & 0x06:
            return None
        return vk, bool(state & 0x01)


class KeySender:
    # Types one character at a time. Only ASCII is needed: exact mode sends base64.

    def __init__(self):
        self._win = _WinInput() if IS_WINDOWS else None
        # Shift stays down across consecutive capitals (fewer key events)
        self._shift_down = False
        self._prev = ""
        self._cps = 20
        self.newline_pause = 0.03

    def set_speed(self, cps):
        # Scale hold / gap to the speed. Each character has a budget of 1/cps seconds.
        if cps == self._cps:
            return
        self._cps = cps
        budget = 1.0 / max(cps, 1)
        hold = min(KEY_HOLD, max(MIN_HOLD, budget * 0.35))
        gap = min(KEY_GAP, max(MIN_GAP, budget * 0.15))
        if self._win:
            self._win.hold, self._win.gap = hold, gap
        # After Enter, the console in the VM needs a little extra time for the new line
        self.newline_pause = max(0.03, budget * 3)

    def _set_shift(self, down):
        if self._win and down != self._shift_down:
            self._win.key_event(VK_SHIFT, up=not down)
            time.sleep(self._win.gap)
            self._shift_down = down

    def release_all(self):
        # Release every held key (called on pause / finish / cancel).
        try:
            self._set_shift(False)
        except Exception:
            self._shift_down = False
        self._prev = ""

    @staticmethod
    def mouse_position():
        p = pyautogui.position()
        return (p[0], p[1])

    def type_char(self, ch):
        # Type one character. Returns False if it was skipped.
        # Mouse in a screen corner raises FailSafeException
        pyautogui.failSafeCheck()
        prev, self._prev = self._prev, ch
        if self._win is None:
            if ch == "\n":
                pyautogui.press("enter")
                time.sleep(self.newline_pause)
                return True
            if pyautogui.isValidKey(ch) or ch == "\t":
                pyautogui.write(ch)
                return True
            return False
        if ch in "\n\t":
            self._set_shift(False)
            self._win.tap(VK_RETURN if ch == "\n" else VK_TAB)
            if ch == "\n":
                time.sleep(self.newline_pause)
            return True
        key = self._win.char_key(ch)
        if key is None:
            return False
        vk, shift = key
        # Two identical keys in a row ("ll", "00") can merge into one in a VM: wait a bit longer
        if ch == prev:
            time.sleep(self._win.hold)
        self._set_shift(shift)
        self._win.tap(vk)
        return True
