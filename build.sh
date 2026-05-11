#!/bin/bash
set -e

echo "=== SmartScan Build ==="

# Ensure virtual environment
if [ ! -d ".venv" ]; then
    echo "[0/3] Creating virtual environment..."
    uv venv
fi

# Install dependencies
echo "[1/3] Installing dependencies..."
uv pip install requests toml pyinstaller

# Build binary
echo "[2/3] Building binary..."
uv run pyinstaller smartscan.spec --clean --noconfirm

# Show result
echo "[3/3] Done!"
BINARY="dist/smartscan"
if [ -f "$BINARY" ]; then
    SIZE=$(du -h "$BINARY" | cut -f1)
    echo ""
    echo "Binary: $BINARY ($SIZE)"
    echo ""
    echo "To install:"
    echo "  cp $BINARY /usr/local/bin/smartscan"
else
    echo "ERROR: Build failed - binary not found"
    exit 1
fi
