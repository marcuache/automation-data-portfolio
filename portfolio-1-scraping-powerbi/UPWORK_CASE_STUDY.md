# Upwork Portfolio Item #1 (Ready to Copy & Paste)

## Project Title
Automated Web Scraping & Power BI Market Intelligence Pipeline

## Role
Data Pipeline & Automation Engineer

## Project Description (Human, Clear, Results-Focused)
**The Problem:**
Teams tracking competitor pricing and catalog availability often spend hours manually copying product listings into spreadsheets, leading to inconsistent formatting, duplicate rows, and outdated reports.

**The Solution:**
I built an automated Python extraction and ETL pipeline that collects multi-category product data, normalizes raw fields, and feeds a clean Power BI executive dashboard:
- **Multi-Category & Paginated Extraction:** Automatically discovers categories and paginates through listings with polite rate-limiting and error handling.
- **Data Cleaning & Enrichment:** Converts text ratings into numeric scores (`1–5`), parses currency values, standardizes boolean stock flags, deduplicates by product ID, and classifies items into pricing tiers (`Budget`, `Mid-Range`, `Premium`).
- **Auditability:** Generates a structured JSON run log (`pipeline_run_log.json`) tracking execution time, pages fetched, and any failed requests.
- **Power BI Reporting:** Outputs `UTF-8-SIG` CSVs modeled with DAX measures (`Total Products`, `Avg Price`, `In Stock %`) for instant filtering by category, rating, and price tier.

## Skills to Tag on Upwork
`Python`, `Web Scraping`, `ETL`, `Data Cleaning`, `Microsoft Power BI`, `DAX`, `Data Extraction`
