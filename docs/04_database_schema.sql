CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE patient_profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_patient_code VARCHAR(64),
    full_name VARCHAR(120) NOT NULL,
    sex VARCHAR(16),
    date_of_birth DATE,
    phone_e164 VARCHAR(24),
    preferred_language VARCHAR(16) NOT NULL DEFAULT 'hi',
    village VARCHAR(120),
    district VARCHAR(120),
    state VARCHAR(120),
    consent_data_processing BOOLEAN NOT NULL DEFAULT FALSE,
    consent_last_updated_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE abha_links (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    abha_address VARCHAR(120) NOT NULL,
    abha_number VARCHAR(32),
    linked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    verification_status VARCHAR(24) NOT NULL DEFAULT 'pending',
    UNIQUE(patient_id, abha_address)
);

CREATE TABLE consultation_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    channel VARCHAR(24) NOT NULL,
    language VARCHAR(16) NOT NULL,
    status VARCHAR(24) NOT NULL DEFAULT 'active',
    chief_complaint TEXT,
    risk_level VARCHAR(16) NOT NULL DEFAULT 'unknown',
    escalation_required BOOLEAN NOT NULL DEFAULT FALSE,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ
);

CREATE TABLE consultation_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES consultation_sessions(id) ON DELETE CASCADE,
    role VARCHAR(16) NOT NULL,
    message_text TEXT NOT NULL,
    language VARCHAR(16),
    red_flag_detected BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE symptom_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES consultation_sessions(id) ON DELETE CASCADE,
    symptom_code VARCHAR(64) NOT NULL,
    symptom_label VARCHAR(120) NOT NULL,
    severity VARCHAR(24),
    duration_text VARCHAR(64),
    present BOOLEAN NOT NULL DEFAULT TRUE,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE diagnosis_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    session_id UUID REFERENCES consultation_sessions(id) ON DELETE SET NULL,
    diagnosis_type VARCHAR(24) NOT NULL DEFAULT 'ai_hypothesis',
    diagnosis_label VARCHAR(180) NOT NULL,
    confidence_score NUMERIC(5,4),
    clinical_notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE uploaded_documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    session_id UUID REFERENCES consultation_sessions(id) ON DELETE SET NULL,
    document_type VARCHAR(32) NOT NULL,
    storage_uri TEXT NOT NULL,
    ocr_text TEXT,
    parsed_json JSONB,
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE referral_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    session_id UUID REFERENCES consultation_sessions(id) ON DELETE SET NULL,
    referral_level VARCHAR(24) NOT NULL,
    reason TEXT NOT NULL,
    destination VARCHAR(180),
    telemedicine_link TEXT,
    status VARCHAR(24) NOT NULL DEFAULT 'open',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at TIMESTAMPTZ
);

CREATE TABLE medicine_reminders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    medicine_name VARCHAR(180) NOT NULL,
    dosage_text VARCHAR(120),
    schedule_json JSONB NOT NULL,
    start_date DATE,
    end_date DATE,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE asha_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asha_worker_id VARCHAR(64) NOT NULL,
    patient_id UUID NOT NULL REFERENCES patient_profiles(id) ON DELETE CASCADE,
    village VARCHAR(120),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(asha_worker_id, patient_id)
);

CREATE INDEX idx_session_patient ON consultation_sessions(patient_id);
CREATE INDEX idx_message_session ON consultation_messages(session_id);
CREATE INDEX idx_symptom_session ON symptom_logs(session_id);
CREATE INDEX idx_diagnosis_patient ON diagnosis_history(patient_id);
CREATE INDEX idx_referral_patient ON referral_records(patient_id);
