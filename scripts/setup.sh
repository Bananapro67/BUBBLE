#!/usr/bin/env bash
# Nexus-Prime Setup Script for macOS/Linux

set -e

# Colors for output
RED='\03P[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}Starting Nexus Prime Installation...${NC}"

# OS Detection
OS="$(uname -s)"
echo -e "${GREEN}✓ Detected OS: ${OS}${NC}"

# Check for Git
if ! command -v git &> /dev/null; then
    echo -e "${RED}Git is not installed. Please install Git and try again.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Git found${NC}"

# Check for Python 3.11+
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo -e "${RED}Python 3 is not installed. Please install Python 3.11+ and try again.${NC}"
    exit 1
fi

PY_VERSION=$($PYTHON_CMD -c 'import sys; print(sys.version_info >= (3, 11))')
if [ "$PY_VERSION" != "True" ]; then
    echo -e "${RED}Python 3.11 or higher is required. Please upgrade your Python version.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3.11+ found${NC}"

# Clone repository if not already in one
if [ ! -d ".git" ]; then
    echo -e "${YELLOW}Cloning Nexus-Prime repository...${NC}"
    git clone https://github.com/Bananapro67/BUBBLE.git nexus-prime
    cd nexus-prime
else
    echo -e "${GREEN}✓ Already in a git repository${NC}"
fi

# Set up Python virtual environment
echo -e "${YELLOW}Setting up Python virtual environment...${NC}"
$PYTHON_CMD -m venv venv
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

# Launch the TUI Wizard
echo -e "${GREEN}Installation complete! Launching Nexus-Prime Setup Wizard...${NC}"
if [ -t 0 ]; then
    PYTHONPATH=. python nexus_prime/main.py
else
    if [ -r /dev/tty ]; then
        PYTHONPATH=. python nexus_prime/main.py < /dev/tty
    else
        echo -e "${YELLOW}Non-interactive stdin detected and /dev/tty is unavailable.${NC}"
        PYTHONPATH=. python nexus_prime/main.py
    fi
fi
