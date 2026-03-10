"""AI Consultation Engine for symptom analysis and response generation."""
from typing import Dict, List, Optional
from app.services.safety import detect_red_flags


# Follow-up questions by symptom category
FOLLOW_UP_QUESTIONS = {
    "fever": [
        "How many days has fever been present?",
        "What is the highest temperature recorded?",
        "Are there chills or sweating?",
        "Any other symptoms like cough, body ache, or headache?",
    ],
    "cough": [
        "Is the cough dry or with phlegm?",
        "Is there any blood in the sputum?",
        "Do you have breathlessness or wheezing?",
        "How long have you had the cough?",
    ],
    "sugar": [
        "What is your latest fasting glucose value?",
        "What is your post-meal glucose reading?",
        "Are you currently on any diabetes medication?",
        "Do you have increased thirst or frequent urination?",
    ],
    "bp": [
        "What are your recent BP readings?",
        "Do you have headache or vision problems?",
        "Any chest pain or palpitations?",
        "Are you on BP medication?",
    ],
    "skin": [
        "Is there itching, pain, or discharge?",
        "Is the rash spreading?",
        "Have you used any new products recently?",
        "Is there fever along with skin issues?",
    ],
    "pregnancy": [
        "How many weeks pregnant are you?",
        "Any bleeding or spotting?",
        "Any swelling in feet or headache?",
        "When was your last checkup?",
    ],
    "stomach": [
        "Where exactly is the pain?",
        "Is there vomiting or diarrhea?",
        "When did you last eat?",
        "Any blood in stool or vomit?",
    ],
    "headache": [
        "How severe is the headache (1-10)?",
        "Is it one-sided or all over?",
        "Do you have sensitivity to light or sound?",
        "Any vision changes or neck stiffness?",
    ],
}

# Hindi translations for common responses
HINDI_RESPONSES = {
    "thanks": "धन्यवाद जानकारी के लिए।",
    "follow_up": "कुछ और सवाल पूछने की अनुमति दें।",
    "disclaimer": "यह सलाहकार उपकरण है, अंतिम निदान नहीं।",
    "seek_care": "लक्षण बिगड़ने पर तुरंत डॉक्टर से मिलें।",
    "emergency": "यह इमरजेंसी हो सकती है। तुरंत 108 कॉल करें।",
}


def generate_response(
    user_text: str,
    emergency_number: str = "108",
    language: str = "hi"
) -> Dict:
    """
    Generate AI response based on user symptoms.
    
    Args:
        user_text: User's symptom description
        emergency_number: Emergency contact number
        language: Response language (hi/en)
    
    Returns:
        Dict with reply, risk_level, escalation_required, emergency_advice
    """
    # First check for emergency red flags
    safety = detect_red_flags(user_text, emergency_number=emergency_number)
    
    if safety.red_flag:
        return {
            "reply": _get_emergency_response(safety.matched_phrase, language),
            "risk_level": safety.risk_level,
            "escalation_required": True,
            "emergency_advice": safety.emergency_advice,
            "follow_up_questions": None,
            "suggested_actions": ["Call emergency services", "Go to nearest hospital"],
        }

    lower_text = user_text.lower()
    
    # Find matching symptom categories
    matched_categories = []
    for key in FOLLOW_UP_QUESTIONS.keys():
        if key in lower_text:
            matched_categories.append(key)
    
    # Generate contextual response
    if matched_categories:
        questions = []
        for cat in matched_categories[:2]:  # Max 2 categories
            questions.extend(FOLLOW_UP_QUESTIONS[cat][:2])  # 2 questions each
        
        if language == "hi":
            reply = (
                f"{HINDI_RESPONSES['thanks']} {HINDI_RESPONSES['follow_up']}\n\n"
                f"• " + "\n• ".join(questions[:3]) + "\n\n"
                f"{HINDI_RESPONSES['disclaimer']}"
            )
        else:
            reply = (
                f"Thank you for sharing. Let me ask a few follow-up questions:\n\n"
                f"• " + "\n• ".join(questions[:3]) + "\n\n"
                "This is guidance only, not a final diagnosis."
            )
        
        return {
            "reply": reply,
            "risk_level": "medium" if safety.emergency_advice else "low",
            "escalation_required": False,
            "emergency_advice": safety.emergency_advice,
            "follow_up_questions": questions[:3],
            "suggested_actions": _get_suggested_actions(matched_categories, language),
        }

    # Default response for unclear symptoms
    if language == "hi":
        reply = (
            "मैं समझ गया। कृपया मुझे बताएं:\n"
            "• लक्षण कितने दिनों से हैं?\n"
            "• तकलीफ कितनी तेज है?\n"
            "• आपकी उम्र और कोई पुरानी बीमारी?\n"
            "• क्या आप कोई दवा ले रहे हैं?\n\n"
            f"{HINDI_RESPONSES['seek_care']}"
        )
    else:
        reply = (
            "I understand. Please tell me:\n"
            "• How long have you had these symptoms?\n"
            "• How severe is the discomfort?\n"
            "• What is your age and any existing conditions?\n"
            "• Are you taking any medications?\n\n"
            "If symptoms worsen, seek in-person care immediately."
        )

    return {
        "reply": reply,
        "risk_level": "low",
        "escalation_required": False,
        "emergency_advice": None,
        "follow_up_questions": [
            "Duration of symptoms?",
            "Severity level?",
            "Age and medical history?",
        ],
        "suggested_actions": None,
    }


def _get_emergency_response(matched_phrase: Optional[str], language: str) -> str:
    """Generate emergency response based on matched phrase."""
    if language == "hi":
        return (
            "⚠️ मुझे चिंता है - ये खतरे के संकेत हो सकते हैं।\n\n"
            "कृपया अभी निकटतम अस्पताल जाएं या 108 कॉल करें।\n"
            "देर न करें।"
        )
    return (
        "⚠️ I am concerned about danger signs.\n\n"
        "Please go to the nearest hospital NOW or call 108.\n"
        "Do not delay seeking care."
    )


def _get_suggested_actions(categories: List[str], language: str) -> List[str]:
    """Get suggested actions based on symptom categories."""
    actions = []
    
    if "fever" in categories:
        actions.append("Monitor temperature every 4 hours" if language == "en" else "हर 4 घंटे तापमान जांचें")
        actions.append("Stay hydrated" if language == "en" else "पानी पीते रहें")
    
    if "cough" in categories:
        actions.append("Avoid cold drinks" if language == "en" else "ठंडा पानी न पिएं")
    
    if "sugar" in categories or "bp" in categories:
        actions.append("Check readings regularly" if language == "en" else "नियमित जांच करें")
    
    if not actions:
        actions.append("Rest and monitor symptoms" if language == "en" else "आराम करें और लक्षण देखें")
    
    return actions
