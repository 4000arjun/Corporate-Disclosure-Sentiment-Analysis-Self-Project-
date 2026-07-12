"""
Script 04 — NSE XBRL Matcher
==============================
Matches sentiment-scored companies to NSE financial filings using fuzzy name matching.
Two-pass: Standalone first, then Consolidated for unmatched companies.

INPUT:  mda_sentiment_scores.xlsx + nse_financial_results.csv
OUTPUT: matched_with_xbrl.xlsx

SETUP:  pip install rapidfuzz openpyxl pandas
USAGE:  python scripts/04_nse_matcher.py
"""

import re
import pandas as pd
from rapidfuzz import process, fuzz

# ── CONFIGURE ─────────────────────────────────────────────────────────────────
SENTIMENT_FILE = r"path\to\mda_sentiment_scores.xlsx"
NSE_FILE       = r"path\to\nse_financial_results.csv"   # from NSE website
OUTPUT_FILE    = r"path\to\matched_with_xbrl.xlsx"
THRESHOLD      = 82
# ─────────────────────────────────────────────────────────────────────────────

def std(n):
    n = str(n).upper().strip()
    n = re.sub(r'\bLIMITED\b','LTD',n)
    n = re.sub(r'\bAND\b','&',n)
    return re.sub(r'\s+',' ',n)

def match_pass(nse_df, sent_names, sent, already_matched):
    results = []
    for _, row in nse_df.iterrows():
        name  = std(row['COMPANY NAME'])
        avail = [(i,n) for i,n in enumerate(sent_names) if i not in already_matched]
        if not avail: break
        idxs, names = zip(*avail)
        match = process.extractOne(name, list(names), scorer=fuzz.token_sort_ratio)
        if match and match[1] >= THRESHOLD:
            si = idxs[list(names).index(match[0])]
            already_matched.add(si)
            results.append({
                'nse_company':    row['COMPANY NAME'],
                'matched_company':sent.iloc[si]['company_name'],
                'match_score':    round(match[1],1),
                'xbrl_url':       row.get('** XBRL',''),
                'bse_group':      sent.iloc[si].get('bse_group',''),
                'sentiment_label':sent.iloc[si]['sentiment_label'],
                'net_sentiment':  sent.iloc[si]['net_sentiment'],
                'pos_pct':        sent.iloc[si]['pos_pct'],
                'neg_pct':        sent.iloc[si]['neg_pct'],
                'uncertainty_pct':sent.iloc[si]['uncertainty_pct'],
                'word_count':     sent.iloc[si]['word_count'],
            })
    return results

def main():
    sent = pd.read_excel(SENTIMENT_FILE, engine='openpyxl')
    sent['bse_group'] = sent.get('bse_group', pd.Series([''] * len(sent))).str.strip()
    sent_names = sent['company_name'].apply(std).tolist()

    nse = pd.read_csv(NSE_FILE, encoding='latin1')
    nse.columns = nse.columns.str.strip().str.replace('ï»¿"','').str.replace('"','')

    filt = (nse['AUDITED / UNAUDITED']=='Audited') & (nse['PERIOD ENDED']=='31-Mar-2023')
    nse_sa = nse[filt & (nse['CONSOLIDATED / NON-CONSOLIDATED']=='Non-Consolidated')].drop_duplicates('COMPANY NAME')
    nse_co = nse[filt & (nse['CONSOLIDATED / NON-CONSOLIDATED']=='Consolidated')].drop_duplicates('COMPANY NAME')

    matched = set()
    p1 = match_pass(nse_sa, sent_names, sent, matched)
    p2 = match_pass(nse_co, sent_names, sent, matched)

    for r in p1: r['match_type'] = 'Standalone'
    for r in p2: r['match_type'] = 'Consolidated'

    final = pd.DataFrame(p1 + p2)
    final.to_excel(OUTPUT_FILE, index=False, engine='openpyxl')

    print(f"Pass 1 (Standalone): {len(p1):,}")
    print(f"Pass 2 (Consolidated): {len(p2):,}")
    print(f"Total matched: {len(final):,}")
    print(f"Saved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
