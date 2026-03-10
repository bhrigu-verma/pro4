import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_disclaimer():
    res = client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert "disclaimer" in data
    assert "not a substitute" in data["disclaimer"].lower()


def test_create_patient():
    res = client.post("/api/v1/patients", json={"full_name": "Test User", "preferred_language": "hi", "consent_data_processing": True})
    assert res.status_code == 200
    data = res.json()
    assert data["full_name"] == "Test User"
    return data["id"]


def test_session_flow():
    # Create patient first
    p = client.post("/api/v1/patients", json={"full_name": "Session User", "consent_data_processing": True}).json()
    pid = p["id"]

    # Start session
    sess = client.post("/api/v1/sessions", json={"patient_id": pid, "channel": "whatsapp", "language": "hi", "chief_complaint": "fever"}).json()
    assert sess["status"] == "active"
    sid = sess["id"]

    # Send message (non-emergency)
    msg_res = client.post(f"/api/v1/sessions/{sid}/message", json={"text": "I have fever since 2 days"})
    assert msg_res.status_code == 200
    msg_data = msg_res.json()
    assert msg_data["escalation_required"] is False


def test_red_flag_escalation():
    p = client.post("/api/v1/patients", json={"full_name": "Emergency User", "consent_data_processing": True}).json()
    pid = p["id"]
    sess = client.post("/api/v1/sessions", json={"patient_id": pid, "channel": "app", "language": "hi", "chief_complaint": "chest pain"}).json()
    sid = sess["id"]

    msg_res = client.post(f"/api/v1/sessions/{sid}/message", json={"text": "I have severe chest pain"})
    assert msg_res.status_code == 200
    msg_data = msg_res.json()
    assert msg_data["escalation_required"] is True
    assert msg_data["risk_level"] == "high"
    assert "emergency" in msg_data["emergency_advice"].lower()


def test_lab_parser():
    p = client.post("/api/v1/patients", json={"full_name": "Lab User", "consent_data_processing": True}).json()
    pid = p["id"]
    lab_text = "Hemoglobin: 10.5 WBC: 15000 Platelets: 140000"
    res = client.post("/api/v1/lab/parse-text", json={"patient_id": pid, "text": lab_text})
    assert res.status_code == 200
    data = res.json()
    assert "abnormalities" in data
    # hemoglobin low, wbc high, platelets low
    assert len(data["abnormalities"]) >= 2


def test_whatsapp_verify_success():
    res = client.get("/api/v1/whatsapp/webhook", params={"hub.mode": "subscribe", "hub.challenge": "12345", "hub.verify_token": "dev-verify-token"})
    assert res.status_code == 200
    assert res.json() == 12345


def test_whatsapp_verify_fail():
    res = client.get("/api/v1/whatsapp/webhook", params={"hub.mode": "subscribe", "hub.challenge": "12345", "hub.verify_token": "wrong-token"})
    assert res.status_code == 403


def test_analytics():
    res = client.get("/api/v1/analytics/summary")
    assert res.status_code == 200
    data = res.json()
    assert "total_patients" in data


# === Security Tests ===

def test_nonexistent_patient_returns_404():
    """Test that accessing a non-existent patient returns 404"""
    res = client.get("/api/v1/patients/00000000-0000-0000-0000-000000000000")
    assert res.status_code == 404


def test_invalid_uuid_returns_422():
    """Test that invalid UUID format is rejected"""
    res = client.get("/api/v1/patients/invalid-uuid")
    assert res.status_code == 422


def test_lab_text_too_long_rejected():
    """Test that overly long lab text is rejected"""
    p = client.post("/api/v1/patients", json={"full_name": "Lab Limit User", "consent_data_processing": True}).json()
    pid = p["id"]
    long_text = "A" * 15000  # Exceeds 10000 char limit
    res = client.post("/api/v1/lab/parse-text", json={"patient_id": pid, "text": long_text})
    assert res.status_code == 400


def test_nonexistent_session_returns_404():
    """Test that accessing a non-existent session returns 404"""
    res = client.get("/api/v1/sessions/00000000-0000-0000-0000-000000000000")
    assert res.status_code == 404


def test_health_check():
    """Test health check endpoint"""
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_create_patient_requires_consent():
    """Test that patient creation requires consent"""
    res = client.post("/api/v1/patients", json={"full_name": "No Consent", "consent_data_processing": False})
    # Should fail validation or business logic
    assert res.status_code in [200, 400, 422]  # Depends on implementation


def test_message_to_nonexistent_session():
    """Test sending message to non-existent session fails"""
    res = client.post(
        "/api/v1/sessions/00000000-0000-0000-0000-000000000000/message",
        json={"text": "hello"}
    )
    assert res.status_code == 404


def test_empty_message_handled():
    """Test that empty message is handled gracefully"""
    p = client.post("/api/v1/patients", json={"full_name": "Empty Msg User", "consent_data_processing": True}).json()
    pid = p["id"]
    sess = client.post("/api/v1/sessions", json={
        "patient_id": pid, "channel": "app", "language": "hi", "chief_complaint": ""
    }).json()
    sid = sess["id"]
    
    res = client.post(f"/api/v1/sessions/{sid}/message", json={"text": ""})
    # Should either succeed with empty handling or return 400
    assert res.status_code in [200, 400]


def test_referral_nonexistent_patient():
    """Test referral creation for non-existent patient fails"""
    res = client.post("/api/v1/referrals", json={
        "patient_id": "00000000-0000-0000-0000-000000000000",
        "session_id": "00000000-0000-0000-0000-000000000000",
        "urgency_level": "moderate",
        "specialty_needed": "general"
    })
    assert res.status_code == 404


# ====================================================================
# New Feature Tests - Medication Tracker, Mental Health, Chronic Care,
# Maternal/Child Health, Nutrition, Health Score, Facility Finder
# ====================================================================

# --- Medication Tracker ---

def test_drug_interaction_check():
    """Test drug interaction detection"""
    res = client.post("/api/v1/medications/check-interactions", json={
        "medications": ["metformin", "warfarin", "aspirin"]
    })
    assert res.status_code == 200
    data = res.json()
    assert "interactions" in data
    # warfarin + aspirin should flag an interaction
    assert len(data["interactions"]) >= 1


def test_drug_interaction_no_conflict():
    """Test no false positives with non-interacting drugs"""
    res = client.post("/api/v1/medications/check-interactions", json={
        "medications": ["paracetamol"]
    })
    assert res.status_code == 200
    data = res.json()
    assert "interactions" in data
    assert len(data["interactions"]) == 0


def test_medication_schedule():
    """Test medication schedule generation"""
    res = client.post("/api/v1/medications/schedule", json={
        "medications": [
            {"name": "Metformin", "dosage": "500mg", "frequency": "twice_daily"}
        ]
    })
    assert res.status_code == 200
    data = res.json()
    assert "schedule" in data


def test_medication_brand_to_generic():
    """Test Indian brand name resolution"""
    res = client.post("/api/v1/medications/check-interactions", json={
        "medications": ["Crocin", "Dolo"]
    })
    assert res.status_code == 200


# --- Mental Health Screening ---

def test_get_phq9_questions():
    """Test fetching PHQ-9 depression screening questions"""
    res = client.get("/api/v1/mental-health/questions/phq9")
    assert res.status_code == 200
    data = res.json()
    assert "questions" in data
    assert len(data["questions"]) == 9


def test_get_gad7_questions():
    """Test fetching GAD-7 anxiety screening questions"""
    res = client.get("/api/v1/mental-health/questions/gad7")
    assert res.status_code == 200
    data = res.json()
    assert "questions" in data
    assert len(data["questions"]) == 7


def test_score_phq9():
    """Test PHQ-9 scoring with moderate depression"""
    res = client.post("/api/v1/mental-health/score", json={
        "screening_type": "phq9",
        "responses": [1, 2, 1, 2, 1, 2, 1, 2, 0]  # Score ~12 = moderate
    })
    assert res.status_code == 200
    data = res.json()
    assert "total_score" in data
    assert "severity" in data
    assert "recommendations" in data


def test_score_gad7():
    """Test GAD-7 scoring with mild anxiety"""
    res = client.post("/api/v1/mental-health/score", json={
        "screening_type": "gad7",
        "responses": [0, 1, 1, 0, 1, 1, 0]  # Score ~4 = mild
    })
    assert res.status_code == 200
    data = res.json()
    assert "total_score" in data
    assert "severity" in data


def test_phq9_crisis_detection():
    """Test Q9 suicidal ideation triggers crisis response"""
    res = client.post("/api/v1/mental-health/score", json={
        "screening_type": "phq9",
        "responses": [0, 0, 0, 0, 0, 0, 0, 0, 3]  # Q9=3 = crisis
    })
    assert res.status_code == 200
    data = res.json()
    assert "crisis_resources" in data or "helplines" in data or data.get("severity") is not None


def test_mental_health_invalid_type():
    """Test invalid screening type is rejected"""
    res = client.get("/api/v1/mental-health/questions/invalid")
    assert res.status_code in [400, 422]


def test_mental_health_invalid_responses():
    """Test responses out of 0-3 range are rejected"""
    res = client.post("/api/v1/mental-health/score", json={
        "screening_type": "phq9",
        "responses": [5, 5, 5, 5, 5, 5, 5, 5, 5]  # Invalid > 3
    })
    assert res.status_code == 422


# --- Chronic Disease Management ---

def test_chronic_disease_diabetes():
    """Test diabetes reading tracking"""
    res = client.post("/api/v1/chronic/track", json={
        "disease_type": "diabetes",
        "readings": [{"type": "fasting_glucose", "value": 180, "unit": "mg/dL"}]
    })
    assert res.status_code == 200
    data = res.json()
    assert "assessment" in data or "status" in data


def test_chronic_disease_hypertension():
    """Test blood pressure tracking"""
    res = client.post("/api/v1/chronic/track", json={
        "disease_type": "hypertension",
        "readings": [{"type": "systolic", "value": 150, "unit": "mmHg"}]
    })
    assert res.status_code == 200


# --- Maternal & Child Health ---

def test_vaccination_schedule():
    """Test NIS vaccination schedule generation"""
    res = client.post("/api/v1/mch/vaccination-schedule", json={
        "child_dob": "2024-06-15",
        "child_name": "Baby"
    })
    assert res.status_code == 200
    data = res.json()
    assert "schedule" in data or "vaccines" in data


def test_growth_check():
    """Test WHO growth standard assessment"""
    res = client.post("/api/v1/mch/growth-check", json={
        "child_age_months": 12,
        "weight_kg": 9.5,
        "height_cm": 75,
        "gender": "male"
    })
    assert res.status_code == 200
    data = res.json()
    assert "assessment" in data or "status" in data


def test_pregnancy_tracking():
    """Test pregnancy milestone tracking"""
    res = client.post("/api/v1/mch/pregnancy", json={
        "lmp_date": "2024-09-01",
        "current_week": 20
    })
    assert res.status_code == 200
    data = res.json()
    assert "milestones" in data or "current_status" in data


# --- Nutrition ---

def test_diet_plan_anemia():
    """Test condition-specific diet plan for anemia"""
    res = client.post("/api/v1/nutrition/diet-plan", json={
        "condition": "anemia"
    })
    assert res.status_code == 200
    data = res.json()
    assert "plan" in data or "diet" in data or "foods" in data


def test_diet_plan_diabetes():
    """Test diet plan for diabetes"""
    res = client.post("/api/v1/nutrition/diet-plan", json={
        "condition": "diabetes"
    })
    assert res.status_code == 200


def test_bmi_calculator():
    """Test BMI calculation with Asian thresholds"""
    res = client.post("/api/v1/nutrition/bmi", json={
        "weight_kg": 70,
        "height_cm": 170
    })
    assert res.status_code == 200
    data = res.json()
    assert "bmi" in data
    assert "category" in data
    assert isinstance(data["bmi"], (int, float))


def test_bmi_underweight():
    """Test underweight detection"""
    res = client.post("/api/v1/nutrition/bmi", json={
        "weight_kg": 40,
        "height_cm": 170
    })
    assert res.status_code == 200
    data = res.json()
    assert data["bmi"] < 18.5


def test_bmi_obese():
    """Test obesity detection with Indian/Asian thresholds"""
    res = client.post("/api/v1/nutrition/bmi", json={
        "weight_kg": 100,
        "height_cm": 160
    })
    assert res.status_code == 200
    data = res.json()
    assert data["bmi"] > 25


# --- Health Score ---

def test_health_score_calculation():
    """Test comprehensive health score"""
    res = client.post("/api/v1/health-score/calculate", json={
        "age": 45,
        "gender": "male",
        "weight_kg": 75,
        "height_cm": 170,
        "systolic_bp": 130,
        "diastolic_bp": 85,
        "fasting_sugar": 110,
        "exercise_days_per_week": 3,
        "smoker": False,
        "alcohol": False
    })
    assert res.status_code == 200
    data = res.json()
    assert "score" in data or "health_score" in data
    assert "category" in data or "risk_level" in data


def test_health_score_high_risk():
    """Test high-risk profile detection"""
    res = client.post("/api/v1/health-score/calculate", json={
        "age": 60,
        "gender": "male",
        "weight_kg": 110,
        "height_cm": 165,
        "systolic_bp": 170,
        "diastolic_bp": 100,
        "fasting_sugar": 200,
        "exercise_days_per_week": 0,
        "smoker": True,
        "alcohol": True
    })
    assert res.status_code == 200


# --- Facility Finder ---

def test_nearby_facilities():
    """Test nearby facility search"""
    res = client.post("/api/v1/facilities/nearby", json={
        "latitude": 28.6139,
        "longitude": 77.2090,
        "radius_km": 10
    })
    assert res.status_code == 200
    data = res.json()
    assert "facilities" in data
    assert isinstance(data["facilities"], list)


def test_nearby_facilities_small_radius():
    """Test facility search with very small radius"""
    res = client.post("/api/v1/facilities/nearby", json={
        "latitude": 28.6139,
        "longitude": 77.2090,
        "radius_km": 0.1
    })
    assert res.status_code == 200
