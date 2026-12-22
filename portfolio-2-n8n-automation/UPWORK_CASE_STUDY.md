# Upwork Portfolio Item #2 (Ready to Copy & Paste)

## Project Title
Automated Lead Intake, Validation & CRM Sync Pipeline (n8n + APIs)

## Role
Workflow Automation & API Integration Specialist

## Project Description (Human, Clear, Results-Focused)
**The Problem:**
Growing teams often connect web forms directly to their CRM without validation or error handling. The result: duplicate contacts, malformed emails polluting the CRM, missed high-value leads, and silent failures when an API times out.

**The Solution:**
I designed and built a resilient **n8n** webhook automation workflow that validates, enriches, and routes leads reliably:
- **Real-Time Webhook Intake:** Captures form submissions via POST webhook and immediately returns structured HTTP `200` / `400` responses.
- **JavaScript Sanitization & Lead Scoring:** Trims and lowercases emails, validates format, extracts company domains, and assigns priority (`Standard`, `Medium`, `High`) based on budget.
- **Clean CRM & Audit Sync:** Logs valid leads to Google Sheets and syncs contacts to HubSpot via REST API with a **3x automatic retry policy** on transient errors.
- **Instant Sales Routing:** Sends real-time Slack alerts to `#sales-alerts` for high-priority leads while blocking invalid payloads before they reach the CRM.

## Deliverables Included
- Importable `n8n` workflow (`workflow_lead_intake_crm.json`)
- Python webhook test script (`test_webhook.py`) for validating both valid and error paths
- Visual system architecture diagram (`architecture.html`)

## Skills to Tag on Upwork
`n8n`, `Automated Workflow`, `API Integration`, `REST API`, `Google Sheets`, `Data Cleaning`
