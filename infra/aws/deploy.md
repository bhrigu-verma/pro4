# Production Deployment Guide (AWS Mumbai - ap-south-1)

## Target architecture

- API: ECS Fargate (FastAPI containers)
- DB: Amazon RDS PostgreSQL (Multi-AZ)
- File storage: S3 (reports/audio)
- Queue/events: SQS + EventBridge
- Cache/rate limit: ElastiCache Redis
- Secrets: AWS Secrets Manager
- Logs/metrics: CloudWatch + X-Ray
- WAF/API edge: API Gateway + WAF

## Security and compliance controls

- Region lock to `ap-south-1` for health data residency.
- Encryption at rest: RDS KMS, S3 SSE-KMS, Secrets Manager.
- Encryption in transit: TLS 1.2+ end-to-end.
- Least privilege IAM roles per microservice.
- PII-aware logging policy (mask phone, ABHA, identifiers).
- Signed consent records for ABDM data exchange.

## Environments

- `dev`: synthetic data only
- `staging`: limited pilot data, strict access
- `prod`: full controls, audit logging enabled

## Rollout plan

1. Deploy API and DB in staging.
2. Run integration tests (WhatsApp sandbox, voice, OCR, referral).
3. Clinical safety UAT with physician panel.
4. Progressive rollout district by district.
5. Monitor escalation false-negative rate and language quality.

## Recommended SLOs

- P95 text response latency < 3s
- Emergency detection recall > 0.98 on curated test set
- WhatsApp webhook success rate > 99.5%
- Monthly uptime target: 99.9%

## Incident playbook

- If safety model degraded: fail-closed to conservative referral mode.
- If LLM unavailable: rule-based triage fallback.
- If document OCR fails: ask user for manual value input.
