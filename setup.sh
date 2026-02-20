#!/bin/bash
# Setup script for Pluto X Obstacle Detection
echo "Setting up Pluto X Obstacle Detection..."

# Check if python3 is installed
if ! command -v python3 &> /dev/null
then
    echo "Python 3 could not be found. Please install Python 3."
    exit
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv venv
fi

echo "Installing requirements into virtual environment..."
./venv/bin/pip install -r requirements.txt

echo "Setup complete!"
echo "Make sure you are connected to the Pluto X Wi-Fi."
echo "To run the project, use:"
echo "./venv/bin/python main.py"
