"""Health risk score calculator and facility finder service."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import math


@dataclass
class HealthScore:
    overall_score: int  # 0-100
    category: str  # "excellent", "good", "moderate", "at_risk", "critical"
    breakdown: Dict[str, int] = field(default_factory=dict)
    improvement_tips: List[str] = field(default_factory=list)
    message_en: str = ""
    message_hi: str = ""


def calculate_health_score(
    age: int,
    sex: str,
    bmi: Optional[float] = None,
    systolic_bp: Optional[int] = None,
    diastolic_bp: Optional[int] = None,
    fasting_sugar: Optional[float] = None,
    hba1c: Optional[float] = None,
    cholesterol: Optional[float] = None,
    smoking: bool = False,
    alcohol: bool = False,
    exercise_minutes_per_week: int = 0,
    family_history_diabetes: bool = False,
    family_history_heart: bool = False,
) -> HealthScore:
    """Calculate comprehensive health risk score (0-100, higher is better)."""
    scores = {}
    tips = []

    # BMI Score (max 15 points)
    if bmi is not None:
        if 18.5 <= bmi <= 23.0:
            scores["bmi"] = 15
        elif 23.0 < bmi <= 25.0:
            scores["bmi"] = 10
            tips.append("Reduce weight by 2-3 kg through diet and exercise.")
        elif bmi > 25.0:
            scores["bmi"] = 5
            tips.append("Consult a dietician. Aim for BMI below 23 (Asian standard).")
        elif bmi < 18.5:
            scores["bmi"] = 8
            tips.append("You are underweight. Increase nutritious calorie intake.")
    else:
        scores["bmi"] = 10  # Default

    # BP Score (max 15 points)
    if systolic_bp is not None:
        if systolic_bp < 120 and (diastolic_bp or 80) < 80:
            scores["blood_pressure"] = 15
        elif systolic_bp < 140 and (diastolic_bp or 80) < 90:
            scores["blood_pressure"] = 10
            tips.append("Reduce salt intake. Practice stress management.")
        else:
            scores["blood_pressure"] = 3
            tips.append("HIGH BP detected. Take medication regularly and reduce sodium.")
    else:
        scores["blood_pressure"] = 10

    # Blood Sugar Score (max 15 points)
    if fasting_sugar is not None:
        if fasting_sugar < 100:
            scores["blood_sugar"] = 15
        elif fasting_sugar < 126:
            scores["blood_sugar"] = 8
            tips.append("Pre-diabetes detected. Reduce carbs and exercise daily.")
        else:
            scores["blood_sugar"] = 3
            tips.append("DIABETES indicated. Start management plan immediately.")
    elif hba1c is not None:
        if hba1c < 5.7:
            scores["blood_sugar"] = 15
        elif hba1c < 6.5:
            scores["blood_sugar"] = 8
        else:
            scores["blood_sugar"] = 3
    else:
        scores["blood_sugar"] = 10

    # Cholesterol Score (max 10 points)
    if cholesterol is not None:
        if cholesterol < 200:
            scores["cholesterol"] = 10
        elif cholesterol < 240:
            scores["cholesterol"] = 6
            tips.append("Borderline high cholesterol. Reduce fried and processed foods.")
        else:
            scores["cholesterol"] = 2
            tips.append("HIGH cholesterol. Consult doctor for lipid management.")
    else:
        scores["cholesterol"] = 7

    # Lifestyle Score (max 20 points)
    lifestyle = 20
    if smoking:
        lifestyle -= 8
        tips.append("Quit smoking. Call Quitline: 1800-11-2356 (free).")
    if alcohol:
        lifestyle -= 5
        tips.append("Reduce alcohol consumption for better health outcomes.")
    if exercise_minutes_per_week < 150:
        lifestyle -= 7
        tips.append(f"You exercise {exercise_minutes_per_week} min/week. Target: 150 min/week.")
    scores["lifestyle"] = max(lifestyle, 0)

    # Age & Family History Score (max 15 points)
    age_score = 15
    if age > 45:
        age_score -= 3
    if age > 60:
        age_score -= 3
    if family_history_diabetes:
        age_score -= 3
        tips.append("Family history of diabetes. Get annual HbA1c testing.")
    if family_history_heart:
        age_score -= 3
        tips.append("Family history of heart disease. Monitor BP and lipids regularly.")
    scores["age_genetics"] = max(age_score, 0)

    # Preventive Care Score (max 10 points - bonus for data completeness)
    data_count = sum(1 for v in [bmi, systolic_bp, fasting_sugar, cholesterol] if v is not None)
    scores["preventive_care"] = min(10, data_count * 2.5)

    # Total
    total = sum(scores.values())
    total = min(100, max(0, int(total)))

    if total >= 80:
        category = "excellent"
        msg_en = "Great job! Your health indicators are excellent. Keep it up!"
        msg_hi = "बहुत अच्छा! आपके स्वास्थ्य संकेतक उत्कृष्ट हैं। ऐसे ही रखें!"
    elif total >= 60:
        category = "good"
        msg_en = "Your health is good with some areas for improvement."
        msg_hi = "आपका स्वास्थ्य अच्छा है, कुछ क्षेत्रों में सुधार की गुंजाइश है।"
    elif total >= 40:
        category = "moderate"
        msg_en = "Moderate health risk detected. Follow the improvement tips below."
        msg_hi = "मध्यम स्वास्थ्य जोखिम पाया गया। नीचे दिए सुझावों का पालन करें।"
    elif total >= 20:
        category = "at_risk"
        msg_en = "You are at significant health risk. Please consult a doctor soon."
        msg_hi = "आप स्वास्थ्य जोखिम में हैं। कृपया जल्द डॉक्टर से मिलें।"
    else:
        category = "critical"
        msg_en = "CRITICAL: Multiple risk factors detected. Seek immediate medical care."
        msg_hi = "गंभीर: कई जोखिम कारक पाए गए। तुरंत चिकित्सा सहायता लें।"

    return HealthScore(
        overall_score=total,
        category=category,
        breakdown=scores,
        improvement_tips=tips,
        message_en=msg_en,
        message_hi=msg_hi,
    )


# --- Facility Finder (basic distance calculation) ---

# Major government hospital data (sample — in production, use NHA HFR API)
SAMPLE_FACILITIES = [
    {"name": "District Hospital", "type": "district_hospital", "lat": 26.8467, "lon": 80.9462, "services": ["emergency", "general", "maternity"], "beds": 200},
    {"name": "CHC Mohanlalganj", "type": "chc", "lat": 26.7505, "lon": 80.9000, "services": ["general", "maternity", "lab"], "beds": 30},
    {"name": "PHC Bakshi Ka Talab", "type": "phc", "lat": 26.9000, "lon": 80.8800, "services": ["general", "vaccination", "antenatal"], "beds": 6},
    {"name": "Sub-Centre Kakori", "type": "sub_centre", "lat": 26.8700, "lon": 80.7800, "services": ["antenatal", "vaccination", "first_aid"], "beds": 0},
    {"name": "Ayushman Hospital (PMJAY)", "type": "empaneled_hospital", "lat": 26.8500, "lon": 80.9500, "services": ["surgery", "cardiology", "dialysis", "pmjay"], "beds": 150},
]


@dataclass
class NearbyFacility:
    name: str
    facility_type: str
    distance_km: float
    services: List[str]
    beds: int
    pmjay_empaneled: bool = False


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in km."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 1)


def find_nearby_facilities(
    lat: float, lon: float, max_distance_km: float = 50, service_filter: Optional[str] = None
) -> List[NearbyFacility]:
    """Find nearby healthcare facilities."""
    results = []
    for f in SAMPLE_FACILITIES:
        dist = haversine_km(lat, lon, f["lat"], f["lon"])
        if dist <= max_distance_km:
            if service_filter and service_filter not in f["services"]:
                continue
            results.append(NearbyFacility(
                name=f["name"],
                facility_type=f["type"],
                distance_km=dist,
                services=f["services"],
                beds=f["beds"],
                pmjay_empaneled="pmjay" in f["services"],
            ))

    results.sort(key=lambda x: x.distance_km)
    return results
