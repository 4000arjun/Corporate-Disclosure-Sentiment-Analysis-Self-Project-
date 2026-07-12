"""
Script 05 — XBRL Financial Data Extractor
==========================================
Downloads and parses NSE XBRL files to extract financial data.
Uses the BSE Ind-AS taxonomy (in-bse-fin namespace, 2020-03-31).

INPUT:  matched_with_xbrl.xlsx
OUTPUT: xbrl_financials_final.xlsx

SETUP:  pip install requests openpyxl pandas lxml
USAGE:  python scripts/05_xbrl_extractor.py
NOTE:   Takes 1-2 hours for ~1,700 companies. Saves checkpoint every 100.
"""

import requests, time, re
import pandas as pd
import xml.etree.ElementTree as ET
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

# ── CONFIGURE ─────────────────────────────────────────────────────────────────
INPUT_FILE  = r"path\to\matched_with_xbrl.xlsx"
OUTPUT_FILE = r"path\to\xbrl_financials_final.xlsx"
# ─────────────────────────────────────────────────────────────────────────────

BSE_NS = "http://www.bseindia.com/xbrl/fin/2020-03-31/in-bse-fin"

TAGS = {
    'revenue':       ['RevenueFromOperations'],
    'pat':           ['ProfitLossForPeriod','ProfitLossForPeriodFromContinuingOperations'],
    'eps_basic':     ['BasicEarningsLossPerShareFromContinuingOperations',
                      'BasicEarningsLossPerShareFromContinuingAndDiscontinuedOperations'],
    'total_equity':  ['Equity','EquityAttributableToOwnersOfParent'],
    'total_assets':  ['Assets'],
}

def get_session():
    s = requests.Session()
    s.headers.update({
        'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer':'https://www.nseindia.com/',
    })
    try: s.get('https://www.nseindia.com', timeout=10); time.sleep(2)
    except: pass
    return s

def get_val(root, tag_list, ctx='Four'):
    for tag in tag_list:
        for el in root.findall(f'.//{{{BSE_NS}}}{tag}'):
            ref = el.get('contextRef','')
            if any(x in ref for x in ['Segment','Member','Axis']): continue
            if ctx and ctx not in ref: continue
            try: return float(el.text.strip().replace(',',''))
            except: continue
        for tag in tag_list:
            for el in root.findall(f'.//{{{BSE_NS}}}{tag}'):
                try: return float(el.text.strip().replace(',',''))
                except: continue
    return None

def extract(url, session):
    res = {k:None for k in TAGS}; res['status']='pending'
    if not url or str(url).strip() in ['','nan','None']:
        res['status']='no_url'; return res
    try:
        r = session.get(str(url).strip(), timeout=20)
        if r.status_code != 200: res['status']=f'http_{r.status_code}'; return res
        try: root = ET.fromstring(r.content)
        except ET.ParseError:
            cs = re.sub(r'&(?!amp;|lt;|gt;|quot;|apos;)','&amp;',r.content.decode('utf-8','ignore'))
            root = ET.fromstring(cs.encode())
        for k, tags in TAGS.items(): res[k] = get_val(root, tags)
        found = sum(1 for v in res.values() if v is not None and v!='pending')
        res['status'] = f'ok_{found}_fields'
    except requests.Timeout: res['status']='timeout'
    except Exception as e: res['status']=f'error:{str(e)[:60]}'
    return res

def perf(m):
    if pd.isna(m): return 'No Data'
    return 'High' if m>=15 else ('Medium' if m>=5 else ('Low' if m>=0 else 'Loss'))

def main():
    df  = pd.read_excel(INPUT_FILE, engine='openpyxl')
    print(f"Companies: {len(df):,} | XBRL URLs: {df['xbrl_url'].notna().sum():,}")
    ses = get_session()
    rows = []

    for i, row in df.iterrows():
        co = str(row.get('nse_company',''))
        if i % 100 == 0:
            print(f"  [{i}/{len(df)}]...")
            pd.DataFrame(rows).to_excel(OUTPUT_FILE.replace('.xlsx','_checkpoint.xlsx'), index=False, engine='openpyxl')
        fin = extract(row.get('xbrl_url',''), ses)
        rows.append({**{c:row.get(c,'') for c in ['nse_company','matched_company','bse_group','match_type',
                      'xbrl_url','sentiment_label','net_sentiment','pos_pct','neg_pct','uncertainty_pct','word_count']},
                    'revenue_cr':fin['revenue'],'pat_cr':fin['pat'],'eps_basic':fin['eps_basic'],
                    'total_equity_cr':fin['total_equity'],'total_assets_cr':fin['total_assets'],'xbrl_status':fin['status']})
        time.sleep(0.5)

    final = pd.DataFrame(rows)
    final['net_profit_margin_pct'] = (final['pat_cr']/final['revenue_cr']*100).round(2)
    final['roe_pct']               = (final['pat_cr']/final['total_equity_cr']*100).round(2)
    final['asset_turnover']        = (final['revenue_cr']/final['total_assets_cr']).round(4)
    final['performance_label']     = final['net_profit_margin_pct'].apply(perf)

    final.to_excel(OUTPUT_FILE, index=False, engine='openpyxl')
    ok = sum(1 for r in rows if 'ok_' in str(r['xbrl_status']))
    print(f"\nSuccessful: {ok:,}/{len(rows):,} | Saved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
