#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inspect test11 PDF more thoroughly to map question pattern."""
import sys
import pdfplumber
import re

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo11.pdf'

with pdfplumber.open(PDF) as pdf:
    print(f'Total pages: {len(pdf.pages)}')
    # Collect all text
    all_text = []
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        if text:
            all_text.append((i+1, text))

    print(f'Pages with text: {len(all_text)}')

    # Show pages 3-15 to understand question structure
    for pg_num, text in all_text[2:12]:
        print(f'\n{"="*50} PAGE {pg_num} {"="*50}')
        safe = text.encode('utf-8', errors='replace').decode('utf-8')
        print(safe[:800])
