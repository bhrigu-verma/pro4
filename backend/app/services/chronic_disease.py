"""Chronic disease management service for diabetes, hypertension, TB tracking."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


# Target ranges from Indian clinical guidelines (API/RSSDI for diabetes, ISH for BP)
CHRONIC_DISEASE_TARGETS = {
    "diabetes": {
        "fasting_sugar": {"low": 70, "high": 130, "unit": "mg/dL", "label": "Fasting Blood Sugar"},
        "pp_sugar": {"low": 70, "high": 180, "unit": "mg/dL", "label": "Post-Prandial Sugar"},
        "hba1c": {"low": 4.0, "high": 7.0, "unit": "%", "label": "HbA1c"},
    },
    "hypertension": {
        "systolic": {"low": 90, "high": 140, "unit": "mmHg", "label": "Systolic BP"},
        "diastolic": {"low": 60, "high": 90, "unit": "mmHg", "label": "Diastolic BP"},
        "heart_rate": {"low": 60, "high": 100, "unit": "bpm", "label": "Heart Rate"},
    },
    "tuberculosis": {
        "weight": {"unit": "kg", "label": "Body Weight"},
        "treatment_day": {"label": "Treatment Day"},
        "sputum_status": {"label": "Sputum Status"},
    },
}

# Management plans
DIABETES_MANAGEMENT = {
    "diet": [
        "Reduce refined carbs (maida, white rice). Use whole grains (roti, brown rice, bajra).",
        "Eat 5 small meals instead of 3 large ones.",
        "Include fiber-rich foods: daliya, oats, green vegetables.",
        "Avoid sweet fruits like mango, chikoo, grapes. Prefer guava, jamun, apple.",
        "Limit sugar, jaggery, honey. Use stevia if needed.",
    ],
    "exercise": [
        "Walk 30-45 minutes daily after meals.",
        "Yoga: Surya Namaskar, Pranayama, Mandukasana (frog pose).",
        "Avoid exercise during hypoglycemia (low sugar) episodes.",
    ],
    "monitoring": [
        "Check fasting sugar at least twice a week.",
        "Get HbA1c every 3 months.",
        "Annual eye checkup (diabetic retinopathy screening).",
        "Check feet daily for cuts, blisters, or infections.",
    ],
}

BP_MANAGEMENT = {
    "diet": [
        "Reduce salt intake to less than 5g/day (1 teaspoon).",
        "Eat potassium-rich foods: banana, coconut water, spinach.",
        "Limit pickle, papad, processed foods, namkeen.",
        "DASH diet: fruits, vegetables, whole grains, low-fat dairy.",
        "Avoid excessive tea/coffee (max 2 cups/day).",
    ],
    "exercise": [
        "Brisk walking 30 minutes, 5 days a week.",
        "Yoga: Shavasana, Bhramari Pranayama for stress reduction.",
        "Avoid heavy weightlifting if BP is uncontrolled.",
    ],
    "monitoring": [
        "Check BP at least twice a week at same time.",
        "Keep a BP diary — note date, time, reading.",
        "Annual kidney function test and ECG.",
    ],
}


@dataclass
class VitalReading:
    reading_type: str  # "fasting_sugar", "systolic", etc.
    value: float
    unit: str
    recorded_at: str
    status: str = "normal"  # "normal", "high", "low", "critical"
    note: Optional[str] = None


@dataclass
class ChronicDiseasePlan:
    disease_type: str
    readings: List[VitalReading] = field(default_factory=list)
    trend: str = "stable"  # "improving", "stable", "worsening"
    risk_score: float = 0.0
    management_plan: Dict[str, List[str]] = field(default_factory=dict)
    alerts: List[str] = field(default_factory=list)
    next_checkup: Optional[str] = None


def assess_reading(disease_type: str, reading_type: str, value: float) -> str:
    """Assess a single reading against target ranges."""
    targets = CHRONIC_DISEASE_TARGETS.get(disease_type, {}).get(reading_type)
    if not targets or "low" not in targets:
        return "unknown"

    low, high = targets["low"], targets["high"]

    # Critical thresholds (60% below low or 150% above high)
    critical_low = low * 0.6
    critical_high = high * 1.5

    if value <= critical_low or value >= critical_high:
        return "critical"
    elif value < low:
        return "low"
    elif value > high:
        return "high"
    return "normal"


def analyze_trend(readings: List[Dict]) -> str:
    """Analyze trend from a series of readings."""
    if len(readings) < 3:
        return "insufficient_data"

    values = [r.get("value", 0) for r in readings[-5:]]
    if len(values) < 2:
        return "stable"

    # Simple linear trend
    increasing = sum(1 for i in range(1, len(values)) if values[i] > values[i - 1])
    decreasing = sum(1 for i in range(1, len(values)) if values[i] < values[i - 1])

    if increasing > decreasing:
        return "worsening"
    elif decreasing > increasing:
        return "improving"
    return "stable"


def generate_disease_plan(
    disease_type: str,
    readings: List[Dict],
    patient_age: Optional[int] = None,
) -> ChronicDiseasePlan:
    """Generate comprehensive disease management plan."""
    vitals = []
    alerts = []

    for r in readings:
        reading_type = r.get("type", "")
        value = r.get("value", 0)
        unit = CHRONIC_DISEASE_TARGETS.get(disease_type, {}).get(reading_type, {}).get("unit", "")
        status = assess_reading(disease_type, reading_type, value)

        vital = VitalReading(
            reading_type=reading_type,
            value=value,
            unit=unit,
            recorded_at=r.get("recorded_at", datetime.utcnow().isoformat()),
            status=status,
        )
        vitals.append(vital)

        if status == "critical":
            label = CHRONIC_DISEASE_TARGETS.get(disease_type, {}).get(reading_type, {}).get("label", reading_type)
            alerts.append(f"🚨 CRITICAL: {label} is {value} {unit}. Seek immediate medical attention!")
        elif status == "high":
            label = CHRONIC_DISEASE_TARGETS.get(disease_type, {}).get(reading_type, {}).get("label", reading_type)
            alerts.append(f"⚠️ {label} is HIGH at {value} {unit}.")
        elif status == "low":
            label = CHRONIC_DISEASE_TARGETS.get(disease_type, {}).get(reading_type, {}).get("label", reading_type)
            alerts.append(f"⬇️ {label} is LOW at {value} {unit}.")

    trend = analyze_trend(readings)

    # Select management plan
    if disease_type == "diabetes":
        plan = DIABETES_MANAGEMENT
    elif disease_type == "hypertension":
        plan = BP_MANAGEMENT
    else:
        plan = {}

    # Calculate risk score (0-100)
    abnormal_count = sum(1 for v in vitals if v.status in ("high", "low", "critical"))
    risk_score = min(100, (abnormal_count / max(len(vitals), 1)) * 100 + (20 if trend == "worsening" else 0))

    return ChronicDiseasePlan(
        disease_type=disease_type,
        readings=vitals,
        trend=trend,
        risk_score=round(risk_score, 1),
        management_plan=plan,
        alerts=alerts,
        next_checkup="Schedule within 2 weeks" if risk_score > 50 else "Next month",
    )
