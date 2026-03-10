# THINK Phase (Before Coding)

## 1) Top 20 common health complaints in rural and semi-urban India

This list combines primary-care burden patterns from NHM/NCD priorities, communicable disease programs (NCDC, TB program), and common OPD realities:

1. Fever (viral, malaria, dengue-like, undifferentiated)
2. Cough/cold/sore throat/URTI
3. Acute diarrhea and vomiting
4. Gastritis/acidity/abdominal pain
5. Musculoskeletal pain (back, neck, joint pain)
6. Headache/migraine
7. Skin infections/itching/fungal disease/scabies
8. Hypertension follow-up and uncontrolled BP
9. Diabetes screening and glycemic control
10. Anemia (especially women/adolescents)
11. Pregnancy-related concerns (ANC symptoms, danger signs)
12. Menstrual and reproductive health issues
13. Child fever, respiratory infections, undernutrition concerns
14. Asthma/COPD symptoms (wheeze, breathlessness)
15. TB-like symptoms (chronic cough, weight loss, fever)
16. Urinary symptoms (UTI, burning urination)
17. Eye/ear complaints (conjunctivitis, ear pain)
18. Dental pain/oral infections
19. Mental health symptoms (anxiety, low mood, sleep problems)
20. Injuries/snakebite/animal bite and first-aid queries

## 2) Real doctor consultation flow (mapped)

1. Chief complaint (CC): why the patient came now.
2. History of present illness (HPI): onset, duration, progression, associated symptoms, aggravating/relieving factors.
3. Severity and red flags: danger signs first (airway, breathing, circulation, altered sensorium, bleeding, severe pain).
4. Past history: chronic diseases, surgeries, allergies, medications.
5. Family/social context: smoking, alcohol, occupation, exposure, pregnancy status.
6. Focused system review: targeted questions by complaint.
7. Examination cues (remote version): measurable vitals and observable signs.
8. Working differential diagnosis: likely causes ranked by probability and risk.
9. Plan:
   - Home/self-care (low-risk)
   - Tests (when needed)
   - Medication advice envelope (non-prescriptive educational guidance unless clinician involved)
10. Safety netting: warning signs and exact timeline for escalation.
11. Referral decision:
   - Emergency now
   - Same-day in-person
   - Routine follow-up
12. Documentation: structured summary for continuity with a real doctor.

## 3) India legal/ethical boundaries for AI medical advice

Reference anchors: Telemedicine Practice Guidelines (MoHFW 2020), EHR standards, ABDM policies (privacy + health data management), Digital Personal Data Protection Act principles, platform liability norms.

### What AI can say

- Symptom education in plain language
- Risk stratification and triage recommendation
- Non-diagnostic phrasing: “possible causes” and uncertainty
- Safety-net instructions and emergency escalation
- Preventive guidance (hydration, hygiene, BP/sugar monitoring adherence)

### What AI should not say

- “Definitive diagnosis” without clinician oversight
- “This replaces a doctor” or discouraging in-person care
- Controlled-drug prescribing or unsafe medication instructions
- Ignoring age/pregnancy/comorbidity red flags
- Processing/sharing records without explicit consent

### Product-safe disclaimer pattern (useful, not useless)

- Short in-flow notice: “I can help with guidance, not final diagnosis.”
- Contextual escalation: immediate emergency script for danger signs.
- Consent gate before record linkage or third-party data pull.
- Always provide “why referral” in plain language.

## 4) Indian digital health infrastructure and integrations

1. ABDM ecosystem:
   - ABHA (patient health account)
   - HPR (health professional registry)
   - HFR (health facility registry)
   - Consent-driven health information exchange APIs
2. eSanjeevani:
   - National telemedicine service
   - ABDM-aligned workflows and large coverage footprint
3. Ayushman Bharat PM-JAY:
   - Insurance coverage and beneficiary ecosystem
   - Eligibility/hospital network pathways
4. DigiLocker:
   - Secure document wallet and issuer/requester ecosystem
   - Potential for verified document retrieval flows (with user consent)
5. Public health linkage opportunities:
   - TB and communicable disease awareness workflows
   - National call centers and emergency referrals

## 5) Emergency handling strategy

Emergency intent must be detected at message 1 and every turn:

- Immediate red flags: chest pain, severe breathlessness, stroke symptoms, seizures, unconsciousness, severe bleeding, suicidal intent, child high fever with lethargy, pregnancy danger signs.
- Actions:
  1. Stop routine questioning.
  2. Give urgent instruction: call emergency service / nearest hospital now.
  3. Offer one-tap escalation to telemedicine doctor.
  4. Share concise emergency summary for clinician handoff.

## 6) Launch language and voice strategy

Minimum launch: Hindi, Tamil, Telugu, Bengali, Marathi.

- NLU: multilingual intent + symptom slot extraction
- STT: Whisper or equivalent with language hinting
- TTS: Indian-language neural voices with fallback
- UX: short sentences, low literacy phrasing, code-mix tolerance
- Safety: emergency prompts translated and validated by native speakers

## 7) Exact first customer

Best first customer: **ASHA/ANM-enabled PHC network (B2G/B2B2G pilot)**

Why:
- Assisted usage reduces digital literacy barriers.
- Existing trust chain in village health workflows.
- Higher-quality follow-up and referrals.
- Faster measurable impact (maternal-child health, NCD screening, fever triage).

Second expansion: direct WhatsApp consumer layer in same regions.

## Useful sources consulted

- ABDM portal and policy links: `https://abdm.gov.in/`
- eSanjeevani platform: `https://esanjeevani.mohfw.gov.in/`
- NHM and MoHFW public resources: `https://www.nhm.gov.in/`, `https://www.mohfw.gov.in/`
- PM-JAY official portal: `https://pmjay.gov.in/`
- DigiLocker official portal: `https://www.digilocker.gov.in/`
- WHO India NCD context: `https://www.who.int/india/health-topics/noncommunicable-diseases`
