# AI-First CRM – HCP Log Interaction Module

A full-stack AI-powered CRM screen for pharmaceutical field representatives to log HCP interactions via a **structured form** or a **conversational AI chat**.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite + Redux Toolkit |
| Backend | Python FastAPI |
| AI Agent | LangGraph (StateGraph) |
| LLM (primary) | Groq – `gemma2-9b-it` |
| LLM (reasoning) | Groq – `llama-3.3-70b-versatile` |
| Database | SQLite (via SQLAlchemy) |
| Font | Google Inter |

## LangGraph Agent Tools

| # | Tool | Description |
|---|---|---|
| 1 | `extract_entities` | Parses free text → structured fields using `gemma2-9b-it` |
| 2 | `log_interaction` | Saves interaction to SQLite DB |
| 3 | `edit_interaction` | Modifies an existing interaction record |
| 4 | `suggest_follow_ups` | Generates 3 follow-up actions using `llama-3.3-70b-versatile` |
| 5 | `search_hcp` | Searches HCP master database |
| 6 | `summarize_notes` | Condenses voice notes / long text using `gemma2-9b-it` |

## Setup

### 1. Add your Groq API Key

Edit `backend/.env`:
```
GROQ_API_KEY=your_actual_groq_api_key_here
```
Get a free key at: https://console.groq.com

### 2. Backend

```bash
# From project root
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
cd ..
python -m uvicorn backend.main:app --reload --app-dir "Log Interaction"
```

Or use the helper script:
```bash
./start_backend.sh
```

API docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## Usage

1. **Chat flow**: Type in the AI Assistant panel, e.g.:
   > *"Met Dr. Anjali Sharma on April 19 at Apollo Hospital. Discussed OncoBoost efficacy and Phase III data. She was very receptive (positive sentiment). Shared the OncoBoost brochure and distributed 2 sample packs."*
   
   → The form auto-fills all fields with animated blue highlights.
   → AI responds: *"Interaction logged successfully! The details (HCP Name, Date, Sentiment and Materials) have been automatically populated..."*

2. **Form flow**: Fill the form manually and click **Save Interaction**.

3. **Follow-ups**: Click any AI Suggested Follow-up to append it to the Follow-up Actions field.
