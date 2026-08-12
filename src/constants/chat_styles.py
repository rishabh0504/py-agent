"""Chat Window Styling and Layout Constants.

All styling parameters for ChatWindow, MessageBubbles, Avatars, and Input Controls
are configured here for easy customization.
"""

# --- Color Palette ---
COLOR_BG_PRIMARY = "#fcfbf9"
COLOR_BG_SIDEBAR = "#f4f3ef"
COLOR_BG_CARD = "#ffffff"
COLOR_BG_HOVER = "#f0efe9"

COLOR_TEXT_PRIMARY = "#1d1d1f"
COLOR_TEXT_SECONDARY = "#2d2d2a"
COLOR_TEXT_MUTED = "#73736c"
COLOR_TEXT_SUBTLE = "#94a3b8"

COLOR_ACCENT_TERRACOTTA = "#d97757"
COLOR_USER_NAME = "#475569"

COLOR_AVATAR_USER_BG = "#e2e8f0"
COLOR_AVATAR_USER_TEXT = "#475569"
COLOR_AVATAR_ASSISTANT_BG = "#d97757"
COLOR_AVATAR_ASSISTANT_TEXT = "#ffffff"

COLOR_BORDER = "#e2e1db"
COLOR_BORDER_FOCUS = "#a8a79f"
COLOR_BORDER_SUBTLE = "#ebeae4"

# --- Typography & Fonts ---
FONT_FAMILY = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
FONT_SIZE_BODY = "13px"
FONT_SIZE_HEADER = "14px"
FONT_SIZE_BADGE = "11px"
FONT_SIZE_TIMESTAMP = "10px"
FONT_SIZE_BRAND = "15px"

# --- Dimensions & Layout Constraints ---
AVATAR_SIZE = 28
USER_MESSAGE_MAX_WIDTH = 620
INPUT_BAR_MIN_HEIGHT = 20
INPUT_BAR_MAX_HEIGHT = 60
BUTTON_SEND_WIDTH = 35
BUTTON_SEND_HEIGHT = 35
BUTTON_ATTACH_SIZE = 24

MARGIN_CHAT_CONTAINER_TOP_BOTTOM = 16
MARGIN_CHAT_CONTAINER_LEFT_RIGHT = 24
SPACING_MESSAGES = 16
SPACING_CONTENT_ROW = 10
SPACING_FOOTER_ROW = 4

FOOTER_MARGIN_USER_RIGHT = 38
FOOTER_MARGIN_ASSISTANT_LEFT = 38

# --- Icons & Labels ---
ICON_USER = "👤"
ICON_ASSISTANT = "✦"
ICON_COPY = "📋"
ICON_COPIED = "✓"
ICON_ATTACH = "+"
ICON_FOLDER = "📁"
ICON_REMOVE = "×"

LABEL_USER = "You"
LABEL_ASSISTANT = "Lokal-AI"
LABEL_SEND = "↑"
LABEL_STOP = "🛑"
LABEL_CLEAR = "Clear chat"
PLACEHOLDER_INPUT = "Reply to Lokal-AI... (Enter to send, Shift+Enter for newline)"

# --- Code Block & Markdown Styles ---
CODE_BLOCK_BG = "#f4f3ef"
CODE_BLOCK_BORDER = "#e2e1db"
CODE_INLINE_BG = "#f0efe9"
CODE_INLINE_COLOR = "#d97757"
CODE_FONT_FAMILY = "monospace, SFMono-Regular, Consolas, sans-serif"
