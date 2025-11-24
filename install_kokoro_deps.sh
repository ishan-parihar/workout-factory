#!/bin/bash
# Script to install kokoro-onnx dependencies locally

echo "Installing kokoro-onnx dependencies locally..."

# Install kokoro-onnx and soundfile to user directory
pip install --user kokoro-onnx soundfile

echo "Dependencies installed successfully!"
echo "Note: You may need to add ~/.local/bin to your PATH"
echo "export PATH=\$PATH:~/.local/bin"