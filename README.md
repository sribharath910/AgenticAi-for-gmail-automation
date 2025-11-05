# Email Assistant with Premium UI

A modern email management system with AI-powered email processing and a premium user interface.

## Features

- 🎨 Premium UI with smooth animations and transitions
- 📊 Real-time email processing dashboard
- 🎯 Smart email categorization and prioritization
- 🔒 Secure Gmail integration
- 🌙 Dark mode support
- 📱 Responsive design for all devices

## Project Structure

```
gmail-assistant/
├── api_server.py        # FastAPI backend server
├── crew.py             # Email processing core logic
├── frontend/           # Next.js frontend application
└── requirements.txt    # Python dependencies
```

## Setup Instructions

### Backend Setup

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up Google OAuth credentials:
   - Place your `credentials.json` in the `app/` directory
   - Run the application once to authenticate with Google

3. Start the FastAPI server:
   ```bash
   python api_server.py
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Usage

1. Open the web interface
2. Click the "Process Emails" button to start email processing
3. View and manage your emails in the premium dashboard interface
4. Use the sidebar navigation to switch between different views
5. Click on individual emails to view details and take actions

## Development

### Running in Development Mode

1. Start the backend server:
   ```bash
   python api_server.py
   ```

2. In a separate terminal, start the frontend:
   ```bash
   cd frontend
   npm run dev
   ```

### Building for Production

1. Build the frontend:
   ```bash
   cd frontend
   npm run build
   ```

2. Start the production server:
   ```bash
   npm start
   ```
