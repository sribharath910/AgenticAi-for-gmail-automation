from langchain_groq import ChatGroq
from langchain.schema import HumanMessage
import re
from typing import Dict, Any, List, Tuple

class PreciseEmailAnalyzer:
    def __init__(self, groq_client):
        self.llm = groq_client
        
    def analyze_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive email analysis returning precise categorization and insights.
        """
        analysis = {
            'summary': self._generate_precise_summary(email_data),
            'category': self._precise_categorization(email_data),
            'priority': self._calculate_precise_priority(email_data),
            'metadata': self._extract_metadata(email_data),
            'security_score': self._assess_security(email_data)
        }
        return analysis

    def _generate_precise_summary(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed, structured summary of email content.
        """
        prompt = f"""Analyze this email with maximum precision:

Email Details:
From: {email_data['from']}
Subject: {email_data['subject']}
Content: {email_data['body']}

Provide a structured analysis:
1. CORE_MESSAGE: (One sentence, crystal clear)
2. KEY_POINTS: (Bulletted, factual points only)
3. REQUIRED_ACTIONS: (Specific actions needed)
4. TIME_ELEMENTS: (All dates, deadlines, timeframes)
5. DECISIONS_NEEDED: (Clear decisions required)
6. DEPENDENCIES: (Requirements or prerequisites)

Extract only factual, verifiable information. No interpretation."""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return str(response.content)

    def _precise_categorization(self, email_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Multi-factor categorization with confidence scoring.
        """
        factors = {
            'sender_type': self._analyze_sender(email_data['from']),
            'content_type': self._analyze_content_type(email_data['body']),
            'urgency_level': self._analyze_urgency(email_data),
            'action_required': self._analyze_required_actions(email_data['body']),
            'relationship_context': self._determine_relationship_context(email_data)
        }
        
        category_scores = self._calculate_category_scores(factors)
        primary_category = max(category_scores.items(), key=lambda x: x[1][0])
        
        return {
            'primary_category': primary_category[0],
            'confidence': primary_category[1][0],
            'secondary_category': self._get_secondary_category(category_scores),
            'factors': factors
        }

    def _calculate_precise_priority(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate priority score using multiple weighted factors.
        """
        factors = {
            'time_sensitivity': self._analyze_time_sensitivity(email_data),
            'sender_importance': self._analyze_sender_importance(email_data['from']),
            'content_urgency': self._analyze_content_urgency(email_data['body']),
            'action_requirements': self._analyze_action_requirements(email_data['body']),
            'business_impact': self._analyze_business_impact(email_data)
        }
        
        weights = {
            'time_sensitivity': 0.35,
            'sender_importance': 0.25,
            'content_urgency': 0.20,
            'action_requirements': 0.15,
            'business_impact': 0.05
        }
        
        score = sum(factors[k] * weights[k] for k in factors.keys())
        
        return {
            'score': round(score),
            'breakdown': factors,
            'justification': self._generate_priority_justification(factors)
        }

    def _extract_metadata(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and structure email metadata.
        """
        return {
            'dates_mentioned': self._extract_dates(email_data['body']),
            'urls': self._extract_urls(email_data['body']),
            'mentioned_people': self._extract_people(email_data['body']),
            'attachments': self._analyze_attachments(email_data.get('attachments', [])),
            'email_thread': self._analyze_thread(email_data.get('thread', []))
        }

    def _assess_security(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive security assessment.
        """
        checks = {
            'sender_verification': self._verify_sender(email_data['from']),
            'content_safety': self._check_content_safety(email_data['body']),
            'link_safety': self._check_links(email_data['body']),
            'attachment_safety': self._check_attachments(email_data.get('attachments', [])),
            'phishing_indicators': self._check_phishing_indicators(email_data)
        }
        
        return {
            'security_score': self._calculate_security_score(checks),
            'risk_level': self._determine_risk_level(checks),
            'warnings': self._generate_security_warnings(checks),
            'checks': checks
        }

    # Helper methods would be implemented here...
    # These would include all the _analyze_*, _extract_*, _check_* methods
    # Each would have specific logic for their respective tasks
