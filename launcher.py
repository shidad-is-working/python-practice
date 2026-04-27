"""
launcher.py — Launch engine for OneClick Launcher
Handles opening apps, URLs, files, folders, and scripts
with per-item delay support using QThread workers.
"""

from __future__ import annotations
import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from typing import Callable

from PyQt5.QtCore import QObject, QThread, pyqtSignal

from models import ItemType, LaunchItem, Workspace


class LaunchWorker(QObject):
    """Runs in a background thread; emits signals as items launch."""

    item_launched  = pyqtSignal(str, bool, str)   # (item_id, success, message)
    all_done       = pyqtSignal(int, int)          # (success_count, fail_count)
    progress       = pyqtSignal(int, int)          # (current, total)

    def __init__(self, items: list[LaunchItem]):
        super().__init__()
        self.items     = items
        self._abort    = False

    def abort(self) -> None:
        self._abort = True

    def run(self) -> None:
        success = fail = 0
        total   = len(self.items)

        # Sort by delay so shortest delays fire first
        sorted_items = sorted(self.items, key=lambda i: i.delay_sec)
        launch_start = time.monotonic()

        for idx, item in enumerate(sorted_items):
            if self._abort:
                break

            # Wait until item's scheduled time
            target_t = launch_start + item.delay_sec
            wait     = target_t - time.monotonic()
            if wait > 0:
                time.sleep(wait)

            ok, msg = _launch_item(item)
            if ok:
                success += 1
            else:
                fail += 1

            self.item_launched.emit(item.id, ok, msg)
            self.progress.emit(idx + 1, total)

        self.all_done.emit(success, fail)


class LaunchManager:
    """Manages launch threads; keeps references to avoid GC."""

    def __init__(self):
        self._threads: list[tuple[QThread, LaunchWorker]] = []

    def launch_workspace(
        self,
        workspace: Workspace,
        on_item:   Callable[[str, bool, str], None] | None = None,
        on_done:   Callable[[int, int], None]        | None = None,
        on_progress: Callable[[int, int], None]      | None = None,
    ) -> None:
        items = workspace.enabled_items
        if not items:
            if on_done:
                on_done(0, 0)
            return

        thread = QThread()
        worker = LaunchWorker(items)
        worker.moveToThread(thread)

        thread.started.connect(worker.run)

        if on_item:
            worker.item_launched.connect(on_item)
        if on_done:
            worker.all_done.connect(on_done)
        if on_progress:
            worker.progress.connect(on_progress)

        # Cleanup on finish
        worker.all_done.connect(thread.quit)
        thread.finished.connect(lambda: self._cleanup(thread))

        self._threads.append((thread, worker))
        thread.start()

    def _cleanup(self, thread: QThread) -> None:
        self._threads = [(t, w) for t, w in self._threads if t is not thread]


# ── Low-level launchers ────────────────────────────────────────────────────

def _launch_item(item: LaunchItem) -> tuple[bool, str]:
    """Dispatch to the correct opener. Returns (success, message)."""
    try:
        match item.item_type:
            case ItemType.WEBSITE:
                return _open_url(item.target)
            case ItemType.FOLDER:
                return _open_folder(item.target)
            case ItemType.FILE:
                return _open_file(item.target)
            case ItemType.SCRIPT:
                return _run_script(item.target, item.args)
            case ItemType.APPLICATION:
                return _open_app(item.target, item.args)
    except Exception as exc:
        return False, str(exc)


def _open_url(url: str) -> tuple[bool, str]:
    if not url.startswith(("http://", "https://", "ftp://")):
        url = "https://" + url
    webbrowser.open(url)
    return True, f"Opened {url}"


def _open_folder(path: str) -> tuple[bool, str]:
    p = Path(path).expanduser()
    if not p.exists():
        return False, f"Folder not found: {path}"
    _xdg_open(str(p))
    return True, f"Opened folder {path}"


def _open_file(path: str) -> tuple[bool, str]:
    p = Path(path).expanduser()
    if not p.exists():
        return False, f"File not found: {path}"
    _xdg_open(str(p))
    return True, f"Opened file {path}"


def _open_app(cmd: str, args: str) -> tuple[bool, str]:
    full = f"{cmd} {args}".strip()
    subprocess.Popen(full, shell=True,
                     stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL)
    return True, f"Launched {cmd}"


def _run_script(target: str, args: str) -> tuple[bool, str]:
    """Execute a script file or inline script content."""
    p = Path(target).expanduser()
    if p.exists():
        ext = p.suffix.lower()
        if ext == ".py":
            cmd = [sys.executable, str(p)] + args.split()
        elif ext in (".bat", ".cmd"):
            cmd = ["cmd", "/c", str(p)] + args.split()
        elif ext == ".sh":
            cmd = ["bash", str(p)] + args.split()
        else:
            cmd = [str(p)] + args.split()
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, f"Ran script {p.name}"
    else:
        # Treat target as inline Python
        subprocess.Popen([sys.executable, "-c", target],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        return True, "Ran inline script"


def _xdg_open(path: str) -> None:
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])
