"""
ui/item_dialog.py — Dialog for adding or editing a LaunchItem
"""

from __future__ import annotations
from pathlib import Path

from PyQt5.QtCore    import Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QDoubleSpinBox, QPushButton, QFileDialog,
    QCheckBox, QFrame, QWidget,
)

from models import ItemType, LaunchItem
import ui.styles as S


_TYPE_LABELS = [
    ("🚀  Application",  ItemType.APPLICATION),
    ("🌐  Website",      ItemType.WEBSITE),
    ("📄  File",         ItemType.FILE),
    ("📁  Folder",       ItemType.FOLDER),
    ("⚡  Script",       ItemType.SCRIPT),
]

_PLACEHOLDERS = {
    ItemType.APPLICATION: "e.g. code, chrome, slack",
    ItemType.WEBSITE:     "e.g. https://github.com",
    ItemType.FILE:        "/path/to/document.pdf",
    ItemType.FOLDER:      "/path/to/folder",
    ItemType.SCRIPT:      "/path/to/script.py  or  print('hello')",
}


def _label(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setObjectName("FormLabel")
    return lbl


class ItemDialog(QDialog):
    """Modal dialog for creating or editing a LaunchItem."""

    def __init__(self, parent=None, item: LaunchItem | None = None):
        super().__init__(parent)
        self._item   = item   # None → add mode
        self._result: LaunchItem | None = None

        self.setWindowTitle("Add Item" if item is None else "Edit Item")
        self.setModal(True)
        self.setMinimumWidth(480)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._build_ui()
        if item:
            self._populate(item)

    # ── UI Build ──────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setObjectName("QDialog")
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

        # Title
        title_row = QHBoxLayout()
        title_lbl = QLabel("ADD ITEM" if self._item is None else "EDIT ITEM")
        title_lbl.setObjectName("DialogTitle")
        title_lbl.setStyleSheet(f"font-size:14px; font-weight:bold; color:{S.ACCENT}; letter-spacing:2px;")
        title_row.addWidget(title_lbl)
        title_row.addStretch()
        layout.addLayout(title_row)

        div = QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color:{S.BORDER};")
        layout.addWidget(div)

        # Type selector
        layout.addWidget(_label("Type"))
        self.type_combo = QComboBox()
        for label, _ in _TYPE_LABELS:
            self.type_combo.addItem(label)
        self.type_combo.currentIndexChanged.connect(self._on_type_changed)
        layout.addWidget(self.type_combo)

        # Name
        layout.addWidget(_label("Display Name"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g. VS Code")
        layout.addWidget(self.name_edit)

        # Target + Browse
        layout.addWidget(_label("Target"))
        target_row = QHBoxLayout()
        self.target_edit = QLineEdit()
        self.target_edit.setPlaceholderText(_PLACEHOLDERS[ItemType.APPLICATION])
        target_row.addWidget(self.target_edit)

        self.browse_btn = QPushButton("Browse")
        self.browse_btn.setObjectName("BtnPrimary")
        self.browse_btn.setFixedWidth(80)
        self.browse_btn.clicked.connect(self._browse)
        target_row.addWidget(self.browse_btn)
        layout.addLayout(target_row)

        # Args
        layout.addWidget(_label("Extra Arguments (optional)"))
        self.args_edit = QLineEdit()
        self.args_edit.setPlaceholderText("--flag value ...")
        layout.addWidget(self.args_edit)

        # Delay
        layout.addWidget(_label("Launch Delay (seconds)"))
        self.delay_spin = QDoubleSpinBox()
        self.delay_spin.setRange(0, 300)
        self.delay_spin.setSingleStep(0.5)
        self.delay_spin.setSuffix(" s")
        self.delay_spin.setDecimals(1)
        layout.addWidget(self.delay_spin)

        # Enabled
        self.enabled_check = QCheckBox("Item enabled")
        self.enabled_check.setChecked(True)
        layout.addWidget(self.enabled_check)

        # Buttons
        div2 = QFrame(); div2.setFrameShape(QFrame.HLine)
        div2.setStyleSheet(f"color:{S.BORDER};")
        layout.addWidget(div2)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("BtnSecondary")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("  Save Item  ")
        save_btn.setObjectName("BtnLaunch")
        save_btn.setFixedHeight(36)
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)

        layout.addLayout(btn_row)
        self._on_type_changed(0)

    # ── Logic ─────────────────────────────────────────────────────────────

    def _on_type_changed(self, idx: int) -> None:
        item_type = _TYPE_LABELS[idx][1]
        self.target_edit.setPlaceholderText(_PLACEHOLDERS[item_type])
        # Show browse button only for local paths
        show_browse = item_type in (ItemType.APPLICATION, ItemType.FILE, ItemType.FOLDER, ItemType.SCRIPT)
        self.browse_btn.setVisible(show_browse)

    def _browse(self) -> None:
        idx       = self.type_combo.currentIndex()
        item_type = _TYPE_LABELS[idx][1]

        if item_type == ItemType.FOLDER:
            path = QFileDialog.getExistingDirectory(self, "Select Folder")
        else:
            path, _ = QFileDialog.getOpenFileName(self, "Select File")

        if path:
            self.target_edit.setText(path)
            if not self.name_edit.text():
                self.name_edit.setText(Path(path).stem)

    def _populate(self, item: LaunchItem) -> None:
        for i, (_, t) in enumerate(_TYPE_LABELS):
            if t == item.item_type:
                self.type_combo.setCurrentIndex(i)
                break
        self.name_edit.setText(item.name)
        self.target_edit.setText(item.target)
        self.args_edit.setText(item.args)
        self.delay_spin.setValue(item.delay_sec)
        self.enabled_check.setChecked(item.enabled)

    def _save(self) -> None:
        name   = self.name_edit.text().strip()
        target = self.target_edit.text().strip()

        if not name:
            self.name_edit.setFocus()
            self.name_edit.setPlaceholderText("⚠ Name required")
            return
        if not target:
            self.target_edit.setFocus()
            self.target_edit.setPlaceholderText("⚠ Target required")
            return

        item_type = _TYPE_LABELS[self.type_combo.currentIndex()][1]

        if self._item:
            self._item.name      = name
            self._item.item_type = item_type
            self._item.target    = target
            self._item.args      = self.args_edit.text().strip()
            self._item.delay_sec = self.delay_spin.value()
            self._item.enabled   = self.enabled_check.isChecked()
            self._result = self._item
        else:
            self._result = LaunchItem(
                name      = name,
                item_type = item_type,
                target    = target,
                args      = self.args_edit.text().strip(),
                delay_sec = self.delay_spin.value(),
                enabled   = self.enabled_check.isChecked(),
            )

        self.accept()

    @property
    def result_item(self) -> LaunchItem | None:
        return self._result
