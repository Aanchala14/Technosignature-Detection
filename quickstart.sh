#!/bin/bash

# Quick Start Script for Technosignature Detection Project
# This script sets up and runs the complete pipeline

echo "========================================"
echo "TECHNOSIGNATURE DETECTION - QUICK START"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install requirements
echo ""
echo "Installing dependencies..."
echo "(This may take a few minutes on first run)"
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating project directories..."
mkdir -p data/raw data/processed data/sample
mkdir -p results/plots results/reports
mkdir -p logs
echo "✓ Directories created"

# Run test
echo ""
echo "Running system tests..."
python test_setup.py

# Ask user if they want to run the full pipeline
echo ""
read -p "Run the full detection pipeline now? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo ""
    echo "Running full pipeline..."
    python main.py
    
    echo ""
    echo "========================================"
    echo "COMPLETE!"
    echo "========================================"
    echo ""
    echo "Results saved to:"
    echo "  - Plots: results/plots/"
    echo "  - Reports: results/reports/"
    echo ""
    echo "To explore interactively:"
    echo "  jupyter notebook notebooks/interactive_analysis.ipynb"
else
    echo ""
    echo "Setup complete! You can now:"
    echo "  1. Run the pipeline: python main.py"
    echo "  2. Run tests: python test_setup.py"
    echo "  3. Explore interactively: jupyter notebook"
fi

echo ""
echo "See GUIDE.md for detailed instructions"
echo "========================================"
