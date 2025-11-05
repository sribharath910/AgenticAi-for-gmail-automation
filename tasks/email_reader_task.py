from crewai import Task
from agents.email_reader_agent import email_reader_agent
from utils.user_preferences import UserPreferences

class EmailReaderTask:
    def __init__(self):
        self.preferences = UserPreferences()
        self.task = self._create_task()

    def _create_task(self):
        # Get user preferences for email fetching
        batch_size = self.preferences.config.get("email_rules", {}).get("batch_size", 5)
        priority_only = self.preferences.config.get("notification_preferences", {}).get("urgent_only", False)

        description = (
            f"Fetch and process unread emails with these criteria:\n"
            f"1. Batch size: {batch_size} emails\n"
            f"2. Priority mode: {'Urgent only' if priority_only else 'All emails'}\n"
            f"3. Apply security checks\n"
            f"4. Filter based on user preferences\n"
            f"5. Extract full email content and metadata"
        )

        return Task(
            description=description,
            expected_output=(
                "List of processed emails with:\n"
                "- Full email content\n"
                "- Metadata (sender, subject, timestamp)\n"
                "- Initial security check results\n"
                "- Preliminary categorization hints"
            ),
            agent=email_reader_agent,
            context={
                "batch_size": batch_size,
                "priority_only": priority_only,
                "user_preferences": self.preferences.config
            }
        )

    def get_task(self):
        return self.task

email_reader_task = EmailReaderTask().get_task()
