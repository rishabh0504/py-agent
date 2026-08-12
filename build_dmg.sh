#!/bin/bash
set -e

echo "🚀 Building macOS Standalone App & DMG Installer for Lokal-AI Workspace..."

# 1. Ensure pyinstaller is installed in virtualenv
if ! ./.venv/bin/pip show pyinstaller > /dev/null 2>&1; then
    echo "📦 Installing PyInstaller..."
    ./.venv/bin/pip install pyinstaller
fi

# 2. Clean previous build artifacts
echo "🧹 Cleaning previous builds..."
rm -rf build dist *.spec *.dmg

# 3. Build standalone macOS .app bundle using PyInstaller
echo "🔨 Compiling standalone .app bundle..."
./.venv/bin/pyinstaller --noconfirm --onedir --windowed \
    --name "Lokal-AI Workspace" \
    --add-data "src:src" \
    --osx-bundle-identifier "com.lokalai.workspace" \
    main.py

echo "✅ App Bundle created at: dist/Lokal-AI Workspace.app"

# 4. Check for create-dmg or create a simple DMG using hdiutil
if command -v create-dmg &> /dev/null; then
    echo "📦 Creating DMG Installer with create-dmg..."
    create-dmg \
        --volname "Lokal-AI Workspace" \
        --window-pos 200 120 \
        --window-size 600 400 \
        --icon-size 100 \
        --app-drop-link 400 185 \
        "Lokal-AI-Workspace.dmg" \
        "dist/Lokal-AI Workspace.app"
else
    echo "📦 Creating DMG Installer using native hdiutil..."
    mkdir -p dist/dmg_root
    cp -R "dist/Lokal-AI Workspace.app" dist/dmg_root/
    ln -s /Applications dist/dmg_root/Applications
    hdiutil create -volname "Lokal-AI Workspace" -srcfolder dist/dmg_root -ov -format UDZO "Lokal-AI-Workspace.dmg"
    rm -rf dist/dmg_root
fi

echo "🎉 Success! DMG Installer created at: $(pwd)/Lokal-AI-Workspace.dmg"
echo "💡 You can now open Lokal-AI-Workspace.dmg, drag 'Lokal-AI Workspace' into Applications, and launch it!"
