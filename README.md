# College Info Chatbot (ML + Streamlit)

A simple chatbot that provides information about colleges. It matches user-entered college names, shows key details, and can optionally use the Gemini model to generate richer answers. Users can also leave feedback (rating and comments).

## Features
- Local fuzzy/semantic matching for college names
- Basic knowledge base with sample colleges (CSV/JSON)
- Streamlit UI for chat-like interaction
- Gemini AI integration (Google Generative AI)
- Feedback capture to a CSV file

## Quick Start

1. Create virtual environment (recommended):
```bash
python -m venv .venv
. .venv/Scripts/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the app:
```bash
streamlit run app.py
```

4. Gemini API key (PowerShell):
```powershell
$env:GEMINI_API_KEY = "your-gemini-key"
```
Note: The code also includes a fallback default key for convenience, but you should set your own key via `GEMINI_API_KEY` in real projects.

## Project Structure
```
Chat Bot/
  app.py                # Streamlit UI
  data/colleges.csv     # Sample dataset
  data/__init__.py
  src/
    __init__.py
    data_loader.py      # Load/search utilities
    responder.py        # Local + Gemini response logic
  requirements.txt
  README.md
```

## Notes
- Replace the sample dataset with your own for better coverage.
- If no API key is set, the app tries the default key but may fail if invalid or rate-limited.
