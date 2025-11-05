import os
import sys
import argparse
from dotenv import load_dotenv
from utils.user_preferences import UserPreferences

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Email Assistant')
    parser.add_argument('--setup', action='store_true', help='Run setup wizard')
    parser.add_argument('--emails', type=int, default=5, help='Number of emails to process (default: 5)')
    args = parser.parse_args()

    # Load environment variables from .env file
    load_dotenv()

    # Check essential keys are loaded
    required_vars = ["GROQ_API_KEY", "MODEL_NAME", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        return

    # Initialize user preferences
    preferences = UserPreferences()

    # Check for setup flag
    if args.setup:
        preferences.setup_wizard()
        return
    
    # Check if configuration exists
    if not os.path.exists('user_preferences.json'):
        print("⚙️ No configuration found. Running setup wizard...")
        preferences.setup_wizard()

    print("🚀 Launching Agentic AI Email Assistant...\n")
    print(f"📥 Processing {args.emails} unread emails...")

    # Lazy-import the heavy dependency that pulls in numpy/crewai. This
    # avoids failing on scripts that only need setup_wizard or basic I/O
    # when system binaries (numpy wheels) are not yet installed.
    try:
        from crew import run_email_automation
    except Exception as e:
        # Provide a clear, actionable message (common issue: numpy C-extension
        # import failure on Windows or unsupported Python version)
        print("\n❗ Failed to import the automation runtime (crewai).\n")
        print("This usually means a native dependency (e.g. numpy) failed to load.")
        print("Actionable steps:")
        print("  1. Activate your venv (PowerShell): venv\\Scripts\\Activate")
        print("  2. Recreate venv with a supported Python (recommended: 3.11):")
        print("       py -3.11 -m venv venv")
        print("       venv\\Scripts\\Activate")
        print("  3. Install dependencies:")
        print("       pip install -r requirements.txt")
        print("If that doesn't help, reinstall numpy with binaries:")
        print("       pip uninstall -y numpy && pip install --no-cache-dir --prefer-binary numpy")
        print("\nFull import error:\n", repr(e))
        return

    try:
        result = run_email_automation(max_emails=args.emails)
    except Exception as e:
        print("\n❌ The automation failed during execution:")
        print(repr(e))
        return

    print("\n📊 Summary:")
    print(f"🧾 Emails Processed: {result['emails_processed']}")
    print(f"✉️ Auto Replied: {result['auto_replied']}")
    print("📅 Scheduled Events:")
    for event in result.get("scheduled_events", []):
        # Use get() with a default value to avoid KeyError
        summary = event.get('summary', 'Untitled Event')
        sender = event.get('from', 'Unknown')
        time = event.get('time', event.get('start_time', 'No time specified'))
        print(f"   - {summary} from {sender} at {time}")

if __name__ == "__main__":
    main()
