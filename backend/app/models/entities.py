from datetime import datetime, date
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import SQLModel, Field


class PatientProfile(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    full_name: str
    sex: Optional[str] = None
    date_of_birth: Optional[date] = None
    phone_e164: Optional[str] = None
    preferred_language: str = "hi"
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    consent_data_processing: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AbhaLink(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    abha_address: str
    abha_number: Optional[str] = None
    verification_status: str = "pending"
    linked_at: datetime = Field(default_factory=datetime.utcnow)


class ConsultationSession(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    channel: str
    language: str
    status: str = "active"
    chief_complaint: Optional[str] = None
    risk_level: str = "unknown"
    escalation_required: bool = False
    started_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None


class ConsultationMessage(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    session_id: UUID = Field(index=True)
    role: str
    message_text: str
    language: Optional[str] = None
    red_flag_detected: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SymptomLog(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    session_id: UUID = Field(index=True)
    symptom_code: str
    symptom_label: str
    severity: Optional[str] = None
    duration_text: Optional[str] = None
    present: bool = True
    recorded_at: datetime = Field(default_factory=datetime.utcnow)


class DiagnosisRecord(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    session_id: Optional[UUID] = None
    diagnosis_type: str = "ai_hypothesis"
    diagnosis_label: str
    confidence_score: Optional[float] = None
    clinical_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UploadedDocument(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    session_id: Optional[UUID] = None
    document_type: str
    storage_uri: str
    ocr_text: Optional[str] = None
    parsed_json: Optional[str] = None
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)


class ReferralRecord(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    session_id: Optional[UUID] = None
    referral_level: str
    reason: str
    destination: Optional[str] = None
    telemedicine_link: Optional[str] = None
    status: str = "open"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AshaAssignment(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    asha_worker_id: str = Field(index=True)
    patient_id: UUID = Field(index=True)
    village: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# --- New Feature Models ---

class MedicationRecord(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    drug_name: str
    generic_name: Optional[str] = None
    dose: Optional[str] = None
    frequency: str = "once_daily"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    active: bool = True
    prescribed_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MedicationLog(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    medication_id: UUID = Field(index=True)
    patient_id: UUID = Field(index=True)
    taken_at: datetime = Field(default_factory=datetime.utcnow)
    skipped: bool = False
    note: Optional[str] = None


class VitalReading(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    reading_type: str  # "fasting_sugar", "systolic", "weight", etc.
    value: float
    unit: Optional[str] = None
    status: str = "normal"  # "normal", "high", "low", "critical"
    recorded_at: datetime = Field(default_factory=datetime.utcnow)
    note: Optional[str] = None


class MentalHealthScreening(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    screening_type: str  # "PHQ-9", "GAD-7"
    total_score: int
    severity: str
    crisis_detected: bool = False
    screened_at: datetime = Field(default_factory=datetime.utcnow)


class PregnancyRecord(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    lmp_date: Optional[date] = None
    edd: Optional[date] = None
    current_week: int = 0
    risk_level: str = "low"
    risk_factors: Optional[str] = None
    status: str = "active"  # "active", "delivered", "miscarriage"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class VaccinationRecord(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    child_name: Optional[str] = None
    vaccine_name: str
    administered_date: Optional[date] = None
    due_date: Optional[date] = None
    status: str = "pending"  # "completed", "pending", "overdue"
    administered_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class HealthScoreRecord(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    patient_id: UUID = Field(index=True)
    overall_score: int
    category: str
    breakdown_json: Optional[str] = None
    calculated_at: datetime = Field(default_factory=datetime.utcnow)
