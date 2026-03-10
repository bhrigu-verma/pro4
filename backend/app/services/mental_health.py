"""Mental health screening service using PHQ-9 and GAD-7 questionnaires."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional


# PHQ-9 Depression Screening (validated Hindi translations available)
PHQ9_QUESTIONS = [
    {
        "id": "phq1",
        "en": "Little interest or pleasure in doing things?",
        "hi": "काम में मन न लगना या रुचि कम होना?",
    },
    {
        "id": "phq2",
        "en": "Feeling down, depressed, or hopeless?",
        "hi": "उदास, निराश या हताश महसूस करना?",
    },
    {
        "id": "phq3",
        "en": "Trouble falling or staying asleep, or sleeping too much?",
        "hi": "नींद न आना, बार-बार नींद टूटना या बहुत ज़्यादा सोना?",
    },
    {
        "id": "phq4",
        "en": "Feeling tired or having little energy?",
        "hi": "थकान या ऊर्जा की कमी महसूस करना?",
    },
    {
        "id": "phq5",
        "en": "Poor appetite or overeating?",
        "hi": "भूख न लगना या ज़्यादा खाना?",
    },
    {
        "id": "phq6",
        "en": "Feeling bad about yourself — or that you are a failure?",
        "hi": "खुद को बुरा या असफल महसूस करना?",
    },
    {
        "id": "phq7",
        "en": "Trouble concentrating on things like reading or watching TV?",
        "hi": "ध्यान केंद्रित करने में कठिनाई (पढ़ने या टीवी देखने में)?",
    },
    {
        "id": "phq8",
        "en": "Moving or speaking so slowly that others noticed? Or being fidgety/restless?",
        "hi": "बहुत धीरे चलना/बोलना या बहुत बेचैन रहना?",
    },
    {
        "id": "phq9",
        "en": "Thoughts that you would be better off dead, or of hurting yourself?",
        "hi": "यह सोचना कि मर जाना बेहतर है, या खुद को नुकसान पहुँचाने के विचार?",
    },
]

# GAD-7 Anxiety Screening
GAD7_QUESTIONS = [
    {
        "id": "gad1",
        "en": "Feeling nervous, anxious, or on edge?",
        "hi": "घबराहट, चिंता या बेचैनी महसूस करना?",
    },
    {
        "id": "gad2",
        "en": "Not being able to stop or control worrying?",
        "hi": "चिंता को रोक या नियंत्रित न कर पाना?",
    },
    {
        "id": "gad3",
        "en": "Worrying too much about different things?",
        "hi": "अलग-अलग चीजों के बारे में बहुत ज़्यादा चिंता करना?",
    },
    {
        "id": "gad4",
        "en": "Trouble relaxing?",
        "hi": "आराम करने में कठिनाई?",
    },
    {
        "id": "gad5",
        "en": "Being so restless that it's hard to sit still?",
        "hi": "इतनी बेचैनी कि बैठना मुश्किल हो?",
    },
    {
        "id": "gad6",
        "en": "Becoming easily annoyed or irritable?",
        "hi": "जल्दी चिड़चिड़ा या नाराज़ हो जाना?",
    },
    {
        "id": "gad7",
        "en": "Feeling afraid, as if something awful might happen?",
        "hi": "डर लगना कि कुछ बुरा हो सकता है?",
    },
]

# Response options (0-3 scale)
RESPONSE_OPTIONS = [
    {"value": 0, "en": "Not at all", "hi": "बिल्कुल नहीं"},
    {"value": 1, "en": "Several days", "hi": "कुछ दिन"},
    {"value": 2, "en": "More than half the days", "hi": "आधे से ज़्यादा दिन"},
    {"value": 3, "en": "Nearly every day", "hi": "लगभग हर दिन"},
]

CRISIS_HELPLINES = {
    "vandrevala_foundation": {"name": "Vandrevala Foundation", "number": "1860-2662-345", "hours": "24/7"},
    "icall": {"name": "iCall", "number": "9152987821", "hours": "Mon-Sat 8am-10pm"},
    "snehi": {"name": "SNEHI", "number": "044-24640050", "hours": "24/7"},
    "kiran": {"name": "KIRAN Mental Health Helpline", "number": "1800-599-0019", "hours": "24/7 (Toll-free)"},
}


@dataclass
class ScreeningResult:
    screening_type: str  # "PHQ-9" or "GAD-7"
    total_score: int
    severity: str
    interpretation_en: str
    interpretation_hi: str
    recommendations: List[str] = field(default_factory=list)
    crisis_detected: bool = False
    crisis_helplines: List[Dict] = field(default_factory=list)
    wellness_exercises: List[Dict] = field(default_factory=list)


def score_phq9(responses: List[int]) -> ScreeningResult:
    """Score PHQ-9 and return result."""
    if len(responses) != 9:
        raise ValueError("PHQ-9 requires exactly 9 responses (0-3 each)")

    total = sum(responses)

    # Check for suicidal ideation (question 9)
    crisis = responses[8] >= 2

    if total <= 4:
        severity, interp_en, interp_hi = "minimal", "Minimal depression", "न्यूनतम अवसाद"
    elif total <= 9:
        severity, interp_en, interp_hi = "mild", "Mild depression", "हल्का अवसाद"
    elif total <= 14:
        severity, interp_en, interp_hi = "moderate", "Moderate depression", "मध्यम अवसाद"
    elif total <= 19:
        severity, interp_en, interp_hi = "moderately_severe", "Moderately severe depression", "मध्यम-गंभीर अवसाद"
    else:
        severity, interp_en, interp_hi = "severe", "Severe depression", "गंभीर अवसाद"

    recommendations = []
    exercises = []

    if severity == "minimal":
        recommendations.append("Your mood appears healthy. Continue self-care practices.")
        exercises.append({"name": "Gratitude Journal", "description": "Write 3 things you're grateful for daily"})
    elif severity == "mild":
        recommendations.append("Consider regular exercise and social activities.")
        recommendations.append("Practice relaxation techniques.")
        exercises.append({"name": "5-Minute Breathing", "description": "Deep breathing: inhale 4s, hold 7s, exhale 8s"})
        exercises.append({"name": "Walking", "description": "30-minute daily walk in nature"})
    elif severity in ("moderate", "moderately_severe"):
        recommendations.append("Consult a mental health professional.")
        recommendations.append("Consider counseling or therapy.")
        recommendations.append("Maintain regular daily routine and social connections.")
        exercises.append({"name": "Progressive Muscle Relaxation", "description": "Tense and relax each muscle group"})
        exercises.append({"name": "Mindfulness Meditation", "description": "10-minute guided meditation daily"})
    else:
        recommendations.append("URGENT: Please consult a psychiatrist immediately.")
        recommendations.append("Contact a crisis helpline if needed.")

    helplines = list(CRISIS_HELPLINES.values()) if crisis or severity in ("moderately_severe", "severe") else []

    return ScreeningResult(
        screening_type="PHQ-9",
        total_score=total,
        severity=severity,
        interpretation_en=interp_en,
        interpretation_hi=interp_hi,
        recommendations=recommendations,
        crisis_detected=crisis,
        crisis_helplines=helplines,
        wellness_exercises=exercises,
    )


def score_gad7(responses: List[int]) -> ScreeningResult:
    """Score GAD-7 and return result."""
    if len(responses) != 7:
        raise ValueError("GAD-7 requires exactly 7 responses (0-3 each)")

    total = sum(responses)

    if total <= 4:
        severity, interp_en, interp_hi = "minimal", "Minimal anxiety", "न्यूनतम चिंता"
    elif total <= 9:
        severity, interp_en, interp_hi = "mild", "Mild anxiety", "हल्की चिंता"
    elif total <= 14:
        severity, interp_en, interp_hi = "moderate", "Moderate anxiety", "मध्यम चिंता"
    else:
        severity, interp_en, interp_hi = "severe", "Severe anxiety", "गंभीर चिंता"

    recommendations = []
    exercises = []

    if severity == "minimal":
        recommendations.append("Your anxiety levels appear normal. Maintain healthy habits.")
    elif severity == "mild":
        recommendations.append("Practice stress management techniques.")
        exercises.append({"name": "Box Breathing", "description": "Breathe in 4s, hold 4s, out 4s, hold 4s"})
    elif severity == "moderate":
        recommendations.append("Consider professional counseling.")
        recommendations.append("Limit caffeine and practice regular exercise.")
        exercises.append({"name": "Body Scan", "description": "Guided body scan meditation, 15 minutes"})
    else:
        recommendations.append("Please consult a mental health professional promptly.")
        recommendations.append("Contact KIRAN helpline: 1800-599-0019 (24/7, toll-free)")

    helplines = list(CRISIS_HELPLINES.values()) if severity == "severe" else []

    return ScreeningResult(
        screening_type="GAD-7",
        total_score=total,
        severity=severity,
        interpretation_en=interp_en,
        interpretation_hi=interp_hi,
        recommendations=recommendations,
        crisis_detected=False,
        crisis_helplines=helplines,
        wellness_exercises=exercises,
    )


def get_screening_questions(screening_type: str, language: str = "hi") -> List[Dict]:
    """Get questionnaire in specified language."""
    if screening_type == "PHQ-9":
        questions = PHQ9_QUESTIONS
    elif screening_type == "GAD-7":
        questions = GAD7_QUESTIONS
    else:
        raise ValueError("Unsupported screening type. Use 'PHQ-9' or 'GAD-7'.")

    lang_key = language if language in ("en", "hi") else "en"
    return [
        {"id": q["id"], "question": q[lang_key], "options": RESPONSE_OPTIONS}
        for q in questions
    ]
