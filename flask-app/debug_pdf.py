#!/usr/bin/env python3
import pdfplumber

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo.pdf'

with pdfplumber.open(PDF) as pdf:
    # Page 6 is index 5 (Q2 options page)
    for pg_idx in [5, 6, 7]:
        page = pdf.pages[pg_idx]
        words = page.extract_words()
        print(f'=== PAGE {pg_idx+1} WORDS WITH X POSITIONS ===')
        for w in words[:80]:
            x0 = w['x0']
            x1 = w['x1']
            top = w['top']
            text = w['text']
            print(f'  x0={x0:6.1f} top={top:6.1f}  text={repr(text)}')
        print()
