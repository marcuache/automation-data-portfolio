"""
Automated Web Scraping & ETL Pipeline (Power BI Ready)
Extracts product catalog data across multiple categories, cleans and normalizes
fields, computes business metrics, and exports Power BI-ready CSVs + run logs.

Target: https://books.toscrape.com/ (public scraping sandbox)
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional


BASE_URL = "https://books.toscrape.com/"
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}
USER_AGENT = "Mozilla/5.0 (compatible; PortfolioDataPipeline/1.0)"


@dataclass
class ProductRecord:
    """Normalized product record ready for Power BI ingestion."""

    product_id: str
    title: str
    category: str
    price_gbp: float
    price_tier: str
    rating_stars: int
    in_stock: bool
    product_url: str
    scraped_at_utc: str


class CategoryLinksParser(HTMLParser):
    """Extracts category names and relative URLs from the sidebar."""

    def __init__(self) -> None:
        super().__init__()
        self._in_nav = False
        self._in_link = False
        self._current_href = ""
        self._current_text: List[str] = []
        self.categories: List[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr_dict = dict(attrs)
        if tag == "div" and "side_categories" in (attr_dict.get("class") or ""):
            self._in_nav = True
        elif self._in_nav and tag == "a":
            self._in_link = True
            self._current_href = attr_dict.get("href") or ""
            self._current_text = []

    def handle_endtag(self, tag: str) -> None:
        if self._in_link and tag == "a":
            name = " ".join("".join(self._current_text).split())
            if name and name.lower() != "books":
                self.categories.append((name, self._current_href))
            self._in_link = False
        elif self._in_nav and tag == "div":
            self._in_nav = False

    def handle_data(self, data: str) -> None:
        if self._in_link:
            self._current_text.append(data)


class ProductListParser(HTMLParser):
    """Extracts raw product cards and optional next-page link from a listing page."""

    def __init__(self) -> None:
        super().__init__()
        self._in_article = False
        self._in_price = False
        self._in_avail = False
        self._in_next = False
        self._current: Dict[str, str] = {}
        self.products: List[Dict[str, str]] = []
        self.next_href: Optional[str] = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr_dict = dict(attrs)
        cls = attr_dict.get("class") or ""

        if tag == "article" and "product_pod" in cls:
            self._in_article = True
            self._current = {"title": "", "price": "", "rating": "", "availability": "", "href": ""}
        elif self._in_article:
            if tag == "p" and "star-rating" in cls:
                parts = cls.split()
                for part in parts:
                    if part in RATING_MAP:
                        self._current["rating"] = part
            elif tag == "a" and attr_dict.get("title"):
                self._current["title"] = attr_dict.get("title") or ""
                self._current["href"] = attr_dict.get("href") or ""
            elif tag == "p" and "price_color" in cls:
                self._in_price = True
            elif tag == "p" and "instock" in cls:
                self._in_avail = True
        elif tag == "li" and "next" in cls:
            self._in_next = True
        elif self._in_next and tag == "a":
            self.next_href = attr_dict.get("href")

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._in_article:
            self.products.append(self._current)
            self._in_article = False
        elif tag == "p":
            self._in_price = False
            self._in_avail = False
        elif tag == "li" and self._in_next:
            self._in_next = False

    def handle_data(self, data: str) -> None:
        if self._in_price:
            self._current["price"] += data
        elif self._in_avail:
            self._current["availability"] += data


def fetch_html(url: str, timeout: int = 15) -> str:
    """Fetches HTML content with a polite User-Agent header."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def classify_price_tier(price: float) -> str:
    """Buckets numeric price into business reporting tiers."""
    if price < 20.0:
        return "Budget (<£20)"
    if price <= 40.0:
        return "Mid-Range (£20-£40)"
    return "Premium (>£40)"


def clean_product(raw: Dict[str, str], category: str, page_url: str, timestamp: str) -> Optional[ProductRecord]:
    """Normalizes raw scraped fields into a typed ProductRecord."""
    title = " ".join(raw.get("title", "").split())
    price_match = re.search(r"(\d+\.\d+)", raw.get("price", ""))
    if not title or not price_match:
        return None

    price_gbp = round(float(price_match.group(1)), 2)
    rating_stars = RATING_MAP.get(raw.get("rating", ""), 0)
    in_stock = "in stock" in raw.get("availability", "").lower()
    product_url = urllib.parse.urljoin(page_url, raw.get("href", ""))

    # Extract stable product ID from URL segment (e.g. "..._999/index.html" -> "999")
    id_match = re.search(r"_(\d+)/index\.html", product_url)
    product_id = id_match.group(1) if id_match else str(abs(hash(product_url)) % 10**8)

    return ProductRecord(
        product_id=product_id,
        title=title,
        category=category,
        price_gbp=price_gbp,
        price_tier=classify_price_tier(price_gbp),
        rating_stars=rating_stars,
        in_stock=in_stock,
        product_url=product_url,
        scraped_at_utc=timestamp,
    )


def build_category_summary(records: List[ProductRecord]) -> List[Dict[str, object]]:
    """Aggregates KPIs per category for quick executive validation."""
    grouped: Dict[str, List[ProductRecord]] = {}
    for rec in records:
        grouped.setdefault(rec.category, []).append(rec)

    summary = []
    for category, items in sorted(grouped.items()):
        prices = [i.price_gbp for i in items]
        ratings = [i.rating_stars for i in items if i.rating_stars > 0]
        in_stock_count = sum(1 for i in items if i.in_stock)
        summary.append(
            {
                "category": category,
                "product_count": len(items),
                "in_stock_count": in_stock_count,
                "avg_price_gbp": round(sum(prices) / len(prices), 2),
                "min_price_gbp": round(min(prices), 2),
                "max_price_gbp": round(max(prices), 2),
                "avg_rating": round(sum(ratings) / len(ratings), 2) if ratings else 0.0,
            }
        )
    return summary


def write_csv(path: Path, rows: List[Dict[str, object]]) -> None:
    """Writes rows to UTF-8-SIG CSV for clean Power BI and Excel compatibility."""
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def run_pipeline(max_categories: int, max_pages_per_category: int, delay_sec: float, out_dir: Path) -> None:
    """Runs the end-to-end scraping, cleaning, and export pipeline."""
    started = time.perf_counter()
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    errors: List[str] = []
    records: List[ProductRecord] = []
    pages_fetched = 0

    print(f"[1/4] Fetching category index from {BASE_URL} ...")
    home_html = fetch_html(BASE_URL)
    pages_fetched += 1

    cat_parser = CategoryLinksParser()
    cat_parser.feed(home_html)
    target_categories = cat_parser.categories[:max_categories]
    print(f"      Found {len(cat_parser.categories)} categories; processing top {len(target_categories)}.")

    print("[2/4] Scraping & normalizing product listings ...")
    for cat_name, rel_url in target_categories:
        current_url: Optional[str] = urllib.parse.urljoin(BASE_URL, rel_url)
        page_num = 0

        while current_url and page_num < max_pages_per_category:
            page_num += 1
            try:
                html = fetch_html(current_url)
                pages_fetched += 1
                list_parser = ProductListParser()
                list_parser.feed(html)

                for raw in list_parser.products:
                    cleaned = clean_product(raw, cat_name, current_url, run_ts)
                    if cleaned:
                        records.append(cleaned)

                current_url = (
                    urllib.parse.urljoin(current_url, list_parser.next_href)
                    if list_parser.next_href
                    else None
                )
                if delay_sec > 0:
                    time.sleep(delay_sec)
            except (urllib.error.URLError, TimeoutError) as exc:
                errors.append(f"{cat_name} (page {page_num}): {exc}")
                break

    print(f"[3/4] Deduplicating & building summaries ({len(records)} raw records) ...")
    deduped_map: Dict[str, ProductRecord] = {r.product_id: r for r in records}
    deduped_records = list(deduped_map.values())
    summary_rows = build_category_summary(deduped_records)

    print(f"[4/4] Exporting Power BI-ready files to {out_dir} ...")
    write_csv(out_dir / "products_clean.csv", [asdict(r) for r in deduped_records])
    write_csv(out_dir / "category_summary.csv", summary_rows)

    duration_sec = round(time.perf_counter() - started, 2)
    run_log = {
        "status": "completed_with_errors" if errors else "success",
        "run_timestamp_utc": run_ts,
        "duration_seconds": duration_sec,
        "categories_processed": len(target_categories),
        "pages_fetched": pages_fetched,
        "total_records_exported": len(deduped_records),
        "errors": errors,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pipeline_run_log.json").write_text(json.dumps(run_log, indent=2), encoding="utf-8")

    print(
        f"Done in {duration_sec}s | Exported {len(deduped_records)} unique products "
        f"across {len(summary_rows)} categories."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Automated Scraping & ETL Pipeline for Power BI")
    parser.add_argument("--categories", type=int, default=8, help="Number of categories to scrape")
    parser.add_argument("--pages", type=int, default=3, help="Max pages per category")
    parser.add_argument("--delay", type=float, default=0.15, help="Polite delay between requests (sec)")
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "output", help="Output directory")
    args = parser.parse_args()

    run_pipeline(
        max_categories=args.categories,
        max_pages_per_category=args.pages,
        delay_sec=args.delay,
        out_dir=args.out,
    )


if __name__ == "__main__":
    main()
