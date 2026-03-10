"""Data Transfer Objects (DTOs) for API request/response validation."""
from typing import Optional, List
from uuid import UUID
from datetime import date

from pydantic import BaseModel, Field, field_validator
import re


# --- Patient DTOs ---
class PatientCreate(BaseModel):
    """Request to create a new patient."""
    full_name: str = Field(min_length=2, max_length=120)
    sex: Optional[str] = Field(default=None, pattern="^(male|female|other)$")
    date_of_birth: Optional[date] = None
    phone_e164: Optional[str] = None
    preferred_language: str = Field(default="hi", max_length=16)
    village: Optional[str] = Field(default=None, max_length=120)
    district: Optional[str] = Field(default=None, max_length=120)
    state: Optional[str] = Field(default=None, max_length=120)
    consent_data_processing: bool = True
    
    @field_validator('phone_e164')
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        # Basic E.164 validation (Indian numbers)
        if not re.match(r'^\+91[6-9]\d{9}$', v):
            # Also allow without +91 prefix
            if not re.match(r'^[6-9]\d{9}$', v):
                raise ValueError('Invalid Indian phone number format')
        return v


class PatientUpdate(BaseModel):
    """Request to update patient details."""
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    sex: Optional[str] = Field(default=None, pattern="^(male|female|other)$")
    phone_e164: Optional[str] = None
    preferred_language: Optional[str] = Field(default=None, max_length=16)
    village: Optional[str] = Field(default=None, max_length=120)
    district: Optional[str] = Field(default=None, max_length=120)
    state: Optional[str] = Field(default=None, max_length=120)


# --- Session DTOs ---
class SessionStartRequest(BaseModel):
    """Request to start a new consultation session."""
    patient_id: UUID
    channel: str = Field(default="whatsapp", pattern="^(whatsapp|app|web|voice|sms)$")
    language: str = Field(default="hi", max_length=16)
    chief_complaint: str = Field(default="", max_length=500)


class SessionEndRequest(BaseModel):
    """Request to end a session."""
    summary: Optional[str] = Field(default=None, max_length=2000)
    outcome: Optional[str] = Field(default=None, pattern="^(resolved|referred|escalated|followup)$")


# --- Message DTOs ---
class MessageRequest(BaseModel):
    """Request to send a message in a session."""
    text: str = Field(min_length=1, max_length=5000)
    language: Optional[str] = Field(default=None, max_length=16)
    audio_base64: Optional[str] = None  # For voice messages


class MessageResponse(BaseModel):
    """Response from the consultation engine."""
    reply: str
    risk_level: str
    escalation_required: bool
    emergency_advice: Optional[str] = None
    follow_up_questions: Optional[List[str]] = None
    suggested_actions: Optional[List[str]] = None


# --- Symptom DTOs ---
class SymptomInput(BaseModel):
    """Input for symptom-based queries."""
    symptoms: List[str] = Field(default_factory=list)
    duration_days: Optional[int] = Field(default=None, ge=0, le=365)
    severity: Optional[str] = Field(default=None, pattern="^(mild|moderate|severe)$")
    additional_notes: Optional[str] = Field(default=None, max_length=1000)


# --- ABHA DTOs ---
class AbhaLinkRequest(BaseModel):
    """Request to link ABHA ID to patient."""
    abha_address: str = Field(min_length=3, max_length=120)
    abha_number: Optional[str] = Field(default=None, max_length=32)
    
    @field_validator('abha_address')
    @classmethod
    def validate_abha_address(cls, v: str) -> str:
        # ABHA address format: username@abdm
        if '@' not in v:
            raise ValueError('ABHA address must contain @')
        return v.lower().strip()


# --- Referral DTOs ---
class ReferralRequest(BaseModel):
    """Request to create a referral."""
    patient_id: UUID
    session_id: Optional[UUID] = None
    reason: str = Field(min_length=5, max_length=500)
    referral_level: str = Field(default="urgent", pattern="^(routine|urgent|emergency)$")
    specialty_needed: Optional[str] = Field(default=None, max_length=64)
    preferred_facility: Optional[str] = Field(default=None, max_length=200)


class ReferralResponse(BaseModel):
    """Response after creating a referral."""
    id: UUID
    status: str
    referral_level: str
    telemedicine_link: Optional[str] = None


# --- Voice DTOs ---
class VoiceSynthesisRequest(BaseModel):
    """Request to synthesize speech."""
    text: str = Field(min_length=1, max_length=1000)
    language: str = Field(default="hi", pattern="^(hi|en|ta|te|bn|mr|gu|kn|ml|pa|or)$")
    voice_gender: Optional[str] = Field(default="female", pattern="^(male|female)$")


class VoiceTranscriptionRequest(BaseModel):
    """Request to transcribe audio."""
    audio_base64: str
    language: str = Field(default="hi", max_length=16)
    format: str = Field(default="wav", pattern="^(wav|mp3|ogg|webm)$")


# --- Lab Report DTOs ---
class LabTextRequest(BaseModel):
    """Request to parse lab report text."""
    patient_id: UUID
    session_id: Optional[UUID] = None
    text: str = Field(min_length=10, max_length=10000)
    report_type: Optional[str] = Field(default=None, max_length=64)


class LabValue(BaseModel):
    """Single lab value with interpretation."""
    marker: str
    value: float
    unit: Optional[str] = None
    status: str  # 'normal', 'low', 'high', 'critical'
    reference_range: Optional[str] = None


class LabParseResponse(BaseModel):
    """Response from lab report parsing."""
    values: dict
    abnormalities: List[dict]
    summary_hi: str
    summary_en: Optional[str] = None
    recommendations: Optional[List[str]] = None


# --- Analytics DTOs ---
class AnalyticsSummary(BaseModel):
    """Analytics summary response."""
    total_patients: int
    total_sessions: int
    active_sessions: int
    escalations: int
    escalation_rate: float
    sessions_by_channel: Optional[dict] = None
    top_complaints: Optional[List[dict]] = None


# --- ASHA Worker DTOs ---
class AshaPatientAssignment(BaseModel):
    """Request to assign patient to ASHA worker."""
    worker_id: str = Field(min_length=1, max_length=64)
    patient_id: UUID
    notes: Optional[str] = Field(default=None, max_length=500)


class AshaWorkerDashboard(BaseModel):
    """ASHA worker dashboard data."""
    worker_id: str
    total_patients: int
    pending_followups: int
    patients: List[dict]


# --- Medication Tracker DTOs ---
class MedicationInput(BaseModel):
    """Request to add/check medications."""
    medications: List[dict] = Field(default_factory=list)
    patient_id: Optional[UUID] = None


class DrugInteractionCheck(BaseModel):
    """Request to check drug interactions."""
    drug_names: List[str] = Field(min_length=2, max_length=20)


# --- Mental Health DTOs ---
class MentalHealthScreeningRequest(BaseModel):
    """Request to score a mental health screening."""
    screening_type: str = Field(pattern="^(PHQ-9|GAD-7)$")
    responses: List[int] = Field(min_length=7, max_length=9)
    language: str = Field(default="hi", max_length=16)

    @field_validator('responses')
    @classmethod
    def validate_responses(cls, v: List[int]) -> List[int]:
        if any(r < 0 or r > 3 for r in v):
            raise ValueError('Each response must be 0-3')
        return v


# --- Chronic Disease DTOs ---
class ChronicDiseaseReadingInput(BaseModel):
    """Request to log vital readings for chronic disease tracking."""
    disease_type: str = Field(pattern="^(diabetes|hypertension|tuberculosis)$")
    readings: List[dict] = Field(min_length=1, max_length=20)
    patient_age: Optional[int] = Field(default=None, ge=0, le=120)


# --- Maternal & Child Health DTOs ---
class VaccinationScheduleRequest(BaseModel):
    """Request to get vaccination schedule."""
    date_of_birth: date
    completed_vaccines: Optional[List[str]] = Field(default=None)


class GrowthCheckRequest(BaseModel):
    """Request to check child growth."""
    age_months: int = Field(ge=0, le=72)
    weight_kg: float = Field(gt=0, le=50)
    sex: str = Field(default="male", pattern="^(male|female)$")


class PregnancyTrackRequest(BaseModel):
    """Request to track pregnancy."""
    current_week: int = Field(ge=1, le=42)
    risk_factors: Optional[List[str]] = Field(default=None)


# --- Nutrition DTOs ---
class DietPlanRequest(BaseModel):
    """Request for a diet plan."""
    condition: str = Field(default="general", max_length=64)
    include_meal_plan: bool = True


class BMIRequest(BaseModel):
    """Request to calculate BMI."""
    weight_kg: float = Field(gt=0, le=300)
    height_cm: float = Field(gt=50, le=250)


# --- Health Score DTOs ---
class HealthScoreRequest(BaseModel):
    """Request to calculate health risk score."""
    age: int = Field(ge=1, le=120)
    sex: str = Field(default="male", pattern="^(male|female|other)$")
    bmi: Optional[float] = Field(default=None, ge=10, le=60)
    systolic_bp: Optional[int] = Field(default=None, ge=60, le=250)
    diastolic_bp: Optional[int] = Field(default=None, ge=30, le=150)
    fasting_sugar: Optional[float] = Field(default=None, ge=20, le=600)
    hba1c: Optional[float] = Field(default=None, ge=3, le=20)
    cholesterol: Optional[float] = Field(default=None, ge=50, le=500)
    smoking: bool = False
    alcohol: bool = False
    exercise_minutes_per_week: int = Field(default=0, ge=0, le=2000)
    family_history_diabetes: bool = False
    family_history_heart: bool = False


class FacilitySearchRequest(BaseModel):
    """Request to find nearby healthcare facilities."""
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    max_distance_km: float = Field(default=50, ge=1, le=200)
    service_filter: Optional[str] = Field(default=None, max_length=64)
