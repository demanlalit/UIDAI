# UIDAI Smart Data Analyzer (Academic Demo)

## Overview
**UIDAI Smart Data Analyzer** is a production-style academic project that demonstrates:
- demographic/enrolment analytics on **anonymized or synthetic** UIDAI-inspired datasets
- modern Streamlit UI (dark theme)
- **simulated** OTP verification + consent gating for “sensitive” actions (e.g., PDF export)
- SQLite-backed audit trail for accountability
- optional AI/NLP for natural language analytics queries (OpenAI or Gemini), with a rule-based fallback

## Disclaimer (must-read)
> “This project is an academic/demo system built using anonymized or synthetic UIDAI-related demographic data. It does not connect to official UIDAI authentication systems, does not verify real Aadhaar identity, and does not expose personal resident information. OTP verification and Aadhaar/VID validation in this project are simulated for educational purposes only.”

## Key Features
- **Interactive dashboard**: KPIs, trends, demographic distribution, state/district comparisons
- **AI Search**: smart filters + top results + AI summary (optional)
- **Natural language assistant**: converts queries into filters + charts (LLM if available; otherwise rule-based)
- **OTP verification (simulated)**: expiry, resend cooldown, retry limit; unlocks secure pages
- **Aadhaar/VID validator (simulated)**: format/pattern checks only
- **Consent gating**: required before report generation
- **Anomaly detection**: z-score / IQR + optional Isolation Forest
- **PDF reports**: professional summary export (fpdf2)
- **Audit trail**: SQLite logs + admin viewer + CSV export
- **Role-based UX**: Analyst / Policy Reviewer / Researcher / Admin

## Architecture
```
uidai_smart_data_analyzer/
  app.py
  pages/
  modules/        # reusable logic (filters, OTP, audit logging, AI, anomaly, reports)
  data/           # anonymized/synthetic dataset + generator
  database/       # sqlite audit.db is created automatically at runtime
  assets/         # CSS theme
```

## Installation
Create/activate a virtual environment, then:
```bash
pip install -r requirements.txt
```

## Data
Default demo data lives at `data/anonymized_uidai_data.csv`.
If you want to regenerate it:
```bash
python data/synthetic_data_generator.py
```

## Run locally
From inside `/`:
```bash
streamlit run app.py
```

## Optional AI setup (OpenAI / Gemini)
Set ONE of the following env vars:
- `OPENAI_API_KEY` (optionally `OPENAI_MODEL`)
- `GEMINI_API_KEY` (optionally `GEMINI_MODEL`)

Example (Windows PowerShell):
```powershell
$env:OPENAI_API_KEY="YOUR_KEY"
streamlit run app.py
```

If no key is set, the app uses a deterministic fallback parser and summaries.

## Notes for academic demos
- This project **does not** integrate with UIDAI.
- This project **must not** be used with real Aadhaar personal data.
- OTP and validation flows are **simulation-only**.

## Future improvements
- Fine-grained RBAC with permissions per action
- Signed PDF reports + watermarking
- More robust NL query execution planner
- Better anomaly explainability and drill-down views

