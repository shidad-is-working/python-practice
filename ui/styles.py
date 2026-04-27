"""
ui/styles.py — QSS stylesheet and design tokens for OneClick Launcher
Dark-mode-first, premium "mission control" aesthetic.
"""

# ── Design Tokens ──────────────────────────────────────────────────────────
COLOR_BG           = "#0D0F14"
COLOR_SURFACE      = "#13161D"
COLOR_SURFACE2     = "#1A1E28"
COLOR_SURFACE3     = "#21263A"
COLOR_BORDER       = "#252A3A"
COLOR_ACCENT       = "#4FC3F7"      # electric sky-blue
COLOR_ACCENT2      = "#7B61FF"      # violet for secondary
COLOR_SUCCESS      = "#43D98C"
COLOR_WARNING      = "#FFB648"
COLOR_DANGER       = "#FF5370"
COLOR_TEXT_PRIMARY = "#E8EAF0"
COLOR_TEXT_MUTED   = "#6B7394"
COLOR_TEXT_DIM     = "#3D4466"

FONT_UI    = "JetBrains Mono, Fira Code, Cascadia Code, Consolas, monospace"
FONT_TITLE = "JetBrains Mono, Fira Code, monospace"

RADIUS_SM  = "6px"
RADIUS_MD  = "10px"
RADIUS_LG  = "14px"


def get_stylesheet() -> str:
    return f"""
/* ── Global ───────────────────────────────────────────────── */
* {{
    font-family: {FONT_UI};
    color: {COLOR_TEXT_PRIMARY};
    border: none;
    outline: none;
}}

QMainWindow, QDialog {{
    background: {COLOR_BG};
}}

QWidget {{
    background: transparent;
}}

QScrollArea {{
    background: transparent;
    border: none;
}}

QScrollBar:vertical {{
    background: {COLOR_SURFACE};
    width: 5px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {COLOR_BORDER};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLOR_ACCENT};
}}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{ height: 0; }}

QScrollBar:horizontal {{
    background: {COLOR_SURFACE};
    height: 5px;
    border-radius: 3px;
}}
QScrollBar::handle:horizontal {{
    background: {COLOR_BORDER};
    border-radius: 3px;
}}
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ── Sidebar ──────────────────────────────────────────────── */
#Sidebar {{
    background: {COLOR_SURFACE};
    border-right: 1px solid {COLOR_BORDER};
    min-width: 220px;
    max-width: 260px;
}}

#SidebarHeader {{
    background: transparent;
    padding: 20px 16px 12px;
}}

#AppTitle {{
    font-size: 15px;
    font-weight: bold;
    color: {COLOR_ACCENT};
    letter-spacing: 1px;
}}

#AppSubtitle {{
    font-size: 10px;
    color: {COLOR_TEXT_MUTED};
    letter-spacing: 2px;
}}

#WorkspaceList {{
    background: transparent;
    border: none;
    padding: 4px 8px;
}}

/* Workspace list items */
#WorkspaceItem {{
    background: transparent;
    border-radius: {RADIUS_MD};
    padding: 10px 12px;
    margin: 2px 0;
    cursor: pointer;
}}
#WorkspaceItem:hover {{
    background: {COLOR_SURFACE2};
}}
#WorkspaceItem[selected="true"] {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 rgba(79,195,247,0.18),
        stop:1 rgba(123,97,255,0.10));
    border-left: 2px solid {COLOR_ACCENT};
}}

#WorkspaceItemName {{
    font-size: 12px;
    font-weight: 600;
}}

#WorkspaceItemCount {{
    font-size: 10px;
    color: {COLOR_TEXT_MUTED};
}}

/* ── Main Panel ───────────────────────────────────────────── */
#MainPanel {{
    background: {COLOR_BG};
    padding: 0;
}}

#PanelHeader {{
    background: {COLOR_SURFACE};
    border-bottom: 1px solid {COLOR_BORDER};
    padding: 20px 28px;
}}

#WorkspaceTitle {{
    font-size: 20px;
    font-weight: bold;
    color: {COLOR_TEXT_PRIMARY};
}}

#WorkspaceHotkey {{
    font-size: 10px;
    color: {COLOR_TEXT_MUTED};
    padding: 3px 8px;
    background: {COLOR_SURFACE2};
    border-radius: 4px;
    border: 1px solid {COLOR_BORDER};
}}

#ItemsArea {{
    background: transparent;
    padding: 16px 24px;
}}

/* ── Launch Item Card ─────────────────────────────────────── */
#ItemCard {{
    background: {COLOR_SURFACE};
    border-radius: {RADIUS_LG};
    border: 1px solid {COLOR_BORDER};
    margin: 5px 0;
    padding: 14px 16px;
}}
#ItemCard:hover {{
    border: 1px solid rgba(79,195,247,0.35);
    background: {COLOR_SURFACE2};
}}
#ItemCard[disabled_item="true"] {{
    opacity: 0.45;
}}

#ItemIcon {{
    font-size: 20px;
    min-width: 36px;
}}

#ItemName {{
    font-size: 13px;
    font-weight: 600;
    color: {COLOR_TEXT_PRIMARY};
}}

#ItemTarget {{
    font-size: 10px;
    color: {COLOR_TEXT_MUTED};
}}

#ItemDelay {{
    font-size: 10px;
    color: {COLOR_ACCENT};
    padding: 2px 7px;
    background: rgba(79,195,247,0.10);
    border-radius: 4px;
}}

#ItemTypeBadge {{
    font-size: 9px;
    font-weight: bold;
    padding: 2px 7px;
    border-radius: 4px;
    letter-spacing: 0.5px;
}}

/* ── Buttons ──────────────────────────────────────────────── */
QPushButton {{
    border-radius: {RADIUS_SM};
    padding: 8px 16px;
    font-size: 12px;
    font-weight: 600;
    font-family: {FONT_UI};
}}

#BtnLaunch {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {COLOR_ACCENT},
        stop:1 {COLOR_ACCENT2});
    color: #080A0F;
    font-size: 13px;
    font-weight: bold;
    padding: 11px 28px;
    border-radius: {RADIUS_MD};
    letter-spacing: 1px;
}}
#BtnLaunch:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #81D4FA, stop:1 #9C84FF);
}}
#BtnLaunch:pressed {{
    background: {COLOR_ACCENT};
}}
#BtnLaunch:disabled {{
    background: {COLOR_BORDER};
    color: {COLOR_TEXT_MUTED};
}}

#BtnPrimary {{
    background: {COLOR_SURFACE2};
    color: {COLOR_ACCENT};
    border: 1px solid {COLOR_BORDER};
    padding: 8px 16px;
    border-radius: {RADIUS_SM};
}}
#BtnPrimary:hover {{
    background: {COLOR_SURFACE3};
    border-color: {COLOR_ACCENT};
}}

#BtnSecondary {{
    background: transparent;
    color: {COLOR_TEXT_MUTED};
    border: 1px solid {COLOR_BORDER};
}}
#BtnSecondary:hover {{
    background: {COLOR_SURFACE2};
    color: {COLOR_TEXT_PRIMARY};
}}

#BtnDanger {{
    background: transparent;
    color: {COLOR_DANGER};
    border: 1px solid transparent;
}}
#BtnDanger:hover {{
    background: rgba(255,83,112,0.12);
    border: 1px solid rgba(255,83,112,0.3);
}}

#BtnIcon {{
    background: transparent;
    border: none;
    color: {COLOR_TEXT_MUTED};
    padding: 4px;
    font-size: 14px;
    border-radius: 4px;
}}
#BtnIcon:hover {{
    background: {COLOR_SURFACE3};
    color: {COLOR_TEXT_PRIMARY};
}}

#BtnCreateWorkspace {{
    background: transparent;
    color: {COLOR_ACCENT};
    border: 1px dashed rgba(79,195,247,0.4);
    border-radius: {RADIUS_MD};
    padding: 8px 12px;
    text-align: left;
    font-size: 11px;
    margin: 4px 8px;
}}
#BtnCreateWorkspace:hover {{
    background: rgba(79,195,247,0.07);
    border-style: solid;
}}

/* ── Inputs ───────────────────────────────────────────────── */
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background: {COLOR_SURFACE2};
    border: 1px solid {COLOR_BORDER};
    border-radius: {RADIUS_SM};
    padding: 8px 12px;
    font-size: 12px;
    color: {COLOR_TEXT_PRIMARY};
    font-family: {FONT_UI};
    selection-background-color: {COLOR_ACCENT};
    selection-color: #080A0F;
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {COLOR_ACCENT};
    background: {COLOR_SURFACE3};
}}

QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {COLOR_TEXT_MUTED};
    width: 0; height: 0;
    margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background: {COLOR_SURFACE2};
    border: 1px solid {COLOR_BORDER};
    border-radius: {RADIUS_SM};
    selection-background-color: rgba(79,195,247,0.20);
    color: {COLOR_TEXT_PRIMARY};
}}

QCheckBox {{
    spacing: 8px;
    font-size: 12px;
}}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 1px solid {COLOR_BORDER};
    background: {COLOR_SURFACE2};
}}
QCheckBox::indicator:checked {{
    background: {COLOR_ACCENT};
    border-color: {COLOR_ACCENT};
}}

QLabel#FormLabel {{
    font-size: 10px;
    color: {COLOR_TEXT_MUTED};
    font-weight: 600;
    letter-spacing: 0.8px;
    margin-bottom: 2px;
}}

/* ── Dialog ───────────────────────────────────────────────── */
QDialog {{
    background: {COLOR_SURFACE};
    border: 1px solid {COLOR_BORDER};
    border-radius: {RADIUS_LG};
}}

#DialogTitle {{
    font-size: 16px;
    font-weight: bold;
    color: {COLOR_TEXT_PRIMARY};
    padding-bottom: 4px;
}}

#DialogDivider {{
    background: {COLOR_BORDER};
    max-height: 1px;
}}

/* ── Progress / Toast ─────────────────────────────────────── */
#LaunchProgress {{
    background: {COLOR_SURFACE2};
    border-radius: {RADIUS_MD};
    padding: 12px 20px;
    border: 1px solid {COLOR_BORDER};
}}

QProgressBar {{
    background: {COLOR_SURFACE2};
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
    border: none;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {COLOR_ACCENT}, stop:1 {COLOR_ACCENT2});
    border-radius: 4px;
}}

#ToastWidget {{
    background: {COLOR_SURFACE2};
    border: 1px solid {COLOR_BORDER};
    border-radius: {RADIUS_MD};
    padding: 12px 20px;
}}

/* ── Status Bar ───────────────────────────────────────────── */
QStatusBar {{
    background: {COLOR_SURFACE};
    border-top: 1px solid {COLOR_BORDER};
    color: {COLOR_TEXT_MUTED};
    font-size: 10px;
    padding: 0 12px;
}}

/* ── Toggle Switch ────────────────────────────────────────── */
#ToggleOff {{
    background: {COLOR_BORDER};
    border-radius: 9px;
    min-width: 36px; max-width: 36px;
    min-height: 18px; max-height: 18px;
}}
#ToggleOn {{
    background: {COLOR_ACCENT};
    border-radius: 9px;
    min-width: 36px; max-width: 36px;
    min-height: 18px; max-height: 18px;
}}

/* ── Separator ────────────────────────────────────────────── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {{
    color: {COLOR_BORDER};
}}

/* ── Tooltip ──────────────────────────────────────────────── */
QToolTip {{
    background: {COLOR_SURFACE2};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
    color: {COLOR_TEXT_PRIMARY};
    font-size: 11px;
    padding: 6px 10px;
}}
"""


# Convenience colour refs exposed for Python code
ACCENT   = COLOR_ACCENT
ACCENT2  = COLOR_ACCENT2
SUCCESS  = COLOR_SUCCESS
DANGER   = COLOR_DANGER
WARNING  = COLOR_WARNING
TEXT_DIM = COLOR_TEXT_MUTED
BG       = COLOR_BG
SURFACE  = COLOR_SURFACE
SURFACE2 = COLOR_SURFACE2
BORDER   = COLOR_BORDER
