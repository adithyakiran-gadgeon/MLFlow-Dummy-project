# GenAI Summarizer: Production-Grade LLM Summarization

A modular, production-ready text summarization system powered by **LangChain**, **Groq/Ollama**, and **MLflow 3.x**. Features iterative refinement, full observability, and experiment tracking.

## 🎯 Key Features

✅ **Multi-Provider Support**: Switch between **Groq** (remote) and **Ollama** (local) seamlessly.  
✅ **Iterative Refinement**: High-quality summaries through multi-pass refinement loops.  
✅ **Full Observability**: Every LLM call is traced using **MLflow Tracing** (GenAI Experiment View).  
✅ **Experiment Management**: Track prompts, model parameters, and results in MLflow.  
✅ **Interactive UI**: Sleek Streamlit interface for real-time experimentation.  
✅ **Production Ready**: Fully instrumented with logging and metrics.

---

## 🏗️ Architecture

```
GenAI Summarizer
├── config.py                 # Centralized parameters & model settings
├── summarizer.py             # Core logic: Iterative summarization + MLflow logging
├── app.py                    # Streamlit Web UI
└── mlruns/                   # MLflow experiment data & artifacts
```

---

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone and enter directory
cd genai_research_assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure your API key in .env
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### 2. Start MLflow Tracking Server

```bash
# In a separate terminal
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns
```

### 3. Launch the UI

```bash
bash launch_ui.sh
```

Visit: **http://localhost:8501**

---

## 📊 MLflow Integration

This project leverages **MLflow 3.x** for advanced LLM observability:

- **Traces Tab**: View the full hierarchy of LLM calls, including system prompts and iterative refinements.
- **Experiment Tracking**: Compare different summarization styles and model parameters across runs.
- **Artifacts**: Input text and final summaries are automatically saved as artifacts.

---

## 🔧 Configuration

All settings are managed in `config.py` and can be overridden via `.env`:

- `LLM_PROVIDER`: `groq` or `ollama`
- `GROQ_API_KEY`: Your Groq API key (starts with `gsk_`)
- `GROQ_MODEL`: Default is `mixtral-8x7b-32768`
- `DEFAULT_NUM_ITERATIONS`: Default number of refinement passes

---

## 📖 Usage Examples

### Python API

```python
from genai_research_assistant.summarizer import Summarizer

# Initialize
summarizer = Summarizer(provider="groq")

# Summarize with refinement
result = summarizer.summarize(
    text="Long input text here...",
    style="detailed",
    num_iterations=2
)

print(result.final_summary)

# Log to MLflow
summarizer.log_to_mlflow(result)
```

---

## 📄 License

MIT License
