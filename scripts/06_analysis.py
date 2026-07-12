"""
Script 06 — Cross-Sectional Analysis
=======================================
Runs the full sentiment vs financial performance analysis.
Produces a multi-sheet Excel with all findings.

INPUT:  xbrl_financials_final.xlsx
OUTPUT: xbrl_financials_analysis.xlsx

SETUP:  pip install openpyxl pandas numpy
USAGE:  python scripts/06_analysis.py
"""

import pandas as pd
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

# ── CONFIGURE ─────────────────────────────────────────────────────────────────
INPUT_FILE  = r"path\to\xbrl_financials_final.xlsx"
OUTPUT_FILE = r"path\to\xbrl_financials_analysis.xlsx"
# ─────────────────────────────────────────────────────────────────────────────

def main():
    df = pd.read_excel(INPUT_FILE, engine='openpyxl')
    df['bse_group'] = df['bse_group'].str.strip()

    # ── CLEAN ─────────────────────────────────────────────────────────────────
    df = df[df['xbrl_status'].str.startswith('ok', na=False)].copy()
    df = df[df['word_count'] >= 500].copy()
    df = df[df['net_profit_margin_pct'].between(-500, 500, inclusive='both')].copy()
    df['pat_revenue_flag'] = df['pat_cr'] > df['revenue_cr']
    df_clean = df[~df['pat_revenue_flag']].copy()
    df_clean = df_clean.drop_duplicates(subset='matched_company', keep='first')
    print(f"Clean dataset: {len(df_clean):,} companies")

    # ── SENTIMENT DISTRIBUTION ────────────────────────────────────────────────
    sent_dist = df_clean['sentiment_label'].value_counts().reset_index()
    sent_dist.columns = ['Sentiment','Count']
    sent_dist['Pct'] = (sent_dist['Count']/len(df_clean)*100).round(1)

    # ── SENTIMENT vs PERFORMANCE CROSSTAB ─────────────────────────────────────
    crosstab = pd.crosstab(df_clean['sentiment_label'], df_clean['performance_label'],
                           normalize='index').mul(100).round(1)

    # ── BY BSE GROUP ──────────────────────────────────────────────────────────
    grp = df_clean.groupby('bse_group').agg(
        companies        =('net_sentiment','count'),
        avg_net_sentiment=('net_sentiment','mean'),
        avg_margin       =('net_profit_margin_pct','mean'),
        avg_roe          =('roe_pct','mean'),
        avg_asset_turnover=('asset_turnover','mean'),
        avg_word_count   =('word_count','mean'),
        pct_positive     =('sentiment_label',lambda x:(x=='Positive').mean()*100),
        loss_rate_pos    =('performance_label',lambda x: 0),
    ).round(2)

    # Loss rate among positive-tone companies per group
    for g in grp.index:
        sub = df_clean[(df_clean['bse_group']==g)&(df_clean['sentiment_label']=='Positive')]
        grp.loc[g,'loss_rate_positive_tone'] = (
            (sub['performance_label']=='Loss').mean()*100 if len(sub)>0 else np.nan
        )
    grp = grp.round(2)

    # ── CORRELATIONS ──────────────────────────────────────────────────────────
    corr_data = {
        'Variable': ['PAT Margin %','ROE %','Asset Turnover','Word Count'],
        'Correlation with Net Sentiment': [
            df_clean['net_sentiment'].corr(df_clean['net_profit_margin_pct']),
            df_clean['net_sentiment'].corr(df_clean['roe_pct']),
            df_clean['net_sentiment'].corr(df_clean['asset_turnover']),
            df_clean['net_sentiment'].corr(df_clean['word_count']),
        ]
    }
    corr_df = pd.DataFrame(corr_data)
    corr_df['Correlation with Net Sentiment'] = corr_df['Correlation with Net Sentiment'].round(4)

    # ── WORD COUNT BY PERFORMANCE ─────────────────────────────────────────────
    wc = df_clean.groupby('performance_label')['word_count'].agg(['mean','median','count']).round(0)

    # ── ASSET TURNOVER BY SENTIMENT ───────────────────────────────────────────
    at = df_clean.groupby('sentiment_label')['asset_turnover'].agg(['mean','median']).round(4)

    # ── OVEROPTIMISTS & UNDERPROMISERS ────────────────────────────────────────
    overopt = df_clean[(df_clean['sentiment_label']=='Positive')&
                       (df_clean['performance_label']=='Loss')][
        ['matched_company','bse_group','net_sentiment','net_profit_margin_pct','roe_pct','word_count']
    ].sort_values('net_sentiment', ascending=False)

    underprom = df_clean[(df_clean['sentiment_label']=='Negative')&
                         (df_clean['performance_label']=='High')][
        ['matched_company','bse_group','net_sentiment','net_profit_margin_pct','roe_pct','word_count']
    ].sort_values('net_sentiment')

    # ── WRITE OUTPUT ──────────────────────────────────────────────────────────
    with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
        df_clean.to_excel(writer,   sheet_name='Full Dataset',           index=False)
        sent_dist.to_excel(writer,  sheet_name='Sentiment Distribution',  index=False)
        crosstab.to_excel(writer,   sheet_name='Sentiment vs Performance')
        grp.to_excel(writer,        sheet_name='By BSE Group')
        corr_df.to_excel(writer,    sheet_name='Correlations',            index=False)
        wc.to_excel(writer,         sheet_name='Word Count by Performance')
        at.to_excel(writer,         sheet_name='Asset Turnover by Sentiment')
        overopt.to_excel(writer,    sheet_name='Overoptimists',           index=False)
        underprom.to_excel(writer,  sheet_name='Underpromisers',          index=False)

    # ── FORMAT ────────────────────────────────────────────────────────────────
    wb = load_workbook(OUTPUT_FILE)
    hf = PatternFill('solid', start_color='1F4E79')
    hfont = Font(bold=True, color='FFFFFF')
    for ws in wb.worksheets:
        for cell in ws[1]:
            cell.fill = hf; cell.font = hfont
            cell.alignment = Alignment(horizontal='center')
        for col in ws.columns:
            w = max((len(str(c.value)) if c.value else 0) for c in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(w+2, 40)
    wb.save(OUTPUT_FILE)

    # ── PRINT SUMMARY ─────────────────────────────────────────────────────────
    print("\n=== KEY FINDINGS ===")
    print(f"Total companies: {len(df_clean):,}")
    print(f"\nSentiment distribution:\n{sent_dist.to_string(index=False)}")
    print(f"\nSentiment vs Performance:\n{crosstab.to_string()}")
    print(f"\nCorrelations:\n{corr_df.to_string(index=False)}")
    print(f"\nOveroptimists (Positive tone + Loss): {len(overopt)}")
    print(f"Underpromisers (Negative tone + High margin): {len(underprom)}")
    print(f"\nSaved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
