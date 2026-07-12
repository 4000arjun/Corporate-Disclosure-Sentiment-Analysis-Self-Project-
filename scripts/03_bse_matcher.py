"""
Script 03 — BSE Master Matcher
================================
Matches company names from summary.xlsx to BSE master list using fuzzy matching.
Adds BSE Code, Group (A/B/X/XT/Z), and ISIN to each company.

INPUT:  summary.xlsx + bse_master.csv
OUTPUT: summary_final.xlsx

SETUP:  pip install rapidfuzz openpyxl pandas
USAGE:  python scripts/03_bse_matcher.py
"""

import re
import pandas as pd
from rapidfuzz import process, fuzz
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font

# ── CONFIGURE ─────────────────────────────────────────────────────────────────
SUMMARY_FILE = r"path\to\summary.xlsx"
BSE_FILE     = r"path\to\bse_master.csv"      # merged T+1 and T+0
OUTPUT_FILE  = r"path\to\summary_final.xlsx"
THRESHOLD    = 85
# ─────────────────────────────────────────────────────────────────────────────

def std(n):
    n = str(n).upper().strip()
    n = re.sub(r'\bLIMITED\b','LTD',n)
    n = re.sub(r'\bAND\b','&',n)
    return re.sub(r'\s+',' ',n)

def extract_name(fn):
    m = re.search(r'^\d+-(.+)-2023\.PDF$', str(fn), re.I)
    return m.group(1).replace('_',' ').strip() if m else ''

def main():
    summary = pd.read_excel(SUMMARY_FILE, dtype=str, engine='openpyxl')
    bse     = pd.read_csv(BSE_FILE, dtype=str, encoding='latin1')

    summary['extracted_name'] = summary['filename'].apply(extract_name)
    summary['std_name']       = summary['extracted_name'].apply(std)
    bse['std_name']           = bse['Issuer Name'].apply(std)

    bse_names = bse['std_name'].tolist()
    results   = []

    print(f"Matching {len(summary):,} companies...")

    for _, row in summary.iterrows():
        name  = row['std_name']
        match = process.extractOne(name, bse_names, scorer=fuzz.token_sort_ratio)
        if match and match[1] >= THRESHOLD:
            idx  = bse_names.index(match[0])
            flag = 'OK' if match[1] >= 92 else 'Review'
            results.append({
                'BSE_Code':  bse.iloc[idx]['Security Code'],
                'BSE_Name':  bse.iloc[idx]['Issuer Name'],
                'BSE_Group': bse.iloc[idx]['Group'],
                'ISIN':      bse.iloc[idx]['ISIN No'],
                'Match_Score': round(match[1],1),
                'Flag':      flag,
            })
        else:
            results.append({'BSE_Code':'NOT FOUND','BSE_Name':'','BSE_Group':'','ISIN':'',
                            'Match_Score':round(match[1],1) if match else 0,'Flag':'Not on BSE'})

    for k, v in pd.DataFrame(results).items():
        summary[k] = v.values

    summary.to_excel(OUTPUT_FILE, index=False, engine='openpyxl')

    matched = sum(1 for r in results if r['BSE_Code'] != 'NOT FOUND')
    print(f"Matched: {matched:,} | Not found: {len(results)-matched:,}")
    print(f"Saved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
