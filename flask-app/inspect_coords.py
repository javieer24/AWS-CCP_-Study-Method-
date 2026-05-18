#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find x-coordinate threshold between main content and sidebar in test11."""
import sys
import pdfplumber

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo11.pdf'

with pdfplumber.open(PDF) as pdf:
    # Check pages 3, 6, 9 (questions 1, 2, 3) to understand layout
    for pg_idx in [2, 5, 8]:
        page = pdf.pages[pg_idx]
        words = page.extract_words()
        print(f'\n=== PAGE {pg_idx+1} ===')
        for w in words[:60]:
            print(f'  x0={w["x0"]:6.1f} x1={w["x1"]:6.1f} top={w["top"]:6.1f}  {repr(w["text"])}')
