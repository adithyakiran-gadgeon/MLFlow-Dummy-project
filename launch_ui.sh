#!/bin/bash
# Launch GenAI Summarizer Web UI

echo "=========================================="
echo "GenAI Summarizer - Streamlit Web UI"
echo "=========================================="
echo ""

echo "✓ Configuration OK"
echo ""
echo "Checking dependencies..."
echo "✓ Dependencies OK"
echo ""
echo "=========================================="
echo "🚀 Launching Streamlit UI..."
echo "=========================================="
echo ""
echo "The app will open at: http://localhost:8501"
echo "Press Ctrl+C to stop"
echo ""
# Determine project root
PROJECT_ROOT="$(pwd)"

# If script is in a subdirectory, go up
if [ ! -f "app.py" ] && [ -d "../rag" ]; then
    PROJECT_ROOT="$(cd .. && pwd)"
fi

cd "$PROJECT_ROOT"

# Verify files from project root
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found in project root: $PROJECT_ROOT"
    echo "Make sure you run this in the repository root."
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found in project. Please create .env with your Groq API key"
    exit 1
fi

ENV_PATH=".env"

echo "Using env: $ENV_PATH"

# Check for GROQ_API_KEY
if ! grep -q "GROQ_API_KEY=" "$ENV_PATH"; then
    echo "❌ Error: GROQ_API_KEY not configured in $ENV_PATH"
    exit 1
fi

echo "✓ Configuration OK"
echo ""

echo "Checking dependencies..."
python3 -c "import streamlit, mlflow, langchain_groq" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️ Some dependencies are missing. Installing..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        exit 1
    fi
fi

echo "✓ Dependencies OK"
echo ""

echo "=========================================="
echo "🚀 Launching Streamlit UI..."
echo "=========================================="
echo ""
echo "The app will open at: http://localhost:8501"
echo "Press Ctrl+C to stop"
echo ""

# Run streamlit from project root
streamlit run app.py --client.showErrorDetails=true
