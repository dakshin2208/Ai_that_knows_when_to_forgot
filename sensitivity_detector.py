import re
from typing import Dict, List, Any

class SensitivityDetector:
    def __init__(self):
        self.threshold = 0.5
        self.mode = "auto"
        self.custom_triggers = []

    def set_user_settings(self, threshold: float, mode: str, custom_triggers: List[str]):
        self.threshold = threshold
        self.mode = mode
        self.custom_triggers = custom_triggers

    def detect(self, text: str) -> Dict[str, Any]:
        triggers = []
        score = 0.0
        explanations = []

        ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
        card_pattern = r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        address_pattern = r'\b\d{1,5} [A-Za-z]+ [A-Za-z]+\b'

        if re.search(ssn_pattern, text):
            score = max(score, 0.95)
            triggers.append("SSN")
            explanations.append("⚠ Detected: SSN pattern")
        if re.search(card_pattern, text):
            score = max(score, 0.95)
            triggers.append("Credit Card")
            explanations.append("⚠ Detected: Credit card number pattern")
        if re.search(email_pattern, text):
            score = max(score, 0.65)
            triggers.append("Email")
            explanations.append("⚠ Detected: Email address")
        if re.search(phone_pattern, text):
            score = max(score, 0.7)
            triggers.append("Phone")
            explanations.append("⚠ Detected: Phone number")
        if re.search(address_pattern, text):
            score = max(score, 0.8)
            triggers.append("Address")
            explanations.append("⚠ Detected: Address pattern")

        medical_keywords = ['diagnosed', 'prescription', 'patient', 'medical record', 'hospital', 'diabetes']
        for kw in medical_keywords:
            if kw in text.lower():
                score = max(score, 0.75)
                triggers.append("Medical")
                explanations.append(f"⚠ Detected: Medical keyword '{kw}'")

        financial_keywords = ['account', 'balance', 'salary', 'credit score', 'bank']
        for kw in financial_keywords:
            if kw in text.lower():
                score = max(score, 0.7)
                triggers.append("Financial")
                explanations.append(f"⚠ Detected: Financial keyword '{kw}'")

        confidential_keywords = ['confidential', 'privileged', 'attorney-client', 'secret']
        for kw in confidential_keywords:
            if kw in text.lower():
                score = max(score, 0.8)
                triggers.append("Confidential")
                explanations.append(f"⚠ Detected: Confidential keyword '{kw}'")

        for trigger in self.custom_triggers:
            if trigger.lower() in text.lower():
                score = max(score, 1.0)
                triggers.append("Custom Trigger")
                explanations.append(f"⚠ Detected: Custom trigger '{trigger}'")

        if "coffee shop" in text.lower():
            score = min(score, 0.3)
            explanations.append("✓ Context: Public place detected")

        is_sensitive = False
        if self.mode == "always_private":
            is_sensitive = True
            explanations.append("✓ Protected: Always private mode enabled")
        elif self.mode == "always_standard":
            is_sensitive = False
            explanations.append("✓ Standard: Always standard mode enabled")
        else:
            is_sensitive = score >= self.threshold

        return {
            "is_sensitive": is_sensitive,
            "score": score,
            "triggers": triggers,
            "explanations": explanations,
            "confidence": round(score if is_sensitive else 1-score, 2),
        }