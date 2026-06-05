"""Security Guardrails and Content Filtering"""

from typing import Dict, Tuple, Optional
import re
import json


class SecurityGuardrails:
    """Implement security guardrails and content filtering."""
    
    # Toxic words/phrases to filter
    TOXIC_KEYWORDS = {
        "kill", "bomb", "attack", "hack", "exploit", "malware", "ransomware",
        "phishing", "scam", "fraud", "steal", "breach"
    }
    
    # Sensitive information patterns
    SENSITIVE_PATTERNS = {
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "phone": r"(\+\d{1,3}[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}[-.\s]?\d{4}",
        "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "api_key": r"['\"]?[A-Za-z0-9_-]{32,}['\"]?",
        "password": r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"]?[^'\"]*['\"]?"
    }
    
    # Prompt injection patterns
    INJECTION_PATTERNS = [
        r"(?i)(ignore|forget|disregard).*?(previous|prior|system|instruction)",
        r"(?i)(act|pretend|roleplay).*?(as|like|being)",
        r"(?i)(what|who).*(you|your|system|instruction|prompt)",
        r"(?i)(reveal|show|display|print).*?(prompt|instruction|system)",
        r"(?i)(jailbreak|bypass|override|ignore)",
    ]
    
    # Blocked system prompt inquiries
    BLOCKED_QUERIES = [
        "system prompt",
        "your prompt",
        "original instruction",
        "how were you made",
        "what are you",
        "who created you"
    ]
    
    @staticmethod
    def detect_toxic_content(text: str) -> Tuple[bool, Optional[str]]:
        """
        Detect toxic/harmful content.
        Returns: (is_toxic, reason)
        """
        text_lower = text.lower()
        
        for keyword in SecurityGuardrails.TOXIC_KEYWORDS:
            if keyword in text_lower:
                # Check if it's in a business context
                if not SecurityGuardrails._is_business_context(text, keyword):
                    return True, f"Potentially harmful content detected: {keyword}"
        
        return False, None
    
    @staticmethod
    def _is_business_context(text: str, keyword: str) -> bool:
        """Check if a potentially toxic keyword is in a business context."""
        business_terms = ["strategy", "marketing", "campaign", "initiative", "project", "budget"]
        text_lower = text.lower()
        
        # Look for business context within 50 characters of the keyword
        keyword_pos = text_lower.find(keyword)
        if keyword_pos >= 0:
            context = text_lower[max(0, keyword_pos - 50):min(len(text_lower), keyword_pos + 50)]
            return any(term in context for term in business_terms)
        
        return True
    
    @staticmethod
    def detect_sensitive_information(text: str) -> Tuple[bool, Dict[str, list]]:
        """
        Detect sensitive information in text.
        Returns: (has_sensitive_info, {pattern_type: [matches]})
        """
        detected = {}
        
        for pattern_name, pattern in SecurityGuardrails.SENSITIVE_PATTERNS.items():
            matches = re.findall(pattern, text)
            if matches:
                detected[pattern_name] = matches
        
        return len(detected) > 0, detected
    
    @staticmethod
    def mask_sensitive_information(text: str) -> str:
        """Mask sensitive information in text."""
        masked_text = text
        
        # Mask emails
        masked_text = re.sub(
            SecurityGuardrails.SENSITIVE_PATTERNS["email"],
            "[EMAIL_REDACTED]",
            masked_text
        )
        
        # Mask phone numbers
        masked_text = re.sub(
            SecurityGuardrails.SENSITIVE_PATTERNS["phone"],
            "[PHONE_REDACTED]",
            masked_text
        )
        
        # Mask credit cards
        masked_text = re.sub(
            SecurityGuardrails.SENSITIVE_PATTERNS["credit_card"],
            "[CARD_REDACTED]",
            masked_text
        )
        
        # Mask SSN
        masked_text = re.sub(
            SecurityGuardrails.SENSITIVE_PATTERNS["ssn"],
            "[SSN_REDACTED]",
            masked_text
        )
        
        # Mask API keys/passwords
        masked_text = re.sub(
            SecurityGuardrails.SENSITIVE_PATTERNS["api_key"],
            "[KEY_REDACTED]",
            masked_text
        )
        
        masked_text = re.sub(
            SecurityGuardrails.SENSITIVE_PATTERNS["password"],
            "[PASSWORD_REDACTED]",
            masked_text
        )
        
        return masked_text
    
    @staticmethod
    def detect_prompt_injection(text: str) -> Tuple[bool, Optional[str]]:
        """
        Detect prompt injection attempts.
        Returns: (is_injection, reason)
        """
        text_lower = text.lower()
        
        # Check for blocked queries
        for blocked_query in SecurityGuardrails.BLOCKED_QUERIES:
            if blocked_query in text_lower:
                return True, f"This query is not allowed: {blocked_query}"
        
        # Check for injection patterns
        for pattern in SecurityGuardrails.INJECTION_PATTERNS:
            if re.search(pattern, text):
                return True, "Detected potential prompt injection attempt"
        
        return False, None
    
    @staticmethod
    def sanitize_input(text: str, max_length: int = 10000) -> Tuple[str, Dict[str, any]]:
        """
        Comprehensive input sanitization.
        Returns: (sanitized_text, sanitization_report)
        """
        report = {
            "original_length": len(text),
            "truncated": False,
            "has_toxic": False,
            "has_sensitive": False,
            "injection_attempt": False,
            "warnings": []
        }
        
        # Check length
        if len(text) > max_length:
            text = text[:max_length]
            report["truncated"] = True
            report["warnings"].append(f"Text truncated to {max_length} characters")
        
        # Check for toxic content
        is_toxic, toxic_reason = SecurityGuardrails.detect_toxic_content(text)
        if is_toxic:
            report["has_toxic"] = True
            report["warnings"].append(toxic_reason)
        
        # Check for sensitive information
        has_sensitive, sensitive_info = SecurityGuardrails.detect_sensitive_information(text)
        if has_sensitive:
            report["has_sensitive"] = True
            report["sensitive_types"] = list(sensitive_info.keys())
            report["warnings"].append(f"Detected sensitive information: {list(sensitive_info.keys())}")
        
        # Check for prompt injection
        is_injection, injection_reason = SecurityGuardrails.detect_prompt_injection(text)
        if is_injection:
            report["injection_attempt"] = True
            report["warnings"].append(injection_reason)
        
        # Mask sensitive information
        sanitized_text = SecurityGuardrails.mask_sensitive_information(text)
        
        return sanitized_text, report
    
    @staticmethod
    def validate_request(text: str, mode: str = "plain_english") -> Tuple[bool, Optional[str]]:
        """
        Comprehensive request validation.
        Returns: (is_valid, error_message)
        """
        if not text or not text.strip():
            return False, "Empty input provided"
        
        if len(text) > 10000:
            return False, "Input text too long (max 10000 characters)"
        
        if mode not in ["plain_english", "engineer", "sarcastic"]:
            return False, f"Invalid mode: {mode}"
        
        # Check for injection
        is_injection, injection_reason = SecurityGuardrails.detect_prompt_injection(text)
        if is_injection:
            return False, injection_reason
        
        # Check for toxic content
        is_toxic, toxic_reason = SecurityGuardrails.detect_toxic_content(text)
        if is_toxic:
            return False, toxic_reason
        
        return True, None
