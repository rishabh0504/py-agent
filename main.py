from __future__ import annotations

import sys

# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import QApplication

# pyrefly: ignore [missing-import]
from src.core.db_manager import db_manager

# pyrefly: ignore [missing-import]
from src.ui_components.ui_widget import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Ollama AI Studio")

    # Connect automatic cleanup to PySide6 application exit event
    app.aboutToQuit.connect(db_manager.cleanup_on_exit)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
