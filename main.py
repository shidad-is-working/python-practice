#!/usr/bin/env python3
"""
main.py — Entry point for OneClick Launcher
Run: python main.py
"""

import sys
import os

# Ensure the project root is on sys.path so ui.* and models import cleanly
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore    import Qt, QCoreApplication
from PyQt5.QtGui     import QFont, QFontDatabase

from ui.styles    import get_stylesheet
from ui.main_window import MainWindow


def main() -> None:
    # High-DPI support
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps,    True)

    app = QApplication(sys.argv)
    app.setApplicationName("OneClick Launcher")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("OneClick")

    # Apply global dark stylesheet
    app.setStyleSheet(get_stylesheet())

    # Prefer monospace UI font (falls back gracefully)
    font = QFont("JetBrains Mono", 10)
    font.setStyleHint(QFont.Monospace)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
