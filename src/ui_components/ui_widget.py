# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import QMainWindow

# pyrefly: ignore [missing-import]
from ..core.theme import CLAUDE_THEME_QSS

# pyrefly: ignore [missing-import]
from .ui.main_view import MainView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lokal-AI Workspace — Ollama AI")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(900, 600)

        # Apply Claude workspace stylesheet theme
        self.setStyleSheet(CLAUDE_THEME_QSS)

        # Set main view widget
        self.main_view = MainView()
        self.setCentralWidget(self.main_view)
        self.show()
