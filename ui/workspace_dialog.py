"""
ui/workspace_dialog.py — Dialog for creating or editing a Workspace
"""

from __future__ import annotations

from PyQt5.QtCore    import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QFrame, QWidget,
)

from models import Workspace
import ui.styles as S


_WORKSPACE_ICONS = ["🗂️", "🏢", "📚", "🎮", "🎨", "🎬", "💡", "🔬", "💻", "🚀", "🌐", "⚡"]

_HOTKEY_PRESETS = [
    "None",
    "Ctrl+Shift+1", "Ctrl+Shift+2", "Ctrl+Shift+3",
    "Ctrl+Shift+4", "Ctrl+Shift+5",
    "Ctrl+Alt+1",   "Ctrl+Alt+2",   "Ctrl+Alt+3",
]


def _label(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setObjectName("FormLabel")
    return lbl


class WorkspaceDialog(QDialog):
    """Create or rename a workspace."""

    def __init__(self, parent=None, workspace: Workspace | None = None):
        super().__init__(parent)
        self._ws     = workspace
        self._result: Workspace | None = None

        self.setWindowTitle("Create Workspace" if workspace is None else "Edit Workspace")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._build_ui()
        if workspace:
            self._populate(workspace)

    # ── UI ────────────────────────────────────────────────────────────────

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

        title = QLabel("CREATE WORKSPACE" if self._ws is None else "EDIT WORKSPACE")
        title.setStyleSheet(f"font-size:14px; font-weight:bold; color:{S.ACCENT}; letter-spacing:2px;")
        layout.addWidget(title)

        div = QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color:{S.BORDER};")
        layout.addWidget(div)

        # Icon picker
        layout.addWidget(_label("Icon"))
        icon_row = QHBoxLayout()
        self.icon_buttons: dict[str, QPushButton] = {}
        self._selected_icon = _WORKSPACE_ICONS[0]

        for icon in _WORKSPACE_ICONS:
            btn = QPushButton(icon)
            btn.setFixedSize(38, 38)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {S.SURFACE2};
                    border: 1px solid {S.BORDER};
                    border-radius: 8px;
                    font-size: 18px;
                }}
                QPushButton:hover {{
                    border-color: {S.ACCENT};
                }}
            """)
            btn.clicked.connect(lambda _, i=icon: self._select_icon(i))
            self.icon_buttons[icon] = btn
            icon_row.addWidget(btn)

        icon_row.addStretch()
        layout.addLayout(icon_row)
        self._select_icon(self._selected_icon)

        # Name
        layout.addWidget(_label("Workspace Name"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g. Work Mode, Gaming, Study")
        layout.addWidget(self.name_edit)

        # Hotkey
        layout.addWidget(_label("Global Hotkey (optional)"))
        self.hotkey_combo = QComboBox()
        for h in _HOTKEY_PRESETS:
            self.hotkey_combo.addItem(h)
        layout.addWidget(self.hotkey_combo)

        div2 = QFrame(); div2.setFrameShape(QFrame.HLine)
        div2.setStyleSheet(f"color:{S.BORDER};")
        layout.addWidget(div2)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel = QPushButton("Cancel")
        cancel.setObjectName("BtnSecondary")
        cancel.clicked.connect(self.reject)
        btn_row.addWidget(cancel)

        save = QPushButton("  Save  ")
        save.setObjectName("BtnLaunch")
        save.setFixedHeight(36)
        save.clicked.connect(self._save)
        btn_row.addWidget(save)

        layout.addLayout(btn_row)

    def _select_icon(self, icon: str) -> None:
        for k, btn in self.icon_buttons.items():
            if k == icon:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: rgba(79,195,247,0.18);
                        border: 2px solid {S.ACCENT};
                        border-radius: 8px;
                        font-size: 18px;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: {S.SURFACE2};
                        border: 1px solid {S.BORDER};
                        border-radius: 8px;
                        font-size: 18px;
                    }}
                    QPushButton:hover {{ border-color: {S.ACCENT}; }}
                """)
        self._selected_icon = icon

    def _populate(self, ws: Workspace) -> None:
        self.name_edit.setText(ws.name)
        icon = ws.icon if ws.icon in self.icon_buttons else _WORKSPACE_ICONS[0]
        self._select_icon(icon)
        preset = ws.hotkey if ws.hotkey else "None"
        idx    = _HOTKEY_PRESETS.index(preset) if preset in _HOTKEY_PRESETS else 0
        self.hotkey_combo.setCurrentIndex(idx)

    def _save(self) -> None:
        name = self.name_edit.text().strip()
        if not name:
            self.name_edit.setPlaceholderText("⚠ Name required")
            self.name_edit.setFocus()
            return

        hotkey_raw = self.hotkey_combo.currentText()
        hotkey     = "" if hotkey_raw == "None" else hotkey_raw

        if self._ws:
            self._ws.name   = name
            self._ws.icon   = self._selected_icon
            self._ws.hotkey = hotkey
            self._result    = self._ws
        else:
            self._result = Workspace(
                name   = name,
                icon   = self._selected_icon,
                hotkey = hotkey,
            )
        self.accept()

    @property
    def result_workspace(self) -> Workspace | None:
        return self._result
