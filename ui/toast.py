"""
ui/toast.py — Non-intrusive slide-in toast notifications
"""

from __future__ import annotations

from PyQt5.QtCore    import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QRect
from PyQt5.QtWidgets import QLabel, QWidget, QHBoxLayout
from PyQt5.QtGui     import QColor

import ui.styles as S


class Toast(QWidget):
    """A temporary notification that slides in from the bottom-right."""

    _DURATION_MS = 3000

    def __init__(self, parent: QWidget, message: str, kind: str = "info"):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_DeleteOnClose)

        colors = {
            "info":    (S.ACCENT,   "ℹ"),
            "success": (S.SUCCESS,  "✓"),
            "warning": (S.WARNING,  "⚠"),
            "error":   (S.DANGER,   "✕"),
        }
        color, icon = colors.get(kind, colors["info"])

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        dot = QLabel(icon)
        dot.setStyleSheet(f"color: {color}; font-size: 14px; background: transparent;")
        layout.addWidget(dot)

        msg_lbl = QLabel(message)
        msg_lbl.setStyleSheet(f"""
            color: {S.TEXT_DIM};
            font-size: 11px;
            background: transparent;
        """)
        msg_lbl.setWordWrap(False)
        layout.addWidget(msg_lbl)

        self.setStyleSheet(f"""
            QWidget {{
                background: {S.SURFACE2};
                border: 1px solid {color};
                border-radius: 10px;
            }}
        """)
        self.adjustSize()

        # Position
        if parent:
            pr = parent.rect()
            x  = pr.right()  - self.width()  - 20
            y  = pr.bottom() - self.height()  - 20
            self.move(x, y)

        self.show()

        # Auto-dismiss
        QTimer.singleShot(self._DURATION_MS, self.close)


def show_toast(parent: QWidget, message: str, kind: str = "info") -> Toast:
    return Toast(parent, message, kind)
