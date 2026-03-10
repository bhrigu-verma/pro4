"""Maternal & child health tracking service."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import date, timedelta


# Indian immunization schedule (National Immunization Schedule - NIS)
VACCINATION_SCHEDULE = [
    {"age_weeks": 0, "vaccine": "BCG", "disease": "Tuberculosis", "route": "Intradermal"},
    {"age_weeks": 0, "vaccine": "OPV-0", "disease": "Polio", "route": "Oral"},
    {"age_weeks": 0, "vaccine": "Hepatitis B-Birth", "disease": "Hepatitis B", "route": "IM"},
    {"age_weeks": 6, "vaccine": "OPV-1 + IPV-1", "disease": "Polio", "route": "Oral + IM"},
    {"age_weeks": 6, "vaccine": "Pentavalent-1", "disease": "DPT+HepB+Hib", "route": "IM"},
    {"age_weeks": 6, "vaccine": "Rotavirus-1", "disease": "Rotavirus diarrhea", "route": "Oral"},
    {"age_weeks": 6, "vaccine": "PCV-1", "disease": "Pneumococcal", "route": "IM"},
    {"age_weeks": 10, "vaccine": "OPV-2 + IPV-2", "disease": "Polio", "route": "Oral + IM"},
    {"age_weeks": 10, "vaccine": "Pentavalent-2", "disease": "DPT+HepB+Hib", "route": "IM"},
    {"age_weeks": 10, "vaccine": "Rotavirus-2", "disease": "Rotavirus diarrhea", "route": "Oral"},
    {"age_weeks": 14, "vaccine": "OPV-3", "disease": "Polio", "route": "Oral"},
    {"age_weeks": 14, "vaccine": "Pentavalent-3", "disease": "DPT+HepB+Hib", "route": "IM"},
    {"age_weeks": 14, "vaccine": "Rotavirus-3", "disease": "Rotavirus diarrhea", "route": "Oral"},
    {"age_weeks": 14, "vaccine": "PCV-2", "disease": "Pneumococcal", "route": "IM"},
    {"age_weeks": 39, "vaccine": "Measles/MR-1", "disease": "Measles/Rubella", "route": "SC"},
    {"age_weeks": 39, "vaccine": "Vitamin A-1", "disease": "Vitamin A deficiency", "route": "Oral"},
    {"age_weeks": 39, "vaccine": "JE-1", "disease": "Japanese Encephalitis", "route": "SC"},
    {"age_weeks": 39, "vaccine": "PCV-Booster", "disease": "Pneumococcal", "route": "IM"},
    {"age_weeks": 68, "vaccine": "DPT Booster-1", "disease": "DPT", "route": "IM"},
    {"age_weeks": 68, "vaccine": "Measles/MR-2", "disease": "Measles/Rubella", "route": "SC"},
    {"age_weeks": 68, "vaccine": "OPV Booster", "disease": "Polio", "route": "Oral"},
    {"age_weeks": 68, "vaccine": "JE-2", "disease": "Japanese Encephalitis", "route": "SC"},
    {"age_weeks": 68, "vaccine": "Vitamin A-2", "disease": "Vitamin A deficiency", "route": "Oral"},
    {"age_weeks": 260, "vaccine": "DPT Booster-2", "disease": "DPT", "route": "IM"},
    {"age_weeks": 520, "vaccine": "TT-1", "disease": "Tetanus", "route": "IM"},
    {"age_weeks": 780, "vaccine": "TT-2", "disease": "Tetanus", "route": "IM"},
]

# WHO Growth Standards (simplified weight-for-age percentiles)
GROWTH_STANDARDS = {
    "male": {
        0: {"p3": 2.5, "p50": 3.3, "p97": 4.4},
        3: {"p3": 5.0, "p50": 6.4, "p97": 8.0},
        6: {"p3": 6.4, "p50": 7.9, "p97": 9.8},
        12: {"p3": 7.8, "p50": 9.6, "p97": 12.0},
        24: {"p3": 9.7, "p50": 12.2, "p97": 15.3},
        36: {"p3": 11.3, "p50": 14.3, "p97": 18.3},
        48: {"p3": 12.7, "p50": 16.3, "p97": 21.2},
        60: {"p3": 14.1, "p50": 18.3, "p97": 24.2},
    },
    "female": {
        0: {"p3": 2.4, "p50": 3.2, "p97": 4.2},
        3: {"p3": 4.6, "p50": 5.8, "p97": 7.4},
        6: {"p3": 5.8, "p50": 7.3, "p97": 9.2},
        12: {"p3": 7.0, "p50": 8.9, "p97": 11.5},
        24: {"p3": 9.0, "p50": 11.5, "p97": 14.8},
        36: {"p3": 10.8, "p50": 13.9, "p97": 18.1},
        48: {"p3": 12.3, "p50": 15.9, "p97": 21.0},
        60: {"p3": 13.7, "p50": 17.9, "p97": 24.0},
    },
}

# Pregnancy week-by-week milestones (trimester-based)
PREGNANCY_MILESTONES = {
    4: "Missed period. Embryo implanting. Take folic acid 400mcg daily.",
    8: "Heart begins to beat. Morning sickness common. First ultrasound recommended.",
    12: "End of 1st trimester. Risk of miscarriage decreases. NT scan due.",
    16: "Baby starts moving. Anomaly scan scheduled. Iron & calcium supplements.",
    20: "Mid-pregnancy ultrasound. Gender can be determined. Halfway point!",
    24: "Eyes open. Glucose screening test. Baby weighs ~600g.",
    28: "Start of 3rd trimester. Kick counts important. Anti-D if Rh negative.",
    32: "Baby gains weight rapidly. Breathing practice begins. More frequent checkups.",
    36: "Baby moves into head-down position. Weekly checkups start.",
    38: "Full term. Baby ready for birth. Watch for labor signs.",
    40: "Due date! Contact hospital if contractions are 5 min apart.",
}

# High-risk pregnancy indicators
HIGH_RISK_INDICATORS = [
    "age_below_18", "age_above_35", "previous_miscarriage", "previous_cesarean",
    "twins_or_more", "diabetes", "hypertension", "anemia_severe",
    "rh_negative", "preeclampsia_history", "bleeding", "reduced_fetal_movement",
]


@dataclass
class VaccinationStatus:
    vaccine: str
    disease: str
    due_date: str
    status: str  # "completed", "due", "overdue", "upcoming"
    age_weeks: int


@dataclass
class GrowthAssessment:
    age_months: int
    weight_kg: float
    sex: str
    percentile_category: str  # "underweight", "normal", "overweight"
    message_en: str
    message_hi: str


@dataclass
class PregnancyTracker:
    current_week: int
    trimester: int
    milestone: str
    upcoming_tests: List[str]
    risk_level: str
    risk_factors: List[str]
    tips: List[str]


def get_vaccination_schedule(
    dob: date, completed_vaccines: Optional[List[str]] = None
) -> List[VaccinationStatus]:
    """Get vaccination schedule with status."""
    today = date.today()
    completed = set(completed_vaccines or [])
    schedule = []

    for vax in VACCINATION_SCHEDULE:
        due_date = dob + timedelta(weeks=vax["age_weeks"])
        if vax["vaccine"] in completed:
            status = "completed"
        elif due_date < today - timedelta(days=14):
            status = "overdue"
        elif due_date <= today + timedelta(days=14):
            status = "due"
        else:
            status = "upcoming"

        schedule.append(VaccinationStatus(
            vaccine=vax["vaccine"],
            disease=vax["disease"],
            due_date=due_date.isoformat(),
            status=status,
            age_weeks=vax["age_weeks"],
        ))

    return schedule


def assess_growth(
    age_months: int, weight_kg: float, sex: str = "male"
) -> GrowthAssessment:
    """Assess child growth against WHO standards."""
    sex = sex.lower() if sex else "male"
    standards = GROWTH_STANDARDS.get(sex, GROWTH_STANDARDS["male"])

    # Find closest age bracket
    brackets = sorted(standards.keys())
    closest = min(brackets, key=lambda x: abs(x - age_months))
    ref = standards[closest]

    if weight_kg < ref["p3"]:
        category = "underweight"
        msg_en = f"Weight ({weight_kg}kg) is below 3rd percentile. Consult pediatrician for nutritional assessment."
        msg_hi = f"वज़न ({weight_kg}kg) 3rd पर्सेंटाइल से कम है। बाल रोग विशेषज्ञ से पोषण मूल्यांकन करवाएं।"
    elif weight_kg > ref["p97"]:
        category = "overweight"
        msg_en = f"Weight ({weight_kg}kg) is above 97th percentile. Monitor diet and activity."
        msg_hi = f"वज़न ({weight_kg}kg) 97th पर्सेंटाइल से अधिक है। आहार और गतिविधि पर ध्यान दें।"
    else:
        category = "normal"
        msg_en = f"Weight ({weight_kg}kg) is within normal range. Keep up good nutrition!"
        msg_hi = f"वज़न ({weight_kg}kg) सामान्य सीमा में है। अच्छा पोषण जारी रखें!"

    return GrowthAssessment(
        age_months=age_months,
        weight_kg=weight_kg,
        sex=sex,
        percentile_category=category,
        message_en=msg_en,
        message_hi=msg_hi,
    )


def track_pregnancy(
    current_week: int,
    risk_factors: Optional[List[str]] = None,
) -> PregnancyTracker:
    """Track pregnancy progress with milestones and risk assessment."""
    factors = risk_factors or []

    # Determine trimester
    if current_week <= 12:
        trimester = 1
    elif current_week <= 27:
        trimester = 2
    else:
        trimester = 3

    # Get milestone
    milestone_weeks = sorted(PREGNANCY_MILESTONES.keys())
    closest_week = min(milestone_weeks, key=lambda w: abs(w - current_week))
    milestone = PREGNANCY_MILESTONES[closest_week]

    # Upcoming tests
    upcoming_tests = []
    if current_week < 12:
        upcoming_tests.append("NT Scan (11-13 weeks)")
    if current_week < 20:
        upcoming_tests.append("Anomaly Scan (18-20 weeks)")
    if current_week < 24:
        upcoming_tests.append("Glucose Screening (24-28 weeks)")
    if current_week < 36:
        upcoming_tests.append("Group B Strep Test (35-37 weeks)")
    if trimester == 3:
        upcoming_tests.append("Non-Stress Test (weekly from 36 weeks)")

    # Risk assessment
    matching_risks = [f for f in factors if f in HIGH_RISK_INDICATORS]
    if len(matching_risks) >= 3:
        risk_level = "high"
    elif len(matching_risks) >= 1:
        risk_level = "moderate"
    else:
        risk_level = "low"

    # Tips
    tips = []
    if trimester == 1:
        tips = [
            "Take folic acid 400mcg daily",
            "Avoid raw/undercooked food",
            "Stay hydrated — 8-10 glasses water daily",
            "Get adequate rest — 8 hours sleep",
        ]
    elif trimester == 2:
        tips = [
            "Start iron and calcium supplements",
            "Do gentle exercises like walking and prenatal yoga",
            "Eat protein-rich foods: dal, paneer, eggs",
            "Monitor weight gain (ideal: 1-2 kg/month)",
        ]
    else:
        tips = [
            "Count baby kicks daily — should feel 10+ in 2 hours",
            "Pack hospital bag by 36 weeks",
            "Learn about labor signs: contractions, water breaking",
            "Attend all weekly checkups",
        ]

    return PregnancyTracker(
        current_week=current_week,
        trimester=trimester,
        milestone=milestone,
        upcoming_tests=upcoming_tests,
        risk_level=risk_level,
        risk_factors=matching_risks,
        tips=tips,
    )
