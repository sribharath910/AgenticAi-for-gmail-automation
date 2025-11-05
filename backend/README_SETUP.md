Backend setup for Agentic AI Email Assistant

This document lists the recommended steps to prepare the backend environment on Windows (PowerShell).

Prerequisites
- Python 3.11 (recommended) installed and available via the `py` launcher.
- Google Cloud OAuth Client credentials (downloaded JSON) if you plan to use Gmail/Calendar integrations.

Automatic helper
- A helper script is provided at `scripts/setup-backend.ps1` which:
  - Creates a `venv` virtual environment (if missing)
  - Upgrades `pip` and installs dependencies from `backend/requirements.txt`
  - Checks for `backend/app/credentials.json` and explains how to run the interactive auth setup

Manual steps (quick)
1. Create a virtual environment and activate it (PowerShell):

```powershell
py -3.11 -m venv venv
venv\Scripts\Activate
```

2. Install dependencies for the backend:

```powershell
pip install --upgrade pip setuptools wheel
pip install -r backend/requirements.txt
```

3. Place your Google OAuth client secrets in `backend/app/credentials.json` (download from Google Cloud Console -> OAuth Client ID -> Desktop)

4. Run the interactive auth setup to generate a token (opens browser):

```powershell
python backend/auth_setup.py
```

This writes `backend/app/token.pickle` which the backend uses for Gmail access.

5. Start the API server (Uvicorn):

```powershell
python -m uvicorn api_server:app --host 0.0.0.0 --port 5000
```

Environment variables
- The project reads several environment variables (see `main.py` and other modules). Create a `.env` file in the repo root with values such as:

```
GROQ_API_KEY=your_groq_api_key
MODEL_NAME=your_model_name
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
```

Notes & troubleshooting
- If you see numpy import errors when importing `crewai`, recreate the venv using a supported CPython (3.11) and install binary numpy wheels:

```powershell
py -3.11 -m venv venv
venv\Scripts\Activate
pip install --no-cache-dir --prefer-binary numpy
pip install -r backend/requirements.txt
```

- Don’t commit `credentials.json` or `token.pickle` to version control. Add them to `.gitignore` if necessary.

If you want, I can run the helper script now or execute the auth setup for you (it will open a browser). Let me know which action to take next.