"""
Nhúng dữ liệu mẫu (đã che PII) vào demo/template.html -> demo/index.html.

Chạy:  python src/build_demo.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sample_tickets_masked.csv"
TEMPLATE = ROOT / "demo" / "template.html"
OUT = ROOT / "demo" / "index.html"

KEEP = ["ticket_id", "created_at", "client", "industry", "contract_tier", "consent_level", "product",
        "channel", "raw_text", "masked_text", "category", "priority", "cluster", "routed_to", "status"]


def main():
    with SRC.open(encoding="utf-8-sig") as f:
        rows = [{k: r[k] for k in KEEP} for r in csv.DictReader(f)]
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    OUT.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", data), encoding="utf-8")
    print(f"Đã nhúng {len(rows)} ticket -> {OUT}")


if __name__ == "__main__":
    main()
