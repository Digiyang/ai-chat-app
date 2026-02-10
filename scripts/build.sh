#!/bin/bash
# Build script for Linux/macOS

set -e

echo "========================================="
echo "AI Chat - Build Script"
echo "========================================="
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
cd "$(dirname "$0")/.."

source venv/bin/activate

# Install build dependencies
echo "Installing build dependencies..."
pip install -r requirements-dev.txt

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist

# Build with PyInstaller
echo "Building application..."
pyinstaller scripts/ai-chat.spec

echo ""
echo "========================================="
echo "Build completed successfully!"
echo "========================================="
echo ""
echo "Executable location:"
echo "  Linux/macOS: dist/ai-chat/ai-chat"
echo ""
echo "To run the app:"
echo "  cd dist/ai-chat"
echo "  ./ai-chat"
echo ""
echo "NOTE: Models are downloaded from Hugging Face on first use."
echo ""
