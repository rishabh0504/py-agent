import sys

# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import QApplication

# pyrefly: ignore [missing-import]
from src.ui_components.ui_widget import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Ollama AI Studio")
    _window = MainWindow()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
