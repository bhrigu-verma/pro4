"""Security utilities for input validation and sanitization."""
import re
import html
import hmac
import hashlib
from typing import Optional


def sanitize_text(text: str, max_length: int = 5000) -> str:
    """Sanitize user input text to prevent XSS and injection attacks."""
    if not text:
        return ""
    
    # Truncate to max length
    text = text[:max_length]
    
    # HTML escape to prevent XSS
    text = html.escape(text)
    
    # Remove null bytes and control characters (except newlines/tabs)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    
    return text.strip()


def sanitize_identifier(identifier: str, max_length: int = 64) -> str:
    """Sanitize identifiers like worker IDs to alphanumeric + basic chars only."""
    if not identifier:
        return ""
    
    # Allow only alphanumeric, hyphens, underscores
    sanitized = re.sub(r'[^a-zA-Z0-9_\-]', '', identifier)
    return sanitized[:max_length]


def verify_whatsapp_signature(payload: bytes, signature: str, app_secret: str) -> bool:
    """Verify WhatsApp webhook signature using HMAC-SHA256."""
    if not app_secret or not signature:
        return False
    
    # WhatsApp sends signature as "sha256=<hash>"
    if not signature.startswith("sha256="):
        return False
    
    expected_signature = signature[7:]  # Remove "sha256=" prefix
    
    computed_hash = hmac.new(
        app_secret.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(computed_hash, expected_signature)


def mask_pii(text: str) -> str:
    """Mask PII data for logging purposes."""
    # Mask phone numbers (Indian format)
    text = re.sub(r'\b(\+91|91)?[6-9]\d{9}\b', '[PHONE]', text)
    
    # Mask Aadhaar numbers
    text = re.sub(r'\b\d{4}\s?\d{4}\s?\d{4}\b', '[AADHAAR]', text)
    
    # Mask ABHA numbers
    text = re.sub(r'\b\d{2}-\d{4}-\d{4}-\d{4}\b', '[ABHA]', text)
    
    return text
