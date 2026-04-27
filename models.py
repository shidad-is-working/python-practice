"""
models.py — Core data models for OneClick Launcher
Defines LaunchItem and Workspace as clean Python dataclasses.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class ItemType(Enum):
    APPLICATION = "application"
    WEBSITE     = "website"
    FILE        = "file"
    FOLDER      = "folder"
    SCRIPT      = "script"


ITEM_TYPE_ICONS = {
    ItemType.APPLICATION: "🚀",
    ItemType.WEBSITE:     "🌐",
    ItemType.FILE:        "📄",
    ItemType.FOLDER:      "📁",
    ItemType.SCRIPT:      "⚡",
}

ITEM_TYPE_COLORS = {
    ItemType.APPLICATION: "#4FC3F7",
    ItemType.WEBSITE:     "#81C784",
    ItemType.FILE:        "#FFB74D",
    ItemType.FOLDER:      "#CE93D8",
    ItemType.SCRIPT:      "#F06292",
}


@dataclass
class LaunchItem:
    """A single launchable unit inside a workspace."""

    name:        str
    item_type:   ItemType
    target:      str                   # path, URL, or script content
    enabled:     bool        = True
    delay_sec:   float       = 0.0     # timer-launch delay
    args:        str         = ""      # extra CLI arguments
    id:          str         = field(default_factory=lambda: str(uuid.uuid4()))

    # ── Serialization ──────────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id":        self.id,
            "name":      self.name,
            "item_type": self.item_type.value,
            "target":    self.target,
            "enabled":   self.enabled,
            "delay_sec": self.delay_sec,
            "args":      self.args,
        }

    @classmethod
    def from_dict(cls, d: dict) -> LaunchItem:
        return cls(
            id        = d.get("id", str(uuid.uuid4())),
            name      = d["name"],
            item_type = ItemType(d["item_type"]),
            target    = d["target"],
            enabled   = d.get("enabled", True),
            delay_sec = d.get("delay_sec", 0.0),
            args      = d.get("args", ""),
        )

    @property
    def icon(self) -> str:
        return ITEM_TYPE_ICONS[self.item_type]

    @property
    def color(self) -> str:
        return ITEM_TYPE_COLORS[self.item_type]


@dataclass
class LaunchRecord:
    """A single entry in the launch history log."""
    workspace_id:   str
    workspace_name: str
    timestamp:      str   = field(default_factory=lambda: datetime.now().isoformat())
    success:        int   = 0
    failed:         int   = 0

    def to_dict(self) -> dict:
        return {
            "workspace_id":   self.workspace_id,
            "workspace_name": self.workspace_name,
            "timestamp":      self.timestamp,
            "success":        self.success,
            "failed":         self.failed,
        }

    @classmethod
    def from_dict(cls, d: dict) -> LaunchRecord:
        return cls(**d)

    @property
    def dt(self) -> datetime:
        try:
            return datetime.fromisoformat(self.timestamp)
        except Exception:
            return datetime.now()


@dataclass
class Workspace:
    """A named collection of launch items with an optional hotkey."""

    name:         str
    items:        list[LaunchItem] = field(default_factory=list)
    hotkey:       str              = ""        # e.g. "Ctrl+Shift+1"
    icon:         str              = "🗂️"
    color:        str              = ""        # optional accent colour
    id:           str              = field(default_factory=lambda: str(uuid.uuid4()))
    launch_count: int              = 0
    last_launched: str             = ""        # ISO datetime string

    # ── Serialization ──────────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id":           self.id,
            "name":         self.name,
            "icon":         self.icon,
            "color":        self.color,
            "hotkey":       self.hotkey,
            "launch_count": self.launch_count,
            "last_launched": self.last_launched,
            "items":        [i.to_dict() for i in self.items],
        }

    @classmethod
    def from_dict(cls, d: dict) -> Workspace:
        return cls(
            id           = d.get("id", str(uuid.uuid4())),
            name         = d["name"],
            icon         = d.get("icon", "🗂️"),
            color        = d.get("color", ""),
            hotkey       = d.get("hotkey", ""),
            launch_count = d.get("launch_count", 0),
            last_launched = d.get("last_launched", ""),
            items        = [LaunchItem.from_dict(i) for i in d.get("items", [])],
        )

    @property
    def enabled_items(self) -> list[LaunchItem]:
        return [i for i in self.items if i.enabled]

    def add_item(self, item: LaunchItem) -> None:
        self.items.append(item)

    def remove_item(self, item_id: str) -> None:
        self.items = [i for i in self.items if i.id != item_id]

    def get_item(self, item_id: str) -> Optional[LaunchItem]:
        return next((i for i in self.items if i.id == item_id), None)

    def record_launch(self) -> None:
        self.launch_count  += 1
        self.last_launched  = datetime.now().isoformat()

    @property
    def last_launched_dt(self) -> Optional[datetime]:
        if not self.last_launched:
            return None
        try:
            return datetime.fromisoformat(self.last_launched)
        except Exception:
            return None
