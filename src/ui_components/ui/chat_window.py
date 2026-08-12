import os
from datetime import datetime

# pyrefly: ignore [missing-import]
from PySide6.QtCore import Qt, QTimer, Signal, Slot

# pyrefly: ignore [missing-import]
from PySide6.QtGui import QGuiApplication, QKeyEvent

# pyrefly: ignore [missing-import]
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

# pyrefly: ignore [missing-import]
from ...constants.chat_styles import (
    AVATAR_SIZE,
    BUTTON_ATTACH_SIZE,
    BUTTON_SEND_HEIGHT,
    BUTTON_SEND_WIDTH,
    COLOR_ACCENT_TERRACOTTA,
    COLOR_BG_HOVER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_SUBTLE,
    FOOTER_MARGIN_ASSISTANT_LEFT,
    FOOTER_MARGIN_USER_RIGHT,
    ICON_ASSISTANT,
    ICON_ATTACH,
    ICON_COPIED,
    ICON_COPY,
    ICON_FOLDER,
    ICON_REMOVE,
    ICON_USER,
    INPUT_BAR_MAX_HEIGHT,
    INPUT_BAR_MIN_HEIGHT,
    LABEL_CLEAR,
    LABEL_SEND,
    LABEL_STOP,
    MARGIN_CHAT_CONTAINER_LEFT_RIGHT,
    MARGIN_CHAT_CONTAINER_TOP_BOTTOM,
    PLACEHOLDER_INPUT,
    SPACING_CONTENT_ROW,
    SPACING_FOOTER_ROW,
    SPACING_MESSAGES,
)

# pyrefly: ignore [missing-import]
from ...core.db_manager import db_manager

# pyrefly: ignore [missing-import]
from ...core.env import EnvConfig

# pyrefly: ignore [missing-import]
from ...core.langchain_worker import LangChainRunnerWorker

# pyrefly: ignore [missing-import]
from ...core.markdown_renderer import MarkdownRenderer

# pyrefly: ignore [missing-import]
from ...prompts.system_prompt import get_system_prompt


class MessageBubbleWidget(QFrame):
    def __init__(self, sender: str, text: str, timestamp: str = ""):
        super().__init__()
        self.sender = sender
        self.raw_text = text
        if not timestamp:
            timestamp = datetime.now().astimezone().strftime("%I:%M %p").lstrip("0")
        self.timestamp = timestamp

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 4, 0, 4)
        main_layout.setSpacing(1)

        # 1. Content Row: Avatar & Message Text starting on the SAME LINE
        content_row = QHBoxLayout()
        content_row.setSpacing(SPACING_CONTENT_ROW)

        avatar_lbl = QLabel()
        avatar_lbl.setFixedSize(AVATAR_SIZE, AVATAR_SIZE)
        avatar_lbl.setAlignment(Qt.AlignCenter)

        self.text_label = QLabel()
        self.text_label.setWordWrap(True)
        self.text_label.setTextInteractionFlags(Qt.TextSelectableByMouse)

        if sender == "user":
            avatar_lbl.setObjectName("AvatarCircleUser")
            avatar_lbl.setText(ICON_USER)

            self.text_label.setAlignment(Qt.AlignRight | Qt.AlignTop)
            self.text_label.setStyleSheet(
                f"font-size: 13px; line-height: 1.4; color: {COLOR_TEXT_PRIMARY}; padding-top: 4px;"
            )
            self.text_label.setText(text)

            content_row.addWidget(self.text_label, stretch=1)
            content_row.addWidget(avatar_lbl, stretch=0, alignment=Qt.AlignTop)
        else:
            avatar_lbl.setObjectName("AvatarCircleAssistant")
            avatar_lbl.setText(ICON_ASSISTANT)

            self.text_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            self.text_label.setTextFormat(Qt.RichText)
            rendered_html = MarkdownRenderer.render_markdown(text)
            self.text_label.setText(rendered_html)

            content_row.addWidget(avatar_lbl, stretch=0, alignment=Qt.AlignTop)
            content_row.addWidget(self.text_label, stretch=1)

        main_layout.addLayout(content_row)

        # 2. Footer Row: Copy Icon + Small Timestamp BELOW the message
        footer_row = QHBoxLayout()
        footer_row.setSpacing(SPACING_FOOTER_ROW)

        self.copy_btn = QPushButton(ICON_COPY)
        self.copy_btn.setObjectName("CopyButton")
        self.copy_btn.setCursor(Qt.PointingHandCursor)
        self.copy_btn.clicked.connect(self.copy_to_clipboard)

        time_lbl = QLabel(self.timestamp)
        time_lbl.setStyleSheet(
            f"font-size: 10px; color: {COLOR_TEXT_SUBTLE}; font-weight: 500;"
        )

        if sender == "user":
            footer_row.addStretch()
            footer_row.addWidget(time_lbl)
            footer_row.addWidget(self.copy_btn)
            footer_row.setContentsMargins(0, 0, FOOTER_MARGIN_USER_RIGHT, 0)
        else:
            footer_row.setContentsMargins(FOOTER_MARGIN_ASSISTANT_LEFT, 0, 0, 0)
            footer_row.addWidget(self.copy_btn)
            footer_row.addWidget(time_lbl)
            footer_row.addStretch()

        main_layout.addLayout(footer_row)

    def copy_to_clipboard(self):
        clipboard = QGuiApplication.clipboard()
        if clipboard:
            clipboard.setText(self.raw_text)
            self.copy_btn.setText(ICON_COPIED)
            QTimer.singleShot(1500, self._reset_copy_button_text)

    def _reset_copy_button_text(self):
        self.copy_btn.setText(ICON_COPY)

    def update_text(self, new_text: str):
        self.raw_text = new_text
        if self.sender == "user":
            self.text_label.setText(new_text)
        else:
            rendered_html = MarkdownRenderer.render_markdown(new_text)
            self.text_label.setText(rendered_html)


class ChatTextArea(QTextEdit):
    send_requested = Signal()

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not (
            event.modifiers() & Qt.ShiftModifier
        ):
            event.accept()
            self.send_requested.emit()
            return
        super().keyPressEvent(event)


class ChatWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.host_url = EnvConfig.get_ollama_host()
        self.selected_model = EnvConfig.get_ollama_model()
        self.messages_history = []

        self.selected_workspace_path = None
        self.active_workspace_record = None

        self.current_worker = None
        self.active_stream_bubble = None

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Header Bar ---
        self.header = QFrame()
        self.header.setObjectName("ChatHeader")
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 10, 20, 10)

        star_brand = QLabel(ICON_ASSISTANT)
        star_brand.setStyleSheet(
            f"font-size: 15px; color: {COLOR_ACCENT_TERRACOTTA}; font-weight: bold;"
        )

        title_box = QHBoxLayout()
        title_box.setSpacing(6)

        self.title_lbl = QLabel("Workspace Chat")
        self.title_lbl.setStyleSheet(
            f"font-weight: 700; font-size: 14px; color: {COLOR_TEXT_PRIMARY};"
        )

        self.subtitle_lbl = QLabel(f"•  {self.selected_model} (LangChain)")
        self.subtitle_lbl.setStyleSheet(f"font-size: 12px; color: {COLOR_TEXT_MUTED};")

        title_box.addWidget(self.title_lbl)
        title_box.addWidget(self.subtitle_lbl)

        self.model_badge = QLabel(self.selected_model)
        self.model_badge.setStyleSheet(
            f"background-color: {COLOR_BG_HOVER}; color: {COLOR_TEXT_SECONDARY}; font-weight: 600; padding: 4px 10px; border-radius: 8px; font-size: 11px;"
        )

        self.clear_btn = QPushButton(LABEL_CLEAR)
        self.clear_btn.setObjectName("SecondaryButton")
        self.clear_btn.clicked.connect(self.clear_chat)

        header_layout.addWidget(star_brand)
        header_layout.addLayout(title_box)
        header_layout.addStretch()
        header_layout.addWidget(self.model_badge)
        header_layout.addWidget(self.clear_btn)

        main_layout.addWidget(self.header)

        # --- Scroll Area for Messages ---
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.messages_container = QWidget()
        self.messages_layout = QVBoxLayout(self.messages_container)
        self.messages_layout.setContentsMargins(
            MARGIN_CHAT_CONTAINER_LEFT_RIGHT,
            MARGIN_CHAT_CONTAINER_TOP_BOTTOM,
            MARGIN_CHAT_CONTAINER_LEFT_RIGHT,
            MARGIN_CHAT_CONTAINER_TOP_BOTTOM,
        )
        self.messages_layout.setSpacing(SPACING_MESSAGES)
        self.messages_layout.addStretch()

        self.scroll_area.setWidget(self.messages_container)
        main_layout.addWidget(self.scroll_area, stretch=1)

        # Initial Welcome Message
        self._add_assistant_message(
            f"Hello! How can I assist you in your workspace today? Powered by **LangChain ChatOllama ({self.selected_model})** engine."
        )

        # --- Bottom Input Area Container ---
        input_container = QFrame()
        input_container.setObjectName("InputBarContainer")
        input_layout = QVBoxLayout(input_container)
        input_layout.setContentsMargins(16, 6, 16, 8)
        input_layout.setSpacing(4)

        # 1. Small Attachment Bar above the chatbox
        attachment_bar = QHBoxLayout()
        attachment_bar.setContentsMargins(0, 0, 0, 0)
        attachment_bar.setSpacing(8)

        self.attach_btn = QPushButton(ICON_ATTACH)
        self.attach_btn.setObjectName("AttachCircleButton")
        self.attach_btn.setFixedSize(BUTTON_ATTACH_SIZE, BUTTON_ATTACH_SIZE)
        self.attach_btn.setCursor(Qt.PointingHandCursor)
        self.attach_btn.setToolTip("Attach workspace folder")
        self.attach_btn.clicked.connect(self.select_workspace_folder)

        # Folder Pill Badge
        self.folder_pill_frame = QFrame()
        self.folder_pill_frame.setObjectName("FolderPillFrame")
        self.folder_pill_frame.setVisible(False)
        folder_pill_layout = QHBoxLayout(self.folder_pill_frame)
        folder_pill_layout.setContentsMargins(6, 1, 4, 1)
        folder_pill_layout.setSpacing(4)

        self.folder_pill_label = QLabel()
        self.folder_pill_label.setObjectName("FolderPillLabel")

        self.folder_remove_btn = QPushButton(ICON_REMOVE)
        self.folder_remove_btn.setObjectName("FolderRemoveButton")
        self.folder_remove_btn.setCursor(Qt.PointingHandCursor)
        self.folder_remove_btn.setToolTip("Detach workspace folder")
        self.folder_remove_btn.clicked.connect(self.clear_workspace_folder)

        folder_pill_layout.addWidget(self.folder_pill_label)
        folder_pill_layout.addWidget(self.folder_remove_btn)

        attachment_bar.addWidget(self.attach_btn)
        attachment_bar.addWidget(self.folder_pill_frame)
        attachment_bar.addStretch()

        input_layout.addLayout(attachment_bar)

        # 2. Text Input Box Frame
        input_box_frame = QFrame()
        input_box_frame.setObjectName("InputBoxFrame")
        input_box_layout = QHBoxLayout(input_box_frame)
        input_box_layout.setContentsMargins(8, 3, 8, 3)
        input_box_layout.setSpacing(8)

        # Multi-line text area
        self.input_edit = ChatTextArea()
        self.input_edit.setObjectName("ChatInputBar")
        self.input_edit.setPlaceholderText(PLACEHOLDER_INPUT)
        self.input_edit.setMinimumHeight(INPUT_BAR_MIN_HEIGHT)
        self.input_edit.setMaximumHeight(INPUT_BAR_MAX_HEIGHT)
        self.input_edit.send_requested.connect(self.send_message)

        # Circular Send & Stop Buttons
        self.send_btn = QPushButton(LABEL_SEND)
        self.send_btn.setObjectName("SendBarButton")
        self.send_btn.setFixedSize(BUTTON_SEND_WIDTH, BUTTON_SEND_HEIGHT)
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.clicked.connect(self.send_message)

        self.stop_btn = QPushButton(LABEL_STOP)
        self.stop_btn.setObjectName("StopButton")
        self.stop_btn.setFixedSize(BUTTON_SEND_WIDTH, BUTTON_SEND_HEIGHT)
        self.stop_btn.setCursor(Qt.PointingHandCursor)
        self.stop_btn.setVisible(False)
        self.stop_btn.clicked.connect(self.stop_generation)

        input_box_layout.addWidget(self.input_edit, stretch=1)
        input_box_layout.addWidget(self.send_btn, alignment=Qt.AlignVCenter)
        input_box_layout.addWidget(self.stop_btn, alignment=Qt.AlignVCenter)

        input_layout.addWidget(input_box_frame)
        main_layout.addWidget(input_container)

    def select_workspace_folder(self):
        """Open folder dialog, save workspace metadata to SQLite, and display badge."""
        folder_path = QFileDialog.getExistingDirectory(
            self, "Select Workspace Folder", os.path.expanduser("~")
        )
        if folder_path:
            self.selected_workspace_path = folder_path
            self.active_workspace_record = db_manager.save_workspace(folder_path)
            folder_name = self.active_workspace_record["folder_name"]
            self.folder_pill_label.setText(f"{ICON_FOLDER} {folder_name}")
            self.folder_pill_frame.setVisible(True)

    def clear_workspace_folder(self):
        """Detach current workspace folder and reset active workspace in db_manager."""
        self.selected_workspace_path = None
        self.active_workspace_record = None
        db_manager.set_active_workspace(None)
        self.folder_pill_label.setText("")
        self.folder_pill_frame.setVisible(False)

    def set_host_url(self, host_url: str):
        self.host_url = host_url

    def set_model(self, model_name: str):
        self.selected_model = model_name
        self.model_badge.setText(model_name)
        self.subtitle_lbl.setText(f"•  {model_name} (LangChain)")

    def clear_chat(self):
        self.messages_history.clear()
        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._add_assistant_message("Conversation reset. How can I help you?")

    def get_effective_system_prompt(self) -> str:
        """Combine official system_prompt with live attached workspace context metadata."""
        base_prompt = get_system_prompt()
        ws_context = db_manager.get_workspace_context_prompt(
            self.selected_workspace_path
        )
        return f"{base_prompt}\n\n{ws_context}"

    def _is_worker_running(self) -> bool:
        """Safely check if current worker thread is running without Shiboken RuntimeError."""
        if not self.current_worker:
            return False
        try:
            return self.current_worker.isRunning()
        except RuntimeError:
            return False

    def send_message(self):
        text = self.input_edit.toPlainText().strip()
        if not text:
            return

        # Stop previous worker thread safely if running
        if self._is_worker_running():
            try:
                self.current_worker.stop()
                self.current_worker.wait(1000)
            except RuntimeError:
                pass

        self.input_edit.clear()

        self._add_user_message(text)
        self.messages_history.append({"role": "user", "content": text})

        # Hide send button and show ONLY stop button during AI generation
        self.send_btn.setVisible(False)
        self.stop_btn.setVisible(True)

        self.active_stream_bubble = MessageBubbleWidget("assistant", "Thinking...")
        self.messages_layout.insertWidget(
            self.messages_layout.count() - 1, self.active_stream_bubble
        )
        self._scroll_to_bottom()

        effective_system_prompt = self.get_effective_system_prompt()

        self.current_worker = LangChainRunnerWorker(
            host_url=self.host_url,
            model=self.selected_model,
            messages=self.messages_history,
            system_prompt=effective_system_prompt,
        )
        self.current_worker.token_received.connect(self._on_token_received)
        self.current_worker.finished_signal.connect(self._on_stream_finished)
        self.current_worker.start()

    @Slot(str)
    def _on_token_received(self, token: str):
        if self.active_stream_bubble:
            curr = self.active_stream_bubble.raw_text
            if curr == "Thinking...":
                curr = ""
            new_text = curr + token
            self.active_stream_bubble.update_text(new_text)
            self._scroll_to_bottom()

    @Slot(str, str)
    def _on_stream_finished(self, full_text: str, error_msg: str):
        # Reveal send button and hide stop button when AI generation is complete
        self.send_btn.setEnabled(True)
        self.send_btn.setVisible(True)
        self.stop_btn.setVisible(False)

        if error_msg:
            final_text = f"⚠️ [Error: {error_msg}]"
            if self.active_stream_bubble:
                self.active_stream_bubble.update_text(final_text)
        elif self.active_stream_bubble:
            if not full_text and self.active_stream_bubble.raw_text == "Thinking...":
                final_text = "No response generated."
                self.active_stream_bubble.update_text(final_text)
            else:
                final_text = self.active_stream_bubble.raw_text
            self.messages_history.append({"role": "assistant", "content": final_text})

        self.active_stream_bubble = None
        self._scroll_to_bottom()

    def stop_generation(self):
        if self._is_worker_running():
            try:
                self.current_worker.stop()
            except RuntimeError:
                pass

    def _add_user_message(self, text: str):
        bubble = MessageBubbleWidget("user", text)
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, bubble)
        self._scroll_to_bottom()

    def _add_assistant_message(self, text: str):
        bubble = MessageBubbleWidget("assistant", text)
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, bubble)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        self.scroll_area.verticalScrollBar().setValue(
            self.scroll_area.verticalScrollBar().maximum()
        )
