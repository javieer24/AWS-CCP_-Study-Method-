#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find coordinates of noise elements in test11."""
import sys, pdfplumber, re

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo11.pdf'

with pdfplumber.open(PDF) as pdf:
    page_height = pdf.pages[0].height
    print(f'Page height: {page_height}')

    # Check pages 3-12 for noise coordinates
    for pg_idx in range(2, 12):
        page = pdf.pages[pg_idx]
        words = page.extract_words()
        for w in words:
            text = w['text']
            # Look for date/time noise
            if re.match(r'\d{2}/\d{2}/\d{4},', text) or text in ('p.', 'm.', '3:44'):
                print(f'PAGE {pg_idx+1}: DATE NOISE  x0={w["x0"]:7.1f} top={w["top"]:7.1f} text={repr(text)}')
            # Look for Exam navigation noise
            if 'Exam' in text and w['x0'] >= 250:
                print(f'PAGE {pg_idx+1}: EXAM NOISE  x0={w["x0"]:7.1f} top={w["top"]:7.1f} text={repr(text)}')
            # Look for Randomized noise
            if 'Randomized' in text and w['x0'] >= 250 and w['top'] > 30:
                print(f'PAGE {pg_idx+1}: RAND NOISE  x0={w["x0"]:7.1f} top={w["top"]:7.1f} text={repr(text)}')
