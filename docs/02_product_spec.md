# Product Spec: SehatSaathi AI

## Product identity

- Name: **SehatSaathi AI**
- Positioning: Trusted, multilingual, safety-first health assistant for India
- Mission: Improve first-line access, triage quality, and care continuity where doctor access is limited

## Core user journey

1. User enters via WhatsApp or app.
2. User speaks/types symptom in local language.
3. Assistant asks targeted follow-up questions.
4. User uploads report/prescription image.
5. Assistant provides plain-language possible causes + risk level.
6. Assistant gives home-care guidance for low-risk cases OR referral advice.
7. Assistant generates doctor-ready summary.
8. Consultation and records persist to profile; optional ABHA link.

## Clinical safety principles

- Never claim final diagnosis.
- Red-flag-first triage at every turn.
- Escalate uncertainty to human clinician.
- Medication guidance constrained to low-risk, generic information.
- Strong pediatric, pregnancy, elderly safety thresholds.

## MVP build order coverage

1. Core LLM consultation engine with guardrails and memory.
2. Hindi voice pipeline (STT/TTS).
3. WhatsApp consultation entry.
4. Lab report reader (photo/text extraction + abnormal marker).
5. Patient profile and timeline.
6. Web and Flutter interfaces.
7. ABHA linking placeholder.
8. Doctor escalation bridge.
9. ASHA worker dashboard.
10. Analytics dashboard.

## Target users and GTM recommendation

- Primary pilot: PHC + ASHA assisted consultations in two states.
- Secondary channel: direct WhatsApp consumer support.
- Enterprise path: insurers and employer health programs after clinical validation.

## Multilingual strategy

- Launch: Hindi, Tamil, Telugu, Bengali, Marathi.
- Standardized symptom ontology in English + localized display names.
- Voice-first prompts with simple vocabulary and short turns.

## Monetization evaluation

1. B2G PHC/ASHA deployment (highest social impact, longer cycle).
2. B2B2C insurer bundling (strong unit economics).
3. Corporate health plans (high ARPU, lower rural impact).
4. Freemium consumer (high reach, CAC-sensitive).

Recommended sequence: B2G pilot credibility -> insurer B2B2C scale -> freemium consumer expansion.
