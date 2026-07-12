"""
Script 02 — LM Sentiment Scorer
=================================
Scores each MD&A using the Loughran-McDonald financial sentiment dictionary.

INPUT:  mda_text/ folder of .txt files + summary.xlsx
OUTPUT: mda_sentiment_scores.xlsx

SETUP:  pip install pysentiment2 openpyxl pandas
USAGE:  python scripts/02_sentiment_scorer.py
"""

import os, re
import pandas as pd
import pysentiment2
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

# ── CONFIGURE ─────────────────────────────────────────────────────────────────
MDA_FOLDER   = r"path\to\mda_text_folder"
SUMMARY_FILE = r"path\to\summary.xlsx"
OUTPUT_FILE  = r"path\to\mda_sentiment_scores.xlsx"
# ─────────────────────────────────────────────────────────────────────────────

def load_lm():
    lm_path = os.path.join(os.path.dirname(pysentiment2.__file__), 'static', 'LM.csv')
    lm = pd.read_csv(lm_path, encoding='latin1')
    return {
        'positive':     set(lm[lm['Positive']>0]['Word'].str.upper()),
        'negative':     set(lm[lm['Negative']>0]['Word'].str.upper()),
        'uncertainty':  set(lm[lm['Uncertainty']>0]['Word'].str.upper()),
        'litigious':    set(lm[lm['Litigious']>0]['Word'].str.upper()),
        'constraining': set(lm[lm['Constraining']>0]['Word'].str.upper()),
    }

def score(text, wl):
    tokens = re.findall(r'[A-Za-z]+', text.upper())
    n = len(tokens)
    if n == 0: return {}
    pos = sum(1 for t in tokens if t in wl['positive'])
    neg = sum(1 for t in tokens if t in wl['negative'])
    unc = sum(1 for t in tokens if t in wl['uncertainty'])
    lit = sum(1 for t in tokens if t in wl['litigious'])
    con = sum(1 for t in tokens if t in wl['constraining'])
    net = (pos-neg)/((pos+neg) or 1)
    return {'word_count':n,'lm_positive':pos,'lm_negative':neg,'lm_uncertainty':unc,
            'lm_litigious':lit,'lm_constraining':con,
            'pos_pct':round(pos/n*100,4),'neg_pct':round(neg/n*100,4),
            'uncertainty_pct':round(unc/n*100,4),'net_sentiment':round(net,4),
            'sentiment_label':'Positive' if net>0.1 else ('Negative' if net<-0.1 else 'Neutral')}

def main():
    print("Loading LM dictionary...")
    wl = load_lm()
    print(f"  Positive: {len(wl['positive']):,} | Negative: {len(wl['negative']):,}")

    summary = pd.read_excel(SUMMARY_FILE, dtype=str, engine='openpyxl')
    name_map = dict(zip(summary['filename'].str.upper(), summary.get('extracted_name', summary['filename'])))

    files   = [f for f in os.listdir(MDA_FOLDER) if f.lower().endswith('.txt')]
    results = []
    print(f"\nScoring {len(files):,} files...")

    for i, fname in enumerate(files):
        if i % 500 == 0: print(f"  [{i}/{len(files)}]...")
        key  = fname.upper().replace('.TXT','.PDF')
        text = open(os.path.join(MDA_FOLDER, fname), encoding='utf-8', errors='ignore').read()
        s    = score(text, wl)
        row  = {'filename':fname, 'company_name':name_map.get(key,'')}
        row.update(s)
        results.append(row)

    df = pd.DataFrame(results)
    df.to_excel(OUTPUT_FILE, index=False, engine='openpyxl')

    # Colour code
    wb = load_workbook(OUTPUT_FILE)
    ws = wb.active
    green  = PatternFill('solid', start_color='C6EFCE')
    red    = PatternFill('solid', start_color='FFC7CE')
    yellow = PatternFill('solid', start_color='FFEB9C')
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', start_color='1F4E79')
    lc = next(c.column for c in ws[1] if c.value=='sentiment_label')
    for row in ws.iter_rows(min_row=2):
        v = row[lc-1].value
        f = green if v=='Positive' else (red if v=='Negative' else yellow)
        for cell in row: cell.fill = f
    wb.save(OUTPUT_FILE)

    print(f"\n{df['sentiment_label'].value_counts().to_string()}\nSaved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
