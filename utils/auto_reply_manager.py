from utils.email_security import EmailSecurityChecker
from utils.sender_categories import SENDER_CATEGORIES
import re

class AutoReplyManager:
    def __init__(self):
        self.security_checker = EmailSecurityChecker()
        
    def analyze_email_context(self, email_data):
        """Analyzes email context to determine appropriate response type"""
        context = {
            'category': None,
            'sender_type': None,
            'urgency': 'normal',
            'response_type': 'standard',
            'requires_action': False,
            'key_points': [],
            'mentioned_dates': [],
            'questions_asked': [],
            'action_items': []
        }
        
        # Identify sender category
        sender = email_data.get('from', '').lower()
        for category, info in SENDER_CATEGORIES.items():
            if any(domain in sender for domain in info['domains']):
                context['sender_type'] = category
                break
        
        # Extract questions
        content = email_data.get('body', '').lower()
        questions = re.findall(r'[^.!?]*\?', content)
        context['questions_asked'] = questions
        
        # Look for action items
        action_keywords = ['please', 'kindly', 'could you', 'can you', 'need you to']
        for line in content.split('\n'):
            if any(keyword in line.lower() for keyword in action_keywords):
                context['action_items'].append(line.strip())
                context['requires_action'] = True
        
        # Check urgency
        urgent_words = ['urgent', 'asap', 'emergency', 'immediate', 'deadline']
        if any(word in content.lower() for word in urgent_words):
            context['urgency'] = 'high'
        
        return context
    
    def can_auto_reply(self, email_data):
        """Determines if an email can be auto-replied to"""
        # Security check
        security_report = self.security_checker.check_email_security(email_data)
        if not security_report['is_safe']:
            return False, security_report
            
        # Check if auto-reply is appropriate
        context = self.analyze_email_context(email_data)
        
        # Don't auto-reply to urgent or high-priority emails
        if context['urgency'] == 'high':
            return False, {'reason': 'Email marked as urgent'}
            
        # Don't auto-reply if multiple action items are required
        if len(context['action_items']) > 1:
            return False, {'reason': 'Multiple action items detected'}
            
        return True, {'context': context, 'security': security_report}
    
    def generate_reply_parameters(self, email_data, analysis_result):
        """Generates parameters for customizing the auto-reply"""
        context = analysis_result['context']
        params = {
            'tone': 'professional',
            'include_timeline': False,
            'add_action_items': False,
            'mention_next_steps': False,
            'include_availability': False
        }
        
        # Adjust tone based on sender type
        if context['sender_type'] in ['linkedin', 'social']:
            params['tone'] = 'professional_friendly'
        elif context['sender_type'] in ['banking', 'utilities']:
            params['tone'] = 'formal'
            
        # Add timeline for scheduling-related emails
        if any(word in email_data['subject'].lower() for word in ['meet', 'schedule', 'appointment']):
            params['include_timeline'] = True
            params['include_availability'] = True
            
        # Include action items if present
        if context['action_items']:
            params['add_action_items'] = True
            
        # Add next steps for project-related emails
        if context['sender_type'] in ['github', 'linkedin', 'jobs']:
            params['mention_next_steps'] = True
            
        return params
