"""Look and feel shared with the ELI desktop applications: ELI's own design (ELI v3's interface,
ELI Creation Station): a near-black ground with a faint cyan grid, glass panels edged with cyan
hairlines, ELI's cyan-to-magenta for what matters most, and calm colours for each state."""

from __future__ import annotations

from eli_legal.domain import plain

# ── ELI's colours ────────────────────────────────────────────────────────────
INK = "#05070d"  # the window's ground
SURFACE = "#0a1019"  # where text is typed
RAISED = "#0d1421"  # cards and popups
HOVER = "#111b2b"
PRESSED = "#16233a"
LINE = "#11232f"  # cyan-tinted hairlines
LINE_STRONG = "#173444"
SUBTLE = "#a9bfdc"
FAINT = "#5b6b86"
BRAND_A = "#22d3ee"  # ELI's cyan
BRAND_B = "#f637ec"  # ELI's magenta
ON_BRAND = "#04121a"  # words on ELI's colours
GLASS = "rgba(13,20,33,0.62)"
GLASS_SOFT = "rgba(20,28,44,0.55)"
HAIRLINE = "rgba(64,224,255,0.15)"

# The names every page uses, in ELI's colours.
BG = INK
PANEL = RAISED
INPUT = SURFACE
BORDER = LINE_STRONG
TEXT = "#dbeafe"
MUTED = "#8aa4c8"
ACCENT = BRAND_A
GOOD = "#34f5c5"
WARN = "#ffd166"
BAD = "#ff5d73"
IDLE = "#6b7f9e"
HUMAN = "#c4a5ff"

# Each group of pages in the sidebar has its colour, so a person knows where they are by it.
SECTION_ACCENT = {
    "START HERE": BRAND_A,
    "THIS CASE": "#a78bfa",
    "CHECKING AND RECORDS": "#ffd166",
    "SET-UP": "#8aa4c8",
}

# How a state reads at a glance, everywhere in the application. The tone of each state is decided
# once, in eli_legal.domain.plain, for every front end; this only gives each tone its colour.
_TONE_COLOURS = {"good": GOOD, "warn": WARN, "bad": BAD, "active": ACCENT, "idle": IDLE}
STATE_COLOUR = {state: _TONE_COLOURS[tone] for state, tone in plain.TONE.items()}


def colour_for(state: str) -> str:
    """The colour for a state code (``held``) or its plain words ("On hold")."""
    return _TONE_COLOURS.get(plain.tone(state), TEXT)


def alpha(colour: str, a: float) -> str:
    """``colour`` (#rrggbb) at opacity ``a``, for a stylesheet."""
    c = colour.lstrip("#")
    r, g, b = (int(c[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{max(0.0, min(1.0, a)):.3f})"


ZOOM_MIN, ZOOM_MAX, ZOOM_STEP = 0.7, 2.5, 0.1


# Text sizes at normal size, in points. They are not in the stylesheet: zooming changes the
# application's font and these few labels (gui/zoom.py), which takes a hundredth of a second,
# where restyling every widget took more than a second.
BASE_POINTS = 10.0
ROLE_POINTS = {"title": 15.0, "navname": 12.0, "navabout": 9.0}


def stylesheet(zoom: float = 1.0) -> str:
    """The application's look (colours, borders, spacing). Applied once, at start."""

    def px(size: float) -> int:
        return max(1, round(size * zoom))

    return f"""
QWidget {{ color: {TEXT}; background: transparent; }}
QMainWindow, QDialog {{ background: {INK}; }}
QLabel {{ background: transparent; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
QMenuBar {{ background: {INK}; color: {SUBTLE}; border-bottom: 1px solid {LINE}; }}
QMenuBar::item {{ background: transparent; padding: {px(6)}px {px(10)}px; }}
QMenuBar::item:selected {{ background: {HOVER}; border-radius: 6px; color: {TEXT}; }}
QMenu {{ background: {RAISED}; color: {SUBTLE}; border: 1px solid {LINE_STRONG}; border-radius: 10px;
    padding: 6px; }}
QMenu::item {{ padding: {px(6)}px {px(24)}px {px(6)}px {px(12)}px; border-radius: 6px; }}
QMenu::item:selected {{ background: {HOVER}; color: {TEXT}; }}
QMenu::separator {{ height: 1px; background: {LINE}; margin: 5px 8px; }}

QPushButton, QToolButton {{
    background: {HOVER}; color: {TEXT}; border: 1px solid {LINE_STRONG};
    padding: {px(6)}px {px(14)}px; border-radius: {px(10)}px; font-weight: 500;
}}
QPushButton:hover, QToolButton:hover {{ background: {PRESSED}; border-color: #3b4560; }}
QPushButton:pressed {{ background: {SURFACE}; }}
QPushButton:disabled {{ color: {FAINT}; border-color: {LINE}; background: {SURFACE}; }}
QPushButton:checked {{ background: {PRESSED}; border-color: {alpha(BRAND_A, 0.6)}; }}
QPushButton[kind="primary"] {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {BRAND_A}, stop:1 {BRAND_B});
    border: none; color: {ON_BRAND}; font-weight: 700;
}}
QPushButton[kind="primary"]:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #43dcf1, stop:1 #f856ef);
}}
QPushButton[kind="primary"]:disabled {{ background: {HOVER}; color: {FAINT}; }}
QPushButton[kind="danger"] {{ background: {alpha(BAD, 0.12)}; border-color: {alpha(BAD, 0.45)}; color: {BAD}; }}
QPushButton[kind="danger"]:hover {{ background: {alpha(BAD, 0.22)}; }}
QPushButton#bell {{
    background: {SURFACE}; border: 1px solid {LINE_STRONG}; border-radius: {px(13)}px;
    padding: {px(4)}px {px(12)}px; color: {SUBTLE};
}}
QPushButton#bell:hover {{ border-color: {alpha(BRAND_A, 0.6)}; color: {TEXT}; }}

QTextEdit, QPlainTextEdit, QTextBrowser, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit,
QDateTimeEdit, QListWidget {{
    background: {SURFACE}; color: {TEXT}; border: 1px solid {LINE_STRONG}; border-radius: {px(10)}px;
    padding: {px(5)}px {px(8)}px; selection-background-color: {alpha(BRAND_A, 0.45)};
}}
QTextEdit:focus, QPlainTextEdit:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus,
QComboBox:focus, QDateEdit:focus {{ border: 1px solid {alpha(BRAND_A, 0.9)}; }}
QLineEdit:disabled, QTextEdit:disabled, QComboBox:disabled {{ color: {FAINT}; }}
QComboBox::drop-down {{ border: none; width: {px(22)}px; }}
QComboBox QAbstractItemView {{
    background: {RAISED}; border: 1px solid {LINE_STRONG}; border-radius: 8px; padding: 4px;
    selection-background-color: {HOVER}; outline: none;
}}
QCheckBox, QRadioButton {{ spacing: {px(8)}px; color: {SUBTLE}; }}
QCheckBox::indicator, QRadioButton::indicator {{
    width: {px(15)}px; height: {px(15)}px; border: 1px solid {LINE_STRONG}; background: {SURFACE};
}}
QCheckBox::indicator {{ border-radius: 5px; }}
QRadioButton::indicator {{ border-radius: {px(8)}px; }}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{ background: {BRAND_A}; border-color: {BRAND_A}; }}
QCheckBox::indicator:disabled {{ background: {RAISED}; border-color: {LINE}; }}
QProgressBar {{ background: {SURFACE}; border: none; border-radius: {px(4)}px; height: {px(6)}px;
    color: transparent; }}
QProgressBar::chunk {{ border-radius: {px(4)}px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {BRAND_A}, stop:1 {BRAND_B}); }}

QGroupBox {{
    background: {GLASS}; border: 1px solid {HAIRLINE}; border-radius: {px(14)}px;
    margin-top: {px(16)}px; padding: {px(14)}px {px(12)}px {px(10)}px {px(12)}px;
}}
QGroupBox::title {{
    subcontrol-origin: margin; left: {px(14)}px; padding: 0 {px(5)}px; color: {SUBTLE};
    font-weight: 600; letter-spacing: 1px;
}}
QTabWidget::pane {{ border: none; background: transparent; }}
QTabBar::tab {{
    background: transparent; color: {MUTED}; border: none; padding: {px(7)}px {px(14)}px;
    margin-right: {px(4)}px; border-radius: {px(8)}px;
}}
QTabBar::tab:selected {{ background: {HOVER}; color: {TEXT}; }}
QTabBar::tab:hover:!selected {{ color: {TEXT}; }}
QTableWidget, QTreeWidget, QTableView, QTreeView {{
    background: {SURFACE}; alternate-background-color: {RAISED}; color: {TEXT};
    gridline-color: {LINE}; border: 1px solid {LINE}; border-radius: {px(10)}px;
    selection-background-color: {alpha(BRAND_A, 0.18)}; selection-color: #ffffff;
}}
QHeaderView::section {{
    background: {RAISED}; color: {MUTED}; padding: {px(6)}px {px(8)}px; border: none;
    border-bottom: 1px solid {LINE}; font-weight: 600;
}}
QTableCornerButton::section {{ background: {RAISED}; border: none; }}
QSplitter::handle {{ background: transparent; }}
QSplitter::handle:hover {{ background: {alpha(BRAND_A, 0.25)}; }}
QScrollBar:vertical {{ background: transparent; width: {px(10)}px; margin: {px(3)}px; }}
QScrollBar::handle:vertical {{ background: rgba(255,255,255,0.12); border-radius: {px(4)}px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: rgba(255,255,255,0.22); }}
QScrollBar:horizontal {{ background: transparent; height: {px(10)}px; margin: {px(3)}px; }}
QScrollBar::handle:horizontal {{ background: rgba(255,255,255,0.12); border-radius: {px(4)}px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{
    width: 0; height: 0; background: none; }}
QStatusBar {{ background: {INK}; color: {MUTED}; border-top: 1px solid {LINE}; }}
QStatusBar QLabel {{ color: {MUTED}; padding: 0 {px(6)}px; }}
QLabel[role="title"] {{ font-weight: bold; color: #ffffff; }}
QLabel[role="muted"], QLabel[class="muted"] {{ color: {MUTED}; }}
QLabel[role="chip"] {{
    background: {SURFACE}; border: 1px solid {LINE_STRONG}; border-radius: {px(11)}px;
    padding: {px(3)}px {px(11)}px;
}}
QFrame[role="header"] {{ background: rgba(5,7,13,0.66); border: none; border-bottom: 1px solid {HAIRLINE}; }}
QFrame[role="step"], QWidget[role="step"] {{
    background: {GLASS}; border: 1px solid {HAIRLINE}; border-radius: {px(12)}px;
}}
QGraphicsView {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: {px(10)}px; }}
QToolTip {{
    background: {RAISED}; color: {TEXT}; border: 1px solid {LINE_STRONG}; border-radius: 6px;
    padding: {px(6)}px {px(8)}px;
}}
QListWidget#nav {{
    background: rgba(8,12,20,0.80); border: none; border-right: 1px solid {HAIRLINE}; border-radius: 0;
    padding: {px(6)}px {px(4)}px;
}}
QListWidget#nav::item {{ border: 1px solid transparent; border-radius: {px(11)}px; margin: 1px 4px; padding: 1px; }}
QListWidget#nav::item:selected {{ background: {alpha(BRAND_A, 0.11)}; border: 1px solid {alpha(BRAND_A, 0.38)}; }}
QListWidget#nav::item:hover:!selected {{ background: {HOVER}; }}
QListWidget#nav::item:disabled {{
    background: transparent; border: none; margin: {px(12)}px 4px 1px 10px;
}}
QWidget#navitem, QWidget#navitem QLabel {{ background: transparent; }}
QLabel[role="navname"] {{ font-weight: 600; color: {TEXT}; }}
QLabel[role="navabout"] {{ color: {MUTED}; }}
QWidget#navitem[accent="true"] QLabel[role="navname"] {{ color: {BRAND_A}; }}
QFrame[role="partcard"] {{ border-radius: {px(12)}px; background: {GLASS}; border: 1px solid {HAIRLINE}; }}
QFrame[role="partcard"]:hover {{ border-color: {alpha(BRAND_A, 0.45)}; }}
QFrame[role="partcard"][done="true"] {{ border: 1px solid {alpha(GOOD, 0.7)}; }}
QFrame[role="partcard"][done="true"] QLabel {{ color: {GOOD}; }}
QFrame[role="partcard"][chosen="true"] {{ background: {alpha(BRAND_A, 0.10)}; border: 2px solid {BRAND_A}; }}
QFrame[role="partcard"] QLabel {{ background: transparent; }}
"""


STYLESHEET = stylesheet(1.0)
