# PowerShell helper to set up backend environment for gmail-assistant
# Usage: Open PowerShell as Administrator (or normal user), cd to project root and run:
#   ./scripts/setup-backend.ps1

$ErrorActionPreference = 'Stop'
Write-Host "== Agentic AI Email Assistant: Backend Setup Helper =="

# 1. Ensure Python 3.11 is available
$pyExe = $null
try {
    & py -3.11 --version > $null 2>&1
    $pyExe = 'py -3.11'
} catch {
    try {
        & py -3 --version > $null 2>&1
        $pyExe = 'py -3'
        Write-Warning "Python 3.11 not found as 'py -3.11'. Using 'py -3' instead — make sure it's a supported CPython (3.10/3.11)."
    } catch {
        Write-Error "Python 3.x not found. Install Python 3.11 and retry."
        exit 1
    }
}
Write-Host "Using Python launcher: $pyExe"

# 2. Create virtual environment if missing
$venvDir = "venv"
if (-Not (Test-Path $venvDir)) {
    Write-Host "Creating virtual environment at $venvDir..."
    & $pyExe -m venv $venvDir
} else {
    Write-Host "Virtual environment already exists at $venvDir"
}

# 3. Install dependencies into venv (use venv\Scripts\python -m pip to avoid activation requirements)
$venvPython = Join-Path $venvDir "Scripts\python.exe"
if (-Not (Test-Path $venvPython)) {
    Write-Error "Couldn't find $venvPython — ensure venv was created successfully."
    exit 1
}

Write-Host "Upgrading pip..."
& $venvPython -m pip install --upgrade pip setuptools wheel

# Install backend requirements
$backendReq = "backend/requirements.txt"
$rootReq = "requirements.txt"
if (Test-Path $backendReq) {
    Write-Host "Installing backend requirements from $backendReq..."
    & $venvPython -m pip install -r $backendReq
} elseif (Test-Path $rootReq) {
    Write-Host "Installing requirements from $rootReq..."
    & $venvPython -m pip install -r $rootReq
} else {
    Write-Warning "No requirements.txt found. You may need to install dependencies manually."
}

# 4. Create backend/app directory structure if missing
$backendApp = "backend/app"
if (-Not (Test-Path $backendApp)) {
    New-Item -ItemType Directory -Path $backendApp | Out-Null
    Write-Host "Created directory: $backendApp"
}

# 5. Check for credentials.json
$credsPath = Join-Path $backendApp "credentials.json"
if (-Not (Test-Path $credsPath)) {
    Write-Warning "No Google OAuth credentials found at $credsPath."
    Write-Host "To run the full automation you'll need to download an OAuth client JSON from Google Cloud Console and save it to: $credsPath"
    Write-Host "If you have the file elsewhere, set the GMAIL_CREDENTIALS_PATH env var before running the app, or copy it to $credsPath."
} else {
    Write-Host "Found Google OAuth client at $credsPath"
}

# 6. Optionally run the backend auth setup to create token.pickle (interactive — opens browser)
Write-Host "\nNext interactive step: run the auth setup to create a token if you placed credentials.json." 
Write-Host "To run it now (it will open a browser for consent), execute:" 
Write-Host "  $venvPython backend/auth_setup.py"
Write-Host "or" 
Write-Host "  $venvPython -m backend.auth_setup"

# 7. How to run the API server
Write-Host "\nTo start the backend API (Uvicorn) use:"
Write-Host "  $venvPython -m uvicorn api_server:app --host 0.0.0.0 --port 5000"

Write-Host "\nEnvironment variables you may need to set (example .env):"
Write-Host "  GROQ_API_KEY=your_groq_key"
Write-Host "  MODEL_NAME=your_model_name"
Write-Host "  GOOGLE_CLIENT_ID=..."
Write-Host "  GOOGLE_CLIENT_SECRET=..."
Write-Host "  GMAIL_CREDENTIALS_PATH=backend/app/credentials.json  # optional"

Write-Host "\nSetup helper finished. If you want, run the auth setup now or start the API server as shown above."
