"""
Script 01 — MD&A Extractor
============================
Extracts the MD&A section from PDF annual reports.

INPUT:  Folder of PDF annual reports
OUTPUT: summary.xlsx + mda_text/ folder of .txt files

SETUP:  pip install pdfplumber openpyxl pandas
USAGE:  python scripts/01_mda_extractor.py
"""

import os, re
import pdfplumber
import pandas as pd

# ── CONFIGURE ─────────────────────────────────────────────────────────────────
PDF_FOLDER  = r"path\to\pdf_folder"
TEXT_FOLDER = r"path\to\mda_text_output"
OUTPUT_FILE = r"path\to\summary.xlsx"
# ─────────────────────────────────────────────────────────────────────────────

MDA_START = [
    r'management[\s\W]*(discussion|discussion\s*&\s*analysis)',
    r'md\s*&\s*a', r'mda\b', r'management\s*report',
]
MDA_END = [
    r'(standalone|consolidated)\s*(financial\s*)?(statements?|accounts?)',
    r'auditors?\s*report', r'independent\s*auditors?\s*report',
    r'balance\s*sheet', r'profit\s*(and|&)\s*loss',
    r'corporate\s*governance\s*report',
]

def find_mda_pages(pdf):
    start, end = None, None
    for i, page in enumerate(pdf.pages):
        try:
            text = (page.extract_text() or '').lower()
            if start is None:
                if any(re.search(p, text) for p in MDA_START):
                    start = i
            elif i > start + 1:
                if any(re.search(p, text) for p in MDA_END):
                    end = i
                    break
        except Exception:
            continue
    return start, end

def extract_mda(pdf_path):
    res = {'status':'not_found','confidence':'low','method':'heading',
           'start_page':None,'end_page':None,'word_count':0,'char_count':0,'text':'','notes':''}
    try:
        with pdfplumber.open(pdf_path) as pdf:
            start, end = find_mda_pages(pdf)
            if start is None:
                res['notes'] = 'No MD&A heading found'; return res
            end = end or min(start + 30, len(pdf.pages))
            text = '\n'.join(p.extract_text() or '' for p in pdf.pages[start:end])
            wc   = len(text.split())
            res.update({'status':'success','confidence':'high' if wc>1000 else ('medium' if wc>300 else 'low'),
                        'start_page':start+1,'end_page':end,'word_count':wc,'char_count':len(text),'text':text})
    except Exception as e:
        res.update({'status':'error','notes':str(e)[:100]})
    return res

def main():
    os.makedirs(TEXT_FOLDER, exist_ok=True)
    files   = [f for f in os.listdir(PDF_FOLDER) if f.lower().endswith('.pdf')]
    records = []
    print(f"Found {len(files):,} PDFs")
    for i, fname in enumerate(files):
        if i % 100 == 0: print(f"  [{i}/{len(files)}]...")
        res = extract_mda(os.path.join(PDF_FOLDER, fname))
        if res['text']:
            with open(os.path.join(TEXT_FOLDER, fname.replace('.PDF','.txt').replace('.pdf','.txt')), 'w', encoding='utf-8') as f:
                f.write(res['text'])
        records.append({'filename':fname,'status':res['status'],'confidence':res['confidence'],
                        'method':res['method'],'start_page':res['start_page'],'end_page':res['end_page'],
                        'word_count':res['word_count'],'char_count':res['char_count'],'notes':res['notes']})
    df = pd.DataFrame(records)
    df.to_excel(OUTPUT_FILE, index=False, engine='openpyxl')
    print(f"\n{df['status'].value_counts().to_string()}\nSaved: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
