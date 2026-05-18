#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inspect structure of new PDFs to understand extraction approach."""
import sys
import pdfplumber

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PDFS = {
    'flashcards': r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\CardsFlahs from TD.pdf',
    'test11': r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo11.pdf',
}

for name, path in PDFS.items():
    print(f'\n{"="*60}')
    print(f'PDF: {name}')
    print(f'{"="*60}')
    with pdfplumber.open(path) as pdf:
        print(f'Total pages: {len(pdf.pages)}')
        # Show first 5 pages
        for i in range(min(5, len(pdf.pages))):
            page = pdf.pages[i]
            text = page.extract_text()
            print(f'\n--- Page {i+1} ---')
            if text:
                safe = text[:1200].encode('utf-8', errors='replace').decode('utf-8')
                print(safe)
            else:
                # Check if page has images
                imgs = page.images
                print(f'(no text) - images on page: {len(imgs)}')
