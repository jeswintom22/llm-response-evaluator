# JudgeAI

JudgeAI compares two candidate responses for the same prompt using an OpenAI LLM judge. It validates judge output with Pydantic, computes a deterministic winner, renders a radar chart, and exports reports as JSON or Markdown.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
pip install -e ".[dev]"
```

3. Configure your API key:

```powershell
Copy-Item .env.example .env
```

Then set `OPENAI_API_KEY`.

## Run

```powershell
streamlit run app/streamlit_app.py
```

## Test

```powershell
pytest
```
