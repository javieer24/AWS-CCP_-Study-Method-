#!/usr/bin/env python3
"""Analyze x-coordinates of options vs question text vs explanation text."""
import pdfplumber

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\Randomized Test - AWS Certified Cloud Practitioner - Tutorials Dojo.pdf'

# Q6 is on page 16 (index 15), options: Unified Operations, Business Support+, Enterprise, Basic
# Q7 options start on page 18 (index 17)
# Q22 options on page 11 (index 10 - check)

with pdfplumber.open(PDF) as pdf:
    # Find Q6 options - page 16 (index 15)
    for pg_idx in [15, 16, 17, 18, 19]:
        page = pdf.pages[pg_idx]
        words = page.extract_words()
        print(f'\n=== PAGE {pg_idx+1} ===')
        # Show all words with x coordinates
        prev_top = -1
        line_words = []
        for w in words:
            if abs(w['top'] - prev_top) > 3 and line_words:
                line_text = ' '.join(line_words)
                x0 = min(lw['x0'] for lw in [w for w in words if abs(w['top'] - prev_top) < 3])
                print(f'  top={prev_top:6.1f} x0_first={x0:6.1f} text={repr(line_text[:80])}')
                line_words = []
            line_words.append(w['text'])
            prev_top = w['top']
        if line_words:
            line_text = ' '.join(line_words)
            print(f'  top={prev_top:6.1f} text={repr(line_text[:80])}')
