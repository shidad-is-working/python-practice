"""
ui/main_window.py — Primary application window for OneClick Launcher
v2: search/filter, history panel, system tray, sidebar drag-reorder,
    duplicate workspace, settings dialog, per-launch stats.
"""

from __future__ import annotations
import uuid
from pathlib import Path

from PyQt5.QtCore    import Qt, QTimer, pyqtSignal, QMimeData, QPoint
from PyQt5.QtGui     import QKeySequence, QDrag, QPixmap, QPainter, QColor
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QScrollArea, QFrame,
    QProgressBar, QShortcut, QFileDialog,
    QStatusBar, QMenu, QLineEdit, QApplication,
)

from models    import Workspace, LaunchRecord
from storage   import Storage
from launcher  import LaunchManager
import ui.styles as S
from ui.item_card        import ItemCard
from ui.item_dialog      import ItemDialog
from ui.workspace_dialog import WorkspaceDialog
from ui.toast            import show_toast
from ui.history_panel    import HistoryPanel, _human_time
from ui.settings_dialog  import SettingsDialog
from ui.tray             import TrayIcon


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar workspace button (drag-to-reorder)
# ─────────────────────────────────────────────────────────────────────────────

class WorkspaceButton(QFrame):
    clicked  = pyqtSignal(str)
    ctx_menu = pyqtSignal(str, object)
    move_to  = pyqtSignal(str, str)   # from_id → to_id

    def __init__(self, ws: Workspace, selected: bool = False, parent=None):
        super().__init__(parent)
        self.ws        = ws
        self._selected = selected
        self.setObjectName("WorkspaceItem")
        self.setCursor(Qt.PointingHandCursor)
        self.setProperty("selected", selected)
        self.setAcceptDrops(True)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(
            lambda pos: self.ctx_menu.emit(self.ws.id, self.mapToGlobal(pos)))
        self._drag_start: QPoint | None = None
        self._build()

    def _build(self) -> None:
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(8)

        lay.addWidget(self._lbl(self.ws.icon, "font-size:16px;"))

        col = QVBoxLayout(); col.setSpacing(1)
        col.addWidget(self._lbl(self.ws.name, f"font-size:12px; font-weight:600; color:{S.TEXT_DIM};",
                                name="WorkspaceItemName"))
        enabled = len(self.ws.enabled_items); total = len(self.ws.items)
        self._count = self._lbl(f"{enabled}/{total} items",
                                f"font-size:10px; color:{S.TEXT_DIM};",
                                name="WorkspaceItemCount")
        col.addWidget(self._count)
        lay.addLayout(col, stretch=1)

        if self.ws.hotkey:
            lay.addWidget(self._lbl(
                self.ws.hotkey.replace("Ctrl+Shift+", "^"),
                f"font-size:9px; color:{S.TEXT_DIM};"))

        if self.ws.launch_count > 0:
            ct = self._lbl(f"×{self.ws.launch_count}",
                           f"color:{S.ACCENT}; font-size:9px; "
                           f"background:rgba(79,195,247,0.10); border-radius:4px; padding:1px 5px;")
            lay.addWidget(ct)

    @staticmethod
    def _lbl(text: str, style: str = "", name: str = "") -> QLabel:
        l = QLabel(text)
        l.setStyleSheet(("background:transparent; " + style).strip())
        if name:
            l.setObjectName(name)
        return l

    def refresh(self) -> None:
        enabled = len(self.ws.enabled_items); total = len(self.ws.items)
        self._count.setText(f"{enabled}/{total} items")

    def set_selected(self, val: bool) -> None:
        self._selected = val
        self.setProperty("selected", val)
        self.style().unpolish(self); self.style().polish(self)

    # drag
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self._drag_start = e.pos()
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self._drag_start is not None:
            if (e.pos() - self._drag_start).manhattanLength() < 8:
                self.clicked.emit(self.ws.id)
        self._drag_start = None
        super().mouseReleaseEvent(e)

    def mouseMoveEvent(self, e):
        if not (e.buttons() & Qt.LeftButton) or self._drag_start is None: return
        if (e.pos() - self._drag_start).manhattanLength() < 12: return
        drag = QDrag(self)
        mime = QMimeData(); mime.setText(f"ws:{self.ws.id}")
        drag.setMimeData(mime)
        pix = QPixmap(self.size()); pix.fill(QColor(0,0,0,0))
        p = QPainter(pix); p.setOpacity(0.55); self.render(p); p.end()
        drag.setPixmap(pix); drag.setHotSpot(e.pos())
        drag.exec_(Qt.MoveAction)

    def dragEnterEvent(self, e):
        if e.mimeData().hasText() and e.mimeData().text().startswith("ws:"):
            e.acceptProposedAction()
            self.setStyleSheet(self.styleSheet() + f"#WorkspaceItem{{border:1px solid {S.ACCENT};}}")

    def dragLeaveEvent(self, e): self.set_selected(self._selected)

    def dropEvent(self, e):
        self.set_selected(self._selected)
        e.acceptProposedAction()
        self.move_to.emit(e.mimeData().text()[3:], self.ws.id)


# ─────────────────────────────────────────────────────────────────────────────
# Items panel
# ─────────────────────────────────────────────────────────────────────────────

class ItemsPanel(QWidget):
    item_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._ws: Workspace | None = None
        self._cards: dict[str, ItemCard] = {}
        self._filter = ""

        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True); self._scroll.setFrameShape(QFrame.NoFrame)
        self._cont = QWidget(); self._cont.setObjectName("ItemsArea")
        self._vl   = QVBoxLayout(self._cont)
        self._vl.setContentsMargins(24,16,24,24); self._vl.setSpacing(6); self._vl.addStretch()
        self._scroll.setWidget(self._cont); lay.addWidget(self._scroll)

        self._empty = QLabel()
        self._empty.setAlignment(Qt.AlignCenter); self._empty.setWordWrap(True)
        self._empty.setStyleSheet(f"color:{S.TEXT_DIM}; font-size:13px; padding:40px;")

    def set_filter(self, text: str) -> None:
        self._filter = text.lower().strip(); self._rebuild()

    def load_workspace(self, ws: Workspace | None) -> None:
        self._ws = ws; self._filter = ""; self._rebuild()

    def _rebuild(self) -> None:
        for c in self._cards.values():
            self._vl.removeWidget(c); c.deleteLater()
        self._cards.clear()
        idx = self._vl.indexOf(self._empty)
        if idx >= 0: self._vl.removeWidget(self._empty); self._empty.setParent(None)

        if not self._ws:
            self._empty.setText("Select a workspace to get started.")
            self._vl.insertWidget(0, self._empty); return

        items = self._ws.items
        if self._filter:
            items = [i for i in items if
                     self._filter in i.name.lower() or
                     self._filter in i.target.lower() or
                     self._filter in i.item_type.value.lower()]

        if not items:
            self._empty.setText(
                f"No items match  \"{self._filter}\"" if self._filter
                else "No items yet.\nClick  + Add Item  to get started.")
            self._vl.insertWidget(0, self._empty); return

        for i, item in enumerate(items):
            card = ItemCard(item, self._cont)
            card.edit_requested.connect(self._on_edit)
            card.delete_requested.connect(self._on_delete)
            card.toggle_requested.connect(self._on_toggle)
            self._vl.insertWidget(i, card); self._cards[item.id] = card

    def handle_drop(self, from_id: str, to_id: str) -> None:
        if not self._ws or from_id == to_id: return
        items = self._ws.items
        src = next((i for i in items if i.id == from_id), None)
        if not src: return
        items.remove(src)
        to_i = next((i for i,x in enumerate(items) if x.id == to_id), len(items))
        items.insert(to_i, src); self._rebuild(); self.item_changed.emit()

    def _on_edit(self, iid: str) -> None:
        if not self._ws: return
        item = self._ws.get_item(iid)
        dlg  = ItemDialog(self.window(), item)
        if dlg.exec_(): self._rebuild(); self.item_changed.emit()

    def _on_delete(self, iid: str) -> None:
        if not self._ws: return
        self._ws.remove_item(iid); self._rebuild(); self.item_changed.emit()

    def _on_toggle(self, iid: str) -> None:
        if not self._ws: return
        item = self._ws.get_item(iid)
        if item:
            item.enabled = not item.enabled
            if iid in self._cards: self._cards[iid].refresh()
            self.item_changed.emit()


# ─────────────────────────────────────────────────────────────────────────────
# Main Window
# ─────────────────────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._storage  = Storage()
        self._launcher = LaunchManager()
        self._ws_btns: dict[str, WorkspaceButton] = {}
        self._active_id = ""
        self._hist_vis  = False

        self._workspaces, self._active_id = self._storage.load()
        self._settings = self._storage.load_settings()
        self._history  = self._storage.load_history()

        self.setWindowTitle("OneClick Launcher")
        self.setMinimumSize(860, 580)
        self.resize(1080, 680)

        self._build_ui()
        self._setup_tray()
        self._register_hotkeys()

        if self._workspaces:
            self._select(self._active_id or self._workspaces[0].id)
        else:
            self._refresh_sidebar()

        if self._settings.get("start_minimized") and self._tray.is_available():
            self.hide()

        self._save_tmr = QTimer(self)
        self._save_tmr.timeout.connect(self._autosave)
        self._save_tmr.start(60_000)

    # ── Build ─────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        central = QWidget(); self.setCentralWidget(central)
        root = QHBoxLayout(central); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ─ sidebar ─
        sb = QWidget(); sb.setObjectName("Sidebar")
        sbl = QVBoxLayout(sb); sbl.setContentsMargins(0,0,0,0); sbl.setSpacing(0)

        hdr = QWidget()
        hl  = QHBoxLayout(hdr); hl.setContentsMargins(16,18,12,12); hl.setSpacing(6)
        col = QVBoxLayout(); col.setSpacing(1)
        b   = QLabel("⚡ ONECLICK")
        b.setStyleSheet(f"font-size:14px;font-weight:bold;color:{S.ACCENT};letter-spacing:1.5px;background:transparent;")
        col.addWidget(b)
        s = QLabel("LAUNCHER")
        s.setStyleSheet(f"font-size:9px;color:{S.TEXT_DIM};letter-spacing:3px;background:transparent;")
        col.addWidget(s)
        hl.addLayout(col, stretch=1)

        for icon, tip, cb in [("⚙", "Settings", self._open_settings),
                               ("⋯", "Import / Export", self._show_io_menu)]:
            btn = QPushButton(icon); btn.setObjectName("BtnIcon")
            btn.setFixedSize(28, 28); btn.setToolTip(tip); btn.clicked.connect(cb)
            hl.addWidget(btn)
        sbl.addWidget(hdr)

        d = QFrame(); d.setFrameShape(QFrame.HLine); d.setStyleSheet(f"color:{S.BORDER};")
        sbl.addWidget(d)

        sc = QScrollArea(); sc.setFrameShape(QFrame.NoFrame); sc.setWidgetResizable(True)
        self._wsl_w = QWidget(); self._wsl_w.setObjectName("WorkspaceList")
        self._wsl   = QVBoxLayout(self._wsl_w)
        self._wsl.setContentsMargins(8,8,8,8); self._wsl.setSpacing(2); self._wsl.addStretch()
        sc.setWidget(self._wsl_w); sbl.addWidget(sc, stretch=1)

        nb = QPushButton("＋  New Workspace"); nb.setObjectName("BtnCreateWorkspace")
        nb.clicked.connect(self._create_ws); sbl.addWidget(nb); sbl.addSpacing(8)
        root.addWidget(sb)

        # ─ main ─
        mp  = QWidget(); mp.setObjectName("MainPanel")
        mpl = QVBoxLayout(mp); mpl.setContentsMargins(0,0,0,0); mpl.setSpacing(0)

        ph  = QWidget(); ph.setObjectName("PanelHeader")
        phl = QVBoxLayout(ph); phl.setContentsMargins(28,18,24,16); phl.setSpacing(10)

        # title row
        tr = QHBoxLayout()
        self._title = QLabel("Select a workspace"); self._title.setObjectName("WorkspaceTitle")
        tr.addWidget(self._title)
        self._hk_lbl = QLabel(); self._hk_lbl.setObjectName("WorkspaceHotkey"); self._hk_lbl.hide()
        tr.addWidget(self._hk_lbl)
        tr.addStretch()

        for attr, icon, tip, cb in [
            ("_btn_edit",  "✏", "Edit workspace",      self._edit_ws),
            ("_btn_dup",   "⧉", "Duplicate workspace", self._dup_ws),
        ]:
            btn = QPushButton(icon); btn.setObjectName("BtnIcon")
            btn.setFixedSize(30,30); btn.setToolTip(tip); btn.clicked.connect(cb); btn.hide()
            setattr(self, attr, btn); tr.addWidget(btn)

        self._btn_del = QPushButton("🗑"); self._btn_del.setObjectName("BtnDanger")
        self._btn_del.setFixedSize(30,30); self._btn_del.setToolTip("Delete workspace")
        self._btn_del.clicked.connect(self._del_ws); self._btn_del.hide()
        tr.addWidget(self._btn_del)
        phl.addLayout(tr)

        # action row
        ar = QHBoxLayout(); ar.setSpacing(10)
        self._add_btn = QPushButton("＋  Add Item"); self._add_btn.setObjectName("BtnPrimary")
        self._add_btn.clicked.connect(self._add_item); self._add_btn.setEnabled(False)
        ar.addWidget(self._add_btn)

        self._search = QLineEdit(); self._search.setPlaceholderText("🔍  Filter items…")
        self._search.setFixedWidth(200); self._search.setEnabled(False)
        self._search.setStyleSheet(f"""
            QLineEdit {{
                background:{S.SURFACE2}; border:1px solid {S.BORDER}; border-radius:6px;
                padding:6px 10px; font-size:11px; color:{S.TEXT_DIM};
            }}
            QLineEdit:focus {{ border-color:{S.ACCENT}; color:{S.TEXT_DIM}; }}
        """)
        self._search.textChanged.connect(lambda t: self._items_panel.set_filter(t))
        ar.addWidget(self._search)
        ar.addStretch()

        self._hist_btn = QPushButton("📋  History"); self._hist_btn.setObjectName("BtnSecondary")
        self._hist_btn.setCheckable(True); self._hist_btn.clicked.connect(self._toggle_hist)
        ar.addWidget(self._hist_btn)

        self._pbar = QProgressBar(); self._pbar.setFixedWidth(140); self._pbar.setFixedHeight(6)
        self._pbar.hide(); ar.addWidget(self._pbar)

        self._launch_btn = QPushButton("⚡  Launch All"); self._launch_btn.setObjectName("BtnLaunch")
        self._launch_btn.clicked.connect(self._launch); self._launch_btn.setEnabled(False)
        ar.addWidget(self._launch_btn)
        phl.addLayout(ar); mpl.addWidget(ph)

        # content
        cr = QHBoxLayout(); cr.setContentsMargins(0,0,0,0); cr.setSpacing(0)
        self._items_panel = ItemsPanel(); self._items_panel.item_changed.connect(self._on_item_changed)
        cr.addWidget(self._items_panel, stretch=1)
        self._hist_panel = HistoryPanel(); self._hist_panel.clear_requested.connect(self._clear_hist)
        self._hist_panel.hide(); cr.addWidget(self._hist_panel)
        mpl.addLayout(cr, stretch=1)
        root.addWidget(mp, stretch=1)

        self._status_lbl = QLabel("Ready  •  OneClick Launcher")
        sb_bar = QStatusBar(); self.setStatusBar(sb_bar); sb_bar.addWidget(self._status_lbl)

    # ── Tray ──────────────────────────────────────────────────────────────

    def _setup_tray(self) -> None:
        self._tray = TrayIcon(self)
        self._tray.set_workspaces(self._workspaces)
        self._tray.show_window_requested.connect(self._restore)
        self._tray.quit_requested.connect(QApplication.quit)
        self._tray.launch_workspace.connect(self._tray_launch)
        if self._tray.is_available(): self._tray.show()

    def _restore(self) -> None:
        self.showNormal(); self.raise_(); self.activateWindow()

    def _tray_launch(self, ws_id: str) -> None:
        ws = self._find(ws_id)
        if ws: self._select(ws_id); self._restore(); self._launch()

    # ── Sidebar ───────────────────────────────────────────────────────────

    def _refresh_sidebar(self) -> None:
        while self._wsl.count() > 1:
            item = self._wsl.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        self._ws_btns.clear()
        for ws in self._workspaces:
            btn = self._make_btn(ws)
            self._wsl.insertWidget(self._wsl.count()-1, btn)
            self._ws_btns[ws.id] = btn
        self._tray.set_workspaces(self._workspaces)

    def _make_btn(self, ws: Workspace) -> WorkspaceButton:
        btn = WorkspaceButton(ws, selected=(ws.id == self._active_id))
        btn.clicked.connect(self._select)
        btn.ctx_menu.connect(self._ctx_menu)
        btn.move_to.connect(self._sidebar_reorder)
        return btn

    def _sidebar_reorder(self, from_id: str, to_id: str) -> None:
        src = self._find(from_id)
        if not src or from_id == to_id: return
        self._workspaces.remove(src)
        to_i = next((i for i,w in enumerate(self._workspaces) if w.id==to_id), len(self._workspaces))
        self._workspaces.insert(to_i, src)
        self._refresh_sidebar(); self._autosave()

    # ── Selection ─────────────────────────────────────────────────────────

    def _select(self, ws_id: str) -> None:
        ws = self._find(ws_id)
        if not ws: return
        self._active_id = ws_id
        for bid, btn in self._ws_btns.items(): btn.set_selected(bid == ws_id)

        self._title.setText(f"{ws.icon}  {ws.name}")
        if ws.hotkey: self._hk_lbl.setText(ws.hotkey); self._hk_lbl.show()
        else: self._hk_lbl.hide()

        for w in [self._btn_edit, self._btn_dup, self._btn_del]: w.show()
        self._add_btn.setEnabled(True); self._search.setEnabled(True)
        self._search.clear(); self._launch_btn.setEnabled(bool(ws.enabled_items))
        self._items_panel.load_workspace(ws)

        last = _human_time(ws.last_launched_dt) if ws.last_launched_dt else "never"
        self._status(f"{ws.name}  •  {len(ws.enabled_items)}/{len(ws.items)} items  •  Last: {last}")

    # ── History ───────────────────────────────────────────────────────────

    def _toggle_hist(self) -> None:
        self._hist_vis = not self._hist_vis
        if self._hist_vis:
            self._history = self._storage.load_history()
            self._hist_panel.load(self._history, self._workspaces)
            self._hist_panel.show(); self._hist_btn.setText("✕  History")
        else:
            self._hist_panel.hide(); self._hist_btn.setText("📋  History")

    def _clear_hist(self) -> None:
        self._storage.clear_history(); self._history = []
        self._hist_panel.load([], self._workspaces)
        show_toast(self, "Launch history cleared", "info")

    # ── Items ─────────────────────────────────────────────────────────────

    def _add_item(self) -> None:
        ws = self._active_ws()
        if not ws: return
        dlg = ItemDialog(self)
        if dlg.exec_():
            item = dlg.result_item
            if item:
                ws.add_item(item); self._items_panel.load_workspace(ws); self._on_item_changed()

    # ── Workspaces ────────────────────────────────────────────────────────

    def _create_ws(self) -> None:
        dlg = WorkspaceDialog(self)
        if dlg.exec_():
            ws = dlg.result_workspace
            if ws: self._workspaces.append(ws); self._refresh_sidebar(); self._select(ws.id); self._autosave()

    def _edit_ws(self) -> None:
        ws = self._active_ws()
        if not ws: return
        dlg = WorkspaceDialog(self, ws)
        if dlg.exec_(): self._refresh_sidebar(); self._select(ws.id); self._autosave()

    def _dup_ws(self) -> None:
        ws = self._active_ws()
        if not ws: return
        raw = ws.to_dict()
        raw["id"] = str(uuid.uuid4()); raw["name"] = ws.name + " (copy)"
        raw["launch_count"] = 0; raw["last_launched"] = ""
        for itd in raw.get("items", []): itd["id"] = str(uuid.uuid4())
        new_ws = Workspace.from_dict(raw)
        self._workspaces.append(new_ws); self._refresh_sidebar(); self._select(new_ws.id)
        self._autosave(); show_toast(self, f"Duplicated '{ws.name}'", "success")

    def _del_ws(self) -> None:
        ws = self._active_ws()
        if not ws: return
        self._workspaces = [w for w in self._workspaces if w.id != ws.id]
        self._refresh_sidebar()
        if self._workspaces:
            self._select(self._workspaces[0].id)
        else:
            self._title.setText("No workspaces")
            for w in [self._btn_edit, self._btn_dup, self._btn_del]: w.hide()
            self._add_btn.setEnabled(False); self._search.setEnabled(False)
            self._launch_btn.setEnabled(False); self._items_panel.load_workspace(None)
        self._autosave(); show_toast(self, f"Deleted '{ws.name}'", "warning")

    def _ctx_menu(self, ws_id: str, pos) -> None:
        menu = self._mk_menu()
        ea = menu.addAction("✏  Edit"); da = menu.addAction("⧉  Duplicate")
        xa = menu.addAction("⬆  Export"); menu.addSeparator(); ra = menu.addAction("🗑  Delete")
        act = menu.exec_(pos)
        if act == ea: self._select(ws_id); self._edit_ws()
        elif act == da: self._select(ws_id); self._dup_ws()
        elif act == xa: self._export_ws(ws_id)
        elif act == ra: self._select(ws_id); self._del_ws()

    # ── Launch ────────────────────────────────────────────────────────────

    def _launch(self) -> None:
        ws = self._active_ws()
        if not ws or not ws.enabled_items: return
        self._launch_btn.setEnabled(False)
        self._pbar.setMaximum(len(ws.enabled_items)); self._pbar.setValue(0); self._pbar.show()
        self._status(f"Launching {ws.name}…")

        def on_item(iid, ok, msg): self._status(f"{'✓' if ok else '✕'} {msg}")
        def on_prog(cur, tot): self._pbar.setValue(cur)
        def on_done(success, fail):
            self._pbar.hide(); self._launch_btn.setEnabled(True)
            ws.record_launch()
            rec = LaunchRecord(workspace_id=ws.id, workspace_name=ws.name, success=success, failed=fail)
            self._storage.append_history(rec)
            self._history = self._storage.load_history()
            if self._hist_vis: self._hist_panel.load(self._history, self._workspaces)

            # Rebuild sidebar btn to show updated launch_count
            if ws.id in self._ws_btns:
                old = self._ws_btns.pop(ws.id)
                idx = self._wsl.indexOf(old); old.deleteLater()
                btn = self._make_btn(ws); btn.set_selected(True)
                self._wsl.insertWidget(idx, btn); self._ws_btns[ws.id] = btn

            msg  = f"✓ Launched {success} item(s)" + (f"  •  {fail} failed" if fail else "")
            kind = "success" if not fail else "warning"
            show_toast(self, msg, kind)
            if self._settings.get("show_notifications") and self._tray.is_available():
                self._tray.notify("OneClick Launcher", f"{ws.name}: {msg}")
            self._status(msg); self._autosave()

        self._launcher.launch_workspace(ws, on_item=on_item, on_done=on_done, on_progress=on_prog)

    # ── Settings ──────────────────────────────────────────────────────────

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self, self._settings)
        if dlg.exec_():
            new = dlg.result_settings
            if new: self._settings = new; self._storage.save_settings(new); show_toast(self, "Settings saved", "info")

    # ── Hotkeys ───────────────────────────────────────────────────────────

    def _register_hotkeys(self) -> None:
        self._shortcuts: list[QShortcut] = []
        for ws in self._workspaces:
            if ws.hotkey:
                try:
                    sc = QShortcut(QKeySequence(ws.hotkey), self)
                    sc.activated.connect(lambda w=ws: (self._select(w.id), self._launch()))
                    self._shortcuts.append(sc)
                except Exception:
                    pass

    # ── Import / Export ───────────────────────────────────────────────────

    def _show_io_menu(self) -> None:
        menu = self._mk_menu()
        ia = menu.addAction("⬇  Import Workspace"); ea = menu.addAction("⬆  Export Current")
        act = menu.exec_(self.mapToGlobal(self.sender().pos()))
        if act == ia: self._import_ws()
        elif act == ea: self._export_ws(self._active_id)

    def _import_ws(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import Workspace", "", "JSON Files (*.json)")
        if not path: return
        ws = self._storage.import_workspace(Path(path))
        if ws:
            self._workspaces.append(ws); self._refresh_sidebar(); self._select(ws.id)
            self._autosave(); show_toast(self, f"Imported '{ws.name}'", "success")
        else: show_toast(self, "Import failed — invalid file", "error")

    def _export_ws(self, ws_id: str) -> None:
        ws = self._find(ws_id)
        if not ws: return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Workspace", f"{ws.name.replace(' ','_')}.json", "JSON Files (*.json)")
        if not path: return
        self._storage.export_workspace(ws, Path(path)); show_toast(self, f"Exported '{ws.name}'", "success")

    # ── Persistence ───────────────────────────────────────────────────────

    def _autosave(self) -> None: self._storage.save(self._workspaces, self._active_id)

    def _on_item_changed(self) -> None:
        ws = self._active_ws()
        if ws:
            self._launch_btn.setEnabled(bool(ws.enabled_items))
            if ws.id in self._ws_btns: self._ws_btns[ws.id].refresh()
        self._autosave()

    # ── Close ─────────────────────────────────────────────────────────────

    def closeEvent(self, e) -> None:
        if self._settings.get("minimize_to_tray") and self._tray.is_available():
            e.ignore(); self.hide()
            self._tray.notify("OneClick Launcher", "Running in the system tray. Double-click to restore.")
        else:
            self._autosave(); e.accept()

    # ── Helpers ───────────────────────────────────────────────────────────

    def _active_ws(self) -> Workspace | None: return self._find(self._active_id)
    def _find(self, ws_id: str) -> Workspace | None:
        return next((w for w in self._workspaces if w.id == ws_id), None)
    def _status(self, text: str) -> None: self._status_lbl.setText(text)

    def _mk_menu(self) -> QMenu:
        m = QMenu(self)
        m.setStyleSheet(f"""
            QMenu {{background:{S.SURFACE2};border:1px solid {S.BORDER};border-radius:8px;
                    padding:6px;color:{S.TEXT_DIM};font-size:12px;font-family:JetBrains Mono,monospace;}}
            QMenu::item {{padding:7px 20px;border-radius:5px;}}
            QMenu::item:selected {{background:{S.SURFACE};color:{S.ACCENT};}}
            QMenu::separator {{height:1px;background:{S.BORDER};margin:4px 8px;}}
        """)
        return m
