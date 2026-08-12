CLAUDE_THEME_QSS = """
/* Global Styling - Pristine Minimalist Aesthetic */
QWidget {
    background-color: #fcfbf9;
    color: #2d2d2a;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
}

/* Sidebar Styles */
#SidebarWidget {
    background-color: #f4f3ef;
    border-right: 1px solid #e7e6e0;
}

/* Scroll Area & Canvas */
QScrollArea {
    border: none;
    background-color: #fcfbf9;
}

QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #dcdbd5;
    min-height: 20px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #b5b4ad;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    border: none;
    background: none;
}

/* Sidebar Inputs & Combos */
QLineEdit {
    background-color: #ffffff;
    color: #2d2d2a;
    border: 1px solid #e2e1db;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}

QComboBox {
    background-color: #ffffff;
    color: #2d2d2a;
    border: 1px solid #e2e1db;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}

QLineEdit:focus, QComboBox:focus {
    border: 1px solid #b5b4ad;
}

QComboBox::drop-down {
    border: none;
    width: 16px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #2d2d2a;
    border: 1px solid #e2e1db;
    selection-background-color: #f0efe9;
    selection-color: #1d1d1f;
    border-radius: 6px;
    padding: 2px;
}

/* Buttons */
QPushButton {
    background-color: #2d2d2a;
    color: #ffffff;
    font-weight: 500;
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
}

QPushButton:hover {
    background-color: #1d1d1f;
}

QPushButton:disabled {
    background-color: #e7e6e0;
    color: #9e9d96;
}

#SecondaryButton {
    background-color: #ffffff;
    color: #2d2d2a;
    border: 1px solid #e2e1db;
}

#SecondaryButton:hover {
    background-color: #f4f3ef;
    border-color: #d8d7d0;
}

#NewChatButton {
    background-color: #ffffff;
    color: #2d2d2a;
    border: 1px solid #e2e1db;
    font-weight: 600;
    padding: 6px 10px;
    border-radius: 8px;
    text-align: left;
    font-size: 12px;
}

#NewChatButton:hover {
    background-color: #edece6;
    border-color: #d8d7d0;
}

/* Copy Action Button */
#CopyButton {
    background-color: transparent;
    color: #73736c;
    border: none;
    font-size: 11px;
    padding: 2px 6px;
    border-radius: 4px;
}

#CopyButton:hover {
    background-color: #f0efe9;
    color: #1d1d1f;
}

/* Circular Avatars */
#AvatarCircleUser {
    background-color: #e2e8f0;
    color: #475569;
    border-radius: 14px;
    font-size: 12px;
    font-weight: bold;
}

#AvatarCircleAssistant {
    background-color: #d97757;
    color: #ffffff;
    border-radius: 14px;
    font-size: 13px;
    font-weight: bold;
}

/* Full Width Integrated Input Container & Box Frame */
#InputBarContainer {
    background-color: #fcfbf9;
    border-top: 1px solid #e7e6e0;
}

#InputBoxFrame {
    background-color: #ffffff;
    border: 1px solid #e2e1db;
    border-radius: 12px;
}

#InputBoxFrame:focus-within {
    border: 1px solid #a8a79f;
}

#ChatInputBar {
    background: transparent;
    border: none;
    color: #2d2d2a;
    font-size: 13px;
    padding: 2px 4px;
}

/* Small Circular Attachment Button (+) */
#AttachCircleButton {
    background-color: #f0efe9;
    color: #73736c;
    font-weight: bold;
    border: 1px solid #e2e1db;
    border-radius: 12px;
    font-size: 13px;
    padding: 0px;
}

#AttachCircleButton:hover {
    background-color: #e2e1db;
    color: #1d1d1f;
}

/* Folder Pill Badge */
#FolderPillFrame {
    background-color: #f4f3ef;
    border: 1px solid #e2e1db;
    border-radius: 10px;
    padding: 2px 6px;
}

#FolderPillLabel {
    font-size: 11px;
    color: #2d2d2a;
    font-weight: 500;
}

#FolderRemoveButton {
    background-color: transparent;
    color: #73736c;
    border: none;
    font-size: 12px;
    font-weight: bold;
    padding: 0px 4px;
    border-radius: 8px;
}

#FolderRemoveButton:hover {
    background-color: #e2e1db;
    color: #dc2626;
}

/* Circular Send & Stop Buttons */
#SendBarButton {
    background-color: #2d2d2a;
    color: #ffffff;
    font-weight: 700;
    border: none;
    border-radius: 17px;
    font-size: 14px;
    padding: 0px;
}

#SendBarButton:hover {
    background-color: #1d1d1f;
}

#SendBarButton:disabled {
    background-color: #e7e6e0;
    color: #b5b4ad;
}

#StopButton {
    background-color: #dc2626;
    color: #ffffff;
    font-weight: 700;
    border: none;
    border-radius: 17px;
    font-size: 14px;
    padding: 0px;
}

#StopButton:hover {
    background-color: #b91c1c;
}

/* Sidebar Section Container */
#SectionFrame {
    background-color: #ffffff;
    border: 1px solid #e7e6e0;
    border-radius: 10px;
}

/* Header */
#ChatHeader {
    background-color: #fcfbf9;
    border-bottom: 1px solid #ebeae4;
}

/* Status Labels */
#StatusBadgeConnected {
    color: #16a34a;
    font-weight: 600;
}

#StatusBadgeDisconnected {
    color: #dc2626;
    font-weight: 600;
}
"""
