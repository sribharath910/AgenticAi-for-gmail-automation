import json
import os
from typing import Dict, List, Any

class UserPreferences:
    def __init__(self):
        self.config_file = 'user_preferences.json'
        self.default_config = {
            "email_rules": {
                "priority_keywords": {
                    "high": ["urgent", "asap", "emergency", "deadline", "important"],
                    "medium": ["review", "update", "follow up", "schedule"],
                    "low": ["newsletter", "subscription", "promotion"]
                },
                "auto_reply_settings": {
                    "enabled": True,
                    "working_hours": {
                        "enabled": True,
                        "start": "09:00",
                        "end": "18:00",
                        "timezone": "Asia/Kolkata"
                    },
                    "vacation_mode": False,
                    "vacation_message": "I'm currently out of office and will return on [date]."
                },
                "label_rules": {
                    "custom_labels": {},
                    "sender_based_labels": True,
                    "auto_categorize": True
                },
                "folder_structure": {
                    "use_nested_labels": True,
                    "custom_hierarchy": {}
                }
            },
            "sender_preferences": {
                "vip_senders": [],
                "blocked_senders": [],
                "custom_rules": {}
            },
            "auto_archive": {
                "enabled": True,
                "rules": {
                    "promotions_after_days": 7,
                    "read_emails_after_days": 30,
                    "newsletters_after_days": 14
                }
            },
            "notification_preferences": {
                "urgent_only": False,
                "vip_senders_only": False,
                "quiet_hours": {
                    "enabled": False,
                    "start": "22:00",
                    "end": "06:00"
                }
            }
        }
        self.config = self.load_config()

    def load_config(self) -> Dict[str, Any]:
        """Load user preferences from file or create default"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return self.default_config

    def save_config(self):
        """Save current preferences to file and sync labels with Gmail"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
        
        # Sync labels with Gmail
        self.sync_labels_with_gmail()

    def setup_wizard(self):
        """Interactive setup wizard for user preferences"""
        print("\n📧 Email Assistant Setup Wizard")
        print("===============================")

        # Set default values optimized for email processing
        self.config["email_rules"]["priority_keywords"] = {
            "high": ["urgent", "asap", "emergency", "deadline", "critical", "immediate", "priority", "important", "time-sensitive", "action-required"],
            "medium": ["meeting", "review", "update", "follow-up", "schedule", "project", "task", "report", "status", "feedback"],
            "low": ["newsletter", "subscription", "promotion", "marketing", "announcement", "invite", "survey", "social", "digest", "update"]
        }

        # Configure auto-reply settings
        self.config["email_rules"]["auto_reply_settings"].update({
            "enabled": True,
            "working_hours": {
                "enabled": True,
                "start": "09:00",
                "end": "17:00",
                "timezone": "UTC"
            }
        })

        # Set up label organization
        self.config["email_rules"]["label_rules"].update({
            "use_nested_labels": True,
            "custom_labels": {
                "Work/Projects": ["project", "task", "deadline", "meeting"],
                "Updates/Reports": ["report", "update", "status", "review"],
                "Urgent/Important": ["urgent", "asap", "critical", "immediate"],
                "Newsletters": ["newsletter", "digest", "subscription"],
                "Personal": ["personal", "private", "confidential"]
            }
        })

        # Configure sender preferences
        self.config["sender_preferences"].update({
            "vip_senders": ["boss@company.com", "manager@company.com", "team-lead@company.com"],
            "blocked_senders": ["spam@example.com", "phishing@example.com", "scam@example.com"]
        })

        # Save the configuration
        self.save_config()
        print("\n✅ Setup complete! Your preferences have been saved with optimized settings for email processing.")

    def _setup_priority_keywords(self):
        """Setup priority keywords"""
        print("\nSet up priority keywords (comma-separated):")
        high_priority = input("High priority keywords: ").split(',')
        medium_priority = input("Medium priority keywords: ").split(',')
        low_priority = input("Low priority keywords: ").split(',')

        if high_priority[0]:
            self.config["email_rules"]["priority_keywords"]["high"] = [k.strip() for k in high_priority]
        if medium_priority[0]:
            self.config["email_rules"]["priority_keywords"]["medium"] = [k.strip() for k in medium_priority]
        if low_priority[0]:
            self.config["email_rules"]["priority_keywords"]["low"] = [k.strip() for k in low_priority]

    def _setup_auto_reply(self):
        """Setup auto-reply preferences"""
        print("\nAuto-reply settings:")
        enabled = input("Enable auto-reply? (y/n): ").lower() == 'y'
        self.config["email_rules"]["auto_reply_settings"]["enabled"] = enabled

        if enabled:
            working_hours = input("Set working hours? (y/n): ").lower() == 'y'
            if working_hours:
                start = input("Working hours start (HH:MM): ")
                end = input("Working hours end (HH:MM): ")
                self.config["email_rules"]["auto_reply_settings"]["working_hours"].update({
                    "enabled": True,
                    "start": start,
                    "end": end
                })

    def _setup_labels(self):
        """Setup labeling preferences"""
        print("\nLabel organization:")
        use_nested = input("Use nested labels? (y/n): ").lower() == 'y'
        self.config["email_rules"]["label_rules"]["use_nested_labels"] = use_nested

        custom_labels = {}
        while True:
            label = input("\nAdd custom label (or press Enter to finish):\nLabel name: ")
            if not label:
                break
            rules = input("Keywords for this label (comma-separated): ").split(',')
            custom_labels[label.strip()] = [r.strip() for r in rules]

        if custom_labels:
            self.config["email_rules"]["label_rules"]["custom_labels"] = custom_labels

    def _setup_sender_preferences(self):
        """Setup sender preferences"""
        print("\nSender preferences:")
        vip_senders = input("VIP senders (comma-separated emails): ").split(',')
        blocked_senders = input("Blocked senders (comma-separated emails): ").split(',')

        if vip_senders[0]:
            self.config["sender_preferences"]["vip_senders"] = [s.strip() for s in vip_senders]
        if blocked_senders[0]:
            self.config["sender_preferences"]["blocked_senders"] = [s.strip() for s in blocked_senders]

    def get_rules_for_sender(self, sender: str) -> Dict[str, Any]:
        """Get specific rules for a sender"""
        rules = {
            "is_vip": sender in self.config["sender_preferences"]["vip_senders"],
            "is_blocked": sender in self.config["sender_preferences"]["blocked_senders"],
            "custom_rules": self.config["sender_preferences"]["custom_rules"].get(sender, {})
        }
        return rules

    def get_label_rules(self) -> Dict[str, Any]:
        """Get label organization rules"""
        return self.config["email_rules"]["label_rules"]

    def get_auto_reply_settings(self) -> Dict[str, Any]:
        """Get auto-reply settings"""
        return self.config["email_rules"]["auto_reply_settings"]

    def should_process_email(self, email_data: Dict[str, Any]) -> bool:
        """Determine if an email should be processed based on rules"""
        sender = email_data.get("from", "")
        rules = self.get_rules_for_sender(sender)
        
        if rules["is_blocked"]:
            return False
            
        return True

    def sync_labels_with_gmail(self):
        """Sync configured labels with Gmail"""
        from app.google_auth import get_gmail_service
        
        try:
            service = get_gmail_service()
            
            # Create base label
            base_label = {
                'name': 'Email_Assistant',
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }
            try:
                service.users().labels().create(userId='me', body=base_label).execute()
                print("✓ Created base label: Email_Assistant")
            except Exception:
                print("• Base label already exists: Email_Assistant")

            # Create category labels
            categories = [
                'Work/Projects',
                'Updates/Reports',
                'Urgent/Important',
                'Newsletters',
                'Personal'
            ]
            
            for category in categories:
                label_path = f"Email_Assistant/{category}"
                label_object = {
                    'name': label_path,
                    'labelListVisibility': 'labelShow',
                    'messageListVisibility': 'show'
                }
                try:
                    service.users().labels().create(userId='me', body=label_object).execute()
                    print(f"✓ Created label: {label_path}")
                except Exception:
                    print(f"• Label exists: {label_path}")

            # Create priority labels
            priorities = ['High_Priority', 'Medium_Priority', 'Low_Priority']
            for priority in priorities:
                label_path = f"Email_Assistant/Priority/{priority}"
                label_object = {
                    'name': label_path,
                    'labelListVisibility': 'labelShow',
                    'messageListVisibility': 'show'
                }
                try:
                    service.users().labels().create(userId='me', body=label_object).execute()
                    print(f"✓ Created label: {label_path}")
                except Exception:
                    print(f"• Label exists: {label_path}")

            print("\n✅ Gmail labels have been created and synchronized")
            
        except Exception as e:
            print(f"\n❌ Error syncing labels with Gmail: {str(e)}")
