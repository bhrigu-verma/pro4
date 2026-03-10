# SehatSaathi AI

> AI-powered healthcare assistant for rural India - Bridging the healthcare gap through intelligent symptom triage, multi-language support, and community health worker integration.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.116+-teal.svg)
![Flutter](https://img.shields.io/badge/Flutter-3.0+-blue.svg)
![Endpoints](https://img.shields.io/badge/API_Endpoints-25+-orange.svg)
![Tests](https://img.shields.io/badge/Tests-50+-brightgreen.svg)

## 🎯 Problem Statement

600+ million Indians in rural areas have limited access to qualified healthcare providers. Key challenges:

- **Doctor Shortage**: 1 doctor per 10,000+ people in many districts
- **Language Barrier**: Most health apps are English-only
- **Low Digital Literacy**: Complex interfaces unusable for target population
- **Emergency Delays**: Late recognition of danger signs costs lives
- **Chronic Disease Gap**: No affordable tracking for diabetes, hypertension
- **Mental Health Stigma**: Zero screening tools in rural areas

## 💡 Solution — 15+ Features

SehatSaathi AI provides a comprehensive health platform:

### Core Features
1. **🩺 AI Consultation Engine** — Multi-turn symptom triage in Hindi + English (8 symptom categories)
2. **🚨 Emergency Red Flag Detection** — 40+ emergency keywords (Hindi/English), instant escalation
3. **🔬 Lab Report Parser** — 50+ biomarkers, automated interpretation with visual results
4. **📱 Multi-Channel Access** — WhatsApp, Web, Flutter App, Voice (IVR)
5. **🆔 ABHA Integration** — India's Ayushman Bharat Digital Health ID
6. **👩‍⚕️ ASHA Worker Dashboard** — Community health worker tools

### New Advanced Features
7. **💊 Medication Tracker** — WHO drug interactions, Indian brand→generic mapping, schedule generation
8. **🧠 Mental Health Screening** — PHQ-9 (depression) & GAD-7 (anxiety), crisis helplines (KIRAN, Vandrevala)
9. **📊 Chronic Disease Management** — Diabetes/BP/TB tracking with Indian clinical guidelines (API/RSSDI/ISH)
10. **🤰 Maternal & Child Health** — Indian NIS vaccination (26 vaccines), WHO growth standards, pregnancy tracker
11. **🍎 Nutrition & Diet Planner** — 30+ Indian foods database, condition-specific diets (anemia, diabetes, pregnancy)
12. **💪 Health Score & Risk Assessment** — 7-component scoring (0-100), bilingual recommendations
13. **🏥 Facility Finder** — Haversine distance search, PM-JAY empanelled hospitals
14. **🦠 Disease Outbreak Mapping** — Community-level surveillance *(coming soon)*
15. **📹 Telemedicine Connect** — eSanjeevani integration *(coming soon)*
16. **📷 Visual Diagnosis AI** — Skin/eye condition analysis *(coming soon)*
17. **🔐 Digital Health Locker** — Encrypted document storage *(coming soon)*
18. **📶 Offline AI Mode** — Edge inference for no-connectivity areas *(coming soon)*

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Channels                                    │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐  ┌──────────┐          │
│  │ WhatsApp │  │ Premium   │  │ Flutter  │  │  Voice   │          │
│  │ Business │  │ Web (3pg) │  │ App (4pg)│  │ (IVR)    │          │
│  └────┬─────┘  └────┬──────┘  └────┬─────┘  └────┬─────┘          │
└───────┴──────────────┴──────────────┴──────────────┴────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend (25+ endpoints)                  │
│                                                                     │
│  ┌────────────────┐  ┌──────────────┐  ┌───────────────┐           │
│  │ Consultation   │  │ Safety       │  │ Lab Parser    │           │
│  │ Engine (8 cat) │  │ (40+ flags)  │  │ (50+ markers) │           │
│  ├────────────────┤  ├──────────────┤  ├───────────────┤           │
│  │ Medication     │  │ Mental       │  │ Chronic       │           │
│  │ Tracker (WHO)  │  │ Health (PHQ) │  │ Disease Mgmt  │           │
│  ├────────────────┤  ├──────────────┤  ├───────────────┤           │
│  │ Maternal &     │  │ Nutrition    │  │ Health Score  │           │
│  │ Child Health   │  │ (Indian DB)  │  │ & Facilities  │           │
│  └────────────────┘  └──────────────┘  └───────────────┘           │
└─────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│               PostgreSQL Database (17 tables)                       │
│  Patients | Sessions | Messages | Labs | Referrals | ASHA |        │
│  Medications | MedicationLogs | VitalReadings | MentalHealth |     │
│  PregnancyRecords | VaccinationRecords | HealthScoreRecords        │
└─────────────────────────────────────────────────────────────────────┘
```

## 🌐 Frontend

### Web (3 Premium Pages)
- **Landing Page** — YC-quality animated hero, feature showcases, testimonials, consultation chat
- **Analytics Dashboard** — Dark sidebar, stat cards, charts, activity heatmap, recent consultations
- **Lab Report Analyzer** — Drag-drop upload, text paste, visual results with range bars

### Mobile (Flutter — 4 Screens)
- **Home Dashboard** — Feature grid, quick actions, health tips
- **AI Consultation** — Chat interface with typing indicator, Hindi quick actions
- **Health Tools** — 12 tools organized by category (Screening, Chronic, Family, Wellness)
- **Profile** — ABHA link, language settings, consultation history

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Research Notes](docs/01_think_research.md) | Background research on Indian healthcare |
| [Product Spec](docs/02_product_spec.md) | Product requirements and user stories |
| [Architecture](docs/03_architecture.md) | System design and data flows |
| [Database Schema](docs/04_database_schema.sql) | SQL schema definitions |
| [API Reference](docs/05_api_reference.md) | Complete API documentation |
| [Setup Guide](docs/06_setup_guide.md) | Deployment instructions |
| [Security](docs/07_security.md) | Security measures and compliance |

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip or conda

### Installation

```bash
# Clone repository
git clone https://github.com/bhrigu-verma/medical-writing.git
cd pro4

# Setup virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Run server
uvicorn app.main:app --reload

# Access API docs
open http://localhost:8000/docs
```

### Run Tests

```bash
cd backend
pytest tests/ -v
```

## 🔒 Security Features

- **Input Sanitization**: XSS and injection prevention
- **Rate Limiting**: 60 requests/minute per IP
- **HMAC Verification**: WhatsApp webhook security
- **PII Masking**: Phone/Aadhaar masked in logs
- **Encryption**: TLS 1.3 in transit, AES-256 at rest

## 🏥 Emergency Detection

Detects **40+ emergency phrases** in English and Hindi:
- Cardiac: chest pain, heart attack
- Respiratory: cannot breathe, severe breathlessness
- Neurological: stroke, unconscious, seizure
- Pregnancy: pregnancy bleeding
- Mental Health: suicidal, self harm

## 📊 Lab Report Parsing

Supports **50+ markers**: CBC, Blood Sugar, Kidney, Liver, Lipid, Thyroid, Vitamins

## 🧪 API Endpoints (25+)

| Category | Endpoints | Description |
|----------|-----------|-------------|
| Patients | `POST /patients`, `GET /patients/:id` | Patient CRUD with consent |
| Sessions | `POST /sessions`, `POST /sessions/:id/message` | Consultation flow |
| Lab Reports | `POST /lab/parse-text` | Lab text analysis |
| WhatsApp | `GET/POST /whatsapp/webhook` | Meta webhook integration |
| Referrals | `POST /referrals` | Emergency referrals |
| Analytics | `GET /analytics/summary` | Platform statistics |
| Medications | `POST /medications/check-interactions`, `POST /medications/schedule` | Drug safety |
| Mental Health | `GET /mental-health/questions/:type`, `POST /mental-health/score` | PHQ-9/GAD-7 |
| Chronic Care | `POST /chronic/track` | Diabetes/BP/TB monitoring |
| MCH | `POST /mch/vaccination-schedule`, `POST /mch/growth-check`, `POST /mch/pregnancy` | Family health |
| Nutrition | `POST /nutrition/diet-plan`, `POST /nutrition/bmi` | Diet & BMI |
| Health Score | `POST /health-score/calculate` | Risk assessment |
| Facilities | `POST /facilities/nearby` | Hospital finder |

## 📁 Project Structure

```
pro4/
├── backend/
│   ├── app/
│   │   ├── api/routes.py              # 25+ API endpoints
│   │   ├── core/
│   │   │   ├── config.py              # Pydantic settings
│   │   │   ├── database.py            # SQLModel engine
│   │   │   └── security.py            # Sanitization, HMAC, PII
│   │   ├── models/entities.py         # 17 SQLModel tables
│   │   ├── schemas/dto.py             # 25+ DTOs with validators
│   │   ├── services/
│   │   │   ├── consultation_engine.py # 8 symptom categories
│   │   │   ├── safety.py              # 40+ emergency keywords
│   │   │   ├── lab_parser.py          # 50+ lab markers
│   │   │   ├── medication_tracker.py  # WHO drug interactions
│   │   │   ├── mental_health.py       # PHQ-9 & GAD-7
│   │   │   ├── chronic_disease.py     # Diabetes/BP/TB
│   │   │   ├── maternal_child.py      # NIS vaccines & growth
│   │   │   ├── nutrition.py           # Indian diet plans
│   │   │   ├── health_score.py        # Risk scoring & facilities
│   │   │   ├── voice.py               # Speech services
│   │   │   └── whatsapp.py            # WhatsApp integration
│   │   └── main.py                    # FastAPI application
│   ├── tests/test_api.py              # 50+ tests
│   └── requirements.txt
├── frontend/
│   ├── web/
│   │   ├── index.html                 # Premium landing + chat
│   │   ├── dashboard.html             # Analytics dashboard
│   │   └── lab-report.html            # Lab report analyzer
│   └── flutter/lib/main.dart          # 4-screen mobile app
├── docs/                              # 7 documentation files
└── infra/aws/                         # Deployment guides
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

MIT License

---

**Disclaimer**: SehatSaathi AI is an assistive triage tool and does not provide medical diagnoses. Always consult qualified healthcare professionals for medical advice.
cd backend
pytest -q
```

## Safety note

This software is an assistive triage and education tool. It is **not** a substitute for a licensed doctor.
