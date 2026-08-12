# Lokal AI Workspace — PySide6 Ollama Desktop Agent

A pristine, minimalist PySide6 desktop GUI client for chatting with local [Ollama](https://ollama.ai) AI models. Powered by **LangChain**, real-time response streaming, live Markdown preview rendering, and customizable constants.

---

## Features

- **🦜🔗 LangChain ChatOllama Engine**: Powered by `langchain-ollama` with native message abstractions (`HumanMessage`, `AIMessage`, `SystemMessage`), streaming callbacks, and future **LangGraph** multi-agent graph readiness.
- **⚡ Local Ollama Engine Integration**: Asynchronous streaming API worker for fast, responsive streaming responses with zero UI freezes.
- **🎨 Configurable Styling & Constants**: All styling parameters (colors, fonts, dimensions, icons, button sizes) are centralized in `src/constants/chat_styles.py`.
- **📝 Live Markdown Preview Engine**: Modular `MarkdownRenderer` parsing headings (`#`), bold (`**`), italics (`*`), bullet lists (`-`), inline code, and styled fenced code blocks (```python ... ```).
- **👤 Circular Avatars & Copy Button**: Distinct circular avatar icons for User (`👤`) and Assistant (`✦`), plus a `📋` copy button for copying message content directly to clipboard with visual confirmation.
- **⚙️ Model Management**: Live sidebar displaying host connection status (`http://localhost:11434`), model selection dropdown (`qwen2.5-coder:7b`), and dynamic model tag fetching.
- **📦 Installable Package & macOS DMG**: Standard PEP 517 packaging with `lokal-ai` CLI launcher and `./build_dmg.sh` script to build standalone macOS `.app` bundles and `.dmg` installers.

---

## Installation

### 1. Prerequisites
- **Python 3.9+**
- **Ollama** installed and running locally:
  ```bash
  # Start Ollama engine
  ollama serve

  # Pull a local model
  ollama pull qwen2.5-coder:7b
  ```

### 2. Install Package
Clone the repository and install in editable mode:
```bash
git clone https://github.com/your-org/python-agent.git
cd python-agent

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies and editable package
pip install -e .
```

---

## Usage

### 🚀 Running the App
Launch the desktop client:
```bash
lokal-ai
# or
python main.py
```

### 🔥 Development Mode (Hot Reloading)

For live hot reloading during UI or styling development:

#### Option 1: Live Code Reloading with `jurigged` (No window restart needed)
```bash
jurigged -w src main.py
```
*(Hot-reloads modified functions, colors, and constants in real-time as you save!)*

#### Option 2: Auto-Restart with `watchfiles`
```bash
watchfiles "python main.py" src main.py
```

---

## Packaging for macOS (`.dmg`)

To build a standalone macOS `.app` bundle and `.dmg` installer for MacBook:
```bash
./build_dmg.sh
```
Output:
- `dist/Lokal-AI Workspace.app`
- `Lokal-AI-Workspace.dmg`

---

## Project Structure

```
python-agent/
├── main.py                          # Entry point script
├── pyproject.toml                   # PEP 517 build configuration
├── setup.py                         # Traditional installer script
├── build_dmg.sh                     # macOS PyInstaller & DMG build script
├── requirements.txt                 # Project dependencies
└── src/
    ├── constants/
    │   └── chat_styles.py           # Configurable UI constants (colors, fonts, sizes, icons)
    ├── core/
    │   ├── langchain_client.py      # LangChain ChatOllama engine wrapper
    │   ├── langchain_worker.py      # Asynchronous QThread worker for Qt UI
    │   ├── markdown_renderer.py     # Modular Markdown to HTML rich-text renderer
    │   └── theme.py                 # QSS stylesheet
    └── ui_components/
        ├── ui_widget.py             # Main Application Window container
        └── ui/
            ├── main_view.py         # Workspace Splitter view (Sidebar + ChatWindow)
            ├── sidebar.py           # Settings sidebar & model selector
            └── chat_window.py       # Chat canvas, message bubbles & input bar
```

---

## License

MIT License © Lokal AI Team
