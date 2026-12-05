# Runs the typing loop on its own thread so the window stays responsive (Cancel, mouse...).

import time

from PyQt5.QtCore import QThread, pyqtSignal

from ..core.session import State


class TypingWorker(QThread):
    # State snapshot for the window to display
    updated = pyqtSignal(dict)
    # Result
    done = pyqtSignal(object)

    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.session = session
        self._last_emit = 0.0

    def snapshot(self):
        s = self.session
        cur = s.current
        return {
            "state": s.state,
            "name": cur.name if cur else "",
            "index": s.index,
            "count": len(s.segments),
            "pos": s.pos,
            "length": len(cur.text) if cur else 0,
            "delay_left": max(s.delay_left, 0.0),
            "progress": s.progress,
        }

    def _on_update(self):
        now = time.monotonic()
        # At most ~20 times per second: smooth without flooding the window
        if now - self._last_emit >= 0.05:
            self._last_emit = now
            self.updated.emit(self.snapshot())

    def run(self):
        try:
            self.session.run_loop(self._on_update)
        finally:
            # Unexpected error: stop for good instead of hanging
            if self.session.state != State.IDLE:
                self.session.state = State.IDLE
            self.done.emit(self.session.result)
