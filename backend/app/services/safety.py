"""Safety detection for emergency red flags in patient symptoms."""
from dataclasses import dataclass
from typing import Optional, Union


RED_FLAG_KEYWORDS = {
    # Cardiac emergencies
    "chest pain",
    "heart attack",
    "cardiac arrest",
    
    # Respiratory emergencies
    "severe breathlessness",
    "cannot breathe",
    "choking",
    "difficulty breathing",
    
    # Neurological emergencies
    "stroke",
    "one side weakness",
    "sudden numbness",
    "unconscious",
    "seizure",
    "fits",
    "convulsions",
    
    # Pregnancy emergencies
    "pregnancy bleeding",
    "heavy bleeding pregnancy",
    "severe abdominal pain pregnant",
    
    # Pediatric emergencies
    "high fever child",
    "not responding baby",
    "child not breathing",
    
    # Mental health emergencies
    "suicidal",
    "want to die",
    "self harm",
    
    # Trauma/Poisoning
    "snake bite",
    "poisoning",
    "severe accident",
    "heavy bleeding",
    
    # Hindi keywords (common)
    "seene mein dard",
    "saans nahi aa rahi",
    "behosh",
}


@dataclass
class SafetyOutcome:
    """Result of red flag detection."""
    red_flag: bool
    matched_phrase: Optional[str]
    risk_level: str  # 'low', 'medium', 'high', 'critical'
    emergency_advice: Optional[str]


def detect_red_flags(
    text: Union[str, object],
    emergency_number: str = "108"
) -> SafetyOutcome:
    """
    Detect emergency red flags in patient text.
    
    Args:
        text: User input text or SymptomInput object
        emergency_number: Emergency contact number for advice
    
    Returns:
        SafetyOutcome with red_flag status and advice
    """
    # Handle both string and SymptomInput-like objects
    if hasattr(text, 'symptoms'):
        # It's a SymptomInput object
        text_to_check = ' '.join(text.symptoms) if text.symptoms else ''
    else:
        text_to_check = str(text) if text else ''
    
    lower_text = text_to_check.lower()
    
    # Check for exact red flag phrases
    for phrase in RED_FLAG_KEYWORDS:
        if phrase in lower_text:
            return SafetyOutcome(
                red_flag=True,
                matched_phrase=phrase,
                risk_level="critical" if phrase in {"chest pain", "cannot breathe", "unconscious", "stroke"} else "high",
                emergency_advice=(
                    f"⚠️ EMERGENCY: This may be a medical emergency. "
                    f"Call {emergency_number} immediately or go to the nearest hospital. "
                    f"Do not delay seeking care."
                ),
            )

    # Complex condition checks
    if "fever" in lower_text and ("child" in lower_text or "baby" in lower_text) and "not responding" in lower_text:
        return SafetyOutcome(
            red_flag=True,
            matched_phrase="child fever not responding",
            risk_level="critical",
            emergency_advice=f"⚠️ EMERGENCY: High-risk child fever signs detected. Seek emergency care NOW or call {emergency_number}.",
        )
    
    # Check for multiple concerning symptoms
    concerning_symptoms = ["fever", "headache", "vomiting", "weakness", "pain"]
    symptom_count = sum(1 for s in concerning_symptoms if s in lower_text)
    
    if symptom_count >= 3:
        return SafetyOutcome(
            red_flag=False,
            matched_phrase=None,
            risk_level="medium",
            emergency_advice=f"Multiple symptoms detected. If symptoms worsen, seek medical care or call {emergency_number}.",
        )

    return SafetyOutcome(
        red_flag=False,
        matched_phrase=None,
        risk_level="low",
        emergency_advice=None
    )
