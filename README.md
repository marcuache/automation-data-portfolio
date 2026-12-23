# Automation & Data Pipelines Portfolio

Production-style automation workflows, Python web scraping & ETL pipelines, and executive reporting systems.

## Projects

### 1. [Automated Web Scraping & Power BI Market Intelligence Pipeline](./portfolio-1-scraping-powerbi)
- **Stack:** Python (Standard Library), ETL, Data Cleaning, Power BI (DAX)
- **What it does:** Scrapes multi-category product catalogs with pagination and polite rate limiting, normalizes messy fields (ratings, prices, stock flags), deduplicates records, generates a structured JSON audit log, and outputs Power BI-ready CSVs.

### 2. [Automated Lead Intake, Validation & CRM Sync Pipeline (n8n + APIs)](./portfolio-2-n8n-automation)
- **Stack:** n8n, Webhooks, JavaScript, REST APIs, HubSpot, Google Sheets, Slack
- **What it does:** Captures real-time lead submissions via POST webhook, sanitizes and scores leads in JavaScript, blocks invalid payloads (`HTTP 400`), syncs clean leads to Google Sheets and HubSpot (with 3x retry policy), and alerts `#sales-alerts` on Slack for high-priority leads.

### 3. [End-to-End Inventory Cleaning, Expiry Risk & Automated Alert Pipeline](./portfolio-3-end-to-end-ops-pipeline)
- **Stack:** Python, ETL, Data Sanitization, JSON Webhooks, HTML Reporting
- **What it does:** Normalizes mixed date formats, deduplicates SKUs, classifies operational risk (`EXPIRED`, `EXPIRING_SOON`, `LOW_STOCK`, `HEALTHY`), generates a webhook-ready alert payload, and renders a standalone executive HTML report.

### 4. [Mobile-First Conversion Landing Page & End-to-End UTM Attribution](./portfolio-4-conversion-landing-utm)
- **Stack:** HTML5, CSS3, Vanilla JavaScript, UTM Attribution (`sessionStorage`)
- **What it does:** Fast, responsive B2B conversion landing page (`MedFlow Ops`) with a working UTM persistence script that captures campaign parameters on load, preserves them across interactions, injects them into hidden form fields, and provides a live verification drawer.
