import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Header
from sqlmodel import Session, select

from app.core.config import get_settings
from app.core.database import get_session
from app.core.security import sanitize_text, sanitize_identifier, verify_whatsapp_signature
from app.models.entities import (
    AbhaLink,
    AshaAssignment,
    ConsultationMessage,
    ConsultationSession,
    PatientProfile,
    ReferralRecord,
    UploadedDocument,
)
from app.schemas.dto import (
    AbhaLinkRequest,
    BMIRequest,
    ChronicDiseaseReadingInput,
    DietPlanRequest,
    DrugInteractionCheck,
    FacilitySearchRequest,
    GrowthCheckRequest,
    HealthScoreRequest,
    LabTextRequest,
    MedicationInput,
    MentalHealthScreeningRequest,
    MessageRequest,
    MessageResponse,
    PatientCreate,
    PregnancyTrackRequest,
    ReferralRequest,
    SessionStartRequest,
    VaccinationScheduleRequest,
    VoiceSynthesisRequest,
)
from app.services.consultation_engine import generate_response
from app.services.lab_parser import parse_lab_text
from app.services.safety import detect_red_flags
from app.services.voice import synthesize_stub, transcribe_stub
from app.services.whatsapp import normalize_incoming_whatsapp
from app.services.medication_tracker import check_interactions, generate_medication_schedule
from app.services.mental_health import score_phq9, score_gad7, get_screening_questions
from app.services.chronic_disease import generate_disease_plan
from app.services.maternal_child import get_vaccination_schedule, assess_growth, track_pregnancy
from app.services.nutrition import get_diet_plan, calculate_bmi
from app.services.health_score import calculate_health_score, find_nearby_facilities

router = APIRouter()
settings = get_settings()
logger = logging.getLogger(__name__)


def validate_patient_exists(patient_id: UUID, db: Session) -> PatientProfile:
    """Helper to validate patient exists and return it."""
    patient = db.get(PatientProfile, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


# --- Patient ---
@router.post("/patients", tags=["patients"])
def create_patient(data: PatientCreate, db: Session = Depends(get_session)):
    # Sanitize inputs
    sanitized_name = sanitize_text(data.full_name, max_length=120)
    if not sanitized_name:
        raise HTTPException(status_code=400, detail="Full name is required")
    
    patient_data = data.model_dump()
    patient_data["full_name"] = sanitized_name
    
    # Sanitize optional fields
    if patient_data.get("village"):
        patient_data["village"] = sanitize_text(patient_data["village"], max_length=120)
    if patient_data.get("district"):
        patient_data["district"] = sanitize_text(patient_data["district"], max_length=120)
    if patient_data.get("state"):
        patient_data["state"] = sanitize_text(patient_data["state"], max_length=120)
    
    patient = PatientProfile(**patient_data)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    
    logger.info(f"Created patient with ID: {patient.id}")
    return patient


@router.get("/patients/{patient_id}", tags=["patients"])
def get_patient(patient_id: UUID, db: Session = Depends(get_session)):
    patient = validate_patient_exists(patient_id, db)
    return patient


@router.get("/patients/{patient_id}/timeline", tags=["patients"])
def get_timeline(patient_id: UUID, db: Session = Depends(get_session)):
    # Validate patient exists first
    validate_patient_exists(patient_id, db)
    
    sessions = db.exec(
        select(ConsultationSession)
        .where(ConsultationSession.patient_id == patient_id)
        .order_by(ConsultationSession.started_at.desc())
    ).all()
    return {"patient_id": str(patient_id), "sessions": sessions}


# --- Session ---
@router.post("/sessions", tags=["sessions"])
def start_session(data: SessionStartRequest, db: Session = Depends(get_session)):
    # Validate patient exists
    validate_patient_exists(data.patient_id, db)
    
    # Sanitize chief complaint
    chief_complaint = sanitize_text(data.chief_complaint, max_length=500) if data.chief_complaint else ""
    
    session = ConsultationSession(
        patient_id=data.patient_id,
        channel=sanitize_identifier(data.channel, max_length=24),
        language=sanitize_identifier(data.language, max_length=16),
        chief_complaint=chief_complaint,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    logger.info(f"Created session {session.id} for patient {data.patient_id}")
    return session


@router.get("/sessions/{session_id}", tags=["sessions"])
def get_session_detail(session_id: UUID, db: Session = Depends(get_session)):
    session = db.get(ConsultationSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = db.exec(
        select(ConsultationMessage)
        .where(ConsultationMessage.session_id == session_id)
        .order_by(ConsultationMessage.created_at)
    ).all()
    return {"session": session, "messages": messages}


@router.post("/sessions/{session_id}/end", tags=["sessions"])
def end_session(session_id: UUID, db: Session = Depends(get_session)):
    """End an active session."""
    session = db.get(ConsultationSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status != "active":
        raise HTTPException(status_code=400, detail="Session is already ended")
    
    from datetime import datetime
    session.status = "ended"
    session.ended_at = datetime.utcnow()
    db.add(session)
    db.commit()
    db.refresh(session)
    
    return {"status": "ended", "session_id": str(session_id)}


# --- Consultation message ---
@router.post("/sessions/{session_id}/message", response_model=MessageResponse, tags=["consultation"])
def send_message(session_id: UUID, data: MessageRequest, db: Session = Depends(get_session)):
    session = db.get(ConsultationSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status != "active":
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # Sanitize and validate input text
    sanitized_text = sanitize_text(data.text, max_length=settings.max_text_length)
    if not sanitized_text:
        raise HTTPException(status_code=400, detail="Message text is required")
    
    user_msg = ConsultationMessage(
        session_id=session_id,
        role="user",
        message_text=sanitized_text,
        language=data.language or session.language
    )
    db.add(user_msg)

    result = generate_response(sanitized_text, emergency_number=settings.emergency_number)

    if result["escalation_required"]:
        session.escalation_required = True
        session.risk_level = "high"
        user_msg.red_flag_detected = True
        logger.warning(f"Red flag detected in session {session_id}")

    ai_msg = ConsultationMessage(
        session_id=session_id,
        role="assistant",
        message_text=result["reply"],
        language=session.language,
        red_flag_detected=result["escalation_required"]
    )
    db.add(ai_msg)
    db.commit()

    return MessageResponse(**result)


# --- Lab report ---
@router.post("/lab/parse-text", tags=["lab"])
def parse_lab_report_text(data: LabTextRequest, db: Session = Depends(get_session)):
    # Validate patient exists
    validate_patient_exists(data.patient_id, db)
    
    # Validate session if provided
    if data.session_id:
        session = db.get(ConsultationSession, data.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    
    # Sanitize and validate text
    sanitized_text = sanitize_text(data.text, max_length=settings.max_text_length)
    if not sanitized_text:
        raise HTTPException(status_code=400, detail="Lab report text is required")
    
    parsed = parse_lab_text(sanitized_text)
    
    doc = UploadedDocument(
        patient_id=data.patient_id,
        session_id=data.session_id,
        document_type="lab_report_text",
        storage_uri="inline",
        ocr_text=sanitized_text,
        parsed_json=str(parsed),
    )
    db.add(doc)
    db.commit()
    
    logger.info(f"Parsed lab report for patient {data.patient_id}")
    return parsed


# --- Voice ---
@router.post("/voice/transcribe", tags=["voice"])
def voice_transcribe(language: str = "hi"):
    sanitized_lang = sanitize_identifier(language, max_length=16) or "hi"
    return transcribe_stub(sanitized_lang)


@router.post("/voice/synthesize", tags=["voice"])
def voice_synthesize(data: VoiceSynthesisRequest):
    sanitized_text = sanitize_text(data.text, max_length=1000)
    if not sanitized_text:
        raise HTTPException(status_code=400, detail="Text is required")
    
    sanitized_lang = sanitize_identifier(data.language, max_length=16) or "hi"
    return synthesize_stub(sanitized_text, sanitized_lang)


# --- WhatsApp webhook ---
@router.get("/whatsapp/webhook", tags=["whatsapp"])
def whatsapp_verify(
    hub_mode: str = Query(alias="hub.mode", default=""),
    hub_challenge: str = Query(alias="hub.challenge", default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default="")
):
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return int(hub_challenge) if hub_challenge.isdigit() else hub_challenge
    
    logger.warning("WhatsApp webhook verification failed")
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("/whatsapp/webhook", tags=["whatsapp"])
async def whatsapp_incoming(
    request: Request,
    x_hub_signature_256: str = Header(default="", alias="X-Hub-Signature-256")
):
    body = await request.body()
    
    # Verify signature if app secret is configured
    if settings.whatsapp_app_secret:
        if not verify_whatsapp_signature(body, x_hub_signature_256, settings.whatsapp_app_secret):
            logger.warning("Invalid WhatsApp webhook signature")
            raise HTTPException(status_code=403, detail="Invalid signature")
    
    try:
        import json
        body_json = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    
    normalized = normalize_incoming_whatsapp(body_json)
    
    # Sanitize incoming text
    normalized["text"] = sanitize_text(normalized.get("text", ""), max_length=settings.max_text_length)
    
    safety = detect_red_flags(normalized["text"], emergency_number=settings.emergency_number)
    
    if safety.red_flag:
        logger.warning(f"Red flag detected from WhatsApp: {safety.matched_phrase}")
    
    return {"received": normalized, "safety": safety.__dict__}


# --- ABHA link ---
@router.post("/patients/{patient_id}/abha", tags=["abha"])
def link_abha(patient_id: UUID, data: AbhaLinkRequest, db: Session = Depends(get_session)):
    # Validate patient exists
    validate_patient_exists(patient_id, db)
    
    # Check if ABHA already linked
    existing = db.exec(
        select(AbhaLink).where(
            AbhaLink.patient_id == patient_id,
            AbhaLink.abha_address == data.abha_address
        )
    ).first()
    
    if existing:
        raise HTTPException(status_code=409, detail="ABHA address already linked to this patient")
    
    link = AbhaLink(
        patient_id=patient_id,
        abha_address=sanitize_text(data.abha_address, max_length=120),
        abha_number=sanitize_text(data.abha_number, max_length=32) if data.abha_number else None
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    
    logger.info(f"Linked ABHA to patient {patient_id}")
    return link


# --- Referral ---
@router.post("/referrals", tags=["referral"])
def create_referral(data: ReferralRequest, db: Session = Depends(get_session)):
    # Validate patient exists
    validate_patient_exists(data.patient_id, db)
    
    # Validate session if provided
    if data.session_id:
        session = db.get(ConsultationSession, data.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    
    ref = ReferralRecord(
        patient_id=data.patient_id,
        session_id=data.session_id,
        referral_level=sanitize_identifier(data.referral_level, max_length=24),
        reason=sanitize_text(data.reason, max_length=500),
    )
    db.add(ref)
    db.commit()
    db.refresh(ref)
    
    logger.info(f"Created referral for patient {data.patient_id}")
    return ref


# --- ASHA dashboard ---
@router.get("/asha/{worker_id}/patients", tags=["asha"])
def asha_patients(worker_id: str, db: Session = Depends(get_session)):
    sanitized_worker_id = sanitize_identifier(worker_id, max_length=64)
    if not sanitized_worker_id:
        raise HTTPException(status_code=400, detail="Invalid worker ID")
    
    assignments = db.exec(
        select(AshaAssignment).where(AshaAssignment.asha_worker_id == sanitized_worker_id)
    ).all()
    
    # Handle empty assignments gracefully
    if not assignments:
        return {"worker_id": sanitized_worker_id, "patients": []}
    
    patient_ids = [a.patient_id for a in assignments]
    patients = db.exec(
        select(PatientProfile).where(PatientProfile.id.in_(patient_ids))
    ).all()
    
    return {"worker_id": sanitized_worker_id, "patients": patients}


@router.post("/asha/{worker_id}/assign/{patient_id}", tags=["asha"])
def asha_assign(worker_id: str, patient_id: UUID, db: Session = Depends(get_session)):
    sanitized_worker_id = sanitize_identifier(worker_id, max_length=64)
    if not sanitized_worker_id:
        raise HTTPException(status_code=400, detail="Invalid worker ID")
    
    # Validate patient exists
    validate_patient_exists(patient_id, db)
    
    # Check if already assigned
    existing = db.exec(
        select(AshaAssignment).where(
            AshaAssignment.asha_worker_id == sanitized_worker_id,
            AshaAssignment.patient_id == patient_id
        )
    ).first()
    
    if existing:
        return {"status": "already_assigned", "assignment_id": str(existing.id)}
    
    assignment = AshaAssignment(asha_worker_id=sanitized_worker_id, patient_id=patient_id)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    
    logger.info(f"Assigned patient {patient_id} to ASHA worker {sanitized_worker_id}")
    return {"status": "assigned", "assignment_id": str(assignment.id)}


# --- Analytics ---
@router.get("/analytics/summary", tags=["analytics"])
def analytics_summary(db: Session = Depends(get_session)):
    total_patients = len(db.exec(select(PatientProfile)).all())
    total_sessions = db.exec(select(ConsultationSession)).all()
    escalations = sum(1 for s in total_sessions if s.escalation_required)
    active_sessions = sum(1 for s in total_sessions if s.status == "active")
    
    return {
        "total_patients": total_patients,
        "total_sessions": len(total_sessions),
        "active_sessions": active_sessions,
        "escalations": escalations,
        "escalation_rate": round(escalations / len(total_sessions) * 100, 2) if total_sessions else 0,
    }


# ===================================================================
# NEW FEATURES — 15+ World-Changing Capabilities
# ===================================================================

# --- 1. Medication Tracker & Drug Interaction Checker ---
@router.post("/medications/check-interactions", tags=["medications"])
def check_drug_interactions(data: DrugInteractionCheck):
    """Check for drug-drug interactions."""
    interactions = check_interactions(data.drug_names)
    return {
        "drugs_checked": data.drug_names,
        "interactions_found": len(interactions),
        "interactions": interactions,
    }


@router.post("/medications/schedule", tags=["medications"])
def create_medication_schedule(data: MedicationInput):
    """Generate daily medication schedule with reminders."""
    schedule = generate_medication_schedule(data.medications)
    return {
        "medications": [
            {"name": m.name, "generic": m.generic_name, "dose": m.dose, "frequency": m.frequency}
            for m in schedule.medications
        ],
        "interactions": schedule.interactions,
        "next_reminder": schedule.next_reminder,
    }


# --- 2. Mental Health Screening ---
@router.get("/mental-health/questions/{screening_type}", tags=["mental_health"])
def get_mental_health_questions(screening_type: str, language: str = "hi"):
    """Get PHQ-9 or GAD-7 screening questions."""
    if screening_type not in ("PHQ-9", "GAD-7"):
        raise HTTPException(status_code=400, detail="Use 'PHQ-9' or 'GAD-7'")
    
    questions = get_screening_questions(screening_type, language)
    return {"screening_type": screening_type, "language": language, "questions": questions}


@router.post("/mental-health/score", tags=["mental_health"])
def score_mental_health(data: MentalHealthScreeningRequest):
    """Score a completed mental health screening."""
    try:
        if data.screening_type == "PHQ-9":
            result = score_phq9(data.responses)
        else:
            result = score_gad7(data.responses)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return {
        "screening_type": result.screening_type,
        "total_score": result.total_score,
        "severity": result.severity,
        "interpretation_en": result.interpretation_en,
        "interpretation_hi": result.interpretation_hi,
        "recommendations": result.recommendations,
        "crisis_detected": result.crisis_detected,
        "crisis_helplines": result.crisis_helplines,
        "wellness_exercises": result.wellness_exercises,
    }


# --- 3. Chronic Disease Management ---
@router.post("/chronic/track", tags=["chronic_disease"])
def track_chronic_disease(data: ChronicDiseaseReadingInput):
    """Log vital readings and get management plan."""
    plan = generate_disease_plan(
        disease_type=data.disease_type,
        readings=data.readings,
        patient_age=data.patient_age,
    )
    return {
        "disease_type": plan.disease_type,
        "trend": plan.trend,
        "risk_score": plan.risk_score,
        "readings": [
            {"type": r.reading_type, "value": r.value, "unit": r.unit, "status": r.status}
            for r in plan.readings
        ],
        "alerts": plan.alerts,
        "management_plan": plan.management_plan,
        "next_checkup": plan.next_checkup,
    }


# --- 4. Maternal & Child Health ---
@router.post("/mch/vaccination-schedule", tags=["maternal_child"])
def vaccination_schedule(data: VaccinationScheduleRequest):
    """Get vaccination schedule with due dates and status."""
    schedule = get_vaccination_schedule(data.date_of_birth, data.completed_vaccines)
    
    overdue = sum(1 for v in schedule if v.status == "overdue")
    due_now = sum(1 for v in schedule if v.status == "due")
    
    return {
        "child_dob": data.date_of_birth.isoformat(),
        "total_vaccines": len(schedule),
        "overdue_count": overdue,
        "due_now_count": due_now,
        "schedule": [
            {"vaccine": v.vaccine, "disease": v.disease, "due_date": v.due_date, "status": v.status}
            for v in schedule
        ],
    }


@router.post("/mch/growth-check", tags=["maternal_child"])
def child_growth_check(data: GrowthCheckRequest):
    """Assess child growth against WHO standards."""
    result = assess_growth(data.age_months, data.weight_kg, data.sex)
    return {
        "age_months": result.age_months,
        "weight_kg": result.weight_kg,
        "sex": result.sex,
        "category": result.percentile_category,
        "message_en": result.message_en,
        "message_hi": result.message_hi,
    }


@router.post("/mch/pregnancy", tags=["maternal_child"])
def pregnancy_tracking(data: PregnancyTrackRequest):
    """Track pregnancy progress with milestones and risk assessment."""
    tracker = track_pregnancy(data.current_week, data.risk_factors)
    return {
        "current_week": tracker.current_week,
        "trimester": tracker.trimester,
        "milestone": tracker.milestone,
        "upcoming_tests": tracker.upcoming_tests,
        "risk_level": tracker.risk_level,
        "risk_factors": tracker.risk_factors,
        "tips": tracker.tips,
    }


# --- 5. Nutrition & Diet Planner ---
@router.post("/nutrition/diet-plan", tags=["nutrition"])
def get_nutrition_plan(data: DietPlanRequest):
    """Get condition-specific diet plan with Indian foods."""
    plan = get_diet_plan(data.condition, data.include_meal_plan)
    return {
        "condition": plan.condition,
        "title": plan.title,
        "title_hi": plan.title_hi,
        "foods_to_eat": plan.foods_to_eat,
        "foods_to_avoid": plan.foods_to_avoid,
        "tips": plan.tips,
        "sample_meal_plan": plan.sample_meal_plan,
    }


@router.post("/nutrition/bmi", tags=["nutrition"])
def calculate_bmi_endpoint(data: BMIRequest):
    """Calculate BMI with Indian-specific interpretation."""
    return calculate_bmi(data.weight_kg, data.height_cm)


# --- 6. Health Score Calculator ---
@router.post("/health-score/calculate", tags=["health_score"])
def health_score_endpoint(data: HealthScoreRequest):
    """Calculate comprehensive health risk score."""
    result = calculate_health_score(
        age=data.age,
        sex=data.sex,
        bmi=data.bmi,
        systolic_bp=data.systolic_bp,
        diastolic_bp=data.diastolic_bp,
        fasting_sugar=data.fasting_sugar,
        hba1c=data.hba1c,
        cholesterol=data.cholesterol,
        smoking=data.smoking,
        alcohol=data.alcohol,
        exercise_minutes_per_week=data.exercise_minutes_per_week,
        family_history_diabetes=data.family_history_diabetes,
        family_history_heart=data.family_history_heart,
    )
    return {
        "overall_score": result.overall_score,
        "category": result.category,
        "breakdown": result.breakdown,
        "improvement_tips": result.improvement_tips,
        "message_en": result.message_en,
        "message_hi": result.message_hi,
    }


# --- 7. Facility Finder ---
@router.post("/facilities/nearby", tags=["facilities"])
def find_facilities(data: FacilitySearchRequest):
    """Find nearby healthcare facilities."""
    facilities = find_nearby_facilities(
        lat=data.latitude,
        lon=data.longitude,
        max_distance_km=data.max_distance_km,
        service_filter=data.service_filter,
    )
    return {
        "search_location": {"lat": data.latitude, "lon": data.longitude},
        "max_distance_km": data.max_distance_km,
        "total_found": len(facilities),
        "facilities": [
            {
                "name": f.name,
                "type": f.facility_type,
                "distance_km": f.distance_km,
                "services": f.services,
                "beds": f.beds,
                "pmjay_empaneled": f.pmjay_empaneled,
            }
            for f in facilities
        ],
    }
