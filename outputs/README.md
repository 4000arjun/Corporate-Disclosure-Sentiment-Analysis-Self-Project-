# Output Files

Each script in the pipeline produces one output file.

| Script | Output File | Description |
|--------|-------------|-------------|
| 01_mda_extractor.py | summary.xlsx | Status, word count, confidence for each PDF |
| 02_sentiment_scorer.py | mda_sentiment_scores.xlsx | LM scores per company |
| 03_bse_matcher.py | summary_final.xlsx | BSE group and ISIN added |
| 04_nse_matcher.py | matched_with_xbrl.xlsx | NSE XBRL URLs matched |
| 05_xbrl_extractor.py | xbrl_financials_final.xlsx | Revenue, PAT, EPS, Equity, Assets |
| 06_analysis.py | xbrl_financials_analysis.xlsx | Final analysis with all findings |

All output files are in Excel format with colour-coded rows and formatted headers.
