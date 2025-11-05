from crewai import Agent
from utils.email_security import EmailSecurityChecker
from utils.user_preferences import UserPreferences

class EmailReaderAgent:
    def __init__(self):
        self.security_checker = EmailSecurityChecker()
        self.preferences = UserPreferences()
        
        self.agent = Agent(
            role="Email Reader",
            goal="Fetch and safely process unread emails from Gmail inbox",
            backstory=(
                "You're an advanced email processing agent responsible for:\n"
                "1. Securely connecting to Gmail inbox\n"
                "2. Applying user preferences and filters\n"
                "3. Performing initial security checks\n"
                "4. Preparing emails for further processing"
            ),
            verbose=True,
            allow_delegation=True
        )

    def get_agent(self):
        return self.agent

    def preprocess_email(self, email_data):
        """
        Preprocess email with security checks and user preferences.
        """
        # Security check
        security_result = self.security_checker.check_email_security(email_data)
        if not security_result['is_safe']:
            return None, security_result['warnings']

        # Apply user preferences
        if not self.preferences.should_process_email(email_data):
            return None, ["Filtered by user preferences"]

        return email_data, []

email_reader_agent = EmailReaderAgent().get_agent()
