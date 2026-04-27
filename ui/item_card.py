"""
ui/item_card.py — Individual launch item card widget
Supports drag-to-reorder, toggle, edit, delete.
"""

from __future__ import annotations
from typing import Callable

from PyQt5.QtCore    import Qt, pyqtSignal
from PyQt5.QtGui     import QDrag, QPixmap, QPainter, QColor
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QSizePolicy, QFrame,
)

from models import LaunchItem
import ui.styles as S


class ItemCard(QFrame):
    """Card widget representing one LaunchItem."""

    edit_requested   = pyqtSignal(str)   # item.id
    delete_requested = pyqtSignal(str)
    toggle_requested = pyqtSignal(str)
    move_requested   = pyqtSignal(str, int)   # item.id, direction (+1/-1)

    def __init__(self, item: LaunchItem, parent=None):
        super().__init__(parent)
        self.item = item
        self.setObjectName("ItemCard")
        self.setProperty("disabled_item", not item.enabled)
        self.setCursor(Qt.ArrowCursor)
        self.setAcceptDrops(True)

        self._build_ui()
        self.refresh()

    # ── Build ─────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)

        # Drag handle
        self._handle = QLabel("⠿")
        self._handle.setStyleSheet(f"color: {S.BORDER}; font-size: 16px;")
        self._handle.setCursor(Qt.SizeVerCursor)
        layout.addWidget(self._handle)

        # Icon
        self._icon_lbl = QLabel()
        self._icon_lbl.setObjectName("ItemIcon")
        self._icon_lbl.setFixedWidth(32)
        layout.addWidget(self._icon_lbl)

        # Info block
        info = QVBoxLayout()
        info.setSpacing(2)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        self._name_lbl = QLabel()
        self._name_lbl.setObjectName("ItemName")
        top_row.addWidget(self._name_lbl)

        self._badge = QLabel()
        self._badge.setObjectName("ItemTypeBadge")
        top_row.addWidget(self._badge)

        self._delay_lbl = QLabel()
        self._delay_lbl.setObjectName("ItemDelay")
        self._delay_lbl.setVisible(False)
        top_row.addWidget(self._delay_lbl)
        top_row.addStretch()
        info.addLayout(top_row)

        self._target_lbl = QLabel()
        self._target_lbl.setObjectName("ItemTarget")
        self._target_lbl.setMaximumWidth(340)
        info.addWidget(self._target_lbl)

        layout.addLayout(info, stretch=1)

        # Action buttons
        actions = QHBoxLayout()
        actions.setSpacing(4)

        self._toggle_btn = QPushButton()
        self._toggle_btn.setObjectName("BtnIcon")
        self._toggle_btn.setFixedSize(28, 28)
        self._toggle_btn.setToolTip("Toggle enable/disable")
        self._toggle_btn.clicked.connect(lambda: self.toggle_requested.emit(self.item.id))
        actions.addWidget(self._toggle_btn)

        edit_btn = QPushButton("✏")
        edit_btn.setObjectName("BtnIcon")
        edit_btn.setFixedSize(28, 28)
        edit_btn.setToolTip("Edit")
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.item.id))
        actions.addWidget(edit_btn)

        del_btn = QPushButton("🗑")
        del_btn.setObjectName("BtnDanger")
        del_btn.setFixedSize(28, 28)
        del_btn.setToolTip("Remove")
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self.item.id))
        actions.addWidget(del_btn)

        layout.addLayout(actions)

    # ── Refresh from model ────────────────────────────────────────────────

    def refresh(self) -> None:
        item = self.item
        self._icon_lbl.setText(item.icon)
        self._name_lbl.setText(item.name)

        # Truncate target display
        target_display = item.target
        if len(target_display) > 55:
            target_display = "…" + target_display[-52:]
        self._target_lbl.setText(target_display)

        # Type badge
        type_name = item.item_type.value.upper()
        self._badge.setText(type_name)
        self._badge.setStyleSheet(f"""
            background: rgba{_hex_to_rgba(item.color, 0.15)};
            color: {item.color};
            font-size: 9px;
            font-weight: bold;
            padding: 2px 7px;
            border-radius: 4px;
            letter-spacing: 0.5px;
        """)

        # Delay badge
        if item.delay_sec > 0:
            self._delay_lbl.setText(f"⏱ {item.delay_sec:.1f}s")
            self._delay_lbl.setVisible(True)
        else:
            self._delay_lbl.setVisible(False)

        # Toggle button
        self._toggle_btn.setText("◉" if item.enabled else "○")
        self._toggle_btn.setToolTip("Disable" if item.enabled else "Enable")
        self._toggle_btn.setStyleSheet(
            f"color: {S.SUCCESS}; background: transparent; border: none;"
            if item.enabled else
            f"color: {S.BORDER}; background: transparent; border: none;"
        )

        # Card opacity via property
        self.setProperty("disabled_item", not item.enabled)
        self.setStyleSheet(self.styleSheet())   # force repaint

    # ── Drag support ──────────────────────────────────────────────────────

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_start = event.pos()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.LeftButton):
            return
        if (event.pos() - self._drag_start).manhattanLength() < 10:
            return
        drag = QDrag(self)
        from PyQt5.QtCore import QMimeData
        mime = QMimeData()
        mime.setText(self.item.id)
        drag.setMimeData(mime)

        # Ghost pixmap
        pix = QPixmap(self.size())
        pix.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pix)
        painter.setOpacity(0.6)
        self.render(painter)
        painter.end()
        drag.setPixmap(pix)
        drag.setHotSpot(event.pos())
        drag.exec_(Qt.MoveAction)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()
            self.setStyleSheet(self.styleSheet() +
                f"#ItemCard {{ border: 1px solid {S.ACCENT}; }}")

    def dragLeaveEvent(self, event):
        self.refresh()

    def dropEvent(self, event):
        self.refresh()
        event.acceptProposedAction()
        # Parent workspace panel handles actual reorder via drop signal
        from PyQt5.QtCore import QEvent
        self.parent().handle_drop(event.mimeData().text(), self.item.id)


# ── Helpers ───────────────────────────────────────────────────────────────

def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    """Convert #RRGGBB to (r,g,b,alpha) string for StyleSheet."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"({r},{g},{b},{alpha})"
