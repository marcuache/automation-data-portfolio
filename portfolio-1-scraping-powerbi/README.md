# Automated E-Commerce Catalog Scraper & Power BI Pipeline

A zero-dependency Python ETL pipeline that extracts multi-category product data, normalizes messy fields (ratings, currencies, stock flags, price tiers), deduplicates records, and exports Power BI-ready CSVs with an audit log.

## 1. Run the Pipeline

From this folder:

```powershell
python pipeline.py
```

Optional flags:
- `--categories 12` (number of categories to extract)
- `--pages 5` (max pagination depth per category)
- `--delay 0.15` (polite request delay in seconds)

### Outputs (`./output/`)
- `products_clean.csv` — Normalized, deduplicated product table (`UTF-8-SIG` for Power BI & Excel)
- `category_summary.csv` — Pre-aggregated KPIs by category
- `pipeline_run_log.json` — Execution audit log (timestamp, duration, page count, errors)

## 2. Build the Power BI Dashboard (5-Minute Setup)

1. Open **Power BI Desktop** → **Get Data** → **Text/CSV** → select `output/products_clean.csv` → **Load**.
2. Create these **3 DAX Measures** (Home → New Measure):

```dax
Total Products = COUNTROWS(products_clean)

Avg Price (£) = AVERAGE(products_clean[price_gbp])

In Stock % = DIVIDE(COUNTROWS(FILTER(products_clean, products_clean[in_stock] = TRUE())), [Total Products], 0)
```

3. Recommended visual layout (clean executive view):
   - **Top Row (3 KPI Cards):** `Total Products`, `Avg Price (£)`, `In Stock %`
   - **Left:** Clustered Bar Chart — `category` vs `Avg Price (£)` (sorted descending)
   - **Right:** Donut Chart — `price_tier` vs `Total Products`
   - **Bottom:** Table — `title`, `category`, `price_gbp`, `rating_stars`, `price_tier`
   - **Slicer (Top-Right):** `category` and `rating_stars`

4. Export a clean screenshot (16:9) of the report canvas for your Upwork Portfolio!
