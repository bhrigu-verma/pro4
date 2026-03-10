"""Lab Report Parser for extracting and interpreting medical test results."""
import re
from typing import Dict, List, Optional, Tuple


# Reference ranges for common lab markers (value: (min, max, unit))
LAB_RANGES: Dict[str, Tuple[float, float, str]] = {
    # Complete Blood Count (CBC)
    "hemoglobin": (12.0, 16.0, "g/dL"),
    "hb": (12.0, 16.0, "g/dL"),
    "wbc": (4000, 11000, "cells/μL"),
    "platelets": (150000, 450000, "cells/μL"),
    "rbc": (4.5, 5.5, "million/μL"),
    "hematocrit": (36, 48, "%"),
    "mcv": (80, 100, "fL"),
    "mch": (27, 33, "pg"),
    "mchc": (32, 36, "g/dL"),
    
    # Blood Sugar
    "glucose_fasting": (70, 99, "mg/dL"),
    "fasting_glucose": (70, 99, "mg/dL"),
    "glucose_pp": (70, 140, "mg/dL"),
    "hba1c": (4.0, 5.6, "%"),
    "random_glucose": (70, 140, "mg/dL"),
    
    # Kidney Function
    "creatinine": (0.6, 1.2, "mg/dL"),
    "urea": (15, 40, "mg/dL"),
    "bun": (7, 20, "mg/dL"),
    "uric_acid": (3.5, 7.2, "mg/dL"),
    
    # Liver Function
    "sgpt": (7, 56, "U/L"),
    "alt": (7, 56, "U/L"),
    "sgot": (10, 40, "U/L"),
    "ast": (10, 40, "U/L"),
    "bilirubin_total": (0.1, 1.2, "mg/dL"),
    "bilirubin_direct": (0.0, 0.3, "mg/dL"),
    "alkaline_phosphatase": (44, 147, "U/L"),
    "alp": (44, 147, "U/L"),
    "albumin": (3.5, 5.0, "g/dL"),
    
    # Lipid Profile
    "cholesterol_total": (0, 200, "mg/dL"),
    "cholesterol": (0, 200, "mg/dL"),
    "ldl": (0, 100, "mg/dL"),
    "hdl": (40, 200, "mg/dL"),
    "triglycerides": (0, 150, "mg/dL"),
    
    # Thyroid
    "tsh": (0.4, 4.0, "mIU/L"),
    "t3": (80, 200, "ng/dL"),
    "t4": (4.5, 12.5, "μg/dL"),
    "ft3": (2.3, 4.2, "pg/mL"),
    "ft4": (0.8, 1.8, "ng/dL"),
    
    # Vitamins & Minerals
    "vitamin_d": (30, 100, "ng/mL"),
    "vitamin_b12": (200, 900, "pg/mL"),
    "iron": (60, 170, "μg/dL"),
    "ferritin": (12, 150, "ng/mL"),
    "calcium": (8.5, 10.5, "mg/dL"),
    
    # Inflammation
    "esr": (0, 20, "mm/hr"),
    "crp": (0, 10, "mg/L"),
}

# Patterns for extracting values
EXTRACTION_PATTERNS = {
    "hemoglobin": r"(?:hemoglobin|hb|haemoglobin)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "wbc": r"(?:wbc|white\s*blood\s*cells?|total\s*leucocyte)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "platelets": r"(?:platelets?|plt)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "rbc": r"(?:rbc|red\s*blood\s*cells?)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "glucose_fasting": r"(?:fasting\s*(?:glucose|sugar|blood\s*sugar)|glucose\s*fasting|fbg)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "glucose_pp": r"(?:pp\s*(?:glucose|sugar)|post\s*(?:prandial|meal)\s*(?:glucose|sugar)?|ppbs)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "hba1c": r"(?:hba1c|glycated\s*hemoglobin|a1c)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "creatinine": r"(?:creatinine|serum\s*creatinine)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "urea": r"(?:urea|blood\s*urea)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "sgpt": r"(?:sgpt|alt)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "sgot": r"(?:sgot|ast)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "cholesterol": r"(?:total\s*cholesterol|cholesterol\s*total|cholesterol)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "tsh": r"(?:tsh|thyroid\s*stimulating\s*hormone)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    "vitamin_d": r"(?:vitamin\s*d|vit\s*d|25-?oh\s*vitamin\s*d)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)",
}


def _find_value(text: str, pattern: str) -> Optional[float]:
    """Extract numeric value using regex pattern."""
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if not match:
        return None
    try:
        return float(match.group(1))
    except (ValueError, IndexError):
        return None


def _get_status(marker: str, value: float) -> str:
    """Determine if value is normal, low, high, or critical."""
    if marker not in LAB_RANGES:
        return "unknown"
    
    low, high, _ = LAB_RANGES[marker]
    
    # Critical thresholds (significantly outside normal)
    critical_low = low * 0.6
    critical_high = high * 1.5
    
    if value < critical_low or value > critical_high:
        return "critical"
    elif value < low:
        return "low"
    elif value > high:
        return "high"
    return "normal"


def parse_lab_text(text: str) -> Dict:
    """
    Parse lab report text and extract values with interpretations.
    
    Args:
        text: Raw lab report text (OCR or typed)
    
    Returns:
        Dict with values, abnormalities, and summary
    """
    values: Dict[str, Optional[float]] = {}
    
    # Extract values using patterns
    for marker, pattern in EXTRACTION_PATTERNS.items():
        value = _find_value(text, pattern)
        if value is not None:
            values[marker] = value

    # Identify abnormalities
    abnormalities: List[Dict] = []
    for marker, value in values.items():
        if value is None:
            continue
        
        status = _get_status(marker, value)
        if status in ("low", "high", "critical"):
            unit = LAB_RANGES.get(marker, (0, 0, ""))[2]
            low, high, _ = LAB_RANGES.get(marker, (0, 0, ""))
            abnormalities.append({
                "marker": marker,
                "value": value,
                "unit": unit,
                "status": status,
                "reference_range": f"{low}-{high} {unit}",
            })

    # Generate summaries
    if not values:
        summary_hi = "रिपोर्ट में कोई पहचाने जाने वाले मार्कर नहीं मिले। कृपया रिपोर्ट की फोटो साफ़ करके दोबारा भेजें।"
        summary_en = "No recognizable markers found. Please send a clearer report image."
    elif abnormalities:
        critical_count = sum(1 for a in abnormalities if a["status"] == "critical")
        if critical_count > 0:
            summary_hi = f"⚠️ {critical_count} गंभीर और {len(abnormalities) - critical_count} असामान्य वैल्यू। तुरंत डॉक्टर से मिलें।"
            summary_en = f"⚠️ {critical_count} critical and {len(abnormalities) - critical_count} abnormal values. See a doctor immediately."
        else:
            summary_hi = f"{len(abnormalities)} वैल्यू सामान्य सीमा से बाहर हैं। कृपया डॉक्टर से परामर्श करें।"
            summary_en = f"{len(abnormalities)} values outside normal range. Please consult a doctor."
    else:
        summary_hi = "मिले हुए पैरामीटर सामान्य सीमा में दिख रहे हैं। फिर भी लक्षण हों तो डॉक्टर से सलाह लें।"
        summary_en = "Parameters appear within normal range. Still consult a doctor if symptoms persist."

    # Generate recommendations
    recommendations = _generate_recommendations(abnormalities)

    return {
        "values": values,
        "abnormalities": abnormalities,
        "summary_hi": summary_hi,
        "summary_en": summary_en,
        "markers_found": len(values),
        "recommendations": recommendations,
    }


def _generate_recommendations(abnormalities: List[Dict]) -> List[str]:
    """Generate health recommendations based on abnormalities."""
    recommendations = []
    
    markers = [a["marker"] for a in abnormalities]
    
    if "hemoglobin" in markers or "hb" in markers:
        recommendations.append("Consider iron-rich foods: green leafy vegetables, dates, jaggery")
    
    if "glucose_fasting" in markers or "hba1c" in markers:
        recommendations.append("Monitor sugar intake and consider dietary changes")
    
    if "cholesterol" in markers or "ldl" in markers or "triglycerides" in markers:
        recommendations.append("Reduce fried foods and increase physical activity")
    
    if "tsh" in markers:
        recommendations.append("Thyroid function may need medication - consult an endocrinologist")
    
    if "creatinine" in markers or "urea" in markers:
        recommendations.append("Stay well hydrated and monitor kidney function")
    
    if "vitamin_d" in markers:
        recommendations.append("Consider sunlight exposure and vitamin D supplements")
    
    if any(a["status"] == "critical" for a in abnormalities):
        recommendations.insert(0, "⚠️ URGENT: Seek medical attention immediately")
    
    return recommendations if recommendations else ["Schedule a follow-up with your doctor"]
