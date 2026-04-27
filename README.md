# ⚡ OneClick Launcher

A modern desktop productivity tool that lets you launch all your apps, websites, files, and scripts with a single click — organized into themed workspaces.

---

## 📸 Features

| Feature | Details |
|---|---|
| **Workspaces** | Create unlimited workspaces (Work, Study, Gaming…) |
| **Item Types** | Applications, Websites, Files, Folders, Scripts |
| **One-Click Launch** | Launch entire workspace simultaneously |
| **Timer Launch** | Set per-item delays (e.g. Slack opens 3s after Chrome) |
| **Hotkeys** | Global keyboard shortcuts to launch any workspace |
| **Drag & Drop** | Reorder items within a workspace |
| **Toggle** | Enable/disable individual items without deleting |
| **Import / Export** | Share workspaces as portable JSON files |
| **Persistence** | Auto-saves to `~/.oneclick_launcher/data.json` |
| **Notifications** | Toast notifications on launch complete |
| **Dark Mode** | Sleek "mission control" dark UI by default |

---

## 🚀 Quick Start

### 1 — Install dependencies

```bash
pip install PyQt5
```

> Or use a virtual environment (recommended):
> ```bash
> python -m venv .venv
> source .venv/bin/activate   # Windows: .venv\Scripts\activate
> pip install PyQt5
> ```

### 2 — Run the app

```bash
python main.py
```

---

## 📁 Project Structure

```
oneclick_launcher/
├── main.py                  # Entry point — boots the Qt app
├── models.py                # Data models: LaunchItem, Workspace
├── storage.py               # JSON persistence (save/load/import/export)
├── launcher.py              # Launch engine with threading & delay support
├── requirements.txt
└── ui/
    ├── __init__.py
    ├── styles.py            # Complete QSS dark stylesheet & design tokens
    ├── main_window.py       # Main application window
    ├── item_card.py         # Individual launch item card widget
    ├── item_dialog.py       # Add/Edit item dialog
    ├── workspace_dialog.py  # Create/Edit workspace dialog
    └── toast.py             # Toast notification widget
```

---

## 🎯 Usage Guide

### Creating a Workspace
1. Click **＋ New Workspace** in the sidebar
2. Pick an icon, enter a name, optionally set a global hotkey
3. Click **Save**

### Adding Items to a Workspace
1. Select a workspace from the sidebar
2. Click **＋ Add Item**
3. Choose the item type:
   - **Application** — enter command name (`code`, `chrome`, `slack`) or browse for `.exe`
   - **Website** — enter URL (`https://github.com`)
   - **File** — browse for any file
   - **Folder** — browse for a directory
   - **Script** — path to `.py`/`.bat`/`.sh` file, or inline Python code
4. Optionally set a **launch delay** (e.g. 2.5s) so items stagger on startup
5. Click **Save Item**

### Launching a Workspace
- Click **⚡ Launch Workspace** in the top-right
- Or press the global hotkey you configured (e.g. `Ctrl+Shift+1`)

### Managing Items
- **Toggle** — Click `◉` to enable/disable without removing
- **Edit** — Click `✏` to modify
- **Delete** — Click `🗑` to remove
- **Reorder** — Drag the `⠿` handle to reorder

### Import / Export
- Click `⋯` in the sidebar header → **Export** / **Import**
- Or right-click any workspace in the sidebar

---

## ⚙️ Configuration

Data is stored at:
- **Linux/macOS**: `~/.oneclick_launcher/data.json`
- **Windows**: `C:\Users\<you>\.oneclick_launcher\data.json`

---

## 🧠 Architecture Notes

| Module | Responsibility |
|---|---|
| `models.py` | Pure data classes with no Qt dependency |
| `storage.py` | Atomic JSON writes, import/export |
| `launcher.py` | `QThread`-based async launcher with delay scheduling |
| `ui/styles.py` | Single source of truth for all colors & QSS |
| `ui/main_window.py` | Orchestrates all UI panels and signals |
| `ui/item_card.py` | Self-contained card with drag support |

### Design Decisions
- **No database** — JSON is human-readable and portable; the file is small
- **QThread per launch** — Keeps the UI responsive during multi-item launches
- **Delay scheduling** — Items are sorted by `delay_sec` and timed relative to launch start, so overlapping delays work correctly
- **Atomic saves** — Write to `.tmp` then rename to prevent corruption on crash

---

## 🛠 Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: PyQt5` | Run `pip install PyQt5` |
| App not launching on Linux | Check `xdg-open` is installed (`sudo apt install xdg-utils`) |
| Hotkeys not working | Some DEs require the app to be focused; `QShortcut` works within the window |
| Items launch but nothing opens | Check the command/path is correct; test it in a terminal first |

---

## 📋 Keyboard Shortcuts (in-app)

| Shortcut | Action |
|---|---|
| `Ctrl+Shift+1–5` | Launch workspace (if configured) |
| `Alt+F4` / `Cmd+Q` | Quit |

---

## License
MIT — free to use and modify.
