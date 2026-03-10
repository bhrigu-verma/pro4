# System Architecture

## High-level components

1. Channel Layer
   - WhatsApp Business webhook
   - Web app
   - Flutter app
2. Experience Layer
   - Conversation orchestrator
   - Multilingual NLU/translation layer
   - Voice pipeline (STT/TTS)
3. Clinical Intelligence Layer
   - Safety and red-flag engine
   - Consultation reasoning engine
   - Lab report understanding engine
4. Care Coordination Layer
   - Referral and escalation engine
   - Telemedicine handoff adapter
5. Data Layer
   - PostgreSQL clinical operational store
   - Object storage for reports/audio
6. Interoperability Layer
   - ABHA/ABDM connectors (consent-led)
   - eSanjeevani bridge adapter
7. Trust Layer
   - Consent, audit trail, PII controls
   - Role-based access control

## Consultation orchestration flow

1. Intake and language detection
2. Red flag pre-check
3. Structured question policy selection
4. Message generation with safety constraints
5. Differential hypothesis (non-final)
6. Triage recommendation + rationale
7. Summary generation (patient + doctor view)

## Voice pipeline

Audio input -> STT (Hindi etc.) -> safety+reasoning -> response text -> TTS -> voice note output.

## Lab report pipeline

Image upload -> OCR extraction -> parameter parser -> normal-range comparison by age/sex context -> Hindi plain-language explanation + follow-up recommendation.

## Data residency and compliance

- Primary deployment in AWS ap-south-1 (Mumbai).
- Encryption in transit and at rest.
- Consent artifact for each external data pull/share.
- Immutable audit logs for medico-legal defensibility.
