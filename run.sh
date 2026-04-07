#!/bin/bash

# Define the virtual environment directory name
VENV_DIR="venv"

# Check if the virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv "$VENV_DIR"
    echo "Virtual environment created."
fi

# Activate the virtual environment
source "$VENV_DIR/bin/activate"

# Install or upgrade dependencies quietly
echo "Checking and installing requirements..."
pip install -r requirements.txt --quiet

# Run the simulator
echo "Starting Chladni Simulator..."
python simulator.py

# Deactivate the environment when done
deactivate
