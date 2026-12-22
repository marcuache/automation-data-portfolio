"""
End-to-End Operations Pipeline: Inventory Cleaning, Risk Classification,
Webhook Alert Payload & Executive HTML Report.

Zero external dependencies (Python standard library only).
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass, asdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional


DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y")


@dataclass
class CleanInventoryItem:
    sku: str
    item_name: str
    category: str
    quantity: int
    reorder_point: int
    unit_cost_usd: float
    total_value_usd: float
    expiry_date: str
    days_until_expiry: int
    alert_status: str
    location: str


def parse_flexible_date(raw_date: str) -> date:
    """Normalizes mixed date formats (YYYY-MM-DD, DD/MM/YYYY, MM-DD-YYYY)."""
    cleaned = raw_date.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {raw_date}")


def classify_item(qty: int, reorder_point: int, days_left: int) -> str:
    """Assigns operational risk priority based on expiry and stock thresholds."""
    if days_left < 0:
        return "EXPIRED"
    if days_left <= 30:
        return "EXPIRING_SOON"
    if qty <= reorder_point:
        return "LOW_STOCK"
    return "HEALTHY"


def load_and_clean(input_csv: Path, ref_date: date) -> List[CleanInventoryItem]:
    """Reads messy CSV, deduplicates by SKU, normalizes dates, and classifies risk."""
    deduped: Dict[str, CleanInventoryItem] = {}

    with input_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sku = row["sku"].strip().upper()
            if sku in deduped:
                continue

            qty = int(row["quantity"].strip())
            reorder = int(row["reorder_point"].strip())
            unit_cost = round(float(row["unit_cost_usd"].strip()), 2)
            exp_date = parse_flexible_date(row["expiry_date"])
            days_left = (exp_date - ref_date).days
            status = classify_item(qty, reorder, days_left)

            deduped[sku] = CleanInventoryItem(
                sku=sku,
                item_name=" ".join(row["item_name"].split()),
                category=row["category"].strip(),
                quantity=qty,
                reorder_point=reorder,
                unit_cost_usd=unit_cost,
                total_value_usd=round(qty * unit_cost, 2),
                expiry_date=exp_date.isoformat(),
                days_until_expiry=days_left,
                alert_status=status,
                location=row["location"].strip(),
            )

    priority_order = {"EXPIRED": 0, "EXPIRING_SOON": 1, "LOW_STOCK": 2, "HEALTHY": 3}
    return sorted(deduped.values(), key=lambda x: (priority_order[x.alert_status], x.days_until_expiry))


def write_clean_csv(path: Path, items: List[CleanInventoryItem]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [asdict(i) for i in items]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_webhook_payload(items: List[CleanInventoryItem], ref_date: date) -> Dict[str, object]:
    """Builds a structured JSON payload ready to POST to n8n / Slack / Email."""
    alerts = [asdict(i) for i in items if i.alert_status != "HEALTHY"]
    at_risk_value = round(sum(a["total_value_usd"] for a in alerts if a["alert_status"] in {"EXPIRED", "EXPIRING_SOON"}), 2)
    return {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "reference_date": ref_date.isoformat(),
        "summary": {
            "total_skus": len(items),
            "expired_count": sum(1 for i in items if i.alert_status == "EXPIRED"),
            "expiring_soon_count": sum(1 for i in items if i.alert_status == "EXPIRING_SOON"),
            "low_stock_count": sum(1 for i in items if i.alert_status == "LOW_STOCK"),
            "at_risk_inventory_usd": at_risk_value,
        },
        "action_items": alerts,
    }


def render_html_report(path: Path, items: List[CleanInventoryItem], payload: Dict[str, object]) -> None:
    """Generates a clean executive HTML dashboard ready for browser viewing/screenshots."""
    summary = payload["summary"]  # type: ignore[index]
    total_value = round(sum(i.total_value_usd for i in items), 2)

    badge_map = {
        "EXPIRED": ("#fee2e2", "#991b1b"),
        "EXPIRING_SOON": ("#fef3c7", "#92400e"),
        "LOW_STOCK": ("#dbeafe", "#1e40af"),
        "HEALTHY": ("#dcfce7", "#166534"),
    }

    rows_html = []
    for item in items:
        bg, fg = badge_map[item.alert_status]
        rows_html.append(
            f"<tr>"
            f"<td><strong>{item.sku}</strong></td>"
            f"<td>{item.item_name}</td>"
            f"<td>{item.category}</td>"
            f"<td>{item.location}</td>"
            f"<td>{item.quantity} / {item.reorder_point}</td>"
            f"<td>${item.total_value_usd:,.2f}</td>"
            f"<td>{item.expiry_date} ({item.days_until_expiry}d)</td>"
            f"<td><span class='pill' style='background:{bg};color:{fg}'>{item.alert_status}</span></td>"
            f"</tr>"
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Automated Inventory &amp; Risk Pipeline Report</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f8fafc; color: #0f172a; padding: 32px; }}
    .wrap {{ max-width: 1100px; margin: 0 auto; background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 28px 32px; box-shadow: 0 8px 24px rgba(15,23,42,0.05); }}
    .top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }}
    .top h1 {{ font-size: 20px; font-weight: 700; }}
    .top p {{ font-size: 13px; color: #475569; margin-top: 4px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
    .kpi {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px 16px; }}
    .kpi .label {{ font-size: 12px; color: #64748b; font-weight: 600; }}
    .kpi .val {{ font-size: 22px; font-weight: 700; margin-top: 6px; }}
    .kpi.warn .val {{ color: #b45309; }}
    .kpi.danger .val {{ color: #b91c1c; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #e2e8f0; }}
    th {{ background: #f1f5f9; font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: #475569; }}
    .pill {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top">
      <div>
        <h1>Automated Inventory &amp; Expiry Risk Pipeline</h1>
        <p>Cleaned CSV + Risk Classification + Webhook Alert Payload (Ref Date: {payload['reference_date']})</p>
      </div>
    </div>
    <div class="kpis">
      <div class="kpi"><div class="label">Total Active SKUs</div><div class="val">{summary['total_skus']}</div></div>
      <div class="kpi"><div class="label">Total Inventory Value</div><div class="val">${total_value:,.2f}</div></div>
      <div class="kpi danger"><div class="label">Expired / Expiring (&le;30d)</div><div class="val">{summary['expired_count'] + summary['expiring_soon_count']} SKUs</div></div>
      <div class="kpi warn"><div class="label">Low Stock Alerts</div><div class="val">{summary['low_stock_count']} SKUs</div></div>
    </div>
    <table>
      <thead>
        <tr>
          <th>SKU</th><th>Item</th><th>Category</th><th>Location</th>
          <th>Qty / Reorder</th><th>Value</th><th>Expiry (Days)</th><th>Status</th>
        </tr>
      </thead>
      <tbody>
        {''.join(rows_html)}
      </tbody>
    </table>
  </div>
</body>
</html>"""
    path.write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="End-to-End Inventory & Alert Pipeline")
    parser.add_argument("--input", type=Path, default=Path(__file__).parent / "data" / "raw_inventory.csv")
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "output")
    parser.add_argument("--date", type=str, default=date.today().isoformat(), help="Reference date YYYY-MM-DD")
    args = parser.parse_args()

    ref_date = date.fromisoformat(args.date)
    items = load_and_clean(args.input, ref_date)
    write_clean_csv(args.out / "inventory_clean.csv", items)
    payload = build_webhook_payload(items, ref_date)
    (args.out / "alerts_payload.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    render_html_report(args.out / "executive_report.html", items, payload)

    print(f"Processed {len(items)} unique SKUs | Summary: {payload['summary']}")


if __name__ == "__main__":
    main()
