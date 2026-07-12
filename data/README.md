# Data Sources & Download Instructions

This project uses four data sources, all freely available.

---

## 1. Annual Report PDFs

**What:** Full annual reports for Indian companies, FY2023
**Format:** PDF
**How to get:**
- BSE listed companies: bseindia.com → Corporates → Annual Reports
- MCA filings (unlisted): mca.gov.in → MCA21 portal

Store all PDFs in a folder and set `PDF_FOLDER` in `scripts/01_mda_extractor.py`.

Naming convention used in this project:
```
{BSE_CODE}-{COMPANY_NAME}-2023.PDF
e.g. 500325-RELIANCE_INDUSTRIES_LTD-2023.PDF
```

---

## 2. BSE Company Master

**What:** Security Code, Company Name, Group (A/B/X/XT/Z), ISIN
**Format:** CSV
**How to get:**
1. Go to: https://www.bseindia.com/corporates/List_Scrips.html
2. Segment → Equity T+1 → Submit → Download CSV
3. Repeat for Equity T+0
4. Merge both files

Save as: `data/bse_master.csv`

---

## 3. NSE Financial Results

**What:** XBRL URLs for all FY2023 annual filings
**Format:** CSV
**How to get:**
1. Go to: https://www.nseindia.com/companies-listing/corporate-filings-financial-results
2. Period Ended → Annual | Date range: 01-04-2023 to 30-09-2023
3. Download CSV

Save as: `data/nse_financial_results.csv`

---

## 4. NSE XBRL Files

Auto-downloaded by `scripts/05_xbrl_extractor.py` using URLs from Step 3.

---

## Output Files

| File | Description |
|------|-------------|
| `summary.xlsx` | Extraction status for all PDFs |
| `summary_final.xlsx` | Summary matched to BSE master |
| `mda_sentiment_scores.xlsx` | LM sentiment scores for all companies |
| `matched_with_xbrl.xlsx` | Companies matched to NSE XBRL URLs |
| `xbrl_financials_final.xlsx` | Financial data from XBRL |
| `xbrl_financials_analysis.xlsx` | Final cross-sectional analysis |
