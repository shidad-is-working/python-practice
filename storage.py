"""
storage.py — JSON-based persistence for OneClick Launcher
Handles save/load, import/export, settings, and launch history.
"""

from __future__ import annotations
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from models import Workspace, LaunchRecord

# Store data alongside the script (or in user's home dir)
DATA_DIR      = Path.home() / ".oneclick_launcher"
DATA_FILE     = DATA_DIR / "data.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
HISTORY_FILE  = DATA_DIR / "history.json"

DEFAULT_SETTINGS = {
    "minimize_to_tray": True,
    "start_minimized":  False,
    "show_notifications": True,
    "theme": "dark",
    "launch_sound": False,
}


class Storage:
    """JSON file storage with atomic writes, settings, and history."""

    def __init__(self, path: Path = DATA_FILE):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    # ── Workspaces ─────────────────────────────────────────────────────────

    def load(self) -> tuple[list[Workspace], str]:
        """Return (workspaces, last_workspace_id)."""
        if not self.path.exists():
            return self._default_data()

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            workspaces = [Workspace.from_dict(w) for w in raw.get("workspaces", [])]
            last_id    = raw.get("last_workspace_id", "")
            return workspaces, last_id
        except Exception as exc:
            print(f"[Storage] Load error: {exc} — returning defaults")
            return self._default_data()

    def save(self, workspaces: list[Workspace], last_workspace_id: str = "") -> None:
        """Persist workspaces to disk (atomic write via temp file)."""
        payload = {
            "version":           2,
            "last_saved":        datetime.now().isoformat(),
            "last_workspace_id": last_workspace_id,
            "workspaces":        [w.to_dict() for w in workspaces],
        }
        self._atomic_write(self.path, payload)

    def export_workspace(self, workspace: Workspace, dest: Path) -> None:
        dest.write_text(
            json.dumps({"workspace": workspace.to_dict()}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def import_workspace(self, src: Path) -> Optional[Workspace]:
        try:
            raw  = json.loads(src.read_text(encoding="utf-8"))
            data = raw.get("workspace") or raw
            return Workspace.from_dict(data)
        except Exception as exc:
            print(f"[Storage] Import error: {exc}")
            return None

    # ── Settings ───────────────────────────────────────────────────────────

    def load_settings(self) -> dict:
        settings_path = SETTINGS_FILE
        if not settings_path.exists():
            return dict(DEFAULT_SETTINGS)
        try:
            raw = json.loads(settings_path.read_text(encoding="utf-8"))
            merged = dict(DEFAULT_SETTINGS)
            merged.update(raw)
            return merged
        except Exception:
            return dict(DEFAULT_SETTINGS)

    def save_settings(self, settings: dict) -> None:
        self._atomic_write(SETTINGS_FILE, settings)

    # ── Launch History ─────────────────────────────────────────────────────

    def load_history(self, limit: int = 100) -> list[LaunchRecord]:
        if not HISTORY_FILE.exists():
            return []
        try:
            raw = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            records = [LaunchRecord.from_dict(r) for r in raw.get("records", [])]
            return records[-limit:]
        except Exception:
            return []

    def append_history(self, record: LaunchRecord) -> None:
        records = self.load_history(limit=500)
        records.append(record)
        # Keep last 200 entries
        records = records[-200:]
        self._atomic_write(HISTORY_FILE, {"records": [r.to_dict() for r in records]})

    def clear_history(self) -> None:
        if HISTORY_FILE.exists():
            HISTORY_FILE.unlink()

    # ── Internals ──────────────────────────────────────────────────────────

    @staticmethod
    def _atomic_write(path: Path, data: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)

    @staticmethod
    def _default_data() -> tuple[list[Workspace], str]:
        """Seed with a couple of example workspaces on first run."""
        from models import LaunchItem, ItemType

        work = Workspace(name="🏢 Work Mode", icon="🏢", hotkey="Ctrl+Shift+1")
        work.add_item(LaunchItem("VS Code",   ItemType.APPLICATION, "code",               delay_sec=0))
        work.add_item(LaunchItem("Gmail",     ItemType.WEBSITE,     "https://gmail.com",  delay_sec=1))
        work.add_item(LaunchItem("Slack",     ItemType.APPLICATION, "slack",              delay_sec=2))

        study = Workspace(name="📚 Study Mode", icon="📚", hotkey="Ctrl+Shift+2")
        study.add_item(LaunchItem("Browser",  ItemType.APPLICATION, "google-chrome",      delay_sec=0))
        study.add_item(LaunchItem("Notes",    ItemType.WEBSITE,     "https://notion.so",  delay_sec=1))

        return [work, study], work.id
