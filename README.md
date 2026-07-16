# Job Fit Agent 🎯

A free AI agent that reads your CV, compares it against a job description, tells you your
match %, missing skills, and gives you an outreach message + smart search links to find
people at the company — all with $0 cost tools.

## Setup (do this once)

### 1. Install Python
Make sure you have Python 3.10+ installed. Check with:
```
python --version
```

### 2. Open this folder in VS Code
```
cd job-fit-agent
code .
```

### 3. Create a virtual environment
```
python -m venv venv
```
Activate it:
- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

### 4. Install dependencies
```
pip install -r requirements.txt
```

### 5. Get your free Gemini API key
1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key"
4. Copy the key

### 6. Set up your .env file
1. Rename `.env.example` to `.env`
2. Paste your Gemini key into it:
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```
3. (Optional) Get a free Tavily key at https://tavily.com for the company insight feature
   and paste it in too. If you skip this, the app still works fine — that feature just
   shows a placeholder message.

### 7. Run the app
```
streamlit run app.py
```
It will open automatically in your browser at `http://localhost:8501`

## How to use it
1. Upload your CV as a PDF
2. Paste the job description text
3. (Optional) Type the company name + role title
4. Click **Analyze**
5. Read your match score, missing skills, and suggested outreach message
6. Click the search links to manually find and message relevant people

## Project structure
```
job-fit-agent/
├── app.py              # Streamlit UI — main entry point
├── cv_parser.py         # Extracts text from uploaded PDF
├── ai_analyzer.py        # Sends CV + JD to Gemini, returns structured fit analysis
├── company_search.py     # Optional company insight + safe search-link builder
├── requirements.txt
├── .env.example          # Copy to .env and fill in your keys
└── README.md
```

## Deploying for free (optional, once it works locally)
1. Push this folder to a GitHub repo
2. Go to https://share.streamlit.io
3. Connect your repo, select `app.py` as the entry point
4. Add your `GEMINI_API_KEY` (and `TAVILY_API_KEY` if used) under "Secrets" in the app settings
5. Deploy — free hosting, shareable link

## Notes / honest limitations
- This does **not** scrape LinkedIn or auto-find real emails — that breaks ToS and most
  "free" email-finder APIs only give ~25-50 free lookups/month anyway. Instead it gives you
  ready-to-click search links so you can find and message people yourself.
- Gemini's free tier (`gemini-1.5-flash`) has a generous daily limit, more than enough for
  personal use and even a small side-hustle.
- CV text extraction works on text-based PDFs. Scanned/image PDFs won't extract properly —
  export your CV as a real PDF (not a scanned photo) from Word/Canva/etc.
