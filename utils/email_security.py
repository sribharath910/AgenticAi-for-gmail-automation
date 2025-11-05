import re
from email.utils import parseaddr
import tld
from urllib.parse import urlparse

class EmailSecurityChecker:
    def __init__(self):
        self.suspicious_patterns = {
            'urgent_money': r'urgent.*money|money.*urgent|wire.*transfer|bank.*urgent',
            'sensitive_info': r'password|ssn|social security|credit card|bank account',
            'pressure_tactics': r'act now|urgent action|limited time|expire.*today',
            'unusual_sender': r'info|admin|support|service|noreply',
            'suspicious_links': r'bit\.ly|tinyurl|goo\.gl',
            'unusual_attachments': r'\.exe$|\.bat$|\.cmd$|\.scr$|\.js$'
        }
        
        self.trusted_domains = {
            # Email Providers
            'gmail.com', 'outlook.com', 'yahoo.com', 'hotmail.com',
            # Social Media
            'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
            # E-commerce
            'amazon.com', 'amazon.in', 'flipkart.com', 'shopify.com',
            # Professional
            'github.com', 'gitlab.com', 'microsoft.com', 'apple.com',
            'naukri.com', 'replit.com', 'mail.replit.com',  # Adding Naukri and Replit
            # Banking (add your bank domains)
            'hdfc.com', 'icici.com', 'sbi.co.in',
            # Education
            'edu', 'ac.in',
            # Business & Tech
            'slack.com', 'zoom.us', 'google.com', 'atlassian.com',
            'googleapis.com', 'gstatic.com', 'w3.org', 'ieplads.com',  # Common service domains
            'taskade.com', 'openrouter.ai', 'discord.gg', 'customer.io',  # Additional tech services
            'awstrack.me',  # AWS tracking domains
            # Cloud Services
            'aws.amazon.com', 'azure.com', 'cloud.google.com',
            # Add more trusted domains as needed
        }

    def check_email_security(self, email_data):
        """
        Comprehensive security check for an email.
        Returns a dictionary with security analysis and risk score.
        """
        security_report = {
            'is_safe': True,
            'risk_score': 0,
            'warnings': [],
            'domain_verified': False,
            'sender_verified': False,
            'contains_suspicious_content': False,
            'contains_sensitive_requests': False
        }

        # Verify sender domain
        sender_email = email_data.get('from', '')
        _, email_address = parseaddr(sender_email)
        if email_address:
            domain = email_address.split('@')[-1].lower()
            if domain in self.trusted_domains:
                security_report['domain_verified'] = True
            else:
                security_report['warnings'].append(f"Unverified sender domain: {domain}")
                security_report['risk_score'] += 2

        # Check email content
        content = email_data.get('body', '').lower()
        subject = email_data.get('subject', '').lower()

        # Check for suspicious patterns
        for pattern_name, pattern in self.suspicious_patterns.items():
            if re.search(pattern, content, re.IGNORECASE) or re.search(pattern, subject, re.IGNORECASE):
                security_report['warnings'].append(f"Suspicious pattern detected: {pattern_name}")
                security_report['risk_score'] += 1
                security_report['contains_suspicious_content'] = True

        # Check for sensitive information requests
        sensitive_requests = [
            'password', 'credit card', 'bank details', 'account number',
            'social security', 'ssn', 'login credentials'
        ]
        for request in sensitive_requests:
            if request in content:
                security_report['warnings'].append(f"Sensitive information request detected: {request}")
                security_report['risk_score'] += 3
                security_report['contains_sensitive_requests'] = True

        # Check URLs in content
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', content)
        for url in urls:
            try:
                domain = urlparse(url).netloc
                if domain and not any(trusted in domain for trusted in self.trusted_domains):
                    security_report['warnings'].append(f"Suspicious URL detected: {domain}")
                    security_report['risk_score'] += 1
            except:
                security_report['warnings'].append("Invalid URL detected")
                security_report['risk_score'] += 1

        # Final safety assessment
        if security_report['risk_score'] > 5:
            security_report['is_safe'] = False

        return security_report

    def is_safe_to_auto_reply(self, email_data, security_report):
        """
        Determines if it's safe to send an auto-reply to this email.
        """
        if not security_report['is_safe']:
            return False

        # Don't reply to no-reply addresses
        sender_email = email_data.get('from', '').lower()
        if 'noreply' in sender_email or 'no-reply' in sender_email:
            return False

        # Don't reply to suspicious senders
        if not security_report['domain_verified']:
            return False

        # Don't reply if sensitive information is requested
        if security_report['contains_sensitive_requests']:
            return False

        return True
