# Typing state machine: waiting -> typing -> (paused when the mouse moves) -> done.
# No Qt dependency. TypingWorker (gui) calls run_loop() on its own thread,
# so the window never freezes while typing.

import time
from dataclasses import dataclass
from enum import Enum

from .keyboard import FailSafeException


class State(Enum):
    IDLE = 0
    WAITING = 1
    TYPING = 2


class Result(Enum):
    NONE = 0
    DONE = 1
    CANCELLED = 2
    FAILSAFE = 3


@dataclass
class Segment:
    name: str
    text: str
    # 0 = use the global speed
    cps: int = 0
    # Pause before typing this segment (seconds)
    pause_before: float = 0.0
    # Continue right away, no countdown between segments
    no_wait: bool = False


@dataclass
class TypingOptions:
    # Seconds to wait before typing / after a pause
    delay: int = 5
    # Characters per second
    cps: int = 20
    # Count down again between segments
    wait_between: bool = True


class TypingSession:
    def __init__(self, sender, should_pause=None):
        self.sender = sender
        # Returns True when typing should not happen now (e.g. the Go Ho window is focused)
        self.should_pause = should_pause or (lambda: False)
        self.cancel_requested = False
        self.options = TypingOptions()
        self.state = State.IDLE
        self.result = Result.NONE
        self.segments = []
        self.index = 0
        self.pos = 0
        self.delay_left = 0.0
        self._next_due = 0.0
        self._last = None
        self._mouse = None

    # Control
    def start(self, segments):
        self.segments = [s for s in segments if s.text]
        if not self.segments:
            return False
        self.index = 0
        self.pos = 0
        self.result = Result.NONE
        self.cancel_requested = False
        self._wait()
        return True

    def cancel(self):
        # Safe to call from another thread: only sets a flag, the loop stops after the current character.
        self.cancel_requested = True

    def run_loop(self, on_update=None, step=0.02):
        # Runs until done / cancelled. on_update() is called after every tick (~20 ms).
        last = time.monotonic()
        while self.state != State.IDLE:
            time.sleep(step)
            now = time.monotonic()
            self.tick(now, now - last)
            last = now
            if on_update:
                on_update()

    # State
    @property
    def current(self):
        return self.segments[self.index] if self.index < len(self.segments) else None

    @property
    def progress(self):
        total = sum(len(s.text) for s in self.segments)
        if not total:
            return 0.0
        done = sum(len(s.text) for s in self.segments[:self.index]) + self.pos
        return done / total

    # Loop
    def tick(self, now, dt):
        # now: time.monotonic(), dt: seconds since the previous call.
        if self.cancel_requested:
            if self.state != State.IDLE:
                self._finish(Result.CANCELLED)
            return
        if self.state == State.WAITING:
            self.delay_left -= dt
            if self.delay_left <= 0:
                self.state = State.TYPING
                self._mouse = self.sender.mouse_position()
                self._last = now
                self._next_due = now
            return

        if self.state != State.TYPING:
            return

        if self.sender.mouse_position() != self._mouse or self.should_pause():
            # Mouse moved, or the user is in the Go Ho window: pause,
            # count down again, then continue where it stopped
            self._wait()
            return

        # Type characters evenly on schedule (no bursts), at most ~50 ms per tick,
        # then go back to check the mouse and the Cancel button.
        cps = max(1, self.current.cps or self.options.cps)
        interval = 1.0 / cps
        self.sender.set_speed(cps)
        text = self.current.text
        slice_end = time.monotonic() + 0.05
        try:
            while self.pos < len(text):
                if self.cancel_requested:
                    self._finish(Result.CANCELLED)
                    return
                t = time.monotonic()
                if t < self._next_due:
                    if self._next_due - t > 0.03:
                        break
                    time.sleep(self._next_due - t)
                ch = text[self.pos]
                self.sender.type_char(ch)
                self.pos += 1
                # Don't catch up when late: a burst of keys makes the VM drop characters
                self._next_due = max(self._next_due + interval, time.monotonic())
                if time.monotonic() >= slice_end:
                    break
        except FailSafeException:
            self._finish(Result.FAILSAFE)
            return
        finally:
            self.sender.release_all()

        if self.pos >= len(text):
            self.index += 1
            self.pos = 0
            if self.index >= len(self.segments):
                self._finish(Result.DONE)
            elif self.current.no_wait:
                self._next_due = time.monotonic() + self.current.pause_before
            elif self.options.wait_between:
                self._wait()

    def _wait(self):
        self.sender.release_all()
        self.state = State.WAITING
        self.delay_left = float(self.options.delay)

    def _finish(self, result):
        self.sender.release_all()
        self.state = State.IDLE
        self.result = result
