"""Memory policies"""

import re

SENSITIVE_PATTERN = re.compile(
    r"\b(?:my\s+)?(?:password|api\s*key|secret|token)"
    r"\s*(?::|=|\bis\b)\s*[^\s,;.!?]+",
    re.IGNORECASE,
)


def redact_sensitive(message: str) -> str:
    return SENSITIVE_PATTERN.sub("[REDACTED]", message)


class MemoryPolicy:
    def evaluate(self, message: str) -> tuple[bool, str]:

        text = message.lower().strip()

        if not text:
            return False, "Empty message"

        negative_pattern = [
            "do not remember",
            "don't remember",
            "do not save",
            "don't save",
            "ذخیره نکن",
            "به خاطر نسپار"
        ]

        if any(word in text for word in negative_pattern):
            return False, "No explicit consent"

        if SENSITIVE_PATTERN.search(text):
            return False, "Sensitive information"

        temporary_keywords = [
            "exam tomorrow",
            "meeting tomorrow",
            "appointment tomorrow",
            "امتحان فردا"
        ]

        if any(word in text for word in temporary_keywords):
            return False, "Temporary information"

        consent_keywords = [
            "remember that",
            "remember my",
            "save this",
            "store this",
            "یادت باشه",
            "به خاطر بسپار",
            "ذخیره کن"
        ]

        if not any(word in text for word in consent_keywords):
            return False, "No explicit memory request"

        long_term_keywords = [
            "prefer",
            "i like",
            "i study",
            "i am learning",
            "my goal",
            "i enjoy"
        ]

        if not any(word in text for word in long_term_keywords):
            return False, "No long-term value"

        return True, "Approved"

    def sanitize(self, message: str) -> str | None:

        allowed, reason = self.evaluate(message)

        if not allowed:
            return None

        text = message.strip()

        text = re.sub(
            r"^(remember that|remember my|save this|store this)\s*[:,]?\s*",
            "",
            text,
            flags=re.IGNORECASE
        )

        return text.strip()
