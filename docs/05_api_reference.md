# SehatSaathi AI - API Reference

## Overview

SehatSaathi AI provides a RESTful API for healthcare consultation services targeting rural Indian patients. The API supports multi-channel access (WhatsApp, Web, Mobile App, Voice) and includes features for symptom triage, lab report parsing, ABHA integration, and ASHA worker dashboards.

**Base URL:** `http://localhost:8000/api/v1`

**Authentication:** API Key (optional, configurable via `API_KEY` environment variable)

---

## Endpoints

### Health & Status

#### GET /
Root endpoint with service information and disclaimer.

**Response:**
```json
{
  "name": "SehatSaathi AI API",
  "status": "ok",
  "disclaimer": "Assistive triage only. Not a substitute for licensed medical care."
}
```

#### GET /health
Health check endpoint for load balancers.

**Response:**
```json
{
  "status": "healthy",
  "service": "SehatSaathi AI API"
}
```

---

### Patients

#### POST /api/v1/patients
Create a new patient profile.

**Request Body:**
```json
{
  "full_name": "राम कुमार",
  "sex": "male",
  "date_of_birth": "1985-03-15",
  "phone_e164": "+919876543210",
  "preferred_language": "hi",
  "village": "रामपुर",
  "district": "वाराणसी",
  "state": "उत्तर प्रदेश",
  "consent_data_processing": true
}
```

**Fields:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| full_name | string | ✅ | Patient's full name (2-120 chars) |
| sex | string | ❌ | "male", "female", or "other" |
| date_of_birth | date | ❌ | YYYY-MM-DD format |
| phone_e164 | string | ❌ | Indian phone (+91XXXXXXXXXX) |
| preferred_language | string | ❌ | Language code (default: "hi") |
| village | string | ❌ | Village name |
| district | string | ❌ | District name |
| state | string | ❌ | State name |
| consent_data_processing | boolean | ❌ | Data consent (default: true) |

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "full_name": "राम कुमार",
  "created_at": "2026-03-01T10:00:00Z"
}
```

#### GET /api/v1/patients/{patient_id}
Get patient details by ID.

**Response:** `200 OK` - Patient object  
**Error:** `404 Not Found` - Patient not found

#### GET /api/v1/patients/{patient_id}/timeline
Get patient's consultation history.

**Response:**
```json
{
  "patient_id": "uuid",
  "sessions": [
    {
      "id": "uuid",
      "started_at": "2026-03-01T10:00:00Z",
      "chief_complaint": "fever",
      "status": "ended"
    }
  ]
}
```

---

### Consultation Sessions

#### POST /api/v1/sessions
Start a new consultation session.

**Request Body:**
```json
{
  "patient_id": "uuid",
  "channel": "whatsapp",
  "language": "hi",
  "chief_complaint": "बुखार 2 दिन से है"
}
```

**Fields:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| patient_id | UUID | ✅ | Patient's ID |
| channel | string | ❌ | "whatsapp", "app", "web", "voice", "sms" |
| language | string | ❌ | Language code (default: "hi") |
| chief_complaint | string | ❌ | Initial complaint (max 500 chars) |

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "status": "active",
  "started_at": "2026-03-01T10:00:00Z"
}
```

#### GET /api/v1/sessions/{session_id}
Get session details with all messages.

**Response:**
```json
{
  "session": {
    "id": "uuid",
    "status": "active",
    "risk_level": "medium"
  },
  "messages": [
    {
      "role": "user",
      "message_text": "2 दिन से बुखार है",
      "created_at": "2026-03-01T10:00:00Z"
    },
    {
      "role": "assistant",
      "message_text": "धन्यवाद...",
      "red_flag_detected": false
    }
  ]
}
```

#### POST /api/v1/sessions/{session_id}/end
End an active session.

**Response:**
```json
{
  "status": "ended",
  "session_id": "uuid"
}
```

#### POST /api/v1/sessions/{session_id}/message
Send a message in an active session.

**Request Body:**
```json
{
  "text": "मुझे 2 दिन से बुखार है और सिरदर्द भी",
  "language": "hi"
}
```

**Response:**
```json
{
  "reply": "धन्यवाद जानकारी के लिए...",
  "risk_level": "medium",
  "escalation_required": false,
  "emergency_advice": null,
  "follow_up_questions": [
    "How many days has fever been present?",
    "What is the highest temperature recorded?"
  ],
  "suggested_actions": [
    "Monitor temperature every 4 hours",
    "Stay hydrated"
  ]
}
```

**Emergency Response (risk_level: "critical"):**
```json
{
  "reply": "⚠️ मुझे चिंता है - ये खतरे के संकेत हो सकते हैं...",
  "risk_level": "critical",
  "escalation_required": true,
  "emergency_advice": "⚠️ EMERGENCY: This may be a medical emergency. Call 108 immediately..."
}
```

---

### Lab Reports

#### POST /api/v1/lab/parse-text
Parse lab report text and extract values.

**Request Body:**
```json
{
  "patient_id": "uuid",
  "session_id": "uuid",
  "text": "Hemoglobin: 10.5 g/dL\nWBC: 15000\nPlatelets: 140000\nFasting Glucose: 126 mg/dL",
  "report_type": "blood_test"
}
```

**Response:**
```json
{
  "values": {
    "hemoglobin": 10.5,
    "wbc": 15000,
    "platelets": 140000,
    "glucose_fasting": 126
  },
  "abnormalities": [
    {
      "marker": "hemoglobin",
      "value": 10.5,
      "unit": "g/dL",
      "status": "low",
      "reference_range": "12.0-16.0 g/dL"
    },
    {
      "marker": "wbc",
      "value": 15000,
      "unit": "cells/μL",
      "status": "high",
      "reference_range": "4000-11000 cells/μL"
    }
  ],
  "summary_hi": "2 वैल्यू सामान्य सीमा से बाहर हैं। कृपया डॉक्टर से परामर्श करें।",
  "summary_en": "2 values outside normal range. Please consult a doctor.",
  "markers_found": 4,
  "recommendations": [
    "Consider iron-rich foods: green leafy vegetables, dates, jaggery",
    "Monitor sugar intake and consider dietary changes"
  ]
}
```

**Supported Lab Markers:**
- **CBC:** Hemoglobin, WBC, Platelets, RBC, Hematocrit, MCV, MCH, MCHC
- **Blood Sugar:** Fasting Glucose, PP Glucose, HbA1c, Random Glucose
- **Kidney Function:** Creatinine, Urea, BUN, Uric Acid
- **Liver Function:** SGPT/ALT, SGOT/AST, Bilirubin, ALP, Albumin
- **Lipid Profile:** Total Cholesterol, LDL, HDL, Triglycerides
- **Thyroid:** TSH, T3, T4, FT3, FT4
- **Vitamins:** Vitamin D, Vitamin B12, Iron, Ferritin, Calcium
- **Inflammation:** ESR, CRP

---

### Voice

#### POST /api/v1/voice/transcribe
Transcribe voice to text (stub - integrate Whisper in production).

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| language | string | "hi" | Language code |

**Response:**
```json
{
  "text": "मुझे 2 दिन से बुखार है",
  "language": "hi",
  "note": "Stub transcription. Replace with Whisper in production."
}
```

#### POST /api/v1/voice/synthesize
Synthesize text to speech (stub - integrate TTS engine in production).

**Request Body:**
```json
{
  "text": "आपको बुखार की दवा लेनी चाहिए",
  "language": "hi",
  "voice_gender": "female"
}
```

**Response:**
```json
{
  "audio_base64": "base64_encoded_audio",
  "mime": "audio/mp3",
  "language": "hi"
}
```

---

### WhatsApp Integration

#### GET /api/v1/whatsapp/webhook
Webhook verification for WhatsApp Business API.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| hub.mode | string | Must be "subscribe" |
| hub.challenge | string | Challenge to return |
| hub.verify_token | string | Must match configured token |

**Response:** Challenge value or `403 Forbidden`

#### POST /api/v1/whatsapp/webhook
Receive incoming WhatsApp messages.

**Headers:**
| Header | Description |
|--------|-------------|
| X-Hub-Signature-256 | HMAC-SHA256 signature |

**Request Body:** WhatsApp webhook payload

**Response:**
```json
{
  "received": {
    "from": "+919876543210",
    "text": "मुझे बुखार है",
    "profile_name": "राम"
  },
  "safety": {
    "red_flag": false,
    "risk_level": "low"
  }
}
```

---

### ABHA Integration

#### POST /api/v1/patients/{patient_id}/abha
Link ABHA ID to patient.

**Request Body:**
```json
{
  "abha_address": "ramkumar@abdm",
  "abha_number": "91-1234-5678-9012"
}
```

**Response:** `200 OK` - AbhaLink object  
**Error:** `409 Conflict` - Already linked

---

### Referrals

#### POST /api/v1/referrals
Create a referral for specialist care or emergency.

**Request Body:**
```json
{
  "patient_id": "uuid",
  "session_id": "uuid",
  "reason": "Suspected cardiac issue - chest pain with breathlessness",
  "referral_level": "emergency",
  "specialty_needed": "cardiology",
  "preferred_facility": "District Hospital"
}
```

**Fields:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| patient_id | UUID | ✅ | Patient's ID |
| session_id | UUID | ❌ | Related session |
| reason | string | ✅ | Referral reason (5-500 chars) |
| referral_level | string | ❌ | "routine", "urgent", "emergency" |
| specialty_needed | string | ❌ | Medical specialty |
| preferred_facility | string | ❌ | Preferred facility name |

---

### ASHA Worker Dashboard

#### GET /api/v1/asha/{worker_id}/patients
Get all patients assigned to an ASHA worker.

**Response:**
```json
{
  "worker_id": "ASHA_001",
  "patients": [
    {
      "id": "uuid",
      "full_name": "राम कुमार",
      "village": "रामपुर"
    }
  ]
}
```

#### POST /api/v1/asha/{worker_id}/assign/{patient_id}
Assign a patient to an ASHA worker.

**Response:**
```json
{
  "status": "assigned",
  "assignment_id": "uuid"
}
```

---

### Analytics

#### GET /api/v1/analytics/summary
Get overall platform analytics.

**Response:**
```json
{
  "total_patients": 1500,
  "total_sessions": 4200,
  "active_sessions": 45,
  "escalations": 320,
  "escalation_rate": 7.62
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid input |
| 403 | Forbidden - Authentication failed |
| 404 | Not Found - Resource doesn't exist |
| 409 | Conflict - Duplicate resource |
| 422 | Validation Error - Invalid field format |
| 429 | Too Many Requests - Rate limited |
| 500 | Internal Server Error |

---

## Rate Limiting

Default: 60 requests per minute per IP address.

**Response when limited:**
```json
{
  "detail": "Too many requests. Please wait."
}
```

---

## Security Features

1. **Input Sanitization:** All text inputs are sanitized to prevent XSS and injection
2. **HMAC Verification:** WhatsApp webhooks are verified using SHA-256 signatures
3. **PII Masking:** Phone numbers and Aadhaar are masked in logs
4. **Rate Limiting:** Built-in request throttling
5. **CORS:** Configurable cross-origin resource sharing
6. **UUID Validation:** All IDs are validated as proper UUIDs

---

## Supported Languages

| Code | Language |
|------|----------|
| hi | Hindi (default) |
| en | English |
| ta | Tamil |
| te | Telugu |
| bn | Bengali |
| mr | Marathi |
| gu | Gujarati |
| kn | Kannada |
| ml | Malayalam |
| pa | Punjabi |
| or | Odia |
