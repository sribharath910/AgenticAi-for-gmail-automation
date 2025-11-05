# Email Assistant Backend

The backend server for the AI-powered Email Assistant application.

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
python main.py
```

The server will start at http://localhost:5000

## API Endpoints

- `POST /api/process-emails`: Process and categorize emails
- `GET /api/health`: Health check endpoint

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── config.py        # Application configuration
│   ├── models.py        # Pydantic models
│   └── email_processor.py  # Email processing logic
├── main.py             # FastAPI application
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Development

1. Install additional dependencies:
```bash
pip install -r requirements.txt
```

2. Run the server in development mode:
```bash
uvicorn main:app --reload --port 5000
```
