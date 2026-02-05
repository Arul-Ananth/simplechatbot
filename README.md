# Simple CrewAI + Ollama Desktop Chat (PySide6)

## What this is
A minimal desktop chatbot UI using **PySide6**, **CrewAI**, and a local **Ollama** server.

## Requirements
- Python 3.12
- Ollama running locally

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configure Ollama
Edit `config.yaml`:
```yaml
ollama_base_url: "http://localhost:11434"
model: "ollama/llama3.1"
```

## Run
```powershell
python app.py
```

## Notes
- The model string should be in the form `ollama/<model_name>`.
- If you installed a different model, update `config.yaml`.