"""
ui/history_panel.py — Slide-in launch history & stats panel
Shows recent launches, per-workspace counts, and a clear button.
"""

from __future__ import annotations
from datetime import datetime, timezone

from PyQt5.QtCore    import Qt, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QSizePolicy,
)

from models import LaunchRecord, Workspace
import ui.styles as S


def _human_time(dt: datetime) -> str:
    """'just now', '3 min ago', 'yesterday', etc."""
    now  = datetime.now()
    diff = now - dt
    secs = int(diff.total_seconds())
    if secs < 60:
        return "just now"
    elif secs < 3600:
        return f"{secs // 60}m ago"
    elif secs < 86400:
        return f"{secs // 3600}h ago"
    elif secs < 172800:
        return "yesterday"
    else:
        return dt.strftime("%b %d")


class HistoryRow(QFrame):
    def __init__(self, record: LaunchRecord, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: {S.SURFACE2};
                border-radius: 8px;
                border: 1px solid {S.BORDER};
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        # Status dot
        ok_all = record.failed == 0
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {S.SUCCESS if ok_all else S.WARNING}; font-size: 8px; background: transparent;")
        layout.addWidget(dot)

        # Workspace name
        name_lbl = QLabel(record.workspace_name)
        name_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {S.TEXT_DIM}; background: transparent;")
        layout.addWidget(name_lbl, stretch=1)

        # Counts
        counts = QLabel(f"✓{record.success}  ✕{record.failed}")
        counts.setStyleSheet(f"font-size: 10px; color: {S.BORDER}; background: transparent;")
        layout.addWidget(counts)

        # Time
        time_lbl = QLabel(_human_time(record.dt))
        time_lbl.setStyleSheet(f"font-size: 10px; color: {S.TEXT_DIM}; background: transparent;")
        time_lbl.setMinimumWidth(56)
        time_lbl.setAlignment(Qt.AlignRight)
        layout.addWidget(time_lbl)


class StatsBar(QFrame):
    """Three summary stats at the top of the history panel."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: {S.SURFACE2};
                border-radius: 10px;
                border: 1px solid {S.BORDER};
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._stat_widgets: list[tuple[QLabel, QLabel]] = []
        labels = ["Total Launches", "Workspaces", "This Week"]
        for i, label in enumerate(labels):
            cell = QWidget()
            cell_l = QVBoxLayout(cell)
            cell_l.setContentsMargins(16, 12, 16, 12)
            cell_l.setSpacing(2)
            cell_l.setAlignment(Qt.AlignCenter)

            val_lbl = QLabel("0")
            val_lbl.setAlignment(Qt.AlignCenter)
            val_lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {S.ACCENT}; background: transparent;")
            cell_l.addWidget(val_lbl)

            key_lbl = QLabel(label)
            key_lbl.setAlignment(Qt.AlignCenter)
            key_lbl.setStyleSheet(f"font-size: 9px; color: {S.TEXT_DIM}; letter-spacing: 0.5px; background: transparent;")
            cell_l.addWidget(key_lbl)

            self._stat_widgets.append((val_lbl, key_lbl))
            layout.addWidget(cell, stretch=1)

            if i < len(labels) - 1:
                div = QFrame()
                div.setFrameShape(QFrame.VLine)
                div.setStyleSheet(f"color: {S.BORDER};")
                layout.addWidget(div)

    def update_stats(self, records: list[LaunchRecord], workspaces: list[Workspace]) -> None:
        total  = sum(ws.launch_count for ws in workspaces)
        ws_ct  = len(workspaces)
        now    = datetime.now()
        weekly = sum(
            1 for r in records
            if (now - r.dt).total_seconds() < 604800   # 7 days
        )
        vals = [total, ws_ct, weekly]
        for (v_lbl, _), val in zip(self._stat_widgets, vals):
            v_lbl.setText(str(val))


class HistoryPanel(QWidget):
    """Slide-in right panel showing recent launches."""

    clear_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(320)
        self.setStyleSheet(f"""
            QWidget {{
                background: {S.SURFACE};
                border-left: 1px solid {S.BORDER};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(14)

        # Header
        hdr_row = QHBoxLayout()
        title = QLabel("LAUNCH HISTORY")
        title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {S.ACCENT}; letter-spacing: 2px; background: transparent;")
        hdr_row.addWidget(title)
        hdr_row.addStretch()

        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("BtnSecondary")
        clear_btn.setFixedHeight(26)
        clear_btn.clicked.connect(self.clear_requested)
        hdr_row.addWidget(clear_btn)
        layout.addLayout(hdr_row)

        # Stats
        self._stats_bar = StatsBar()
        layout.addWidget(self._stats_bar)

        # Records list
        records_lbl = QLabel("RECENT")
        records_lbl.setStyleSheet(f"font-size: 9px; color: {S.TEXT_DIM}; letter-spacing: 1.5px; background: transparent;")
        layout.addWidget(records_lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        self._list_widget = QWidget()
        self._list_layout = QVBoxLayout(self._list_widget)
        self._list_layout.setContentsMargins(0, 0, 0, 0)
        self._list_layout.setSpacing(5)
        self._list_layout.addStretch()

        scroll.setWidget(self._list_widget)
        layout.addWidget(scroll, stretch=1)

        self._empty_lbl = QLabel("No launches yet.")
        self._empty_lbl.setAlignment(Qt.AlignCenter)
        self._empty_lbl.setStyleSheet(f"color: {S.TEXT_DIM}; font-size: 12px; background: transparent;")

    def load(self, records: list[LaunchRecord], workspaces: list[Workspace]) -> None:
        # Clear list
        while self._list_layout.count() > 1:
            item = self._list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._stats_bar.update_stats(records, workspaces)

        if not records:
            self._list_layout.insertWidget(0, self._empty_lbl)
            return

        # Remove empty label if present
        idx = self._list_layout.indexOf(self._empty_lbl)
        if idx >= 0:
            self._list_layout.removeWidget(self._empty_lbl)
            self._empty_lbl.setParent(None)

        for i, rec in enumerate(reversed(records[-40:])):
            row = HistoryRow(rec)
            self._list_layout.insertWidget(i, row)
