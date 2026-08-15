# 📧 Cold Mail Detector

Classifies any email as **Cold Email** (unsolicited outreach/sales pitch) or
**Genuine Email**, with a confidence score and reasons — using the Gemini API.

Supports single-email checking and batch mode (multiple emails → CSV export).

## Setup (VS Code)

### 1. Create project folder & open in VS Code
```
mkdir cold-mail-detector
cd cold-mail-detector
code .
```
Copy all the project files into this folder.

### 2. Create a virtual environment
```
python -m venv venv
```
Activate it:

Windows:
```
venv\Scripts\activate
```
Mac/Linux:
```
source venv/bin/activate
```

### 3. Install dependencies
```
pip install -r requirements.txt
```

### 4. Get a free Gemini API key
(Skip if you already have one from another project — you can reuse it.)
1. Go to https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key" → copy it

### 5. Set up your API key
Copy `.env.example` to a new file named `.env`, then paste your key:
```
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.5-flash
```
If `gemini-3.5-flash` isn't available on your key yet, change `GEMINI_MODEL`
in `.env` to whatever model your API key has access to (e.g. `gemini-2.0-flash`).

### 6. Run the app
```
streamlit run app.py
```
It will open automatically at http://localhost:8501

## Usage
1. **Single Email mode**: paste one email, click Analyze — get a label,
   confidence %, and bullet-point reasons.
2. **Batch mode**: paste multiple emails separated by a line with just `---`,
   click Analyze All — get a results table, downloadable as CSV.

## Project Structure
```
cold-mail-detector/
├── app.py              # Streamlit UI — main entry point
├── gemini_helper.py    # Gemini API calls + prompt engineering
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Tech Stack
- Frontend/UI: Streamlit
- Backend logic: Python
- AI: Google Gemini API

**Note:** `.env` (which holds your real API key) is excluded via `.gitignore`
and is never pushed to GitHub.

## Talking points for interviews
- Why LLM-based over rule-based: adapts to new phrasing patterns without
  hand-written keyword lists; trade-off is API cost + latency.
- Prompt is engineered to force strict JSON output so the UI can parse it
  reliably (`_extract_json` also strips ```json fences as a safety net).
- Batch mode reuses the same `analyze_email()` function — no duplicated logic.
