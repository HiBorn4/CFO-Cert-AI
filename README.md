# 📋 CFO Cert AI
### Intelligent Treasury Compliance Certificate Extractor

> **Transform scanned CFO Certificates into structured, audit-ready data — automatically.**  
> Dual-engine extraction: GPT-4o Vision + Tesseract OCR, zero manual transcription.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![Azure OpenAI](https://img.shields.io/badge/Azure-OpenAI%20GPT--4o-0078D4?logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)](.)

---

## 🎯 What This Does

CFO Cert AI extracts every compliance field from a scanned **CFO / Treasury Compliance Certificate** (common in Indian corporate treasury reporting under FEMA, RBI, and bank compliance frameworks) and outputs clean, machine-readable CSVs and JSON — ready for dashboards, audits, or downstream analytics.

**No more manual copy-pasting. No more Excel gymnastics. Just drop in a PDF and get structured data.**

---

## 🏗️ Architecture

![CFO Cert AI Architecture](assets/architecture.svg)

The pipeline uses two complementary extraction strategies:

| Path | Handles | Engine |
|------|---------|--------|
| **Vision** | Sections A, B, C1–C6, C8, C9 (free-text / Yes-No fields) | GPT-4o Vision via Azure OpenAI |
| **OCR** | Section C7 (structured borrowings table) | Tesseract + img2table |

GPT-4o Vision handles the nuanced, semi-structured parts of the certificate where answers are narrative or conditional. Tesseract handles the tabular C7 section deterministically — no token cost, no hallucination risk.

---

## 📤 Outputs

For each PDF processed, the pipeline generates:

| File | Contents |
|------|----------|
| `output.json` | Full raw extraction — all sections, all companies |
| `summary.csv` | One row per company — Sections A, B, C scalar fields |
| `c7_table.csv` | Borrowings table (Particulars / Count / Value in Rs Cr) |
| `c8_table.csv` | ODI disclosures (overseas direct investments) |
| `c9_table.csv` | FEMA outstanding transactions |

### Sample Output — `summary.csv`

```
Company,A1.1,A1.2,A2,A3,...,C5,C6
Mahindra Aerospace Ltd,Limit increase -,No,Yes,No,...,Yes (LSF payment submitted),Unreported transactions pending RBI approval
```

---

## 🚀 Quickstart

### 1. Prerequisites

```bash
# Python 3.10+
pip install -r requirements.txt

# Tesseract OCR binary (required for C7 extraction)
sudo apt-get install tesseract-ocr          # Ubuntu/Debian
brew install tesseract                       # macOS
```

### 2. Configure Azure OpenAI

```bash
cp .env.example .env
# Edit .env with your Azure OpenAI credentials
```

```env
AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
AZURE_OPENAI_API_KEY="your-key-here"
AZURE_OPENAI_DEPLOYMENT="gpt-4o"
```

> ⚠️ A **GPT-4o** (or later vision-capable) deployment is required. GPT-4 Turbo also works.

### 3. Add Your PDFs

```bash
# Place your CFO Certificate PDFs in:
src/data/your_company_cert.pdf
```

Edit `main.py` to add your input files:

```python
input_pdfs = [
    {"company": "Company A", "path": "data/company_a.pdf"},
    {"company": "Company B", "path": "data/company_b.pdf"},
    # Add as many as needed — batch processing supported
]
```

### 4. Run

```bash
cd src/
python main.py
```

**Expected output:**
```
📄  Processing: Mahindra Aerospace Ltd
    ✅  summary.csv written
    ✅  c7_table.csv written
    ✅  c8_table.csv written
    ✅  c9_table.csv written
📦  output.json written

📊  TOKEN USAGE
    Input  : 28,410
    Output :  1,203
    Total  : 29,613

✅  C7 via OCR + img2table | Sections A/B/C via GPT-4o Vision
```

---

## 📁 Project Structure

```
cfocert-ai/
│
├── src/
│   ├── main.py              # Core pipeline — all extraction logic
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment template
│   ├── data/                # Place input PDFs here (gitignored)
│   │
│   ├── output.json          # Sample extraction output
│   ├── summary.csv          # Sample: scalar compliance fields
│   ├── c7_table.csv         # Sample: C7 borrowings table
│   ├── c8_table.csv         # Sample: C8 ODI disclosures
│   └── c9_table.csv         # Sample: C9 outstanding transactions
│
├── docs/
│   ├── CFO Certificate -Format - Q2.docx                     # Blank certificate template
│   ├── CFO Certificate -Format - Q2 - with metrics.docx      # Template with assessment notes
│   └── CFO certificate-Summary - Sep 25.xlsx                  # Reference summary workbook
│
├── assets/
│   ├── architecture.svg     # System architecture diagram
│   ├── screenshots/         # UI / output screenshots
│   └── demo/                # Screen recording / demo files
│
└── README.md
```

---

## 🧠 Technical Deep-Dive

### Why Two Engines?

CFO Certificates are not homogeneous documents:

- **Sections A, B, C1–C6** contain free-text answers, conditional explanations, and checked boxes — ideally suited for a language model that can interpret context.
- **Section C7** is a structured table (borrowings details) where layout and cell boundaries matter more than language — Tesseract's deterministic approach is more reliable and cheaper here.

This hybrid design eliminates the two most common failure modes: LLMs hallucinating tabular data, and OCR misreading natural-language explanations.

### Page-by-Page Accumulation

The extraction is stateful — each PDF page sends its already-extracted data alongside the new page image. This allows GPT-4o to avoid re-extracting fields already captured and to cross-reference context across pages.

```python
# Each page call includes what's already been extracted
prompt = EXTRACTION_PROMPT.format(
    already_extracted=json.dumps(cumulative, indent=2),
    page_num=page["page"],
)
```

### Token Efficiency

- Only pages with relevant content are sent (all pages, since certificates vary in length)
- `temperature=0` ensures deterministic, reproducible extractions
- Token usage is logged per run for cost monitoring and optimization

---

## 📸 Screenshots & Demo

> **For portfolio presentation, capture the following:**

### Recommended Screenshots

| # | What to Capture | Notes |
|---|----------------|-------|
| 1 | Terminal output showing the pipeline running | Include the token usage summary at the bottom |
| 2 | `summary.csv` opened in Excel/Google Sheets | Show all company columns and compliance fields |
| 3 | `c7_table.csv` with borrowings data | Clean tabular output showing the OCR result |
| 4 | `output.json` in VS Code or a JSON viewer | Show the nested structure of sections A/B/C |
| 5 | Side-by-side: PDF page vs extracted JSON | The "wow" shot — shows what the AI parsed |

**Place screenshots in:** `assets/screenshots/`

```
assets/screenshots/
  01_terminal_run.png
  02_summary_csv.png
  03_c7_table.png
  04_output_json.png
  05_pdf_vs_json.png
```

### Recommended Screen Recording

Record a 60–90 second demo:

1. **Show the input PDF** (a scanned CFO Certificate) — 10 sec
2. **Run `python main.py`** — let it run in real time — 30 sec
3. **Open `summary.csv`** — scroll through the extracted fields — 15 sec
4. **Open `output.json`** — expand one company's section — 15 sec

**Suggested tools:** OBS Studio (free), Loom, or macOS Screen Recording  
**Place demo in:** `assets/demo/demo.mp4`

---

## 🌐 Deployment Notes

This is a **batch processing CLI tool** — it is best run locally or on a scheduled cloud job.

**Recommended free deployment options:**

| Option | Use Case |
|--------|----------|
| **GitHub Actions** | Schedule nightly runs on new PDFs committed to the repo |
| **Render.com** (free tier) | Wrap in a Flask API if you want HTTP-triggered extraction |
| **Google Colab** | Ad-hoc runs with GPU-accelerated Tesseract |

> A lightweight Flask/FastAPI wrapper is a natural next step if you want to turn this into a web service. See the [extending the project](#-extending-the-project) section below.

---

## 🔧 Extending the Project

| Extension | Effort | Value |
|-----------|--------|-------|
| FastAPI wrapper | Medium | Enable HTTP-triggered extraction |
| Streamlit dashboard | Medium | Upload PDF → view extracted data in browser |
| Multi-quarter comparison | Medium | Trend analysis across Q1/Q2/Q3/Q4 certificates |
| Anomaly detection | High | Flag unusual values vs historical baselines |
| Email ingestion | Medium | Auto-process certificates received via email |
| SharePoint / Google Drive integration | Medium | Pull PDFs from cloud storage automatically |

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `openai` | Azure OpenAI SDK |
| `PyMuPDF` (fitz) | PDF → PNG page rendering |
| `img2table` | Table structure detection |
| `pytesseract` | OCR engine Python wrapper |
| `pandas` | CSV output and data handling |
| `python-dotenv` | Environment variable management |
| `Pillow` | Image processing |

---

## 💡 Acknowledgements

Built to solve a real problem in Indian corporate treasury operations — quarterly CFO Certificates are mandatory compliance documents submitted to banks under RBI/FEMA frameworks, yet extraction remains largely manual across the industry.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <sub>Built with GPT-4o Vision + Tesseract OCR · Designed for Indian treasury compliance workflows</sub>
</p>
