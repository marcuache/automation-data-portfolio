# Upwork Portfolio Item #3 (Ready to Copy & Paste)

## Project Title
End-to-End Inventory Cleaning, Expiry Risk & Automated Alert Pipeline

## Role
Automation & Data Operations Engineer

## Project Description (Human, Clear, Results-Focused)
**The Problem:**
Operations and healthcare teams often track supplies across spreadsheets with inconsistent date formats, duplicate SKUs, and no automated warning when stock drops below reorder levels or items approach expiration.

**The Solution:**
I built an automated Python pipeline that turns raw inventory exports into clean reporting data and actionable alerts:
- **Data Sanitization & Deduplication:** Standardizes mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `MM-DD-YYYY`), removes duplicate SKU rows, and computes total inventory value.
- **Automated Risk Classification:** Flags `EXPIRED`, `EXPIRING_SOON` (<= 30 days), and `LOW_STOCK` items prioritized by urgency.
- **Webhook-Ready Alert Payload:** Generates a structured JSON payload (`alerts_payload.json`) ready to trigger Slack, email, or `n8n` reorder workflows.
- **Executive Reporting:** Outputs both a Power BI-ready CSV (`inventory_clean.csv`) and a standalone HTML operational report (`executive_report.html`).

## Skills to Tag on Upwork
`Python`, `ETL`, `Data Cleaning`, `Automated Workflow`, `REST API`, `Microsoft Power BI`
