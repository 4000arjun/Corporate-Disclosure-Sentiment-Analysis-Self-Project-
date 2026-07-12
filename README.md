# MD&A Sentiment Analysis
### Does Management Tone Reflect Financial Reality?
*A Cross-Sectional Study of 1,422 BSE-Listed Indian Companies — FY2023*

---

## Overview

This project builds an end-to-end pipeline to extract, score, and analyse Management Discussion & Analysis (MD&A) sections from Indian company annual reports for FY2023. Sentiment scores derived from 4,043 MD&As are matched to audited financial data from NSE XBRL filings for 1,422 unique companies to test whether management tone aligns with financial performance.

**Key Finding:** MD&A sentiment reliably signals financial distress but does not predict above-median performance. Negative-tone firms show an 18.7% loss rate versus 11.4% for positive-tone firms. Continuous scores confirm near-zero correlation with PAT margin (r = 0.018) and ROE (r = -0.007).

---

## Repository Structure

```
mda-sentiment-analysis/
│
├── README.md                        # This file
├── requirements.txt                 # Python dependencies
│
├── scripts/
│   ├── 01_mda_extractor.py          # Extract MD&A sections from PDFs
│   ├── 02_sentiment_scorer.py       # Score MD&As using LM dictionary
│   ├── 03_bse_matcher.py            # Match companies to BSE master list
│   ├── 04_nse_matcher.py            # Match companies to NSE XBRL filings
│   ├── 05_xbrl_extractor.py         # Extract financials from XBRL files
│   └── 06_analysis.py               # Cross-sectional analysis
│
├── data/
│   ├── README.md                    # Data sources and instructions
│   └── sample/                      # 10-company sample for testing
│
├── outputs/
│   └── README.md                    # Output file descriptions
│
└── notebooks/
    └── analysis_walkthrough.ipynb   # Step-by-step notebook
```

---

## Pipeline Overview

```
Step 1: PDF Annual Reports (4,043 files)
            ↓
Step 2: MD&A Extraction (Python + pdfplumber)
            ↓
Step 3: Sentiment Scoring (Loughran-McDonald Dictionary)
            ↓
Step 4: BSE Master Match (fuzzy name matching)
            ↓
Step 5: NSE XBRL Financial Extraction
            ↓
Step 6: Cross-Sectional Analysis (1,422 companies)
```

---

## Setup

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
git clone https://github.com/yourusername/mda-sentiment-analysis.git
cd mda-sentiment-analysis
pip install -r requirements.txt
```

---

## Usage

Run each script in order:

```bash
# Step 1: Extract MD&A sections from PDFs
python scripts/01_mda_extractor.py

# Step 2: Score sentiment using LM dictionary
python scripts/02_sentiment_scorer.py

# Step 3: Match to BSE master list
python scripts/03_bse_matcher.py

# Step 4: Match to NSE financial filings
python scripts/04_nse_matcher.py

# Step 5: Extract XBRL financial data
python scripts/05_xbrl_extractor.py

# Step 6: Run cross-sectional analysis
python scripts/06_analysis.py
```

Each script reads from and writes to clearly named files. Configure input/output paths at the top of each script.

---

## Data Sources

| Source | What it provides | Access |
|--------|-----------------|--------|
| Company Annual Reports (PDF) | Raw MD&A text | BSE/MCA filings |
| BSE Company Master | Security Code, Group, ISIN | bseindia.com (free) |
| NSE Financial Results | XBRL URLs for FY2023 filings | nseindia.com (free) |
| NSE XBRL Files | Revenue, PAT, EPS, Equity, Assets | nseindia.com (free) |

Full data download instructions: see `data/README.md`

---

## Key Results

| Finding | Number |
|---------|--------|
| MD&As extracted | 4,043 |
| Companies in final dataset | 1,422 |
| Positive-tone firms — loss rate | 11.4% |
| Negative-tone firms — loss rate | 18.7% |
| PAT margin correlation with sentiment | r = 0.018 |
| ROE correlation with sentiment | r = -0.007 |
| Asset turnover: Positive / Neutral / Negative | 0.83 / 0.77 / 0.71 |
| A-group positive-tone loss rate | 5.5% |
| XT-group positive-tone loss rate | 14.6% |
| Avg words — High performers | 3,803 |
| Avg words — Loss-making firms | 3,226 |

---

## Methodology

**Sentiment Scoring:** Loughran-McDonald (LM) Master Dictionary — the standard lexicon for financial text analysis. Net sentiment = (Positive − Negative) / (Positive + Negative). Labels: Positive (> 0.1), Negative (< −0.1), Neutral.

**Financial Matching:** Two-pass fuzzy name matching (token sort ratio, threshold 82%) — Pass 1 on Standalone filings, Pass 2 on Consolidated filings for unmatched companies.

**XBRL Extraction:** BSE Ind-AS taxonomy (in-bse-fin namespace, 2020-03-31). Annual figures extracted using contextRef filter for full-year cumulative context.

**Performance Labels:** High (PAT margin ≥ 15%), Medium (5–15%), Low (0–5%), Loss (< 0%).

---

## Citation

If you use this code or dataset, please cite:

```
MD&A Sentiment Analysis: Does Management Tone Reflect Financial Reality?
Cross-Sectional Study of BSE-Listed Indian Companies, FY2023
July 2026
```

---

## License

MIT License — free to use, modify, and distribute with attribution.
