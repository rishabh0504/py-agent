# pyrefly: ignore [missing-import]
from PySide6.QtCore import Qt, Signal

# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# pyrefly: ignore [missing-import]
from ...core.ollama_client import fetch_ollama_models


class SideBar(QWidget):
    host_changed = Signal(str)
    model_changed = Signal(str)
    new_chat_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("SidebarWidget")
        self.setMinimumWidth(190)
        self.setMaximumWidth(220)
        self.available_models = []

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 12, 10, 12)
        main_layout.setSpacing(10)

        # App Title & Header
        title_box = QHBoxLayout()
        title_box.setSpacing(6)
        app_icon = QLabel("✦")
        app_icon.setStyleSheet("font-size: 16px; color: #d97757; font-weight: bold;")
        app_title = QLabel("Ollama Studio")
        app_title.setStyleSheet("font-weight: 700; font-size: 14px; color: #1d1d1f;")
        title_box.addWidget(app_icon)
        title_box.addWidget(app_title)
        title_box.addStretch()
        main_layout.addLayout(title_box)

        # New Chat Button
        self.new_chat_btn = QPushButton("＋  New Chat")
        self.new_chat_btn.setObjectName("NewChatButton")
        self.new_chat_btn.setCursor(Qt.PointingHandCursor)
        self.new_chat_btn.clicked.connect(self.new_chat_requested.emit)
        main_layout.addWidget(self.new_chat_btn)

        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("color: #e7e6e0;")
        main_layout.addWidget(divider)

        # --- Section 1: Ollama Host & Model Config ---
        config_box = QFrame()
        config_box.setObjectName("SectionFrame")
        config_layout = QVBoxLayout(config_box)
        config_layout.setContentsMargins(8, 8, 8, 8)
        config_layout.setSpacing(6)

        config_title = QLabel("SETTINGS")
        config_title.setStyleSheet(
            "font-weight: 600; font-size: 10px; color: #73736c; letter-spacing: 0.5px;"
        )

        host_label = QLabel("Host URL:")
        host_label.setStyleSheet("font-size: 11px; color: #444440; font-weight: 500;")

        self.host_input = QLineEdit("http://localhost:11434")
        self.host_input.setPlaceholderText("http://localhost:11434")

        self.refresh_btn = QPushButton("Connect")
        self.refresh_btn.setObjectName("SecondaryButton")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.connect_and_load_models)

        # Connection Status Label
        self.status_label = QLabel("● Checking...")
        self.status_label.setStyleSheet("font-size: 10px; color: #73736c;")

        # Model Selector
        model_label = QLabel("Model:")
        model_label.setStyleSheet("font-size: 11px; color: #444440; font-weight: 500;")

        self.model_combo = QComboBox()
        self.model_combo.currentTextChanged.connect(self._on_model_selected)

        config_layout.addWidget(config_title)
        config_layout.addWidget(host_label)
        config_layout.addWidget(self.host_input)
        config_layout.addWidget(self.refresh_btn)
        config_layout.addWidget(self.status_label)
        config_layout.addWidget(model_label)
        config_layout.addWidget(self.model_combo)

        main_layout.addWidget(config_box)

        # Activity Header
        recent_title = QLabel("CHATS")
        recent_title.setStyleSheet(
            "font-weight: 600; font-size: 10px; color: #73736c; letter-spacing: 0.5px; margin-top: 4px;"
        )
        main_layout.addWidget(recent_title)

        active_chat_lbl = QLabel("💬 Active Session")
        active_chat_lbl.setStyleSheet(
            "font-size: 12px; color: #1d1d1f; padding: 6px 8px; background: #e7e6e0; border-radius: 6px; font-weight: 500;"
        )
        main_layout.addWidget(active_chat_lbl)

        main_layout.addStretch()

        # Footer info
        footer = QLabel("Ollama Local")
        footer.setStyleSheet("font-size: 10px; color: #8e8e86; text-align: center;")
        footer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(footer)

        # Auto connect on launch
        self.connect_and_load_models()

    def connect_and_load_models(self):
        host_url = self.host_input.text().strip() or "http://localhost:11434"
        success, models, msg = fetch_ollama_models(host_url)
        self.model_combo.blockSignals(True)
        self.model_combo.clear()

        if success and models:
            self.status_label.setText(f"● Connected ({len(models)} models)")
            self.status_label.setStyleSheet(
                "color: #16a34a; font-weight: bold; font-size: 10px;"
            )
            self.model_combo.addItems(models)

            # Auto-select qwen2.5-coder:7b if present
            default_index = 0
            for i, m in enumerate(models):
                if "qwen2.5-coder:7b" in m:
                    default_index = i
                    break
            self.model_combo.setCurrentIndex(default_index)
            self.available_models = models
        else:
            self.status_label.setText(f"● Offline: {msg}")
            self.status_label.setStyleSheet(
                "color: #dc2626; font-weight: bold; font-size: 10px;"
            )
            self.model_combo.addItem("No models found")

        self.model_combo.blockSignals(False)
        current_model = self.model_combo.currentText()
        self.host_changed.emit(host_url)
        self.model_changed.emit(current_model)

    def _on_model_selected(self, model_name):
        if model_name and model_name != "No models found":
            self.model_changed.emit(model_name)

    def get_selected_host(self):
        return self.host_input.text().strip()

    def get_selected_model(self):
        return self.model_combo.currentText()
