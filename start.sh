#!/bin/bash

# AI Chatbot One-Click Launcher
# This script automates the environment setup and starts the server.

# Colors for better output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}===================================================${NC}"
echo -e "${GREEN}       Starting AI Assistant    ${NC}"
echo -e "${BLUE}===================================================${NC}"

# 1. Environment Detection
echo -e "🔍 Checking environment..."

if ! command -v python3 &> /dev/null
then
    echo -e "${RED}❌ Python3 not found. Please install Python 3.10+ and try again.${NC}"
    exit 1
fi

# 2. Virtual Environment Setup
if [ ! -d "venv" ]; then
    echo -e "🛠️  Creating virtual environment..."
    python3 -m venv venv || { echo -e "${RED}❌ Failed to create virtual environment.${NC}"; exit 1; }
fi

source venv/bin/activate

# 3. Dependency Installation
echo -e " Installing/Updating dependencies..."
pip install --upgrade pip
pip install -r requirements.txt || { echo -e "${RED}❌ Dependency installation failed.${NC}"; exit 1; }

# 4. Environment Variables Check
if [ ! -f ".env" ]; then
    echo -e "  .env file not found. Creating a template..."
    echo "GEMINI_API_KEY=YOUR_API_KEY_HERE" > .env
    echo "ORGANIZATION_NAME=\"AI Assistant\"" >> .env
    echo "ORGANIZATION_INFO=\"Expert support assistant\"" >> .env
    echo "CONTACT_INFO=\"support@example.com\"" >> .env
    echo -e "${BLUE}PLEASE EDIT .env AND ADD YOUR GEMINI_API_KEY${NC}"
fi

# Check for API Key
source .env
if [[ -z "$GEMINI_API_KEY" || "$GEMINI_API_KEY" == "YOUR_API_KEY_HERE" ]]; then
    echo -e "${RED} GEMINI_API_KEY is missing or invalid in .env!${NC}"
    echo -e "Please get one at: https://aistudio.google.com/app/apikey"
    exit 1
fi

# 5. Starting the Application
echo -e "${GREEN} Setup complete! Launching FastAPI server...${NC}"
echo -e "${BLUE} Server will be available at: http://localhost:8000${NC}"
echo -e "${BLUE}---------------------------------------------------${NC}"

# Start the uvicorn server
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
