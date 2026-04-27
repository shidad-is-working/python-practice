"""
ui/tray.py — System tray icon with workspace quick-launch menu
Allows OneClick Launcher to run silently in the background.
"""

from __future__ import annotations
from typing import Callable

from PyQt5.QtCore    import QObject, pyqtSignal
from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui     import QIcon, QPixmap, QPainter, QColor, QFont

from models import Workspace
import ui.styles as S


def _make_tray_icon() -> QIcon:
    """Generate a simple ⚡ icon programmatically (no image files needed)."""
    size = 64
    pix  = QPixmap(size, size)
    pix.fill(QColor(0, 0, 0, 0))

    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing)

    # Circle background
    painter.setBrush(QColor(S.ACCENT))
    painter.setPen(QColor(0, 0, 0, 0))
    painter.drawEllipse(2, 2, size - 4, size - 4)

    # Lightning bolt text
    painter.setPen(QColor("#080A0F"))
    font = QFont("Arial", 32, QFont.Bold)
    painter.setFont(font)
    painter.drawText(pix.rect(), 0x0084, "⚡")   # Qt.AlignCenter

    painter.end()
    return QIcon(pix)


class TrayIcon(QObject):
    """Manages the system tray icon and its context menu."""

    show_window_requested  = pyqtSignal()
    quit_requested         = pyqtSignal()
    launch_workspace       = pyqtSignal(str)   # workspace.id

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tray = QSystemTrayIcon(parent)
        self._tray.setIcon(_make_tray_icon())
        self._tray.setToolTip("OneClick Launcher")
        self._tray.activated.connect(self._on_activated)
        self._workspaces: list[Workspace] = []

    def set_workspaces(self, workspaces: list[Workspace]) -> None:
        self._workspaces = workspaces
        self._rebuild_menu()

    def show(self) -> None:
        self._tray.show()

    def hide(self) -> None:
        self._tray.hide()

    def is_available(self) -> bool:
        return QSystemTrayIcon.isSystemTrayAvailable()

    def notify(self, title: str, message: str, duration_ms: int = 3000) -> None:
        """Show a system notification bubble."""
        self._tray.showMessage(title, message,
                               QSystemTrayIcon.Information, duration_ms)

    # ── Internal ──────────────────────────────────────────────────────────

    def _rebuild_menu(self) -> None:
        menu = QMenu()
        menu.setStyleSheet(f"""
            QMenu {{
                background: {S.SURFACE2};
                border: 1px solid {S.BORDER};
                border-radius: 10px;
                padding: 6px;
                color: {S.TEXT_DIM};
                font-size: 12px;
                font-family: JetBrains Mono, monospace;
            }}
            QMenu::item {{ padding: 8px 24px 8px 14px; border-radius: 6px; }}
            QMenu::item:selected {{
                background: rgba(79,195,247,0.15);
                color: {S.ACCENT};
            }}
            QMenu::separator {{ height: 1px; background: {S.BORDER}; margin: 4px 8px; }}
        """)

        # Header
        header = QAction("⚡  OneClick Launcher", menu)
        header.setEnabled(False)
        menu.addAction(header)
        menu.addSeparator()

        # Quick-launch section
        if self._workspaces:
            for ws in self._workspaces:
                count = len(ws.enabled_items)
                act   = QAction(f"{ws.icon}  {ws.name}  [{count}]", menu)
                act.triggered.connect(lambda _, wid=ws.id: self.launch_workspace.emit(wid))
                menu.addAction(act)
        else:
            no_ws = QAction("  No workspaces", menu)
            no_ws.setEnabled(False)
            menu.addAction(no_ws)

        menu.addSeparator()

        open_act = QAction("🗖  Open Window", menu)
        open_act.triggered.connect(self.show_window_requested)
        menu.addAction(open_act)

        quit_act = QAction("✕  Quit", menu)
        quit_act.triggered.connect(self.quit_requested)
        menu.addAction(quit_act)

        self._tray.setContextMenu(menu)

    def _on_activated(self, reason: int) -> None:
        """Double-click → show window."""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_window_requested.emit()
