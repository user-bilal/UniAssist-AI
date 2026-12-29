"""Send CSV, TXT and PDF files in data/ to the n8n ingestion webhook."""
import csv, os, sys
from pathlib import Path
import requests
from dotenv import load_dotenv
from pypdf import PdfReader

def load(path: Path) -> list:
    base = {"source": path.name, "title": path.stem.replace("_", " "), "category": path.stem}
    if path.suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            return [{**base, "id": str(i), "content": "; ".join(f"{k}: {v}" for k, v in row.items())}
                    for i, row in enumerate(csv.DictReader(f))]
    if path.suffix == ".pdf":
        text = "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    elif path.suffix == ".txt":
        text = path.read_text(encoding="utf-8")
    else:
        return []
    return [{**base, "id": "0", "content": text}] if text.strip() else []

if __name__ == "__main__":
    load_dotenv()
    docs = [d for p in sorted(Path("data").iterdir()) for d in load(p)]
    for i in range(0, len(docs), 10):
        r = requests.post(os.environ["N8N_INGESTION_WEBHOOK_URL"], json={"documents": docs[i:i+10]},
                          headers={"X-Webhook-Secret": os.environ["N8N_WEBHOOK_SECRET"]}, timeout=280)
        r.raise_for_status()
        result = r.json()
        print(i, result)
        if not result.get("success"):
            sys.exit("Some records failed. Check the n8n execution log, then run again.")
