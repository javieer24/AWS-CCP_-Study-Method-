#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract flashcards from TD CardsFlahs PDF using OCR."""
import sys, json, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

from PIL import Image
import pdfplumber
import io

PDF = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\Documentation\CardsFlahs from TD.pdf'
FLASHCARDS_JSON = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\flashcards.json'

def extract_images_from_page(page):
    """Extract all images from a pdfplumber page as PIL Images."""
    images = []
    for img in page.images:
        try:
            # Get image data from the page
            x0, top, x1, bottom = img['x0'], img['top'], img['x1'], img['bottom']
            # Crop region from page render
            pil_page = page.to_image(resolution=200).original
            # Crop to image bounds (scale from points to pixels at 200dpi)
            scale = 200 / 72.0
            box = (int(x0 * scale), int(top * scale), int(x1 * scale), int(bottom * scale))
            cropped = pil_page.crop(box)
            images.append(cropped)
        except Exception as e:
            pass
    return images

def ocr_page(page):
    """OCR an entire page by rendering it as image."""
    try:
        pil_page = page.to_image(resolution=200).original
        text = pytesseract.image_to_string(pil_page, lang='eng', config='--psm 6')
        return text.strip()
    except Exception as e:
        return ''

print('Extracting flashcards via OCR...')
all_page_texts = []

with pdfplumber.open(PDF) as pdf:
    print(f'Total pages: {len(pdf.pages)}')
    for i, page in enumerate(pdf.pages):
        print(f'  Processing page {i+1}...', end='', flush=True)
        text = ocr_page(page)
        all_page_texts.append(text)
        # Show first 200 chars
        preview = text[:200].replace('\n', ' | ')
        print(f' {preview[:150]}')

# Save raw OCR output for inspection
raw_output = r'C:\Users\javie\Escritorio\CCP Certification\AWS-CCP_-Study-Method-\flask-app\data\flashcards_ocr_raw.txt'
with open(raw_output, 'w', encoding='utf-8') as f:
    for i, text in enumerate(all_page_texts):
        f.write(f'\n{"="*60}\n')
        f.write(f'PAGE {i+1}\n')
        f.write(f'{"="*60}\n')
        f.write(text)
        f.write('\n')

print(f'\nRaw OCR saved to: {raw_output}')
print('Review the raw output before parsing flashcards.')
