# Settings pane: delay, speed and target machine (Windows / Linux).

from PyQt5.QtWidgets import QComboBox, QGridLayout, QHBoxLayout, QLabel, QSpinBox

from ..core.transfer import TARGET_LINUX, TARGET_WINDOWS
from .widgets import Card


class OptionsPanel(Card):
    TARGETS = ((TARGET_WINDOWS, "target_windows"), (TARGET_LINUX, "target_linux"))
    PRESETS = (("preset_safe", 30), ("preset_fast", 60), ("preset_max", 100))

    def __init__(self, tr, parent=None):
        super().__init__(parent)
        self.tr = tr

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        self.delay_label = QLabel()
        self.delay_input = QSpinBox()
        self.delay_input.setRange(0, 1000)
        self.speed_label = QLabel()
        self.cps_input = QSpinBox()
        self.cps_input.setRange(1, 2000)
        self.preset_combo = QComboBox()
        for _ in self.PRESETS:
            self.preset_combo.addItem("")
        # Custom
        self.preset_combo.addItem("")
        self.preset_combo.activated.connect(self._on_preset)
        self.cps_input.valueChanged.connect(self._sync_preset)
        self.target_label = QLabel()
        self.target_combo = QComboBox()
        for _ in self.TARGETS:
            self.target_combo.addItem("")
        grid.addWidget(self.delay_label, 0, 0)
        grid.addWidget(self.delay_input, 1, 0)
        grid.addWidget(self.speed_label, 0, 1)
        speed_row = QHBoxLayout()
        speed_row.setSpacing(6)
        speed_row.addWidget(self.cps_input)
        speed_row.addWidget(self.preset_combo)
        grid.addLayout(speed_row, 1, 1)
        grid.addWidget(self.target_label, 0, 2)
        grid.addWidget(self.target_combo, 1, 2)
        grid.setColumnStretch(2, 1)
        self.body().addLayout(grid)
        self.retranslate()

    def retranslate(self):
        tr = self.tr
        self.title.setText(tr("settings_title"))
        self.delay_label.setText(tr("delay"))
        self.delay_input.setSuffix(tr("seconds"))
        self.speed_label.setText(tr("speed"))
        self.cps_input.setSuffix(tr("cps"))
        self.cps_input.setToolTip(tr("speed_tip"))
        for i, (key, cps) in enumerate(self.PRESETS):
            self.preset_combo.setItemText(i, "%s · %d" % (tr(key), cps))
        self.preset_combo.setItemText(len(self.PRESETS), tr("preset_custom"))
        self.preset_combo.setToolTip(tr("speed_tip"))
        self._sync_preset()
        self.target_label.setText(tr("target"))
        for i, (_, key) in enumerate(self.TARGETS):
            self.target_combo.setItemText(i, tr(key))
        self.target_combo.setToolTip(tr("target_tip"))

    def _on_preset(self, index):
        if index < len(self.PRESETS):
            self.cps_input.setValue(self.PRESETS[index][1])

    def _sync_preset(self, *_):
        value = self.cps_input.value()
        idx = next((i for i, (_, c) in enumerate(self.PRESETS) if c == value), len(self.PRESETS))
        self.preset_combo.setCurrentIndex(idx)

    # Load / save settings
    @property
    def target(self):
        return self.TARGETS[self.target_combo.currentIndex()][0]

    def load(self, s):
        self.delay_input.setValue(s.delay)
        self.cps_input.setValue(s.cps)
        targets = [t for t, _ in self.TARGETS]
        self.target_combo.setCurrentIndex(targets.index(s.target) if s.target in targets else 0)

    def store(self, s):
        s.delay = self.delay_input.value()
        s.cps = self.cps_input.value()
        s.target = self.target

    def set_busy(self, busy):
        self.target_combo.setEnabled(not busy)
