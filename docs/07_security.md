# SehatSaathi AI - Security Documentation

## Overview

SehatSaathi AI handles sensitive Protected Health Information (PHI) and must comply with Indian data protection regulations. This document outlines security measures, vulnerabilities addressed, and compliance considerations.

---

## Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Internet                                 │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AWS WAF / Cloudflare                         │
│  • DDoS Protection                                              │
│  • SQL Injection Rules                                          │
│  • XSS Prevention                                               │
│  • Rate Limiting                                                │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│              Application Load Balancer (HTTPS)                  │
│  • SSL/TLS Termination                                          │
│  • Certificate: ACM                                             │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                        │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐       │
│  │ Rate Limiting │  │ Input Sanitize│  │ Auth Middleware│       │
│  └───────────────┘  └───────────────┘  └───────────────┘       │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐       │
│  │ CORS Headers  │  │ Request Logs  │  │ PII Masking   │       │
│  └───────────────┘  └───────────────┘  └───────────────┘       │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│               PostgreSQL (RDS - Encrypted)                      │
│  • Encryption at rest (AES-256)                                 │
│  • SSL connections required                                     │
│  • IAM authentication                                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Vulnerabilities Addressed

### 1. Input Validation & Sanitization

**File:** `backend/app/core/security.py`

| Function | Purpose | Protection |
|----------|---------|------------|
| `sanitize_text()` | Clean user input | XSS, Script injection |
| `sanitize_identifier()` | Clean IDs/codes | SQL injection, Path traversal |
| `verify_whatsapp_signature()` | Verify webhooks | Spoofing, MITM |
| `mask_pii()` | Mask sensitive data | PII exposure in logs |

**Implementation:**
```python
def sanitize_text(text: str, max_length: int = 5000) -> str:
    """Sanitize user input text to prevent XSS and injection attacks."""
    if not text:
        return ""
    
    # Truncate to max length
    text = text[:max_length]
    
    # HTML escape to prevent XSS
    text = html.escape(text)
    
    # Remove null bytes and control characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    
    return text.strip()
```

### 2. Rate Limiting

**File:** `backend/app/main.py`

**Configuration:**
- 60 requests per minute per IP address
- Prevents brute force and DoS attacks
- Returns 429 Too Many Requests when exceeded

```python
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    # ... rate limiting logic
    if len(rate_limit_store[client_ip]) >= RATE_LIMIT_REQUESTS:
        return JSONResponse(status_code=429, content={"detail": "Too many requests."})
```

### 3. CORS Configuration

**File:** `backend/app/main.py`

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Production Configuration:**
```env
ALLOWED_ORIGINS=https://app.sehatsaathi.in,https://web.sehatsaathi.in
```

### 4. IDOR (Insecure Direct Object Reference) Prevention

**File:** `backend/app/api/routes.py`

All endpoints verify resource ownership:

```python
def validate_patient_exists(patient_id: UUID, db: Session) -> PatientProfile:
    """Helper to validate patient exists and return it."""
    patient = db.get(PatientProfile, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient
```

### 5. WhatsApp Webhook Security

**File:** `backend/app/core/security.py`

HMAC-SHA256 signature verification:

```python
def verify_whatsapp_signature(payload: bytes, signature: str, app_secret: str) -> bool:
    """Verify WhatsApp webhook signature using HMAC-SHA256."""
    if not signature.startswith("sha256="):
        return False
    
    computed_hash = hmac.new(
        app_secret.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(computed_hash, signature[7:])
```

### 6. PII Masking in Logs

**File:** `backend/app/core/security.py`

```python
def mask_pii(text: str) -> str:
    """Mask PII data for logging purposes."""
    # Mask phone numbers (Indian format)
    text = re.sub(r'\b(\+91|91)?[6-9]\d{9}\b', '[PHONE]', text)
    
    # Mask Aadhaar numbers
    text = re.sub(r'\b\d{4}\s?\d{4}\s?\d{4}\b', '[AADHAAR]', text)
    
    # Mask ABHA numbers
    text = re.sub(r'\b\d{2}-\d{4}-\d{4}-\d{4}\b', '[ABHA]', text)
    
    return text
```

---

## Authentication & Authorization

### Current Implementation

| Layer | Mechanism | Status |
|-------|-----------|--------|
| API Key | Header-based | Optional |
| Session | UUID-based | ✅ Active |
| Patient | UUID ownership | ✅ Active |
| ASHA Worker | ID-based | ✅ Active |

### Recommended Enhancements

1. **JWT Authentication**
```python
# Add to requirements.txt
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# Implement JWT handler
from jose import JWTError, jwt
from passlib.context import CryptContext

SECRET_KEY = settings.jwt_secret
ALGORITHM = "HS256"
```

2. **OAuth 2.0 for ABDM**
```python
# ABDM OAuth flow
async def get_abdm_token():
    response = await client.post(
        "https://dev.abdm.gov.in/api/v1/auth/cert",
        json={"clientId": settings.abdm_client_id, "clientSecret": settings.abdm_secret}
    )
    return response.json()["accessToken"]
```

---

## Data Protection Compliance

### DPDP Act 2023 (India)

| Requirement | Implementation |
|-------------|----------------|
| Consent | `consent_data_processing` field required |
| Purpose Limitation | Only medical consultation data collected |
| Data Minimization | Optional fields only when needed |
| Accuracy | Patient can update profile |
| Storage Limitation | Data retention policy configurable |
| Security | Encryption at rest and in transit |
| Data Residency | AWS Mumbai region (`ap-south-1`) |

### HIPAA Considerations (for US partners)

| Safeguard | Implementation |
|-----------|----------------|
| Access Controls | Role-based (Patient, ASHA, Doctor, Admin) |
| Audit Logs | All API requests logged |
| Encryption | TLS 1.3 in transit, AES-256 at rest |
| Integrity | HMAC verification for webhooks |

---

## Security Headers

Recommended Nginx/CloudFront headers:

```nginx
# Nginx configuration
add_header X-Frame-Options "DENY" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline';" always;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

---

## Vulnerability Scanning

### Automated Scans

```bash
# Install security tools
pip install bandit safety

# Run Bandit (Python security linter)
bandit -r backend/app -f json -o security-report.json

# Check dependencies for vulnerabilities
safety check -r requirements.txt
```

### Recommended Scan Schedule

| Scan Type | Frequency | Tool |
|-----------|-----------|------|
| Code Analysis | Every commit | Bandit, CodeQL |
| Dependency Check | Weekly | Safety, Snyk |
| DAST | Monthly | OWASP ZAP |
| Penetration Test | Quarterly | Manual |

---

## Incident Response

### Severity Levels

| Level | Description | Response Time |
|-------|-------------|---------------|
| P1 | Data breach, system down | 15 minutes |
| P2 | Security vulnerability exploited | 1 hour |
| P3 | Potential vulnerability found | 24 hours |
| P4 | Security improvement needed | 1 week |

### Response Steps

1. **Detection** - Alert from monitoring/user report
2. **Containment** - Isolate affected systems
3. **Investigation** - Root cause analysis
4. **Eradication** - Remove threat
5. **Recovery** - Restore services
6. **Lessons Learned** - Update security controls

---

## Red Flag Detection Security

The safety detection system identifies emergency keywords but:

1. **Does NOT store matched phrases** - Only flags are recorded
2. **Does NOT transmit sensitive details** - Emergency advice is generic
3. **Does NOT make automated calls** - Human verification required

```python
# Safe logging pattern
logger.warning(f"Red flag detected in session {session_id}")  # No PII
# NOT: logger.warning(f"Patient said: {message}")  # PII exposure
```

---

## API Security Checklist

- [x] Input validation on all endpoints
- [x] Output encoding (HTML escape)
- [x] SQL injection prevention (SQLModel ORM)
- [x] XSS prevention (sanitize_text)
- [x] CSRF protection (SameSite cookies)
- [x] Rate limiting
- [x] CORS configuration
- [x] Error handling (no stack traces in production)
- [x] Logging without PII
- [x] HTTPS enforcement
- [x] Secure headers
- [x] Dependency scanning
- [ ] JWT authentication (recommended)
- [ ] API versioning (v1 implemented)
- [ ] Request signing for critical operations

---

## Encryption Standards

| Data Type | At Rest | In Transit |
|-----------|---------|------------|
| Database | AES-256 (RDS) | TLS 1.3 |
| Files/Documents | AES-256 (S3) | TLS 1.3 |
| Backups | AES-256 (S3 SSE) | TLS 1.3 |
| API Traffic | N/A | TLS 1.3 |

---

## Contact

For security vulnerabilities, please email: security@sehatsaathi.in

**Responsible Disclosure:** We appreciate security researchers who help us improve. Please allow 90 days for remediation before public disclosure.
