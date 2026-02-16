#!/bin/bash
# Build script for Pong CTF binary
# Uses PyInstaller to create a standalone executable

set -e

echo "=== Pong CTF Build Script ==="

# Check if in virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source .env/bin/activate
fi

# Install PyInstaller if not present
if ! command -v pyinstaller &> /dev/null; then
    echo "Installing PyInstaller..."
    pip install pyinstaller
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build/ dist/ *.spec

# Download the model if not present (needed for bundling)
if [ ! -f "hand_landmarker.task" ]; then
    echo "Downloading hand landmarker model..."
    python -c "from camera import ensure_model; ensure_model()"
fi

# Build with PyInstaller
echo "Building binary..."
pyinstaller \
    --onefile \
    --name pong_ctf \
    --add-data "hand_landmarker.task:." \
    --hidden-import=mediapipe \
    --hidden-import=mediapipe.tasks \
    --hidden-import=mediapipe.tasks.python \
    --hidden-import=mediapipe.tasks.python.vision \
    --collect-all mediapipe \
    main.py

echo ""
echo "=== Build Complete ==="
echo "Binary location: dist/pong_ctf"
echo ""
echo "To run: ./dist/pong_ctf"
