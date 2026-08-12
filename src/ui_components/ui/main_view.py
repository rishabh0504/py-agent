# pyrefly: ignore [missing-import]
from PySide6.QtCore import Qt

# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import QHBoxLayout, QSplitter, QWidget

# pyrefly: ignore [missing-import]
from .chat_window import ChatWindow

# pyrefly: ignore [missing-import]
from .sidebar import SideBar


class MainView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Create Splitter for smooth resizable sidebar
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #e7e6e0;
                width: 1px;
            }
        """)

        self.sidebar = SideBar()
        self.chat_window = ChatWindow()

        splitter.addWidget(self.sidebar)
        splitter.addWidget(self.chat_window)

        # Set compact sidebar initial ratio
        splitter.setSizes([200, 1000])
        splitter.setCollapsible(0, False)

        layout.addWidget(splitter)

        # Connect Sidebar signals to ChatWindow
        self.sidebar.host_changed.connect(self.chat_window.set_host_url)
        self.sidebar.model_changed.connect(self.chat_window.set_model)
        self.sidebar.new_chat_requested.connect(self.chat_window.clear_chat)

        # Initial signal synchronization
        self.chat_window.set_host_url(self.sidebar.get_selected_host())
        self.chat_window.set_model(self.sidebar.get_selected_model())
