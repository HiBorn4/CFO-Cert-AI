# 🎬 Screenshot & Demo Guide

A step-by-step guide to capturing the best visuals for your portfolio.

---

## Tools You Need

| Tool | Purpose | Free? |
|------|---------|-------|
| OBS Studio | Screen recording | ✅ |
| Shottr / Cleanshot (macOS) or ShareX (Windows) | Screenshots | ✅ |
| VS Code | Viewing JSON beautifully | ✅ |
| Excel or Google Sheets | Viewing CSVs | ✅ |

---

## Screenshots to Capture

### 01 — Terminal Run
**File:** `assets/screenshots/01_terminal_run.png`

Steps:
1. Open terminal, `cd` into `src/`
2. Run `python main.py`
3. Capture the **full terminal window** once the run completes
4. Make sure the token usage summary is visible at the bottom

**Tips:**
- Use a dark terminal theme (makes it look more dramatic)
- Increase font size to 14–16px for readability in thumbnails
- Clear the terminal before running (`Cmd+K` / `Ctrl+L`)

---

### 02 — Summary CSV
**File:** `assets/screenshots/02_summary_csv.png`

Steps:
1. Open `src/summary.csv` in Excel or Google Sheets
2. Freeze the first column (Company name)
3. Apply light alternating row colors
4. Capture with all column headers visible

**Tips:**
- Widen columns so no text is truncated
- Take a wide screenshot (1400px+) to show breadth of data

---

### 03 — C7 Borrowings Table
**File:** `assets/screenshots/03_c7_table.png`

Steps:
1. Open `src/c7_table.csv` in Excel
2. Auto-fit all columns
3. Capture the full table

---

### 04 — output.json
**File:** `assets/screenshots/04_output_json.png`

Steps:
1. Open `src/output.json` in VS Code
2. Install "Prettier" extension if not already installed
3. Format with `Shift+Alt+F`
4. Collapse everything, then expand just the first company's sections
5. Capture showing the nested A/B/C_SCALAR/C7/C8/C9 structure

**Tips:**
- Use the VS Code Dracula or One Dark Pro theme — makes JSON pop
- Show the outline panel on the left for extra context

---

### 05 — Side-by-Side: PDF vs JSON (The "Wow" Shot)
**File:** `assets/screenshots/05_pdf_vs_json.png`

Steps:
1. Open the sample CFO Certificate PDF in a viewer (left half of screen)
2. Open `output.json` in VS Code (right half of screen)
3. Navigate both to show the same section (e.g., Section A)
4. Screenshot the full screen

**This is your hero image** — shows the before (scanned PDF) and after (structured JSON) in one frame.

---

## Screen Recording — 90-Second Demo

**File:** `assets/demo/demo.mp4`

### Script

| Time | Action | Notes |
|------|--------|-------|
| 0–10s | Open and scroll through the CFO Certificate PDF | Show it's a real scanned document |
| 10–15s | Narrate: "This is what finance teams manually transcribe every quarter" | Optional voiceover |
| 15–20s | Open terminal, navigate to `src/` | |
| 20–50s | Run `python main.py` — let it run live | Don't fast-forward — show real AI processing time |
| 50–60s | Open `summary.csv` in Excel | Scroll right to show all the extracted fields |
| 60–75s | Open `output.json` in VS Code | Expand sections to show structure |
| 75–90s | Return to terminal — zoom in on token usage | "28,000 tokens — about $0.12 per certificate" |

### Recording Tips

1. **Resolution:** Record at 1920×1080 minimum
2. **No cursor hiding** — viewers should see what you're clicking
3. **Slow down** — don't rush; let viewers read the output
4. **Add a simple intro title card** (even a plain text slide) before the demo
5. **Compress the final video** to under 50MB for GitHub compatibility

### Adding to README

Once recorded, upload to GitHub as a release asset (Releases → Create Release → attach file), then link in README:

```markdown
## Demo

[![Demo Video](assets/screenshots/01_terminal_run.png)](https://github.com/your-username/cfocert-ai/releases/download/v1.0/demo.mp4)
```

Or use a YouTube/Loom link for easier embedding.

---

## README Hero Image (Optional but High-Impact)

Consider creating a simple banner image for the top of the README using Canva or Figma:

- **Size:** 1280×640px
- **Content:** Project name + tagline + architecture diagram preview
- **Style:** Dark background, tech aesthetic, minimal

**File:** `assets/hero.png`

Add to README:
```markdown
![CFO Cert AI](assets/hero.png)
```
