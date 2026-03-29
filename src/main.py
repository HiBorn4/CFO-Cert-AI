"""
CFO Cert AI - Treasury Compliance Certificate Extractor
========================================================
Extracts structured data from scanned CFO Certificate PDFs using:
  • GPT-4o Vision  → Sections A, B, C1–C6, C8, C9
  • Tesseract OCR  → Section C7 (tabular data via img2table)

Outputs: output.json, summary.csv, c7_table.csv, c8_table.csv, c9_table.csv
"""

import fitz  # PyMuPDF
import base64
import json
import pandas as pd
import os
from dotenv import load_dotenv
from openai import AzureOpenAI

from img2table.document import PDF
from img2table.ocr import TesseractOCR

# ──────────────────────────────────────────────
# ENV & CLIENT SETUP
# ──────────────────────────────────────────────
load_dotenv()

MODEL = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version="2024-02-01",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)

# Token usage tracking
TOTAL_INPUT_TOKENS = 0
TOTAL_OUTPUT_TOKENS = 0


# ──────────────────────────────────────────────
# PDF → IMAGES  (for GPT Vision)
# ──────────────────────────────────────────────
def pdf_to_images(pdf_path: str, zoom: int = 2) -> list[dict]:
    """Render each PDF page to a PNG at 2× zoom for vision clarity."""
    doc = fitz.open(pdf_path)
    mat = fitz.Matrix(zoom, zoom)
    return [
        {"page": i + 1, "image": page.get_pixmap(matrix=mat).tobytes("png")}
        for i, page in enumerate(doc)
    ]


def to_base64(img_bytes: bytes) -> str:
    return base64.b64encode(img_bytes).decode("utf-8")


# ──────────────────────────────────────────────
# C7 - OCR-BASED TABLE EXTRACTION
# ──────────────────────────────────────────────
def extract_c7_using_img2table(pdf_path: str) -> dict:
    """
    Deterministic Tesseract OCR extraction for Section C7 borrowing table.
    Returns a dict-of-lists: {Particulars, Count of cases, Value (Rs cr)}.
    """
    ocr = TesseractOCR(lang="eng")
    pdf = PDF(src=pdf_path)
    extracted = pdf.extract_tables(ocr=ocr, implicit_rows=True, borderless_tables=False)

    for _page, tables in extracted.items():
        for table in tables:
            df = table.df
            df.columns = df.iloc[0]
            df = df[1:].reset_index(drop=True)
            return {
                "Particulars":      df.iloc[:, 0].fillna("").tolist(),
                "Count of cases":   df.iloc[:, 1].fillna("").tolist(),
                "Value (Rs cr)":    df.iloc[:, 2].fillna("").tolist(),
            }
    return {}


# ──────────────────────────────────────────────
# GPT VISION EXTRACTION  (A, B, C1–C6, C8, C9)
# ──────────────────────────────────────────────
EXTRACTION_PROMPT = """
You are analyzing a scanned Treasury Compliance Certificate (CFO Certificate).

RULES:
- Sections A, B, C1–C6 → Yes / No / NA / short explanation
- Section C7 is handled separately - DO NOT extract C7
- C8 and C9 are disclosure tables → extract as dict-of-lists

RETURN STRICT JSON ONLY (no markdown, no prose):

{
  "A":  { "A1.1": "", "A1.2": "", "A2": "", "A3": "", "A4": "", "A5": "", "A6": "", "A7": "" },
  "B":  { "B1.1": "", "B1.2": "", "B1.3": "", "B2": "" },
  "C_SCALAR": {
    "C1": "", "C2.1": "", "C2.2": "",
    "C3.1": "", "C3.2": "", "C4.1": "", "C4.2": "", "C4.3": "", "C4.4": "",
    "C5": "", "C6": ""
  },
  "C8": {},
  "C9": {}
}

ALREADY EXTRACTED (to avoid re-extraction):
{already_extracted}

PAGE: {page_num}
"""


def merge_cumulative(cumulative: dict, partial: dict) -> None:
    """Deep-merge partial extraction into cumulative result."""
    for key, value in partial.items():
        if isinstance(value, dict):
            cumulative.setdefault(key, {}).update(value)
        else:
            cumulative[key] = value


def extract_from_images(images: list[dict]) -> dict:
    """Send each page through GPT-4o Vision and accumulate structured output."""
    global TOTAL_INPUT_TOKENS, TOTAL_OUTPUT_TOKENS
    cumulative: dict = {}

    for page in images:
        prompt = EXTRACTION_PROMPT.format(
            already_extracted=json.dumps(cumulative, indent=2),
            page_num=page["page"],
        )
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {
                        "url": f"data:image/png;base64,{to_base64(page['image'])}"
                    }},
                ],
            }],
            temperature=0,
        )

        if response.usage:
            TOTAL_INPUT_TOKENS  += response.usage.prompt_tokens
            TOTAL_OUTPUT_TOKENS += response.usage.completion_tokens

        content = response.choices[0].message.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()

        try:
            merge_cumulative(cumulative, json.loads(content))
        except Exception:
            print(f"  ⚠️  Page {page['page']}: JSON parse failed - skipping")

    return cumulative


# ──────────────────────────────────────────────
# DOCUMENT PROCESSOR
# ──────────────────────────────────────────────
def process_document(pdf_path: str, company: str) -> dict:
    """Full pipeline: Vision + OCR → structured dict for one PDF."""
    print(f"📄  Processing: {company}")
    images = pdf_to_images(pdf_path)
    data   = extract_from_images(images)
    data["C7"]      = extract_c7_using_img2table(pdf_path)
    data["Company"] = company
    return data


# ──────────────────────────────────────────────
# CSV BUILDERS
# ──────────────────────────────────────────────
def build_summary_csv(results: list[dict]) -> None:
    rows = []
    for r in results:
        row = {"Company": r["Company"]}
        row.update(r.get("A", {}))
        row.update(r.get("B", {}))
        row.update(r.get("C_SCALAR", {}))
        rows.append(row)
    pd.DataFrame(rows).to_csv("summary.csv", index=False)
    print("  ✅  summary.csv written")


def build_c7_csv(results: list[dict]) -> None:
    rows = []
    for r in results:
        c7 = r.get("C7", {})
        for i in range(len(c7.get("Particulars", []))):
            rows.append({
                "Company":        r["Company"],
                "Particulars":    c7["Particulars"][i],
                "Count of cases": c7["Count of cases"][i],
                "Value (Rs cr)":  c7["Value (Rs cr)"][i],
            })
    if rows:
        pd.DataFrame(rows).to_csv("c7_table.csv", index=False)
        print("  ✅  c7_table.csv written")


def build_simple_table(results: list[dict], key: str, filename: str) -> None:
    rows = []
    for r in results:
        for header, values in r.get(key, {}).items():
            for v in values:
                rows.append({"Company": r["Company"], "Field": header, "Value": v})
    if rows:
        pd.DataFrame(rows).to_csv(filename, index=False)
        print(f"  ✅  {filename} written")


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
if __name__ == "__main__":
    # ── Configure your input PDFs here ──
    input_pdfs = [
        {
            "company": "Mahindra Aerospace Ltd",
            "path":    "data/MAL CFO Certificate  Q2F26.pdf",
        },
        # Add more companies:
        # {"company": "Company B", "path": "data/company_b.pdf"},
    ]

    results = []
    for item in input_pdfs:
        results.append(process_document(item["path"], item["company"]))

    # Save raw extraction
    with open("output.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\n📦  output.json written")

    # Build CSVs
    build_summary_csv(results)
    build_c7_csv(results)
    build_simple_table(results, "C8", "c8_table.csv")
    build_simple_table(results, "C9", "c9_table.csv")

    # Token report
    print(f"\n📊  TOKEN USAGE")
    print(f"    Input  : {TOTAL_INPUT_TOKENS:,}")
    print(f"    Output : {TOTAL_OUTPUT_TOKENS:,}")
    print(f"    Total  : {TOTAL_INPUT_TOKENS + TOTAL_OUTPUT_TOKENS:,}")
    print("\n✅  C7 via OCR + img2table | Sections A/B/C via GPT-4o Vision")
