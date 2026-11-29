# Copyright (©) 2026, Alexander Suvorov. All rights reserved.
from PyQt5.QtGui import QFont, QPalette, QColor

class ModernStyle:
    PRIMARY = "#007ACC"
    SECONDARY = "#6c757d"
    SUCCESS = "#2a8f5e"
    DANGER = "#dc3545"
    WARNING = "#ffc107"
    BG_DARK = "#14171b"
    BG_MEDIUM = "#1c1f24"
    BG_LIGHT = "#24262c"
    FG_LIGHT = "#ffffff"
    FG_MEDIUM = "#7f8794"
    FG_DARK = "#82828c"
    BORDER = "#2f343d"
    SELECTION = "#007ACC"
    HOVER = "#2a6fb0"
    PRESSED = "#23262c"
    DISABLED_FG = "#5a606b"
    FONT_FAMILY = "Arial"
    FONT_SIZE_NORMAL = 10
    FONT_SIZE_TITLE = 14

    @classmethod
    def apply(cls, app):
        font = QFont(cls.FONT_FAMILY, cls.FONT_SIZE_NORMAL)
        app.setFont(font)
        app.setStyle('Fusion')
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(24, 26, 30))
        palette.setColor(QPalette.WindowText, QColor(220, 220, 230))
        palette.setColor(QPalette.Base, QColor(30, 32, 38))
        palette.setColor(QPalette.AlternateBase, QColor(36, 38, 44))
        palette.setColor(QPalette.ToolTipBase, QColor(45, 48, 56))
        palette.setColor(QPalette.ToolTipText, QColor(220, 220, 230))
        palette.setColor(QPalette.Text, QColor(220, 220, 230))
        palette.setColor(QPalette.Button, QColor(45, 48, 56))
        palette.setColor(QPalette.ButtonText, QColor(220, 220, 230))
        palette.setColor(QPalette.BrightText, QColor(255, 80, 80))
        palette.setColor(QPalette.Link, QColor(0, 122, 204))
        palette.setColor(QPalette.Highlight, QColor(0, 122, 204))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        palette.setColor(QPalette.Disabled, QPalette.Text, QColor(130, 130, 140))
        palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(130, 130, 140))
        app.setPalette(palette)
        app.setStyleSheet(cls.stylesheet())

    @classmethod
    def stylesheet(cls):
        p = cls
        return f"""
        QMainWindow {{ background-color: {p.BG_DARK}; }}
        QWidget {{ color: {p.FG_LIGHT}; font-family: {p.FONT_FAMILY}; }}
        QSplitter::handle {{ background-color: {p.BG_DARK}; }}
        QSplitter::handle:horizontal {{ width: 8px; }}
        QSplitter::handle:vertical {{ height: 8px; }}
        QPushButton {{
            background-color: #2d3038;
            color: {p.FG_LIGHT};
            border: 1px solid {p.BORDER};
            border-radius: 4px;
            padding: 6px 12px;
            font-weight: 500;
        }}
        QPushButton:hover {{ background-color: #3a3f48; border-color: {p.SELECTION}; }}
        QPushButton:pressed {{ background-color: {p.PRESSED}; }}
        QPushButton:disabled {{ background-color: {p.PRESSED}; color: {p.DISABLED_FG}; }}
        QPushButton[class="primary"] {{ background-color: {p.PRIMARY}; color: white; border-color: {p.PRIMARY}; }}
        QPushButton[class="primary"]:hover {{ background-color: {p.HOVER}; }}
        QPushButton[class="danger"] {{ background-color: {p.DANGER}; color: white; border-color: {p.DANGER}; }}
        QPushButton[class="warning"] {{ background-color: {p.WARNING}; color: #14171b; border-color: {p.WARNING}; }}
        QLineEdit, QComboBox {{
            background-color: {p.BG_MEDIUM};
            border: 1px solid {p.BORDER};
            border-radius: 4px;
            padding: 5px 10px;
            color: {p.FG_LIGHT};
        }}
        QLineEdit:focus, QComboBox:focus {{ border: 1px solid {p.HOVER}; }}
        QCheckBox::indicator {{
            width: 18px; height: 18px;
            border: 1px solid {p.BORDER};
            border-radius: 3px;
            background-color: {p.BG_MEDIUM};
        }}
        QCheckBox::indicator:checked {{ background-color: {p.SELECTION}; border-color: {p.SELECTION}; }}
        QTreeWidget {{
            background-color: {p.BG_MEDIUM};
            border: 1px solid {p.BORDER};
            border-radius: 4px;
            outline: none;
        }}
        QTreeWidget::item {{ padding: 5px; border-bottom: 1px solid {p.BORDER}; }}
        QTreeWidget::item:selected {{ background-color: {p.SELECTION}; }}
        QTreeWidget::item:hover {{ background-color: #2a3038; }}
        QHeaderView::section {{
            background-color: {p.BG_LIGHT};
            padding: 5px;
            border: none;
            font-weight: bold;
        }}
        QProgressBar {{
            border: 1px solid {p.BORDER};
            border-radius: 4px;
            text-align: center;
            background-color: {p.BG_MEDIUM};
        }}
        QProgressBar::chunk {{ background-color: {p.SELECTION}; border-radius: 3px; }}
        QGroupBox {{
            border: 1px solid {p.BORDER};
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
        }}
        QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; }}
        QMenuBar {{ background-color: {p.BG_DARK}; border-bottom: 1px solid #1f2227; }}
        QMenuBar::item {{ padding: 5px 10px; border-radius: 4px; }}
        QMenuBar::item:selected {{ background-color: {p.SELECTION}; }}
        QMenu {{ background-color: {p.BG_MEDIUM}; border: 1px solid {p.BORDER}; }}
        QMenu::item {{ padding: 5px 20px; }}
        QMenu::item:selected {{ background-color: {p.SELECTION}; }}
        QStatusBar {{ background-color: {p.BG_DARK}; color: {p.FG_MEDIUM}; border-top: 1px solid #1f2227; }}
        QScrollBar:vertical {{
            border: none; background-color: {p.BG_DARK}; width: 10px; border-radius: 5px;
        }}
        QScrollBar::handle:vertical {{
            background-color: {p.BG_LIGHT}; border-radius: 5px; min-height: 20px;
        }}
        QScrollBar::handle:vertical:hover {{ background-color: {p.HOVER}; }}
        """
