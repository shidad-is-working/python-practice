"""
ui/settings_dialog.py — Application settings dialog
"""

from __future__ import annotations

from PyQt5.QtCore    import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QCheckBox, QPushButton, QFrame, QWidget,
    QGroupBox,
)

import ui.styles as S


def _group(title: str) -> QGroupBox:
    g = QGroupBox(title)
    g.setStyleSheet(f"""
        QGroupBox {{
            font-size: 10px;
            font-weight: bold;
            color: {S.TEXT_DIM};
            letter-spacing: 1px;
            border: 1px solid {S.BORDER};
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 4px;
            background: {S.SURFACE};
        }}
    """)
    return g


class SettingsDialog(QDialog):
    """Modal settings dialog."""

    def __init__(self, parent=None, settings: dict | None = None):
        super().__init__(parent)
        self._settings = dict(settings or {})
        self._result: dict | None = None

        self.setWindowTitle("Settings")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._build_ui()
        self._load_values()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: {S.SURFACE};
                border: 1px solid {S.BORDER};
                border-radius: 14px;
            }}
        """)
        outer.addWidget(card)

        layout = QVBoxLayout(card)
        layout.setSpacing(14)
        layout.setContentsMargins(28, 24, 28, 24)

        title = QLabel("SETTINGS")
        title.setStyleSheet(f"font-size:14px; font-weight:bold; color:{S.ACCENT}; letter-spacing:2px;")
        layout.addWidget(title)

        div = QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color:{S.BORDER};")
        layout.addWidget(div)

        # ── Behaviour group ────────────────────────────────────────────────
        beh = _group("BEHAVIOUR")
        beh_l = QVBoxLayout(beh)
        beh_l.setSpacing(10)

        self.minimize_tray = QCheckBox("Minimize to system tray instead of taskbar")
        beh_l.addWidget(self.minimize_tray)

        self.start_minimized = QCheckBox("Start minimized on launch")
        beh_l.addWidget(self.start_minimized)

        layout.addWidget(beh)

        # ── Notifications group ────────────────────────────────────────────
        notif = _group("NOTIFICATIONS")
        notif_l = QVBoxLayout(notif)
        notif_l.setSpacing(10)

        self.show_notif = QCheckBox("Show notifications when workspace launches")
        notif_l.addWidget(self.show_notif)

        layout.addWidget(notif)

        # ── Data group ────────────────────────────────────────────────────
        data_grp = _group("DATA")
        data_l = QVBoxLayout(data_grp)

        data_info = QLabel(
            "Data is stored in  ~/.oneclick_launcher/\n"
            "Includes workspaces, settings, and launch history."
        )
        data_info.setStyleSheet(f"color: {S.TEXT_DIM}; font-size: 11px; background: transparent;")
        data_info.setWordWrap(True)
        data_l.addWidget(data_info)

        layout.addWidget(data_grp)
        layout.addStretch()

        div2 = QFrame(); div2.setFrameShape(QFrame.HLine)
        div2.setStyleSheet(f"color:{S.BORDER};")
        layout.addWidget(div2)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel = QPushButton("Cancel")
        cancel.setObjectName("BtnSecondary")
        cancel.clicked.connect(self.reject)
        btn_row.addWidget(cancel)

        save = QPushButton("  Save Settings  ")
        save.setObjectName("BtnLaunch")
        save.setFixedHeight(36)
        save.clicked.connect(self._save)
        btn_row.addWidget(save)

        layout.addLayout(btn_row)

    def _load_values(self) -> None:
        self.minimize_tray.setChecked(self._settings.get("minimize_to_tray", True))
        self.start_minimized.setChecked(self._settings.get("start_minimized", False))
        self.show_notif.setChecked(self._settings.get("show_notifications", True))

    def _save(self) -> None:
        self._settings["minimize_to_tray"]   = self.minimize_tray.isChecked()
        self._settings["start_minimized"]    = self.start_minimized.isChecked()
        self._settings["show_notifications"] = self.show_notif.isChecked()
        self._result = self._settings
        self.accept()

    @property
    def result_settings(self) -> dict | None:
        return self._result
